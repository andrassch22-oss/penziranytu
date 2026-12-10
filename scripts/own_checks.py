"""Our own before/after checks, complementing Adaption's built-in quality evaluation.

Usage: python3 scripts/own_checks.py data/seed_hu_finance.jsonl data/adapted_hu_finance.jsonl
Writes eval/own_checks.md and eval/own_checks.json.

Checks (all automatic, no LLM involved):
- size, average prompt/completion length
- exact and near-duplicate prompts
- share of rows that look Hungarian (accented letters + common function words)
- share of completions that point to an official source (NAV, MNB, ÁKK, Kincstár, Diákhitel)
- share of completions that end with a concrete next step (imperative cue words)
- key-fact consistency: rows mentioning a key topic must use the correct 2026 figure
"""
import json
import re
import statistics
import sys
import unicodedata
from collections import Counter
from pathlib import Path

HU_WORDS = {"a", "az", "és", "hogy", "nem", "is", "egy", "ha", "van", "meg", "kell", "vagy", "mint", "csak", "már", "után", "között"}
HU_CHARS = set("áéíóöőúüűÁÉÍÓÖŐÚÜŰ")
OFFICIAL = re.compile(r"\b(NAV|MNB|ÁKK|Kincstár|Államkincstár|Diákhitel Központ|allampapir\.hu|nav\.gov\.hu|mnb\.hu)", re.I)
# wider list, added with run 6, whose topics (health insurance, consumer rights, renting) point to other bodies
OFFICIAL_WIDE = re.compile(OFFICIAL.pattern[:-1] + r"|NEAK|kormányablak|kormányhivatal|fogyasztóvédelmi hatóság|békéltető testület|Tempus Közalapítvány)", re.I)
# the standard "rules change yearly" sentence added by context_pass.py contains "ellenőrizd"; it is removed
# before the next-step check so that it is not counted as a next step
STD_NOTE = re.compile(r"\s*A vonatkozó szabályok és (összegek|eljárások|díjak) évente változhatnak, ezért az aktuális \w+ mindig hivatalos forrásból ellenőrizz?(d|étek)\.")
NEXT_STEP = re.compile(r"(következő lépés|első lépés|érdemes|nézd meg|ellenőrizd|kezdd|kérdezd|számold ki|nyisd|állíts be|írd fel|hasonlítsd össze|keresd)", re.I)

# (topic regex, correct-figure regex, wrong-figure regex, description)
FACTS = [
    (r"minimálbér", r"322[\s. ]?800", r"\b(266[\s.]?800|290[\s.]?800|296[\s.]?400|347[\s.]?000)\b", "2026 gross minimum wage = 322 800 Ft"),
    (r"25 év alatt", r"715[\s. ]?765", r"\b(656[\s.]?785|576[\s.]?601|499[\s.]?952)\b", "2026 under-25 SZJA exemption cap = 715 765 Ft/month"),
    (r"kamatadó|betét.{0,40}kamat", r"28\s?%|15\s?%", r"\b(16|23|43)\s?%\s*(kamatadó|szja)", "interest tax 15% SZJA + 13% szocho = 28%"),
    (r"TBSZ", r"(5|öt)\s*év", r"\b(10|tíz)\s*év(es)? lekötés", "TBSZ: 5-year lock-up, tax-free after 5 years"),
    (r"nyugdíjpénztár", r"150[\s. ]?000", r"\b(200[\s.]?000|300[\s.]?000)\s*(forint|Ft).{0,30}jóváírás", "voluntary pension fund credit cap 150 000 Ft"),
    (r"betétbiztosítás|OBA", r"100[\s. ]?000\s*eur", r"\b(50[\s.]?000|200[\s.]?000)\s*eur", "deposit insurance 100 000 EUR"),
]


def load(p):
    rows = [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
    out = []
    for r in rows:
        prompt = r.get("prompt") or r.get("instruction") or ""
        comp = r.get("completion") or r.get("response") or ""
        if isinstance(prompt, list):
            prompt = " ".join(t.get("content", "") for t in prompt)
        if isinstance(comp, list):
            comp = " ".join(t.get("content", "") for t in comp)
        out.append((str(prompt), str(comp)))
    return out


def looks_hungarian(text):
    words = re.findall(r"\w+", text.lower())
    if not words:
        return False
    hu = sum(w in HU_WORDS for w in words) / len(words)
    acc = any(c in HU_CHARS for c in text)
    return acc and hu > 0.04


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[^a-z0-9 ]", "", "".join(c for c in s if unicodedata.category(c) != "Mn")).strip()


def stats(rows):
    n = len(rows)
    pw = [len(p.split()) for p, _ in rows]
    cw = [len(c.split()) for _, c in rows]
    exact = n - len({p for p, _ in rows})
    near = n - len({norm(p) for p, _ in rows})
    fact_rows, fact_bad = Counter(), Counter()
    bad_examples = []
    for p, c in rows:
        text = p + " " + c
        for topic, good, bad, desc in FACTS:
            if re.search(topic, text, re.I):
                fact_rows[desc] += 1
                if re.search(bad, text, re.I):
                    fact_bad[desc] += 1
                    bad_examples.append({"fact": desc, "prompt": p[:160]})
    return {
        "rows": n,
        "avg_prompt_words": round(statistics.mean(pw), 1),
        "avg_completion_words": round(statistics.mean(cw), 1),
        "exact_duplicate_prompts": exact,
        "near_duplicate_prompts": near,
        "hungarian_share": round(sum(looks_hungarian(p + " " + c) for p, c in rows) / n, 3),
        "official_source_share": round(sum(bool(OFFICIAL.search(c)) for _, c in rows) / n, 3),
        "official_body_wide_share": round(sum(bool(OFFICIAL_WIDE.search(c)) for _, c in rows) / n, 3),
        "next_step_share": round(sum(bool(NEXT_STEP.search(STD_NOTE.sub("", c).rstrip()[-260:])) for _, c in rows) / n, 3),
        "key_fact_rows": dict(fact_rows),
        "key_fact_contradictions": dict(fact_bad),
        "contradiction_examples": bad_examples[:20],
    }


def main():
    before, after = load(sys.argv[1]), load(sys.argv[2])
    sb, sa = stats(before), stats(after)
    Path("eval").mkdir(exist_ok=True)
    json.dump({"before": sb, "after": sa}, open("eval/own_checks.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    lines = ["# Our own checks – before vs after", "",
             "Automatic checks run by `scripts/own_checks.py` (no LLM involved).", "",
             "| Check | Before (seed) | After (final dataset) |", "|---|---|---|"]
    labels = [("rows", "Rows"), ("avg_prompt_words", "Avg. prompt length (words)"),
              ("avg_completion_words", "Avg. completion length (words)"),
              ("exact_duplicate_prompts", "Exact duplicate prompts"),
              ("near_duplicate_prompts", "Near-duplicate prompts (case/accents/punctuation ignored)"),
              ("hungarian_share", "Rows detected as Hungarian"),
              ("official_source_share", "Completions pointing to an official source (NAV, MNB, ÁKK…)"),
              ("official_body_wide_share", "Completions naming an official body, wider list (adds NEAK, kormányablak/kormányhivatal, consumer-protection authority, conciliation board, Tempus)"),
              ("next_step_share", "Completions ending with a concrete next step")]
    for k, lab in labels:
        b, a = sb[k], sa[k]
        if isinstance(b, float) and k.endswith("share"):
            b, a = f"{b:.0%}", f"{a:.0%}"
        lines.append(f"| {lab} | {b} | {a} |")
    lines += ["", "## Key-fact consistency (2026 figures)", "",
              "Rows that mention a topic and contain a known *wrong* figure for it.", "",
              "| Fact | Rows mentioning (before → after) | Contradictions (before → after) |", "|---|---|---|"]
    for _, _, _, desc in FACTS:
        lines.append(f"| {desc} | {sb['key_fact_rows'].get(desc, 0)} → {sa['key_fact_rows'].get(desc, 0)} | "
                     f"{sb['key_fact_contradictions'].get(desc, 0)} → {sa['key_fact_contradictions'].get(desc, 0)} |")
    if sa["contradiction_examples"]:
        lines += ["", "Flagged rows in the improved dataset:", ""]
        lines += [f"- {e['fact']}: “{e['prompt']}”" for e in sa["contradiction_examples"]]
    Path("eval/own_checks.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
