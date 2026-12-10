"""Step 6: prompt-answer alignment and line-by-line fact review (manual pass outside Adaption, December 2026).

Reads  data/intermediate/final_after_run2_review.jsonl  (300 rows, output of final_review.py)
       data/intermediate/alignment_edits.json           (every decision of the review)
Writes data/final_hu_finance.jsonl / .csv, data/intermediate/alignment_log.json and the snapshot
       data/intermediate/final_after_alignment.jsonl (264 rows), the input of scripts/add_expansion.py

Why: Adaption's Prompt Rephrase had turned the short questions into long, multi-part
requests (avg. 68 words) that the 90-180-word answers did not follow, and reading every
row showed more factual slips in the generated answers than the automatic checks had caught.
In this pass each prompt was cut back to the question the answer really answers (the long
Adaption prompt is kept in `adaption_prompt`), wrong or unverifiable statements were
corrected or removed, and near-duplicate or unusable rows were dropped.

Usage: python3 scripts/align_review.py
"""
import csv
import json
from pathlib import Path

from review_ops import NON_LATIN, apply_edits, finish

ROOT = Path(__file__).resolve().parent.parent
SNAP = ROOT / "data" / "intermediate" / "final_after_run2_review.jsonl"
EDITS = json.load(open(ROOT / "data" / "intermediate" / "alignment_edits.json", encoding="utf-8"))

rows = [json.loads(l) for l in open(SNAP, encoding="utf-8")]
comp = {r["id"][-4:]: r["completion"] for r in rows}
log = {"dropped": [], "rows": {}}
touched = apply_edits(comp, EDITS["rewrites"], EDITS["ops"])

out = []
for r in rows:
    k = r["id"][-4:]
    if k in EDITS["drops"]:
        log["dropped"].append({"id": r["id"], "source_prompt": r["source_prompt"], "reason": EDITS["drops"][k]})
        continue
    c = finish(comp[k])
    g = dict(r)
    g["adaption_prompt"] = r["prompt"]          # the long prompt written by Adaption's Prompt Rephrase
    g["prompt"] = EDITS["prompts"][k]           # the aligned prompt
    g["completion"] = c
    g["edited_in_review"] = k in touched            # completion changed in this review
    assert not NON_LATIN.search(g["prompt"] + g["completion"]), r["id"]
    log["rows"][r["id"]] = {"prompt_changed": g["prompt"] != r["prompt"], **touched.get(k, {})}
    out.append(g)

FIELDS = ["id", "prompt", "completion", "source_prompt", "adaption_prompt", "origin", "seed_id", "seed_response",
          "sources", "category", "persona_injection", "checklist_score", "checklist_max", "edited_in_review"]
for path in (ROOT / "data" / "final_hu_finance.jsonl", ROOT / "data" / "intermediate" / "final_after_alignment.jsonl"):
    with open(path, "w", encoding="utf-8") as f:
        for g in out:
            f.write(json.dumps({k: g.get(k) for k in FIELDS}, ensure_ascii=False) + "\n")
with open(ROOT / "data" / "final_hu_finance.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["id", "prompt", "completion", "origin", "seed_id", "category", "edited_in_review"])
    w.writeheader()
    for g in out:
        w.writerow({k: g[k] for k in w.fieldnames})
log["summary"] = {
    "rows_in": len(rows), "rows_out": len(out), "dropped": len(log["dropped"]),
    "prompts_changed": sum(v["prompt_changed"] for v in log["rows"].values()),
    "completions_edited": sum(1 for g in out if g["edited_in_review"]),
    "completions_rewritten": sum(1 for v in log["rows"].values() if v.get("rewritten")),
    "targeted_edits": len(EDITS["ops"]),
}
json.dump(log, open(ROOT / "data" / "intermediate" / "alignment_log.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(log["summary"])
