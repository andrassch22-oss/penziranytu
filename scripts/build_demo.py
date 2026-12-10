"""Builds demo/index.html from the final dataset (data/final_hu_finance.jsonl).

Usage: python3 scripts/build_demo.py <score_before> <score_after> [percentile_before percentile_after]
Seed rows show a toggle between the original seed answer and the final answer
(improved with Adaption, then aligned and fact-checked row by row). The question shown is the dataset's `prompt`;
the original short question (`source_prompt`) is used as extra text for matching.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
final = [json.loads(l) for l in open(ROOT / "data" / "final_hu_finance.jsonl", encoding="utf-8")]
seed_n = sum(1 for _ in open(ROOT / "data" / "seed_hu_finance.jsonl", encoding="utf-8"))

CAT_RULES = [
    ("nyugdij", r"nyugdíj|NYESZ|öngondoskod"),
    ("allampapir", r"állampapír|MÁP|kincstár|takarékjegy"),
    ("hitel", r"hitel|kölcsön|THM|KHR|törleszt|Otthon Start|CSOK|babaváró"),
    ("ado", r"adó|szja|SZJA|szocho|járulék|NAV|kripto|illeték|kedvezmény"),
    ("befektetes", r"befektet|részvény|ETF|kötvény|tőzsde|alap\b|osztalék|portfóli|arany|diverzifik"),
    ("bank", r"bank|kártya|számla|utal|készpénz|csalás|adathalász"),
    ("megtakaritas", r"megtakar|vésztartalék|tartalék|kamat|inflác|betét"),
    ("munka", r"munka|bér|fizetés|diákmunka|állás|megbízás"),
    ("koltsegvetes", r"költségvetés|spórol|kiadás|előfizetés|lakbér|vásárl"),
]


def category(row):
    if row.get("category"):
        return row["category"]
    for cat, rx in CAT_RULES:
        if re.search(rx, row["prompt"] + " " + row["source_prompt"], re.I):
            return cat
    return "koltsegvetes"


rows = []
for r in final:
    alt = r["source_prompt"] if r["source_prompt"].strip() != r["prompt"].strip() else ""
    rows.append({"id": r["id"], "q": r["prompt"], "alt": alt, "before": r.get("seed_response"), "after": r["completion"],
                 "cat": category(r), "sources": r.get("sources") or ""})

args = sys.argv[1:]
meta = {"rows_before": seed_n, "rows_after": len(rows), "has_after": True,
        "score_before": args[0] if len(args) > 0 else None, "score_after": args[1] if len(args) > 1 else None,
        "pct_before": args[2] if len(args) > 2 else None, "pct_after": args[3] if len(args) > 3 else None,
        "note": ("A kiinduló 99 kérdés–válasz ehhez a projekthez készült, a változó tényeket 2026-os forrásokkal ellenőriztük. "
                 "Az Adaption több körben javította és bővítette az adatkészletet. Minden sort egyenként átnéztünk: "
                 "a kérdést a válaszhoz igazítottuk, a tényeket hivatalos forrásokból ellenőriztük (2026. decemberi állapot), "
                 "a hibás, ellenőrizhetetlen vagy ismétlődő sorokat kivettük. A pontszám az Adaption saját minőségértékelése "
                 "a második kör után (a későbbi körök pontszámát a README írja le).")}
html = (ROOT / "demo" / "template.html").read_text(encoding="utf-8")
html = html.replace("/*__DATA__*/null", json.dumps(rows, ensure_ascii=False))
html = html.replace("/*__META__*/null", json.dumps(meta, ensure_ascii=False))
(ROOT / "demo" / "index.html").write_text(html, encoding="utf-8")
print("demo rows:", len(rows), "with before/after:", sum(1 for r in rows if r["before"] and r["after"]))
