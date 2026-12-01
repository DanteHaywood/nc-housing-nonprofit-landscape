"""Score the held-out test set once: classify it with v001, evaluate, draw charts.

    python -m evals.score_test          # says how many API calls it needs, then stops
    python -m evals.score_test --yes    # makes the calls (60 on a cold cache)

The 60-organization test set (evals/labels/labels_test.csv, D-015) is scored
once per final prompt version, after prompt work on dev is done. Everything is
used as is: prompt v001, the model in config.yaml, the random seed, and the
NTEE map (D-018). The prompt version is fixed here on purpose.

Steps:
1. src/classify/run_dev.run(split="test") classifies the sheet with Claude and
   the random baseline, writing CSVs to data/processed/. Responses are cached,
   so a rerun makes no new calls and reproduces the same numbers.
2. evals/classify_eval.run(split="test") writes
   evals/results/classify_test__v001__{model}.{json,md,csv}.
3. evals/plot_confusion draws docs/images/{confusion,precision_recall}_test_v001_
   {light,dark}.png.
"""

import argparse
import logging
import sys

from evals.classify_eval import run as evaluate_split
from evals.plot_confusion import IMAGES_DIR, THEMES, plot, plot_precision_recall
from src.classify.run_dev import run as classify_split
from src.config import load_config, load_env

PROMPT_VERSION = "v001"  # the final prompt from dev work; don't change it here
SPLIT = "test"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--yes", action="store_true", help="allow more than 20 new API calls"
    )
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    load_env()  # ANTHROPIC_API_KEY from .env, unless already set in the shell
    config = load_config()

    print(
        f"Scoring the held-out {SPLIT} set with prompt {PROMPT_VERSION}. This is "
        "done once per final prompt version: don't tune the prompt on what you "
        "see here."
    )
    code = classify_split(config, PROMPT_VERSION, yes=args.yes, split=SPLIT)
    if code != 0:
        sys.exit(code)

    try:
        results = evaluate_split(config, SPLIT, PROMPT_VERSION)
    except (FileNotFoundError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    suffix = f"{SPLIT}_{PROMPT_VERSION}"
    for mode in THEMES:
        plot(results, mode, IMAGES_DIR / f"confusion_{suffix}_{mode}.png")
        plot_precision_recall(
            results, mode, IMAGES_DIR / f"precision_recall_{suffix}_{mode}.png"
        )
    print(f"Charts written to {IMAGES_DIR}")
    for name, s in results["scores"].items():
        print(
            f"{name:>7}: {s['correct']}/{s['n']} correct ({100 * s['accuracy']:.1f}%)"
        )


if __name__ == "__main__":
    main()
