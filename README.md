# Pénziránytű – a Hungarian personal-finance assistant for young adults

Submission to the **Adaption Dataset Challenge** (Hackyard × Adaption Labs, 2026) by Schauer András (solo).

**▶ Live demo:** https://andrassch22-oss.github.io/penziranytu/demo/

Pénziránytű ("money compass") answers everyday money questions **in Hungarian** for 18–25-year-olds: budgeting, bank accounts and card safety, savings, Hungarian government bonds, investing basics, taxes (including the under-25 income-tax exemption and the TBSZ long-term investment account), retirement savings, loans and first jobs. Answers follow the Hungarian rules in force in December 2026.

## Results at a glance

| | Original seed | Final dataset |
|---|---|---|
| Rows | 99 | 320 |
| **Adaption quality score (0–10)** | **6.0** | **6.8** after run 2, the last Adaption run we adopted; the published file: **6, 6, 6** in three separate evaluations |
| Adaption grade | C | C |
| Percentile among personal-finance datasets | 7.5 | 15.6 (run 2); published file 7.2–8.2 |
| Rows re-read against official sources in the last review | – | 320 (all) |
| Avg. answer length (words) | 46.7 | 161 |
| Answers pointing to an official source (NAV, MNB, ÁKK…) | 10% | 80% (83% counting NEAK, government offices and consumer-protection bodies) |
| Answers ending with a concrete next step | 33% | 88% |
| Contradictions with verified 2026 key figures | 0 | 0 |

Adaption scores come from Adaption's own data evaluation (screenshots in `eval/`); the last five rows come from our row-by-row review and our own automatic checks (`scripts/own_checks.py`).

**Read the Adaption score with care.** The published file is the run-2 output after two further review passes outside Adaption (rows dropped, prompts shortened, facts corrected), plus the rows of two later runs that passed the same review. Before step 10, Adaption's quick evaluation rated the reviewed file **5 to 6**, and it gave three different results (5, 6, 5) for three uploads of one identical file. After step 10 (yearly-change notes and country/year context in the prompts) the published file scored **6 in all three of three uploads** (percentile 7.5, 8.2, 7.2). Details are under [How stable is Adaption's score?](#how-stable-is-adaptions-score).

## The problem and who it is for

Hungarian is a mid-resource language with about 13 million speakers, and Hungarian personal finance is full of country-specific rules that general-purpose assistants often get wrong or answer in English terms: the 28% tax on deposit interest (15% personal income tax + 13% social contribution tax), tax-free retail government bonds, the 3- and 5-year tax schedule of the TBSZ account, the 20% state credit on voluntary pension savings, the under-25 income-tax exemption, the legal cap on loan APR (THM) and the Hungarian credit registry (KHR).

**Target users:** Hungarian university students and young employees (18–25) opening their first bank account, getting their first salary, or starting to save and invest. They need short, correct, plain-language answers that point to official sources, not product sales pitches.

**Practical value:** a fact-checked, Hungarian-language instruction dataset that can be used to fine-tune or ground an assistant for this audience, plus a working demo built on it.

## What is in this repository

| Path | What it is |
|---|---|
| `data/seed_hu_finance.jsonl` / `.csv` | **Original dataset**: 99 Hungarian instruction/response pairs in 9 categories written for this project, with the source used to check each time-sensitive fact |
| `data/final_hu_finance.jsonl` / `.csv` | **Improved dataset** (320 rows): the reviewed output of Adaption runs 2, 5 and 6, see below |
| `data/intermediate/` | Adaption exports and inputs, and the log of every review decision (`curation_dropped.json`, `final_review_log.json`, `alignment_edits.json`, `alignment_log.json`, `expansion_edits.json`, `run6_edits.json`, `expansion_log.json`) |
| `eval/` | Before/after evaluation: Adaption screenshots, score table and our own checks |
| `adaption/` | The blueprints (rule sets) used in the Adaption runs |
| `demo/index.html` | The assistant demo (single self-contained page, served via GitHub Pages) |
| `scripts/` | Scripts that build the seed, apply each review pass, run our checks and build the demo |

**Fields of the final dataset:** `id`, `prompt`, `completion`, `source_prompt` (the short question before Adaption's Prompt Rephrase), `adaption_prompt` (the long prompt Prompt Rephrase produced), `origin` (`seed`, `adaption_expand_similar` for rows Adaption generated in run 1, `adaption_expand_run5` for rows from the expansion run, `adaption_answers_run6` for the run-6 questions answered by Adaption), `seed_id` and `seed_response` (seed rows only), `sources`, `category`, `persona_injection`, `checklist_score` / `checklist_max` (Adaption's per-row checklist from the run the row comes from; it describes Adaption's text, before our review), `edited_in_review` (the answer was changed in our review). Ids 0001–0300 keep the numbering from before step 6, ids 0301–0499 number the run-5 output in export order, and ids 0501–0537 the run-6 rows; gaps mark dropped rows.

## Data source, license and how the work was done

- All 99 seed pairs were **written for this project**; no third-party text was copied. Time-sensitive facts (tax rates, limits, minimum wage, bond types, loan caps, family allowance) were checked against Hungarian sources (NAV, the official legal database njt.jog.gov.hu, MNB, ÁKK, and personal-finance news and comparison sites); the source of each seed row is stored in its `sources` field.
- Improved and additional rows were generated by **Adaption Adaptive Data** from the seed and reviewed as described below. For run 6 we wrote 37 new questions on topics the dataset lacked and let Adaption write the answers.
- **AI assistance outside Adaption.** This project was built with an AI assistant (Anthropic's Claude): it drafted the seed pairs, the scripts and the demo, and carried out the row-by-row review passes, checking current rules in official sources. "Review" below means these passes done outside Adaption, row by row, as opposed to Adaption's automated runs.
- **License:** data under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (see `LICENSE-DATA.md`), code under MIT.
- The data contains no personal, confidential or unsafe content.

## Approach – how we used Adaption

All Adaption steps were done in the Adaption web app (*Improve Data Quality* = Adaptive Data).

**1. Seed (99 rows).** Hungarian Q&A written for this project, one question per common situation, facts checked for 2026.

**2. Adaption run 1 – improve + expand.** Upload → *Instruction dataset* → column mapping (`instruction` → prompt, `response` → completion) → evaluation (**6.0/10, grade C**) → recipes: House Special, Prompt Deduplication, Hallucination mitigation, Checklist verification → blueprint with our rules (`adaption/blueprint.md`: Hungarian only, informal *te* form, 2026 reference facts, no personalised advice, 80–200-word answers ending with a next step) → length *Detailed*, safety classification on → expansion **+400 same-task rows** (no "other domain" rows, to stay Hungarian and on-topic). Result: 493 rows, **6.0 → 6.4 (+6.7%)**, 5 credits.

**3. Curation between the runs.** Reading the run-1 output showed real problems in part of the generated rows: invented terms ("személyi CDF"), a wrong claim that bank accounts are free by law for 18–27-year-olds, current deposit and bond rates tied to named banks, foreign topics (Greek inheritance tax, US tax returns), garbled Hungarian prompts and a few non-Latin characters. Adaption's per-row checklist also showed the most frequent weaknesses: missing "these figures change yearly" notes, greeting filler ("Szia!"), and prompts without context. We therefore:
- flagged every row automatically (`scripts/curate_run1.py`): unverified specific amounts or rates, named banks/products, foreign jurisdictions, trading advice, non-Latin characters, known hallucinations;
- spell-checked every prompt and answer with the Hungarian Hunspell dictionary;
- dropped flagged generated rows, near-duplicate prompts and rows with garbled questions, repaired two seed rows, fixed obviously misspelled prompts, and removed greeting filler (`scripts/build_curated_v2.py`).

493 → **331 rows** (all 99 seed rows kept). The reason for every dropped row is in `data/intermediate/curation_dropped.json`.

**4. Adaption run 2 – polish.** The curated set was uploaded again with **Prompt Rephrase** and Prompt Metadata Injection added to the recipes, and a stricter blueprint (`adaption/blueprint_run2.md`) targeting the checklist weaknesses: no greetings, no market rates or brand names, a short "2026 figures, check NAV/MNB/ÁKK" note whenever a figure is given, our 2026 reference figures, 90–180-word answers. No expansion. Result: 331 rows, **6.0 → 6.8 (+13.3%)**, percentile **7.2 → 15.6**, 4 credits. Prompt Rephrase turned the short questions into detailed, structured requests (avg. 6 → 69 words), and Persona Injection added a separate expert-persona field (kept as `persona_injection`).

**5. First review of the run-2 output.** We re-ran every automatic check on the run-2 output and read flagged rows. Adaption had introduced one factual error into a seed row (it claimed the KHR negative-list threshold is ten times the minimum wage; it is one minimum wage plus 90 days of delay) and a wrong worked net-wage example in two generated rows; Prompt Rephrase had left a few English words and three non-Latin character sequences in prompts. We fixed 32 spots and dropped 31 rows (foreign tax systems that slipped through, trading-signal questions, unclear terms, two answers about physical emergency stockpiles instead of an emergency fund). Log: `data/intermediate/final_review_log.json`. 331 → **300 rows**.

**6. Prompt–answer alignment and row-by-row fact review.** Two things were still wrong with the 300 rows, and neither shows up in an automatic check:
- *Prompts and answers no longer matched.* Prompt Rephrase had turned each question into a long request with a numbered list of sub-tasks (avg. 68 words), but the 90–180-word answers did not follow those lists. In Adaption's own run-2 checklists about a third of the rows failed the items on requested structure, format and coverage.
- *Facts.* Reading all 300 rows against official sources found errors the pattern checks had missed.

In this pass every prompt was cut back to the question its answer really answers (avg. 68 → 8 words; the long version is kept in `adaption_prompt`), every answer was read and checked, **206 answers were edited** (402 targeted edits and 22 full rewrites) and **36 rows were dropped** (near-duplicates, unverifiable or wrong content). Examples of what was corrected in generated answers:
- the home-savings (LTP) state subsidy described as available (it ended for contracts signed from 17 October 2018);
- the two student loans swapped (Diákhitel2 is the interest-free one);
- invented definitions of the FixMÁP and BMÁP government bonds;
- a claim that private donations reduce personal income tax (they do not; only the 1%+1% designation exists);
- an invented law on bank-account fees and a wrong description of how to get one's own credit report;
- outdated rules on the free cash-withdrawal limit and on carrying forward crypto losses;
- the Otthon Start home loan described as open (closed to new applicants in autumn 2026; the answer now also describes its successor, Wekerle Plusz).

One error came from **our own blueprint**: the reference list we gave Adaption in runs 2 and 3 said that customers pay a 0.45% transaction levy on transfers above 50,000 Ft. The levy is paid by the banks; every answer repeating the claim was corrected. Three more errors were in the seed itself (see [Seed errata](#seed-errata)).

The pass is reproducible: `scripts/align_review.py` applies `data/intermediate/alignment_edits.json` (every prompt, drop reason, rewrite and edit) to the 300-row snapshot and writes `alignment_log.json` and the result (`data/intermediate/final_after_alignment.jsonl`). Dataset after this step: **264 rows** (99 from the seed, 165 generated by Adaption).

**7. Adaption runs 3 and 4 – tried, not adopted.** Run 3 (before step 6) and run 4 (after step 6) used the same recipes without Prompt Rephrase: Reasoning traces, Hallucination mitigation, Checklist verification, House Special and Deduplication, 3 credits each. For run 4 we added a "fact fidelity" rule and corrected reference facts to the blueprint (`adaption/blueprint_run4.md`). Run 3 raised Adaption's score, run 4 lowered it (table below). We adopted neither output: each run rewrites every answer, and the rewritten answers would need a new row-by-row fact check. In the run-3 output, for example, the answer on free cash withdrawals had lost the statutory rule (two withdrawals, 300,000 Ft a month) and said that each bank sets the number.

**8. Adaption run 5 – expansion, mostly rejected.** To widen coverage we uploaded the final 264 rows again with *expand* switched on (about 200 new rows of the same task, no other domains) and a blueprint that listed topics the dataset still lacked (insurance, health-insurance status after graduation, payslips, renting, Erasmus, scams; `adaption/blueprint_run5.md`). Adaption generated 199 new rows. We reviewed every one and **kept 19**; the reason for each of the 180 drops is in `data/intermediate/expansion_edits.json`:
- about 65 repeated a topic already in the dataset;
- about 50 were built on a term or premise that does not exist in Hungarian finance (for example "kamutörvény", "NKF számla", "DIF");
- about 30 were about trading or about foreign systems (Brazilian Pix, US 401k and Roth accounts, Indian SEBI rules), which the dataset excludes;
- the rest were outside the 18–25 target group (company liquidation, pensioners' allowances), asked for named brands, personal advice or current market rates, or were vague.

The topic list in the blueprint was almost entirely ignored.

The 19 kept rows (for example renting out or selling a flat, switching bank accounts, overdrafts, the MNB debt-brake rules, tax for freelancers and in the first job, reporting fraud) were edited like the rest: 18 of them got targeted corrections, such as the TBSZ tax schedule, the investor-protection fund (BEVA, not BISZ) and the KHR listing rule. `scripts/add_expansion.py` applies the decisions and adds the rows (ids 0301–0499). Dataset: **283 rows** (99 seed, 184 generated by Adaption).

**9. Adaption run 6 – answers to targeted questions.** Since Adaption ignored the topic list in run 5, we wrote the missing questions ourselves: 37 short questions on health insurance after graduation and the European Health Insurance Card, travel and contents insurance, car costs, payslips, casual work and flat-rate taxation, the SZÉP card, renting (contract, deposit, sharing utility bills, housing support), Erasmus money matters, consumer rights (returns, warranty), gifts and loans within the family, and scams (money mules, fake job offers, "safety transfer" calls) (`data/intermediate/run6_gap_questions.csv`). They were uploaded without answers, with the "I don't have completion" option, so that Adaption wrote the answers (recipes: Deduplication, House Special, Hallucination mitigation, Checklist verification; blueprint `adaption/blueprint_run6.md`; length *Detailed*; 1 credit). The export was not downloaded; the 37 answers were read from the app's View tab, which shows all of them (`data/intermediate/run6_view_dump.txt`).

We checked every answer against official sources and **kept all 37 questions**, but 22 answers had to be rewritten and the other 15 corrected. Typical errors: the SZÉP card described with its three separate pockets, which were merged in 2023; the car tax attributed to the government office and to the State Treasury instead of the NAV; a statutory two-month cap and a mandatory interest-bearing account for rental deposits, which we could not find in any law; the old password-only Ügyfélkapu presented as still usable for most tasks, although it closed in January 2025; a payslip with a separate pension contribution, which has been part of the single 18.5% social security contribution since 2020; an EU court ruling on Erasmus grants that we could not find; a duty to apply for a TAJ number in person, although Hungarian citizens receive it at birth; and the consumer-protection authority named for private rental disputes. Two facts in Adaption's answers checked out and were kept: the 2026 daily public charge of casual work (4,800 Ft) and the 2026 health service contribution (12,300 Ft a month). The decisions are in `data/intermediate/run6_edits.json`. Dataset: **320 rows** (99 seed, 221 from Adaption runs).

**10. A targeted pass for Adaption's two most frequent failed checks** (`scripts/context_pass.py`, log in `data/intermediate/context_pass_log.json`). Adaption's per-row checklists (run-5 export, 463 rows) showed where the points were lost:
- "If the completion provides financial, tax, or legal guidance, it explicitly notes that specific figures, limits, or rules change yearly" – failed in 272 of 379 assessments. Only 175 of our 320 answers said *yearly*; many said only that the figures "can change". We added the word "évente" (yearly) to 45 existing caveats and one standard sentence to 45 answers that had none ("A vonatkozó szabályok és összegek évente változhatnak, ezért az aktuális részleteket mindig hivatalos forrásból ellenőrizd."). Eight purely conceptual answers (budgeting habits, diversification, the Sharpe ratio, real vs nominal rates) were left as they were. Now 313 of 320 answers carry a yearly-change note.
- "The prompt provides sufficient context or detail (e.g. specific country, region, or timeframe)" – the third most frequent failure. 225 prompts named neither the country nor the year. We added "Magyarországon", "magyar" or "2026-ban" to the 122 that depend on Hungarian rules (taxes, laws, products, fees, procedures), for example "Hogyan kell adózni a kriptovaluták után?" → "Hogyan kell adózni a kriptovaluták után Magyarországon 2026-ban?"; conceptual questions were left short.

No fact was changed in this pass. The standard sentence contains "ellenőrizd", so `scripts/own_checks.py` removes it before looking for a closing next step; otherwise it would count as one.

**11. Adaption run 7 on the published file – a 7.3 we did not adopt.** To make the published file trainable with AutoScientist (which only accepts datasets that have been through a run), we ran it through Adaption once more with only *Checklist verification* switched on, no blueprint and no expansion (4 credits). Adaption still rewrote every answer, and its rewrite scored **7.3, grade B, +21.7%** over the published text (6.0), percentile 7.2 → 10.8 (`eval/adaption_quality_final320.jpg`). This is the only time an Adaption output crossed 7.0. We did not adopt it: in the first 100 rows (View tab) the rewritten answers average 459 words against 157, 84 rows contain at least one number of two or more digits that is not in our reviewed answer (473 such numbers in total), and the ones we spot-checked include errors, for example a table giving bank-deposit interest tax as "15% SZJA (2026-tól 28%)" (it is 28% = 15% + 13% szocho, not a 2026 change) and mixing up the Diszkont Kincstárjegy with the Kincstári Takarékjegy. Checking 320 answers of this length again was not possible before the deadline, so the published dataset stays the reviewed text.


## Results

**Adaption's evaluation** (full table in `eval/adaption_scores.md`):

| Step | Rows | Score | Grade | Percentile |
|---|---|---|---|---|
| Original seed | 99 | 6.0 | C | 7.5 |
| After run 1 | 493 | 6.4 (+6.7%) | C | 8.4 |
| Curated run-1 output | 331 | 6.0 | C | 7.2 |
| **After run 2 (last adopted run)** | 331 | **6.8 (+13.3%)** | C | **15.6** |
| 300 reviewed rows, uploaded again (run-3 input) | 300 | 5.0 | C | 13.8 |
| After run 3 (not adopted) | 300 | 5.9 (+18.0%) | C | 13.8 |
| Same 300-row file, second upload | 300 | 6 | C | 7.9 |
| Same 300-row file, third upload | 300 | 5 | C | 7.8 |
| Final 264 rows after step 6 (run-4 input) | 264 | 5.0 | C | 7.2 |
| After run 4 (not adopted) | 264 | 4.6 (−8.0%) | D | 6.9 |
| Same 264-row file, uploaded again (run-5 input) | 264 | 5 | C | 6.9 |
| After run 5 (expansion; 19 of 199 new rows kept) | 463 | 4.1 (−18.0%) | D | 6.8 |
| 37 new questions without answers (run-6 input) | 37 | 5.0 | C | 12.2 |
| After run 6 (answers written by Adaption; all reviewed) | 37 | 4.2 (−16.0%) | D | 6.8 |
| **Published file after step 10, evaluated three times** | 320 | **6 / 6 / 6** | C | 7.5 / 8.2 / 7.2 |
| After run 7 (Adaption's rewrite of the published file; not adopted) | 320 | 7.3 (+21.7%) | B | 10.8 |

On the run-2 output Adaption reports easy / medium / hard requirement pass rates of 94.9% / 94.1% / 80.6%, and about half of the pairs pass 95–100% of their per-row quality checks. Its most frequently failed check is "factual accuracy; no fabricated details", which matches what we saw when reading the data and is why we added the review passes.

### How stable is Adaption's score?

After run 3 scored below run 2, we tested the measurement itself: we uploaded the identical 300-row file three times and went only as far as the free data evaluation. The results were **5 (percentile 13.8), 6 (7.9) and 5 (7.8)** (`eval/adaption_variance_test_a.jpg`, `_b.jpg`). The evaluation reports different average prompt and answer lengths for each upload of the same file, so it evidently scores a sample of the rows. What follows from this:
- a difference of about one point between two evaluations is within the noise of the measurement;
- the "before" value of a run is this same quick evaluation, so the relative gain of a run carries the same noise (in an earlier version of this README we called the relative gain the more reliable signal; the test does not support that);
- the percentile does not move in step with the score (a 6 was ranked lower than a 5).

**Run 4 lowered the score.** On the final, reviewed 264 rows the same recipes that had given +18.0% in run 3 gave **−8.0%** (5.0 → 4.6, grade C → D, percentile 7.2 → 6.9; `eval/adaption_quality_run4.jpg`). Two observations from the run-4 output (first 100 rows in the app's View tab):
- Adaption's own per-row checklist rated the rewritten answers 95% on average (23.8 of 25 points), while its overall quality score for the same output fell.
- In 77 of the 100 rows the rewritten answer contained at least one number of two or more digits that was neither in the reviewed answer nor in our reference list. Most are new worked examples, which the blueprint asked for, but some are new factual claims, and each would have to be checked again.

We read this as follows: once the data has been cleaned row by row, another automated pass adds nothing that this metric can see, and it re-opens the fact-checking work. A change of 0.4 points is also inside the noise band found above.

**Run 5 lowered it further** (5.0 → 4.1; `eval/adaption_quality_run5.jpg`). Its own diagnosis explains much of the drop: the most often failed quality check was "warns that financial or legal figures may change yearly", failed in 272 of 379 assessments (72%). Adaption's rewrites had removed most of these warnings: of the 264 input answers, 230 said that a figure or rule can change ("változhat", "változik", "módosulhat"); of Adaption's rewritten versions only 47 did, and 48 of its 199 new rows. Our final answers keep them (256 of 320).

**Run 6** scored 4.2. Its "before" value (5.0) rates the questions alone, without answers, so the −16.0% says little. The most often failed check was again the warning that rules can change yearly (15 of 23 applicable assessments); 12 of Adaption's 37 answers contained such a warning, 21 do after our review.

**What the Adaption score shows and what it does not.** Within a run, the adapted text scored above its input four times (+6.7%, +13.3%, +18.0%, +21.7%) and below it three times (−8.0%, −18.0%, −16.0%). The best results came from runs that rewrote and lengthened answers we had not yet fact-checked (run 2) or had fact-checked but would have to check again (runs 3 and 7). Across uploads the score moves by about a point for one and the same file, so it cannot tell our review passes apart from noise. For those we rely on the row-by-row reading and on deterministic checks.

**Our own checks** (`eval/own_checks.md`, seed → final): 99 → 320 rows; average answer 47 → 161 words; answers pointing to NAV/MNB/ÁKK/Kincstár 10% → 80% (83% with the wider list that also counts NEAK, government offices and consumer-protection bodies, which the run-6 topics point to); answers ending with a concrete next step 33% → 88% (the check looks for a fixed list of phrases, and several run-6 answers end with steps it does not recognise, such as "Kérd el…" or "Hívd fel…"); 100% of rows Hungarian; 0 duplicate or near-duplicate prompts; 0 rows contradicting the checked 2026 figures for the minimum wage, under-25 exemption, interest tax, TBSZ, pension credit or deposit insurance (the answers mention these figures 200 times, against 29 in the seed).

**What improved, in plain terms:** the seed gave short, correct but bare answers. The final answers explain the rule, give a worked example where it helps, say that the figures are 2026 values that can change, name the official place to check, and end with one practical next step. The dataset grew from 99 to 320 questions, covering topics the seed did not (e.g. family tax allowance, CSOK Plusz, home-office allowance, property-purchase duty, the szocho cap on capital income, selling or renting out a flat, switching bank accounts, health insurance after graduation, payslips, renting, consumer rights and common scams), and every row has now been read against official sources.

**Step 10 helped a little and consistently:** the same file scored 6 in three of three evaluations, where the reviewed files before it (300 and 264 rows) had scored 5 in four of five evaluations (`eval/adaption_eval_v7_a.jpg`, `_b.jpg`, `_c.jpg`). The quick evaluation reports whole numbers only, and a one-point step is the size of its noise, so we read this as a small real gain, not a proof.

**What did not reach our target:** we aimed for an Adaption score of 7.5 (grade B). Among the outputs we could stand behind, none got there: the best adopted run scored 6.8 (run 2), and the published file scores 6. Adaption's unreviewed rewrite of the published file reached 7.3 (step 11), which shows the target was reachable on this metric, but only by publishing text we had not checked. Adaption's most frequent failed check was factual accuracy, and we chose to fix or remove such rows outside Adaption rather than keep a larger, riskier dataset, even though the score does not reward this.

## Seed errata

The seed file is kept unchanged as the "before" state. The last review found three errors in it; the final dataset has the corrected text:
- `hu-fin-019` gave 10 million Ft as the limit of instant transfers; it has been 20 million Ft since 1 September 2023.
- `hu-fin-068` said gains on shares typically also carry the 13% social contribution tax; gains on exchange-traded shares bear the 15% personal income tax only.
- `hu-fin-089` described the Otthon Start home loan as open; it was closed to new applicants in autumn 2026.

## Limitations

- **Rules change.** The answers reflect the rules as of **December 2026**. Several figures change every half-year (bond coupons, loan APR cap, student-loan rate) and some 2027 changes were already adopted in late 2026 (e.g. a higher minimum wage from January 2027); these are not in the dataset. Answers tell the user to check NAV, MNB or ÁKK.
- **The review is not an expert audit.** Every row was read against official sources, but the review was AI-assisted and was not done by a tax adviser or lawyer. Errors can remain, especially in less common topics.
- **Adaption's checklist scores are stale for edited rows.** `checklist_score` describes Adaption's text before our review; 261 answers were edited afterwards (`edited_in_review`).
- **Coverage.** Topics are the common questions of students and young employees; complex cases (self-employment in depth, inheritance, cross-border taxation) are thin or excluded.
- **Not advice.** The assistant gives general information, not personalised financial, tax or legal advice.
- **Demo is retrieval-based.** The demo finds the closest question in the dataset and shows its answer; it does not generate new text.
- **No model was trained.** AutoScientist requires at least 1,000 training rows; with 320 rows it would have to add 680 Adaption-generated rows (7 credits), which we have not reviewed. In run 5, 180 of 199 generated rows failed our review.

## Team

- **Schauer András** – Corvinus University of Budapest, Finance and Accounting BSc (solo entry)
