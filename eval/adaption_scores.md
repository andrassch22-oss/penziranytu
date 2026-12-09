# Adaption's own evaluation, run by run

| Step | Rows | Quality score (0–10) | Grade | Percentile (personal-finance) | Avg. prompt / completion words (Adaption) |
|---|---|---|---|---|---|
| Original seed (run-1 input) | 99 | 6.0 | C | 7.5 | 7.0 / 46.5 |
| Run 1 output (improve + expand) | 493 | 6.4 | C | 8.4 | 6 / 147 |
| Curated run-1 output (run-2 input, after human review) | 331 | 6.0* | C | 7.2 | 6.4 / 109.2 |
| Run 2 output (final) | 331 | 6.8 | C | 15.6 | 68 / 165 |
| Final 300 rows after human review, uploaded again (run-3 input) | 300 | 5.0 | C | 13.8 | – |
| Run 3 output (not adopted) | 300 | 5.9 | C | 13.8 | 68 / 182 |

\* Adaption's quick evaluation of the curated file before run 2; it rates the same 6.0 as the original seed.

Run 3 was a third pass on the final, human-reviewed 300 rows (Reasoning traces, Hallucination mitigation, Checklist verification, House Special, Deduplication; no Prompt Rephrase; blueprint `adaption/blueprint_run3.md`). Adaption reported **+18.0%** relative improvement (5.0 → 5.9), but the absolute score stayed below run 2's 6.8 and the grade (C) and percentile (13.8) did not change. The run-2 output, scored 6.8, scored 5.0 on re-upload after we had dropped 31 of its rows and edited 34, so absolute scores are not stable across uploads; the relative gain within a run is the more reliable comparison. The run-3 output was not adopted.

Relative improvement reported by Adaption: run 1 **+6.7%**, run 2 **+13.3%**, run 3 **+18.0%** (not adopted). Overall from the original seed: **6.0 → 6.8 (+13.3%)**, percentile **7.5 → 15.6**.

Adaption also reports for run 2 (Measure page): easy / medium / hard requirement pass rates 94.9% / 94.1% / 80.6%; nearly half of the pairs pass 95–100% of their quality checks and about one in ten passes less than 80%. The most frequently failed check is "factual accuracy; no fabricated details".

Screenshots: `adaption_eval_before.jpg` (seed), `adaption_quality_run1.jpg`, `adaption_eval_run2_input.jpg`, `adaption_quality_run2.jpg`, `adaption_quality_run3.jpg`.
