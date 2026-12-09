"""Builds data/curated_v2.jsonl: run-1 output after manual review, ready for the second Adaption pass.

Steps
1. Drop Adaption-generated rows with high-risk flags (scripts/curate_run1.py): unverified figures, named
   banks/products, foreign jurisdictions, trading advice, non-Latin characters, known hallucinations.
2. Drop generated rows whose prompt is garbled Hungarian (hunspell, data/spellcheck_run1.json) unless the
   prompt can be repaired with a clear meaning (PROMPT_FIX), and rows with 5+ misspellings in the answer.
3. Drop near-duplicate generated prompts (DUPLICATES).
4. Repair specific seed rows individually (SEED_FIX) and normalise small typos.
5. Remove greeting filler ("Szia!") from the start of answers.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
rows = [json.loads(l) for l in open(ROOT / "data" / "intermediate" / "adapted_run1.jsonl", encoding="utf-8")]
report = {e["i"]: e for e in json.load(open(ROOT / "data" / "intermediate" / "curation_report.json", encoding="utf-8"))}
spell = {e["i"]: e for e in json.load(open(ROOT / "data" / "intermediate" / "spellcheck_run1.json", encoding="utf-8"))}

BENIGN = {"ban", "fintech", "neobankot", "kripto", "ETF-nek", "ETF-stratégia", "Sharpe-ráta", "kata",
          "lakástakarékpénztár", "CSOK-pluszt", "diákhiteltörlesztési", "nyugdíjmegtakarítás", "adóvisszatérítést",
          "adóvisszatérítésnek", "MiFID-teszt", "legadóoptimalizáltabb", "volatilis"}

PROMPT_FIX = {
    "Milyen adókedvezményeket vehetek igénybe családakkal?": "Milyen adókedvezményeket vehetek igénybe gyermekes családként 2026-ban?",
    "Milyen adóvonatok vonatkoznak magánszemély autójának eladására?": "Milyen adót kell fizetnem, ha magánszemélyként eladom az autómat?",
    "Milyen adó terheli at atólagos kamatokat?": "Milyen adó terheli a bankbetétek kamatát?",
    "Mi a difference a megtakarítási és befektetési számla között?": "Mi a különbség a megtakarítási és a befektetési számla között?",
    "Mi a legjobb megtakarítási stratégia studenteknek?": "Mi a legjobb megtakarítási stratégia egyetemistáknak?",
    "Milyen adókedvezmény jár egy studentnek?": "Milyen adókedvezmények járnak egyetemistáknak?",
    "Hogyan kellbe a NAV rendszerbe belépni?": "Hogyan lépek be a NAV online rendszerébe?",
    "Milyen megtakarítási lehetőségek vannak studenteknek?": "Milyen megtakarítási lehetőségek vannak egyetemistáknak?",
    "Milyen adóvonatok terhelik a befektetési hozamot?": "Milyen adó terheli a befektetési hozamot?",
    "Mennyi a maximum hitelkeret studentnek?": "Mekkora hitelkeretet kaphatok egyetemistaként?",
    "Milyen befektetési stratégiát válasszon egy student?": "Milyen befektetési stratégiát válasszon egy egyetemista?",
    "Hogyan igényelhetek supports-t egyéni vállalkozóként?": "Milyen támogatásokat igényelhetek egyéni vállalkozóként?",
    "Milyen banki szolgáltatások ingyenesek studenteknek?": "Milyen banki szolgáltatások ingyenesek egyetemistáknak?",
    "Milyen adókedvezmény jár egyszüli anyának?": "Milyen adókedvezmény jár egyedülálló szülőnek?",
    "Milyen hitelt érdemes felvenni studentnek?": "Milyen hitelt érdemes felvenni egyetemistaként?",
    "Hogyan kerüljem el a hitalkártya kamatokat?": "Hogyan kerüljem el a hitelkártya kamatait?",
    "Milyen befektetés ajánlott kezdőknak Magyarországon?": "Milyen befektetés ajánlott kezdőknek Magyarországon?",
    "Hogyan adózok a kripto-pénzből származó nyereség után?": "Hogyan adózom a kriptovalutákon elért nyereség után?",
    "Milyen adóvonzatai vannak a kripto-eszközöknek?": "Milyen adóvonzatai vannak a kriptoeszközöknek?",
    "Hogyan kezeljek egy kis student költségvetést?": "Hogyan kezeljek egy szűkös egyetemista költségvetést?",
    "Mi az a diversifikáció befektetéseknél?": "Mi a diverzifikáció a befektetéseknél?",
    "Hogyan csökkentssem a banki költségeimet?": "Hogyan csökkentsem a banki költségeimet?",
    "Hogyan kezeldem a diákhitel visszafizetését?": "Hogyan kezeljem a diákhitel visszafizetését?",
    "Hogyan működik a diákhiteltörlesztési moratórium?": "Hogyan működik a diákhitel törlesztésének szüneteltetése?",
    "Milyen adóvisszatérítést kapok a nyugdíjmegtakarítás után?": "Mennyi adójóváírást kapok a nyugdíj-megtakarításom után?",
    "Milyen adóvisszatérítést kapok egészségpénztári befizetés után?": "Mennyi adójóváírást kapok egészségpénztári befizetés után?",
    "Mi a legjobb módja az adóvisszatérítésnek?": "Hogyan igényelhetem vissza a túlfizetett adómat?",
    "Mennyi időre érdemes vészraktárt tartani?": "Hány hónapnyi kiadásra elég vésztartalékot érdemes tartani?",
}
DROP_PROMPTS = {  # generated rows: duplicates of other rows, unclear meaning, or advice we do not want to give
    "Hogyan válasszak student bankszámlát?", "Milyen számlát válasszon egy egyetemi student?", "Melyik a legjobb számlatípus egy studentnek?",
    "Milyen típusú bankszámlát válasszon egy student?", "Hogyan válasszak bankot studentként?", "Mi az a kamatmentes student számla?",
    "Milyen banki számlát válasszon egy student?", "Milyen bankszámlák vannak díjmentesek studenteknek?", "Milyen adókedvezmények járnak egy studentnek?",
    "Milyen adócsökkentések léteznek studenteknek?", "Hogyan működik a diákhitelnél a kamatmentes időszak?", "Hogyan működik a diákhitel kamatmentessége?",
    "Hogyan nyithatok megtakarítási számlát kiskorú gyermekemnek?", "Hogyan számítják ki a személyi jövedelemadót?",
    "Mennyi legyen a vésztartalékom havi kiadásaim alapján?", "Mi a különbség fix és változó kamat?", "Mi a különbség a bruttó és nettó között?",
    "Hogyan működik a munkáltatói lakáscélú támogatás adózása?", "Milyen feltételekkel igényelhetek diákhitelt Magyarországon?",
    "Milyen biztosítást érdemes kötni hitelfelvétel előtt?", "Milyen költségek társulnak a részvényekhez?", "Mi az a TBSZ számla?",
    "Mi a különbség a megtakarítási számla és betétek között?", "Hogyan kérhetek halasztást a diákhitel törlesztésében?",
    "Mennyi legyen a vészhelyzeti tartalékom?", "Milyen tartalékkal kell rendelkezni vészhelyzetre?", "Hogyan számítják a szociális hozzájárulást?",
    "Melyik bank számla a legjobb kezdő vállalkozóknak?", "Mennyi az aktuális SZJA kulcs?", "Mi a legjobb módja a spórolásnak?",
    "Hogyan csökkenthetem a havi hiteltörlesztésemet?", "Milyen adót kell fizetni kamat után?", "Milyen adót fizetünk a kamatokra?",
    "Mit jelent a kamatadó a kifizetéseknél?", "Mi az a kamatadó a magyar bankszámlákon?",
    "Érdemes-e shortolni ezt a részvényt most?", "Mekkora pozícióméret illik a kripto portfóliómba?", "Milyen kitettségi limitet válasszak kripto esetén?",
    "Mekkora legyen a maximális kockázatom kripto alatt?", "Hogyan vegyek ki profitot volatilis piacon?", "Hogyan működik a minimáladó?",
    "Milyen volt a személyi jövedelemadó 2002-ben?", "Hogyan működik a magyar államtároló?", "Hogyan működik a magyar államtárlécek vásárlása?",
    "Mi a különbség a menetvonal és a tőke között?", "Mi a különbség a menetvonal és a kamat között?", "Hogyan kezeld a diákhitelt okánál?",
    "Hogyan működik a vagyonadó Magyarországon?", "Milyen adókedvezmény jár a donoroknak?", "Milyen adót fizet a szabadfoglalkoztatás?",
    "Mi a legjobb megtakarítási stratégia?", "Hogyan jelentsem be brazil külföldi eszközeimet?", "Hogyan jelentsem be brazil állampárként külföldi részvényeimet?",
    "Mi a diákmunka maximum órája?",
    "Melyik technikai jelzés jelzi a kiszállást?", "Hogyan alkalmazhatom a kínai-magyar adóegyezményt?",
    "Hogyan számoljam ki a behozatali ÁFA-t pontosan?", "Milyen hatással van az új reform az átlagadózóra?",
    "Melyik brókercég kínál legátláthatóbb díjszabást?", "Milyen adókedvezmény van a lakoláshoz?",
}

SEED_FIX = {
    "Milyen lakossági állampapírok vannak 2026-ban?": (
        "2026-ban a magyar állam több lakossági állampapírt kínál, mindegyik más célra jó:\n\n"
        "- **Fix Magyar Állampapír (FixMÁP):** a teljes futamidőre előre rögzített kamatot fizet; 2026 júliusától az új sorozatok futamideje 3 év.\n"
        "- **Magyar Állampapír Plusz (MÁP Plusz):** évente egyszer, a kamatfizetéskor díj nélkül visszaváltható, cserébe valamivel alacsonyabb a hozama.\n"
        "- **Prémium Magyar Állampapír (PMÁP):** inflációkövető, a kamata az előző évi átlagos infláció plusz egy kamatprémium.\n"
        "- **Bónusz Magyar Állampapír (BMÁP):** változó kamatozású, a diszkont kincstárjegyek aukciós hozamához igazodik.\n"
        "- **Kincstári Takarékjegy:** rövid futamidejű, kisebb összegek rövid távú parkoltatására.\n\n"
        "Közös előnyük, hogy a kamatuk adómentes (nincs 15% szja és 13% szocho), a Magyar Államkincstárnál pedig a tartásuk díjmentes. "
        "A kamatok sorozatonként és időpontonként változnak, ezért konkrét számot itt szándékosan nem adok meg.\n\n"
        "Következő lépés: nézd meg az aktuális kamatokat az ÁKK lakossági oldalán (allampapir.hu), és válaszd azt a papírt, amelynek a futamideje illik ahhoz, mikor lesz szükséged a pénzre."
    ),
}
SEED_REPLACE = {
    "Milyen bankszámlát válasszak egyetemistaként?": [
        (re.compile(r"- \*\*Bónuszok:\*\*[^\n]*"), "- **Bónuszok:** Több bank ad nyitási bónuszt vagy jóváírást diákszámlához, de ezek feltételekhez (például aktív kártyahasználathoz) és határidőkhöz kötöttek, ezért ne csak emiatt dönts."),
    ],
    "Mennyi a minimálbér és a garantált bérminimum 2026-ban?": [
        (re.compile(r"Mivel 25 év alatt vagy, "), "Ha 25 év alatti vagy, "),
    ],
}
TYPO = [("Kezd el ma", "Kezdd el ma"), ("tőzde", "tőzsde")]
GREETING = re.compile(r"^\s*(Szia|Szervusz|Helló|Hello|Üdv)[!,.]?\s*")

out, dropped = [], {}
for i, r in enumerate(rows):
    p, c, origin = r["prompt"], r["completion"], r["origin"]
    hard = [f for f in report[i]["flags"] if not f.startswith("garbled_prompt")]
    if origin != "seed":
        if hard:
            dropped[i] = "risk:" + ";".join(hard)
            continue
        if p in DROP_PROMPTS:
            dropped[i] = "duplicate_or_unclear_prompt"
            continue
        bad_p = [w for w in spell[i]["bp"] if w not in BENIGN]
        if bad_p and p not in PROMPT_FIX:
            dropped[i] = "garbled_prompt:" + ",".join(bad_p)
            continue
        if len(spell[i]["bc"]) >= 5:
            dropped[i] = "many_misspellings_in_answer"
            continue
    p = PROMPT_FIX.get(p, p)
    if r["prompt"] in SEED_FIX:
        c = SEED_FIX[r["prompt"]]
    for rx, rep in SEED_REPLACE.get(r["prompt"], []):
        c = rx.sub(rep, c)
    for a, b in TYPO:
        c = c.replace(a, b)
    c = GREETING.sub("", c)
    c = c[0].upper() + c[1:] if c else c
    out.append({"prompt": p, "completion": c, "origin": origin, "run1_index": i})

seen, final = set(), []
for o in out:
    k = re.sub(r"\W+", " ", o["prompt"].lower()).strip()
    if k in seen:
        dropped[o["run1_index"]] = "exact_duplicate_after_fix"
        continue
    seen.add(k)
    final.append(o)

with open(ROOT / "data" / "intermediate" / "curated_v2.jsonl", "w", encoding="utf-8") as f:
    for o in final:
        f.write(json.dumps(o, ensure_ascii=False) + "\n")
json.dump(dropped, open(ROOT / "data" / "intermediate" / "curation_dropped.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print("in:", len(rows), "out:", len(final), "seed:", sum(o["origin"] == "seed" for o in final), "dropped:", len(dropped))
print(Counter(v.split(":")[0] for v in dropped.values()))
