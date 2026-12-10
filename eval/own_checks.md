# Our own checks – before vs after

Automatic checks run by `scripts/own_checks.py` (no LLM involved).

| Check | Before (seed) | After (final dataset) |
|---|---|---|
| Rows | 99 | 320 |
| Avg. prompt length (words) | 6.8 | 8.2 |
| Avg. completion length (words) | 46.7 | 158.6 |
| Exact duplicate prompts | 0 | 0 |
| Near-duplicate prompts (case/accents/punctuation ignored) | 0 | 0 |
| Rows detected as Hungarian | 100% | 100% |
| Completions pointing to an official source (NAV, MNB, ÁKK…) | 10% | 80% |
| Completions naming an official body, wider list (adds NEAK, kormányablak/kormányhivatal, consumer-protection authority, conciliation board, Tempus) | 10% | 83% |
| Completions ending with a concrete next step | 33% | 88% |

## Key-fact consistency (2026 figures)

Rows that mention a topic and contain a known *wrong* figure for it.

| Fact | Rows mentioning (before → after) | Contradictions (before → after) |
|---|---|---|
| 2026 gross minimum wage = 322 800 Ft | 3 → 21 | 0 → 0 |
| 2026 under-25 SZJA exemption cap = 715 765 Ft/month | 6 → 34 | 0 → 0 |
| interest tax 15% SZJA + 13% szocho = 28% | 4 → 51 | 0 → 0 |
| TBSZ: 5-year lock-up, tax-free after 5 years | 8 → 53 | 0 → 0 |
| voluntary pension fund credit cap 150 000 Ft | 6 → 16 | 0 → 0 |
| deposit insurance 100 000 EUR | 2 → 25 | 0 → 0 |
