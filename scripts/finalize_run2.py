"""Turns the Adaption run-2 export into the final dataset files.

Usage: python3 scripts/finalize_run2.py <run2_export.jsonl>
Writes data/final_hu_finance.jsonl and .csv with:
  id, prompt (Adaption-rephrased), completion (Adaption-improved), source_prompt (prompt sent to run 2),
  origin (seed | adaption_expand_similar), seed_id, seed_response (original hand-written answer, seed rows only),
  checklist_score, checklist_max
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
seed = [json.loads(l) for l in open(ROOT / "data" / "seed_hu_finance.jsonl", encoding="utf-8")]
seed_by_q = {r["instruction"]: r for r in seed}
curated = [json.loads(l) for l in open(ROOT / "data" / "intermediate" / "curated_v2.jsonl", encoding="utf-8")]
cur_by_p = {r["prompt"]: r for r in curated}
run1 = [json.loads(l) for l in open(ROOT / "data" / "intermediate" / "adapted_run1.jsonl", encoding="utf-8")]

raw = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
NONE = (None, "None", "")
out = []
for k, r in enumerate(raw):
    src_p = r.get("instruction")
    prompt = r.get("enhanced_prompt") if r.get("enhanced_prompt") not in NONE else src_p
    comp = r.get("enhanced_completion") if r.get("enhanced_completion") not in NONE else r.get("response")
    cur = cur_by_p.get(src_p)
    origin = cur["origin"] if cur else "unknown"
    seed_row = None
    if cur and origin == "seed":
        seed_row = seed_by_q.get(run1[cur["run1_index"]]["prompt"])
    out.append({
        "id": f"penziranytu-{k + 1:04d}",
        "prompt": prompt,
        "completion": comp,
        "source_prompt": src_p,
        "origin": origin,
        "seed_id": seed_row["id"] if seed_row else None,
        "seed_response": seed_row["response"] if seed_row else None,
        "sources": seed_row["sources"] if seed_row else "",
        "category": seed_row["category"] if seed_row else "",
        "persona_injection": r.get("persona_injection") if r.get("persona_injection") not in NONE else None,
        "checklist_score": int(r["checklist_total_score"]) if r.get("checklist_total_score") not in NONE else None,
        "checklist_max": int(r["checklist_max_score"]) if r.get("checklist_max_score") not in NONE else None,
    })

with open(ROOT / "data" / "final_hu_finance.jsonl", "w", encoding="utf-8") as f:
    for o in out:
        f.write(json.dumps(o, ensure_ascii=False) + "\n")
with open(ROOT / "data" / "final_hu_finance.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["id", "prompt", "completion", "origin", "seed_id", "category", "checklist_score", "checklist_max"])
    w.writeheader()
    for o in out:
        w.writerow({k: o[k] for k in w.fieldnames})
from collections import Counter
print(len(out), Counter(o["origin"] for o in out))
print("seed rows matched:", sum(1 for o in out if o["seed_response"]))
