# Adaption's own evaluation, run by run

| Step | Rows | Quality score (0–10) | Grade | Percentile (personal-finance) | Avg. prompt / completion words (Adaption) |
|---|---|---|---|---|---|
| Original seed (run-1 input) | 99 | 6.0 | C | 7.5 | 7.0 / 46.5 |
| Run 1 output (improve + expand) | 493 | 6.4 | C | 8.4 | 6 / 147 |
| Curated run-1 output (run-2 input) | 331 | 6.0* | C | 7.2 | 6.4 / 109.2 |
| Run 2 output (last adopted run) | 331 | 6.8 | C | 15.6 | 68 / 165 |
| 300 reviewed rows, uploaded again (run-3 input) | 300 | 5.0 | C | 13.8 | – |
| Run 3 output (not adopted) | 300 | 5.9 | C | 13.8 | 68 / 182 |
| Same 300-row file, second upload (variance test) | 300 | 6 | C | 7.9 | – |
| Same 300-row file, third upload (variance test) | 300 | 5 | C | 7.8 | – |
| Final 264 rows after alignment and fact review (run-4 input) | 264 | 5.0 | C | 7.2 | 8.4 / 124.3 |
| Run 4 output (not adopted) | 264 | 4.6 | D | 6.9 | 8 / 160 |
| Same 264-row file, uploaded again (run-5 input) | 264 | 5 | C | 6.9 | – |
| Run 5 output (expansion; 19 of 199 new rows kept) | 463 | 4.1 | D | 6.8 | – |
| 37 new questions without answers (run-6 input) | 37 | 5.0 | C | 12.2 | – |
| Run 6 output (answers written by Adaption) | 37 | 4.2 | D | 6.8 | 9 / 137 |
| Published file after step 10 (yearly-change notes, country/year in prompts), upload 1 | 320 | 6 | C | 7.5 | 7.6 / 162.6 |
| Same file, upload 2 | 320 | 6 | C | 8.2 | 9.6 / 161.1 |
| Same file, upload 3 | 320 | 6 | C | 7.2 | 8.1 / 168.2 |
| Run 7 output (Checklist verification only; Adaption still rewrote every answer; not adopted) | 320 | 7.3 | B | 10.8 | 9 / 500 |

\* Adaption's quick evaluation of the curated file before run 2; it rates the same 6.0 as the original seed.

Relative improvement reported by Adaption: run 1 **+6.7%**, run 2 **+13.3%**, run 3 **+18.0%** (not adopted), run 4 **−8.0%** (not adopted), run 5 **−18.0%** (only 19 of its new rows adopted, after review), run 6 **−16.0%** (its "before" value rates questions without answers). From the original seed to the last adopted run: **6.0 → 6.8 (+13.3%)**, percentile **7.5 → 15.6**.

## Runs 3 and 4

Both used the same recipes: Reasoning traces, Hallucination mitigation, Checklist verification, House Special, Deduplication; no Prompt Rephrase; length *Detailed*; 3 credits each.

- **Run 3** took the 300 rows as they were after the first review of the run-2 output (long rephrased prompts, blueprint `adaption/blueprint_run3.md`). Adaption scored the uploaded file 5.0, although all of it had come out of run 2, which it had scored 6.8 (in between we had dropped 31 rows and edited 34). Result: 5.0 → 5.9 (+18.0%).
- **Run 4** took the final 264 rows after the prompt–answer alignment and the row-by-row fact review (short prompts, blueprint `adaption/blueprint_run4.md` with a "fact fidelity" rule and corrected reference facts). Result: 5.0 → 4.6 (**−8.0%**), grade C → D, percentile 7.2 → 6.9. In the first 100 output rows (View tab) Adaption's per-row checklist averaged 23.8 of 25 points (95%), and in 77 rows the rewritten answer contained at least one number of two or more digits that was neither in the reviewed answer nor in the reference list (mostly new worked examples, some new claims).

Neither output was adopted: each run rewrites every answer, and the rewritten answers would need a new row-by-row fact check.

## Run 5 (expansion)

Input: the final 264 rows again, with *expand* switched on (+200 rows, same task, no other domains), blueprint `adaption/blueprint_run5.md` listing the topics the dataset still lacked. Adaption returned 463 rows (one removed as a duplicate), 199 of them new. Result: 5.0 → 4.1 (**−18.0%**), grade D, percentile 6.8 (`adaption_eval_run5_input.jpg`, `adaption_quality_run5.jpg`).

Most frequently failed quality checks (Measure page): "warns that financial or legal figures may change yearly" 272 of 379 assessments failed (72%); "avoids invented detail" 45 of 461; "prompt gives enough context" 32 of 446; technical terms explained 22 of 461; everything else under 10. The first check fits a count in the export: 230 of the 264 input answers said that a figure or rule can change ("változhat", "változik", "módosulhat"), against 47 of Adaption's rewritten versions and 48 of its 199 new rows.

We reviewed all 199 new rows and kept 19 (see `data/intermediate/expansion_edits.json` for each decision); the rewritten versions of the 264 existing rows were not adopted.

## Run 6 (answers to targeted questions)

Input: 37 questions written for this project on topics the dataset lacked, uploaded without answers ("I don't have completion"), so Adaption wrote the answers. Recipes: Deduplication, House Special, Hallucination mitigation, Checklist verification; blueprint `adaption/blueprint_run6.md`; length *Detailed*; 1 credit. Result: 37 rows, 5.0 → 4.2 (**−16.0%**), grade C → D, percentile 12.2 → 6.8 (`adaption_quality_run6.jpg`). The "before" score rates the questions alone.

Most frequently failed quality checks (Measure page): "warns that financial or legal rules can change yearly" 15 of 23 applicable assessments; "keeps facts accurate and avoids invented claims" 2 of 12; "prefers factual precision over plausible detail" 4 of 37; "provides enough context" 3 of 35; everything else 1–2. Per-row checklist (View tab): 21 of the 37 answers reached the maximum of their checklist; the lowest were 15 of 20 (rental deposit) and 16 of 20 (Ügyfélkapu+), both answers that our review found wrong.

All 37 rows were kept after review; 22 answers were rewritten and 15 corrected (`data/intermediate/run6_edits.json`).

## Step 10 (no Adaption run)

The published file was evaluated three times after the targeted pass in `scripts/context_pass.py` (yearly-change notes in 313 of 320 answers, Hungary/2026 context in 122 prompts). All three quick evaluations gave **6** (percentile 7.5, 8.2, 7.2). The reviewed files before this pass had scored 5, 6, 5 (300 rows) and 5, 5 (264 rows) in their quick evaluations. The evaluations again report different average prompt and answer lengths for the same file, which confirms that they score a sample of rows.

## Run 7 (published file, not adopted)

Input: the published 320-row file, with only Checklist verification switched on, no blueprint, no expansion; 4 credits. Purpose: AutoScientist only trains on datasets that have been through a run. Result: 6.0 → 7.3 (**+21.7%**), grade C → B, percentile 7.2 → 10.8 (`adaption_quality_final320.jpg`). Adaption rewrote every answer anyway: in the first 100 rows the rewritten answers average 459 words (ours: 157), 84 rows contain numbers of two or more digits that are not in our text (473 in total), and spot checks found errors (deposit interest tax given as "15% SZJA (2026-tól 28%)"; Diszkont Kincstárjegy and Kincstári Takarékjegy mixed up). Adaption's per-row checklist on the rewritten text: 97.6% of points in the first 100 rows, 59 at the maximum.

AutoScientist was then configured on the original (our) columns: it requires at least 1,000 training rows, so it would add 680 generated rows (7 credits; training itself 0 credits with the free-month voucher, model Qwen3 4B Base, LoRA). Not launched.

## Variance test

The identical 300-row file (the run-3 input) was uploaded three times and evaluated without running any recipe:

| Upload | Score | Percentile | Screenshot |
|---|---|---|---|
| 1 (as run-3 input) | 5.0 | 13.8 | `adaption_quality_run3.jpg` (before value) |
| 2 | 6 | 7.9 | `adaption_variance_test_a.jpg` |
| 3 | 5 | 7.8 | `adaption_variance_test_b.jpg` |

The evaluation shows different average prompt and answer lengths for each upload of the same file, so it scores a sample of rows. A difference of about one point between two evaluations is therefore within the noise of the measurement; the "before" value of a run is this same quick evaluation, so a run's relative gain carries the same noise; and the percentile does not move in step with the score.

## Run 2 detail

Adaption also reports for run 2 (Measure page): easy / medium / hard requirement pass rates 94.9% / 94.1% / 80.6%; nearly half of the pairs pass 95–100% of their quality checks and about one in ten passes less than 80%. The most frequently failed check is "factual accuracy; no fabricated details".

Screenshots: `adaption_eval_before.jpg` (seed), `adaption_quality_run1.jpg`, `adaption_eval_run2_input.jpg`, `adaption_quality_run2.jpg`, `adaption_quality_run3.jpg`, `adaption_variance_test_a.jpg`, `adaption_variance_test_b.jpg`, `adaption_eval_run4_input.jpg`, `adaption_quality_run4.jpg`, `adaption_quality_run4_grade.jpg`, `adaption_eval_run5_input.jpg`, `adaption_quality_run5.jpg`, `adaption_quality_run6.jpg`, `adaption_eval_v7_a.jpg`, `adaption_eval_v7_b.jpg`, `adaption_eval_v7_c.jpg`, `adaption_quality_final320.jpg`.
