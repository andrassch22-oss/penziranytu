"""Step 6: prompt-answer alignment and line-by-line fact review (manual pass outside Adaption, December 2026).

Reads  data/intermediate/final_after_run2_review.jsonl  (300 rows, output of final_review.py)
       data/intermediate/alignment_edits.json           (every decision of the review)
Writes data/final_hu_finance.jsonl / .csv and data/intermediate/alignment_log.json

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
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SNAP = ROOT / "data" / "intermediate" / "final_after_run2_review.jsonl"
EDITS = json.load(open(ROOT / "data" / "intermediate" / "alignment_edits.json", encoding="utf-8"))

# language fixes applied to every completion
GLOBAL = [
    (r"\b([Aa]) (?=[aáeéiíoóöőuúüű]\w)", lambda m: ("Az " if m.group(1) == "A" else "az ")),  # a + vowel -> az
    (r"\bKezd el\b", "Kezdd el"),
    (r"magyar kiskereskedelmi állampapírok", "lakossági állampapírok"),
    (r"a magyar állampapírok kamata(i?) adómentes", r"a lakossági állampapírok kamata\1 adómentes"),
    (r"használd ki az adómentességet a magyar állampapírokban", "használd ki a lakossági állampapírok adómentességét"),
]
NON_LATIN = re.compile(r"[Ͱ-῿⺀-￯]")


def sent_spans(t):
    """Sentence = text up to . ! ? followed by whitespace + capital/quote/list marker, or a line break."""
    spans, start = [], 0
    for m in re.finditer(r'[.!?][”"\')]*(?=\s+[A-ZÁÉÍÓÖŐÚÜŰ„"*\-•\d]|\s*\n|\s*$)|\n', t):
        end = m.end()
        if t[start:end].strip():
            spans.append((start, end))
        start = end
    if t[start:].strip():
        spans.append((start, len(t)))
    return spans


def find_sent(t, snip):
    hits = [(a, b) for a, b in sent_spans(t) if snip in t[a:b]]
    assert len(hits) == 1, (snip, len(hits))
    return hits[0]


def tidy(t):
    t = re.sub(r"[ \t]+\n", "\n", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    t = re.sub(r" {2,}", " ", t)
    t = re.sub(r"\n +", "\n", t)
    return t.strip()


rows = [json.loads(l) for l in open(SNAP, encoding="utf-8")]
comp = {r["id"][-4:]: r["completion"] for r in rows}
log = {"dropped": [], "rows": {}}
touched = {}
for k, v in EDITS["rewrites"].items():
    comp[k] = v.strip()
    touched.setdefault(k, {"rewritten": True, "ops": 0, "deleted_sentences": []})
for op, k, *args in EDITS["ops"]:
    t = comp[k]
    info = touched.setdefault(k, {"rewritten": False, "ops": 0, "deleted_sentences": []})
    info["ops"] += 1
    if op == "sub":
        old, new = args
        assert t.count(old) == 1, (k, old[:60], t.count(old))
        comp[k] = t.replace(old, new)
    elif op == "del":
        a, b = find_sent(t, args[0])
        info["deleted_sentences"].append(t[a:b].strip())
        comp[k] = t[:a].rstrip(" ") + t[b:]
    elif op == "ins":
        a, b = find_sent(t, args[0])
        head, tail = t[:b].rstrip(" "), t[b:].lstrip(" ")
        comp[k] = head + ("" if head.endswith("\n") else " ") + args[1] + ("" if tail[:1] in ("\n", "") else " ") + tail
    else:
        raise ValueError(op)

out = []
for r in rows:
    k = r["id"][-4:]
    if k in EDITS["drops"]:
        log["dropped"].append({"id": r["id"], "source_prompt": r["source_prompt"], "reason": EDITS["drops"][k]})
        continue
    c = tidy(comp[k])
    for pat, rep in GLOBAL:
        c = re.sub(pat, rep, c)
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
with open(ROOT / "data" / "final_hu_finance.jsonl", "w", encoding="utf-8") as f:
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
