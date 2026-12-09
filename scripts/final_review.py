"""Final manual review of the Adaption run-2 output (data/final_hu_finance.jsonl, written by finalize_run2.py).

- Drops generated rows that are off-topic for Hungarian young adults (foreign tax systems, project management),
  trading-signal style questions, unclear/garbled questions, and rows with a wrong worked calculation.
- Fixes factual errors Adaption introduced into seed rows and a few generated rows.
- Replaces English words / non-Latin characters that Prompt Rephrase left in prompts and answers.
Rewrites data/final_hu_finance.jsonl/.csv in place and records every change in data/intermediate/final_review_log.json.
Also writes the result to data/intermediate/final_after_run2_review.jsonl (300 rows): that snapshot is the input of the
next and last step, scripts/align_review.py, which produces the published data/final_hu_finance.jsonl (264 rows).
"""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
rows = [json.loads(l) for l in open(ROOT / "data" / "final_hu_finance.jsonl", encoding="utf-8")]

DROP = {  # source prompt -> reason
    "Hogyan vegyek ki részleges profitot biztonságosan?": "trading signal",
    "Hogyan érvényesíthetem a 179-es paragrafust?": "foreign (US tax code section 179)",
    "Hogyan kezeljem a túlzott hitelforrást?": "unclear question",
    "Hogyan őrizze meg a fegyelmem a veszteségnél?": "trading psychology, garbled",
    "Melyik technikai elemzés segít a belépésben?": "trading signal",
    "Mikor érvénytelenítsem a befektetési tézisemet?": "trading",
    "Mi a különbség a PMK és a PMS között?": "off-topic (project management)",
    "Melyik kanadai megtakarítási forma éri meg jobban?": "foreign (Canada)",
    "Hogyan működnek a magyar államtárlécek kamatai?": "garbled term",
    "Milyen szankciók várhatók a be nem jelentett vagyonra?": "unverifiable legal detail",
    "Hogyan osszam meg a jövedelmet kínai feleségemmel?": "off-topic",
    "Mi az államkészlet és a kötvény?": "garbled term",
    "Melyik részvény alkalmas hosszú távú növekedésre?": "stock-picking advice",
    "Milyen változások várhatók a közelgő adórendeletben?": "speculative, unverified future tax changes",
    "Hogyan csökkentsem a portfólióm kockázatát most?": "trading timing",
    "Mi a kettes adórendszer különbsége?": "unclear question",
    "Mi az a kiegészítő adó?": "unclear question",
    "Milyen szabályok vonatkoznak a kanadai T4-re?": "foreign (Canada)",
    "Milyen adókedvezmény jár kínai kisvállalkozásoknak?": "foreign (China)",
    "Hogyan működik a tőkebevetés?": "unclear term",
    "Mi a TBSZ törvényszemleges időtartama?": "garbled term",
    "Milyen új levonási lehetőségek vannak Kínában?": "foreign (China)",
    "Mi az a személyi mentesség?": "foreign concept (US personal exemption)",
    "Mennyi a törvényes kamat késedelmes fizetés esetén?": "unverified central-bank rate figures",
    "Mi a diákszakasz adómentessége?": "garbled term",
    "Hogyan számoljam ki az R-szoros értéket?": "trading",
    "Igényelhetek lakásvásárlási támogatást külföldi szolgálat után?": "unclear question",
    "Hogyan számoljam ki a nettó béremet bruttóból?": "wrong worked example (SZJA base)",
    "Hogyan számítják a nettó bért?": "wrong worked example (SZJA base)",
    "Mennyi legyen egy átlagos vészraktár?": "answered as a physical emergency stockpile, not money",
    "Hogyan építsem fel az első vészraktáramat?": "answered as a physical emergency stockpile, not money",
}

FIX = [  # (source prompt or None for all rows, field, old, new)
    ("Mi az a KHR lista, és mikor kerülök fel rá?", "completion",
     re.compile(r"Felkerülsz a listára, ha hitelszerződést kötsz, vagy ha tartozásod 90 napot meghaladó késedelembe kerül, illetve ha a tartozás meghaladja a minimálbér tízszeresét\. 2026-ban ez az összeg bruttó 3 228 000 forint feletti késedelem esetén automatikus bejegyzést eredményezhet\."),
     "A KHR minden hitelszerződésedet nyilvántartja. Negatív adatként akkor kerülsz fel, ha a lejárt tartozásod meghaladja a minimálbér összegét (2026-ban bruttó 322 800 forintot), és ez több mint 90 napig folyamatosan fennáll."),
    ("Hogyan adózik a TBSZ 2026-ban?", "completion",
     re.compile(r"mert ez megszakítja a lekötést és visszamenőlegesen a legmagasabb adókulcsot vonja maga után"),
     "mert ez megszakítja a lekötést, és a hozam a kivét időpontjától függő kulccsal (28% vagy 18%) adózik"),
    ("Milyen bankszámlát válasszak egyetemistaként?", "completion",
     re.compile(r"A 20–120 ezer forint közötti nyitási bónuszok vonzók"), "A nyitási bónuszok vonzók"),
    ("Milyen adókedvezmények járnak a többgyermekes családoknak?", "completion",
     re.compile(r"20 001 Ft, 39 999 Ft"), "20 000 Ft, 40 000 Ft"),
    ("Milyen adót fizet a kriptovaluta?", "completion",
     re.compile(r"Létezik egy kisösszegű kedvezmény is, amely 2026-ban ügyletenként legfeljebb 32 860 forint bevételig biztosít mentességet, de ennek éves és napi korlátai vannak\."),
     "Létezik egy kisösszegű ügyletekre vonatkozó mentesség is; ennek pontos értékhatárát és feltételeit a NAV tájékoztatójában ellenőrizd."),
    ("Mi a legjobb módja a takarékosságnak?", "completion",
     re.compile(r" A kiadások csökkentésére azonnal alkalmazható módszer a banki tranzakciós illeték optimalizálása: 50 000 forint felett már 0,45%-os díj terheli az utalást, ezért érdemes csoportosítani a fizetéseket\."), ""),
    ("Hogyan adózik a TBSZ 2026-ban?", "completion", re.compile(r"hozzáférhez a pénzhez, a hozam után 28% adót \(15% SZJA és 13% szocho\) kell fizetnie"),
     "hozzáférsz a pénzhez, a hozam után 28% adót (15% SZJA és 13% szocho) kell fizetned"),
    (None, "both", re.compile(r"a clarity érdekében"), "az áttekinthetőség érdekében"),
    (None, "both", re.compile(r"a current year mérleg"), "a tárgyévi mérleg"),
    (None, "both", re.compile(r"a current hatályos"), "a jelenleg hatályos"),
    (None, "both", re.compile(r"a current (szabályokat|feltételeket)"), r"az aktuális \1"),
    (None, "both", re.compile(r"szereplő current "), "szereplő aktuális "),
    (None, "both", re.compile(r"bullet pointok segítségével"), "felsorolás segítségével"),
    (None, "both", re.compile(r"bullet pointok"), "felsorolások"),
    (None, "both", re.compile(r"\(pl\. diverzifikáció, hedgelés, dollar-cost averaging\)"), "(pl. diverzifikáció, fedezeti ügyletek, költségátlagolás)"),
    (None, "both", re.compile(r"\(pl\. cost averaging\)"), "(pl. költségátlagolás)"),
    (None, "both", re.compile(r"az átlagolás \(cost averaging\)"), "a költségátlagolás"),
    (None, "both", re.compile(r"\(cost averaging\)"), "(költségátlagolás)"),
    (None, "both", re.compile(r"válaszkod"), "válaszod"),
    (None, "both", re.compile(r"Mention any fees, transaction costs, and tax implications associated with buying and holding government bonds in Hungary\."),
     "Említsd meg az állampapírok vásárlásával és tartásával járó díjakat, tranzakciós költségeket és adózási következményeket Magyarországon."),
    (None, "both", re.compile(r"meg公平 módon"), "meg igazságosan"),
    (None, "both", re.compile(r"аспекtusokra"), "szempontokra"),
    (None, "both", re.compile(r"Mely形式k"), "Mely formák"),
]
NON_LATIN = re.compile(r"[Ѐ-ӿ֐-ۿ぀-ヿ一-鿿]")

log = {"dropped": [], "fixed": []}
out = []
for r in rows:
    sp = r["source_prompt"]
    if sp in DROP and r["origin"] != "seed":
        log["dropped"].append({"id": r["id"], "source_prompt": sp, "reason": DROP[sp]})
        continue
    for target, field, rx, rep in FIX:
        if target is not None and target != sp:
            continue
        for f in (["prompt", "completion"] if field == "both" else [field]):
            new = rx.sub(rep, r[f])
            if new != r[f]:
                log["fixed"].append({"id": r["id"], "field": f, "pattern": rx.pattern[:80]})
                r[f] = new
    if not re.search(r'[.?!:)\]*"”»]\s*$', r["prompt"].strip()):
        # Prompt Rephrase cut a few prompts off at a closing quotation mark; fall back to the original question
        log["fixed"].append({"id": r["id"], "field": "prompt", "pattern": "truncated rephrased prompt -> source prompt"})
        r["prompt"] = sp
    assert not NON_LATIN.search(r["prompt"] + r["completion"]), r["id"]
    out.append(r)

# renumber ids
for k, r in enumerate(out):
    r["id"] = f"penziranytu-{k + 1:04d}"
(ROOT / "data" / "intermediate").mkdir(exist_ok=True)
for path in (ROOT / "data" / "final_hu_finance.jsonl", ROOT / "data" / "intermediate" / "final_after_run2_review.jsonl"):
    with open(path, "w", encoding="utf-8") as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
with open(ROOT / "data" / "final_hu_finance.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["id", "prompt", "completion", "origin", "seed_id", "category", "checklist_score", "checklist_max"])
    w.writeheader()
    for r in out:
        w.writerow({k: r[k] for k in w.fieldnames})
(ROOT / "data" / "intermediate").mkdir(exist_ok=True)
json.dump(log, open(ROOT / "data" / "intermediate" / "final_review_log.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("rows:", len(rows), "->", len(out), "| dropped", len(log["dropped"]), "| fixes", len(log["fixed"]))
