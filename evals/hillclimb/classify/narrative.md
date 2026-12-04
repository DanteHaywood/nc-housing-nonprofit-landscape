| round | change (one line) | dev accuracy (40 × 3) | dev vs baseline (paired) | test accuracy (60 × 3) | test vs v001 (paired) | not_housing precision (dev / test) | $/pass (dev) |
|---|---|---|---|---|---|---|---|
| 0 | baseline: v001 as is | 0.825 ± 0.107 | — | 0.839 ± 0.091 | — | 0.969 / 0.922 | $0.0121 |
| 1 | v002: special-population apartments are development, not supportive housing | 0.850 ± 0.112 | +0.025 ± 0.113 | 0.861 ± 0.087 | +0.022 ± 0.069 | 0.955 / 0.922 | $0.0128 (1.06×) |

Intervals are 95%, over organizations. Total API spend for the climb, including the final test runs: about $0.15.

## Summary

**Recommended change: none for now.** v002 is the best version on both dev and test, but its gain is within noise on both: +2.5 ± 11.3 points on dev and +2.2 ± 6.9 points on test. Keep v001 as the reported prompt, and keep v002 on file as an evidence-backed candidate.

**Versus baseline.** On test, v001 scored 83.9% and v002 scored 86.1%. Each was averaged over 3 runs of the 60 held-out organizations, which were scored once, at the end. The single-run v001 score in the README (85.0%) falls inside v001's run-to-run range on test, which was 81.7% to 85.0%. `not_housing` precision didn't change (0.922 on test for both). Cost per call rose about 6%, from the longer prompt.

**Why trust this.**
- The analyzer read only dev organizations. Test was never opened during the climb and was scored once.
- Headline numbers were recomputed from the raw per-run rows.
- Every call was served by `claude-haiku-5-5`, with no errors and no truncated answers.
- The change did what it was designed to do. The targeted development organizations went from 0 of 9 runs right to 9 of 9 on dev, and from 0 of 9 to 9 of 9 on test.
- The cost of the change was also predictable. Organizations hand-labeled `supportive_housing` that describe housing for a special population without naming services flipped to development: 1 on dev and 2 on test. The net is +1 organization on each set.

**What else was tried.** Nothing beyond round 1. After it, sorting the remaining 6 dev failures by cause found:
- 4 whose hand labels the analyzer judged inconsistent with the labeling guide.
- 2 genuinely ambiguous filings.

No prompt change could move accuracy beyond the noise floor, so the climb stopped rather than spend rounds inside the noise (guide Step 4.5).

**What would move the number next.**
1. **Review the hand labels on the supportive-housing vs. development boundary.** Two near-identical dev organizations carry opposite labels: special-population housing with no services named. No prompt can satisfy both. The labeling guide needs one rule, recorded in a decision entry, and the affected labels relabeled under it. The other flagged labels are rapid rehousing, free family lodging, and a crisis fund that pays rent among other needs.
2. **Re-run v001 and v002 on the corrected labels.** No API calls are needed, because every answer is cached.
3. **Collect more labeled organizations near that boundary.** The noise floor, not the prompt, is the limit at 40 dev organizations.
