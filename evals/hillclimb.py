"""Hill-climb runner: score one prompt version on the dev sheet, R runs per org.

    python -m evals.hillclimb --version v001 --variant baseline --reps 3 --yes
    python -m evals.hillclimb --version v002 --variant v1 --compare baseline --yes

Each run of each organization is one cached API call (run k lives in
data/interim/api_cache/{version}__{model}__rep{k}.jsonl; run 0 is the original
cache file, D-019). The runner writes the hill-climb record for the variant to
evals/hillclimb/classify/{variant}/:

- results.jsonl: one row per (org, run): grade, prediction, hand label, model,
  usage, stop reason, and the full prompt.
- errors.jsonl: runs that produced no scorable answer (API errors). They are
  never scored as wrong.
- traces/{ein}_rep{k}.json: the prompt and Claude's tool call, for the analyzer.
- summary.json: what the variant is and its headline numbers.

It prints accuracy with a 95% interval over organizations, accuracy per run,
not_housing precision (a guardrail), cost, and, with --compare, the paired
difference against an earlier variant. The climb uses only the dev sheet;
--split test is for the single final score of the baseline and the winner
(D-019).
"""

import argparse
import json
import logging
import math
import sys
from pathlib import Path
from typing import Any

import pandas as pd

from evals.classify_eval import EVALS_DIR, load_hand_labels, load_sample_groups
from src.classify.classifier import (
    STATUS_API_ERROR,
    STATUS_OK,
    TOOL_NAME,
    cache_path,
    classify_claude,
    eval_set_path,
    load_prompt,
    load_sheet,
    read_cache,
    render_prompt,
    uncached_eins,
)
from src.config import load_config, load_env

FLOW_DIR = EVALS_DIR / "hillclimb" / "classify"
CALL_LIMIT = 20
# $ per million tokens (first-party prices). Cost is derived from each row's
# served model and usage, never from config.
PRICES = {"claude-haiku-5-5": {"in": 0.10, "out": 0.50}}


def row_cost(model: str, usage: dict[str, Any]) -> float:
    """Dollar cost of one call from its usage block (cache reads at 0.1x input)."""
    price = PRICES[model]
    fresh = usage.get("input_tokens", 0)
    written = usage.get("cache_creation_input_tokens", 0) or 0
    read = usage.get("cache_read_input_tokens", 0) or 0
    tokens_in = fresh + 1.25 * written + 0.1 * read
    return (
        tokens_in * price["in"] + usage.get("output_tokens", 0) * price["out"]
    ) / 1e6


def tool_input(response: dict[str, Any]) -> dict[str, Any]:
    """The record_label tool input from a response dict, or {} if absent."""
    for block in response.get("content", []):
        if block.get("type") == "tool_use" and block.get("name") == TOOL_NAME:
            return block.get("input") or {}
    return {}


def run_variant(
    config: dict[str, Any],
    prompt_version: str,
    variant: str,
    reps: int,
    yes: bool,
    description: str,
    split: str = "dev",
) -> pd.DataFrame | None:
    """Classify a split's sheet (dev by default) `reps` times and write a record.

    Returns the scored rows (one per org and run), or None if more than
    CALL_LIMIT new calls are needed and `yes` is False.
    """
    labels = list(config["housing_labels"])
    model = config["model"]
    sheet_path = eval_set_path(config, split)
    sheet = load_sheet(sheet_path)
    hand = load_hand_labels(sheet_path, labels).set_index("ein")["hand_label"]
    groups = load_sample_groups(Path(config["paths"]["labels"])).set_index("ein")
    template = load_prompt(prompt_version)

    new_calls = sum(
        len(uncached_eins(sheet, config, prompt_version, rep)) for rep in range(reps)
    )
    print(
        f"{variant}: prompt {prompt_version} on {model}, {len(sheet)} orgs x {reps} "
        f"runs = {len(sheet) * reps} answers, {new_calls} new API calls."
    )
    if new_calls > CALL_LIMIT and not yes:
        print(f"More than {CALL_LIMIT} calls: rerun with --yes.", file=sys.stderr)
        return None

    out = FLOW_DIR / variant
    (out / "traces").mkdir(parents=True, exist_ok=True)
    rows, errors = [], []
    for rep in range(reps):
        predictions = classify_claude(sheet, config, prompt_version, rep=rep)
        cache = read_cache(cache_path(config, prompt_version, model, rep))
        for (_, org), (_, pred) in zip(
            sheet.iterrows(), predictions.iterrows(), strict=True
        ):
            ein = org["ein"]
            if pred["status"] == STATUS_API_ERROR:
                errors.append({"prompt_id": ein, "rep": rep, "class": "api_error"})
                continue
            response = cache[ein]["response"]
            served = response.get("model")
            if served != model:
                raise RuntimeError(
                    f"EIN {ein} run {rep}: served by {served}, not {model}"
                )
            prompt = render_prompt(template, org)
            correct = int(
                pred["status"] == STATUS_OK and pred["predicted"] == hand[ein]
            )
            rows.append(
                {
                    "prompt_id": ein,
                    "rep": rep,
                    "prompt": prompt,
                    "tags": [groups.loc[ein, "sample_group"], hand[ein]],
                    "grade": {"correct": correct},
                    "predicted": pred["predicted"],
                    "hand_label": hand[ein],
                    "reason": pred["reason"],
                    "status": pred["status"],
                    "model": served,
                    "stop_reason": response.get("stop_reason"),
                    "usage": response.get("usage", {}),
                    "cost_usd": round(row_cost(served, response.get("usage", {})), 7),
                }
            )
            trace = [
                {"role": "user", "content": prompt},
                {
                    "role": "tool_call",
                    "name": TOOL_NAME,
                    "content": json.dumps(tool_input(response), ensure_ascii=False),
                },
            ]
            (out / "traces" / f"{ein}_rep{rep}.json").write_text(
                json.dumps(trace, indent=1, ensure_ascii=False), encoding="utf-8"
            )

    with (out / "results.jsonl").open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    with (out / "errors.jsonl").open("w", encoding="utf-8") as f:
        for row in errors:
            f.write(json.dumps(row) + "\n")
    table = pd.DataFrame(rows)
    summary = {
        "description": description,
        "target": "system_prompt",
        "prompt_version": prompt_version,
        "model": model,
        "reps": reps,
        **headline(table),
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return table


def per_case(table: pd.DataFrame) -> pd.Series:
    """Each organization's mean correctness across runs."""
    return (
        table.assign(c=table["grade"].map(lambda g: g["correct"]))
        .groupby("prompt_id")["c"]
        .mean()
    )


def interval(values: pd.Series) -> tuple[float, float]:
    """Mean and 95% half-width (normal approximation) over organizations."""
    n = len(values)
    sd = values.std(ddof=1) if n > 1 else 0.0
    return float(values.mean()), 1.96 * float(sd) / math.sqrt(n) if n else 0.0


def headline(table: pd.DataFrame) -> dict[str, Any]:
    """Accuracy (with interval), accuracy per run, not_housing precision, cost."""
    mean, half = interval(per_case(table))
    correct = table["grade"].map(lambda g: g["correct"])
    by_rep = correct.groupby(table["rep"]).mean().round(4).to_dict()
    said_nh = table["predicted"] == "not_housing"
    nh_precision = (
        float((table.loc[said_nh, "hand_label"] == "not_housing").mean())
        if said_nh.any()
        else None
    )
    return {
        "accuracy": round(mean, 4),
        "accuracy_ci95": round(half, 4),
        "accuracy_by_run": {str(k): v for k, v in by_rep.items()},
        "not_housing_precision": round(nh_precision, 4) if nh_precision else None,
        "cost_usd_per_pass": round(
            float(table["cost_usd"].sum()) / table["rep"].nunique(), 5
        ),
        "answers": len(table),
    }


def load_variant(variant: str) -> pd.DataFrame:
    """Read a variant's results.jsonl."""
    path = FLOW_DIR / variant / "results.jsonl"
    return pd.read_json(path, lines=True, dtype={"prompt_id": str})


def paired_difference(new: pd.DataFrame, old: pd.DataFrame) -> tuple[float, float]:
    """Mean per-organization accuracy change (new - old) and its 95% half-width."""
    a, b = per_case(new), per_case(old)
    return interval((a - b.reindex(a.index)).dropna())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--version", required=True, help="prompt version, e.g. v002")
    parser.add_argument("--variant", required=True, help="record name, e.g. v1")
    parser.add_argument("--reps", type=int, default=3)
    parser.add_argument("--compare", help="earlier variant for a paired difference")
    parser.add_argument("--description", default="")
    parser.add_argument("--yes", action="store_true", help="allow > 20 new API calls")
    parser.add_argument(
        "--split", choices=["dev", "test"], default="dev", help="test: final score only"
    )
    args = parser.parse_args()
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(message)s")
    load_env()
    table = run_variant(
        load_config(),
        args.version,
        args.variant,
        args.reps,
        args.yes,
        args.description,
        args.split,
    )
    if table is None:
        sys.exit(1)
    h = headline(table)
    print(
        f"accuracy {h['accuracy']:.3f} +/- {h['accuracy_ci95']:.3f} "
        f"(runs: {h['accuracy_by_run']}), not_housing precision "
        f"{h['not_housing_precision']}, ${h['cost_usd_per_pass']:.4f} per pass"
    )
    if args.compare:
        diff, half = paired_difference(table, load_variant(args.compare))
        print(f"vs {args.compare}: {diff:+.3f} +/- {half:.3f} (paired, per org)")


if __name__ == "__main__":
    main()
