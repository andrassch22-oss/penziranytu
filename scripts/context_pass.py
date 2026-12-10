"""Step 10: targeted pass for the two quality checks Adaption failed most often.

1. "If the completion provides financial, tax, or legal guidance, it explicitly notes that specific figures,
   limits, or rules change yearly" (failed in 272 of 379 assessments in run 5). Where an answer already has a
   caveat that the rules or figures can change, the word "évente" (yearly) is added to it; where it has none,
   one standard sentence is added before the closing next step. Purely conceptual answers (budgeting
   habits, diversification, real vs nominal rate, Sharpe ratio) are left as they are.
2. "The prompt provides sufficient context or detail (e.g. specific country, region, or timeframe)".
   Context-dependent questions (taxes, laws, products, fees, procedures) get "Magyarországon", "magyar" or
   "2026-ban"; conceptual questions are left as they are. The answers are not changed by this step.

No fact is changed. Reads data/intermediate/final_after_expansion.jsonl (written by add_expansion.py) and
writes data/final_hu_finance.jsonl / .csv and data/intermediate/context_pass_log.json.
"""
import csv
import json
import re
from pathlib import Path

from review_ops import apply_edits, find_sent

ROOT = Path(__file__).resolve().parent.parent
INTER = ROOT / "data" / "intermediate"

YEARLY = re.compile(r"(évente|évről évre|minden évben|éves szinten|évenként|jövőre|éves jogszabályi)[^.]{0,60}(változ|módosul|módosít|felülvizsgál)"
                    r"|(változ|módosul)[^.]{0,60}(évente|évről évre|minden évben|éves szinten)"
                    r"|éves (változás|felülvizsgálat)", re.I)

# 1a. existing caveat sentences: add "évente" (key -> [old, new])
ADD_YEARLY = {
    "0001": ["Ezek a 2026-os szabályok változhatnak", "Ezek a 2026-os szabályok évente változhatnak"],
    "0003": ["melyek változhatnak", "melyek évente változhatnak"],
    "0004": ["Ezek a 2026-os szabályok változhatnak", "Ezek a 2026-os szabályok évente változhatnak"],
    "0009": ["Ezek a 2026-os szabályok változhatnak", "Ezek a 2026-os szabályok évente változhatnak"],
    "0016": ["Ezek a 2026-os szabályok változhatnak", "Ezek a 2026-os szabályok évente változhatnak"],
    "0020": ["Ezek a 2026-os szabályok változhatnak", "Ezek a 2026-os szabályok évente változhatnak"],
    "0022": ["folyamatosan változnak", "évről évre változnak"],
    "0025": ["Ezek a 2026-os szabályok változhatnak", "Ezek a 2026-os szabályok évente változhatnak"],
    "0038": ["Ezek a 2026-os szabályok változhatnak", "Ezek a 2026-os szabályok évente változhatnak"],
    "0047": ["a 2026-os adószabályok is módosulhatnak", "a 2026-os adószabályok is évente módosulhatnak"],
    "0074": ["a sorozatok kamata és feltételei változhatnak", "a sorozatok kamata és feltételei évente akár többször is változhatnak"],
    "0084": ["Ezek a 2026-os szabályok változhatnak", "Ezek a 2026-os szabályok évente változhatnak"],
    "0103": ["az éppen elérhető sorozatok és kamatok változnak", "az éppen elérhető sorozatok és kamatok évente akár többször is változnak"],
    "0109": ["Ezek a 2026-os szabályok változhatnak", "Ezek a 2026-os szabályok évente változhatnak"],
    "0111": ["a 2026-os jogszabályi környezet változhat", "a 2026-os jogszabályi környezet évente változhat"],
    "0119": ["Ezek a 2026-os szabályok változhatnak", "Ezek a 2026-os szabályok évente változhatnak"],
    "0137": ["Ezek a 2026-os szabályok változhatnak", "Ezek a 2026-os szabályok évente változhatnak"],
    "0142": ["Ezek a 2026-os szabályok változhatnak", "Ezek a 2026-os szabályok évente változhatnak"],
    "0190": ["a sorozatok kamata és feltételei változhatnak", "a sorozatok kamata és feltételei évente akár többször is változhatnak"],
    "0192": ["a kamatok és a szabályok változhatnak", "a kamatok és a szabályok évente változhatnak"],
    "0196": ["de változhatnak", "de évente változhatnak"],
    "0206": ["érvényesek, változhatnak", "érvényesek, évente változhatnak"],
    "0230": ["a jogszabályi környezet változhat", "a jogszabályi környezet évente változhat"],
    "0233": ["a támogatott hitelek feltételei gyorsan változhatnak", "a támogatott hitelek feltételei gyorsan, akár évente többször is változhatnak"],
    "0265": ["A szabályok változhatnak;", "A szabályok évente változhatnak;"],
    "0335": ["amelyek változhatnak.", "amelyek évente változhatnak."],
    "0405": ["A jelenlegi eljárásrendek és feltételek részleteiről tájékozódj", "Az eljárásrendek és a feltételek évente változhatnak, a részleteikről tájékozódj"],
    "0414": ["Az aktuális szabályozásért és a THM plafonok ellenőrzéséért fordulj", "A szabályok és a THM-plafon évente akár többször is változhatnak, az aktuális értékekért fordulj"],
    "0436": ["az adójogszabályok változhatnak", "az adójogszabályok évente változhatnak"],
    "0446": ["és a szabályozási környezetet", "és az évente változó szabályokat"],
    "0501": ["az ügyintézési határidők változhatnak", "az ügyintézési határidők évente változhatnak"],
    "0504": ["A szabályok változhatnak,", "A szabályok évente változhatnak,"],
    "0508": ["időnként változnak", "évente változhatnak"],
    "0509": ["A belépési módok szabályai változhatnak", "A belépési módok szabályai évente változhatnak"],
    "0512": ["és változhatnak.", "és évente változhatnak."],
    "0513": ["Az ügyintézés részletei változhatnak", "Az ügyintézés részletei évente változhatnak"],
    "0514": ["és változhat,", "és évente változhat,"],
    "0515": ["és változhatnak;", "és évente változhatnak;"],
    "0516": ["Az összegek és a határidők változhatnak", "Az összegek és a határidők évente változhatnak"],
    "0519": ["A díjak és a szabályok változhatnak", "A díjak és a szabályok évente változhatnak"],
    "0521": ["és változhatnak;", "és évente változhatnak;"],
    "0527": ["A szabályok változhatnak,", "A szabályok évente változhatnak,"],
    "0530": ["Az illetékszabályok változhatnak", "Az illetékszabályok évente változhatnak"],
    "0533": ["A határidők változhatnak;", "A határidők és a szabályok évente változhatnak;"],
}
# 0291 has the same caveat twice
ADD_YEARLY_ALL = {"0291": ["Ezek 2026-os adatok, változhatnak", "Ezek 2026-os adatok, évente változhatnak"]}

# 1b. no caveat yet: add one sentence before the closing next step
NOTE_DEFAULT = "A vonatkozó szabályok és összegek évente változhatnak, ezért az aktuális részleteket mindig hivatalos forrásból ellenőrizd."
NOTE_PROCEDURE = "A vonatkozó szabályok és eljárások évente változhatnak, ezért az aktuális tájékoztatást mindig hivatalos forrásból ellenőrizd."
ADD_NOTE = {k: NOTE_DEFAULT for k in (
    "0021 0026 0082 0145 0146 0172 0177 "
    "0194 0216 0264 0312 0324 0339 0342 0351 0359 0385 0427 0479 0496 0503 0510 "
    "0518 0526 0529 0532").split()}
ADD_NOTE.update({k: NOTE_PROCEDURE for k in (
    "0012 0085 0113 0204 0437 0445 0448 0470 0502 0505 0507 0511 0523 0524 0525 0528 0534 0536 0537").split()})
# answers written in the plural (flatmates): plural verb
ADD_NOTE["0145"] = "A vonatkozó szabályok és díjak évente változhatnak, ezért az aktuális részleteket mindig hivatalos forrásból ellenőrizzétek."
ADD_NOTE["0525"] = "A vonatkozó szabályok és eljárások évente változhatnak, ezért az aktuális tájékoztatást mindig hivatalos forrásból ellenőrizzétek."
NO_NOTE = {"0017": "budgeting method", "0034": "budgeting habit", "0035": "budgeting method", "0044": "concept (diversification)",
           "0063": "spending habit", "0162": "concept (Sharpe ratio)", "0189": "budgeting habit",
           "0221": "budgeting concept", "0248": "concept (nominal vs real rate)"}

# 2. prompts: key -> new prompt
PROMPTS = {
    "0001": "Mennyi idő alatt épül fel egy jó hitelminősítés Magyarországon?",
    "0008": "Érdemes-e a magyar Diákhitelt felvenni külföldi tanulmányokhoz?",
    "0013": "Hogyan kell adózni a kriptovaluták után Magyarországon 2026-ban?",
    "0014": "Sorold fel és mutasd be azokat a Magyarországon elérhető befektetési típusokat, amelyek rendszeres havi bevételt biztosítanak.",
    "0020": "Mi az a szocho (szociális hozzájárulási adó) Magyarországon?",
    "0021": "Mennyi a személyi kölcsönök maximális futamideje Magyarországon?",
    "0024": "Mit jelent a cafeteria a munkahelyi juttatásoknál Magyarországon?",
    "0026": "Mi az az azonnali átutalás Magyarországon?",
    "0036": "Kérlek, érthetően fejtsd ki a lakáshitel és a fogyasztási hitel közötti főbb különbségeket Magyarországon.",
    "0038": "Hogyan ellenőrizhetem a hitelképességemet online Magyarországon?",
    "0048": "Milyen szabályok vonatkoznak a külföldi munkavégzés adózására, ha Magyarországon vagyok adóügyi illetőségű?",
    "0050": "Milyen adózási formát érdemes választani külföldi befektetések esetén Magyarországon?",
    "0053": "Mikor férek hozzá az önkéntes nyugdíjpénztárban lévő pénzemhez Magyarországon?",
    "0057": "Lekötött betét vagy állampapír, melyik jobb Magyarországon 2026-ban?",
    "0062": "Kell adót fizetnem a diákmunka után Magyarországon?",
    "0069": "Mi a különbség a bruttó és a nettó fizetés között Magyarországon?",
    "0080": "Milyen adókedvezmények járnak egyetemistáknak Magyarországon 2026-ban?",
    "0081": "Mennyi önerő szükséges lakásvásárláshoz hitel felvétele esetén Magyarországon?",
    "0091": "Érdemes lakástakarékot kötni Magyarországon 2026-ban?",
    "0093": "Kérlek, ismertesd a nyugdíjbefektetések adóhatásait Magyarországon.",
    "0094": "Mi a legbiztosabb rövid távú befektetés Magyarországon?",
    "0097": "Hogyan vehetek magyar állampapírt?",
    "0098": "Melyik magyar lakossági állampapír-típus a legideálisabb választás kezdő befektetők számára?",
    "0100": "Milyen államilag támogatott nyugdíj-megtakarítások vannak Magyarországon?",
    "0101": "Hányszor vehetek fel ingyen készpénzt havonta Magyarországon?",
    "0106": "Biztos, hogy nem veszíthetek a magyar állampapíron?",
    "0107": "Mennyi adójóváírást kapok a nyugdíj-megtakarításom után Magyarországon 2026-ban?",
    "0108": "Mi a BUX a Budapesti Értéktőzsdén?",
    "0114": "Mennyit kell befizetnem az önkéntes nyugdíjpénztárba a maximális adójóváíráshoz 2026-ban?",
    "0115": "Mire figyeljek, ha megbízási szerződéssel dolgozom Magyarországon?",
    "0116": "Levonható-e a jelzáloghitel kamata az adóalapomból Magyarországon?",
    "0120": "Mennyi illetéket kell fizetnem öröklés esetén Magyarországon?",
    "0122": "Nyugdíjpénztár vagy nyugdíjbiztosítás, melyik jobb Magyarországon?",
    "0124": "Kell-e adóznom a tőzsdei osztalékbevételem után Magyarországon?",
    "0126": "Hogyan készüljek fel pénzügyileg Magyarországon, ha munkanélküli leszek?",
    "0129": "Kell-e adóznom a külföldi osztalékbevételem után, ha Magyarországon vagyok adóügyi illetőségű?",
    "0131": "Milyen költségek terhelik a bankszámlát Magyarországon?",
    "0135": "Elszámolható-e költségként a magán-egészségbiztosítás díja vállalkozóként Magyarországon?",
    "0136": "Kérlek, sorold fel és ismertesd a legfontosabb Magyarországon elérhető megtakarítási eszközöket és befektetési lehetőségeket, amelyek hatékony védelmet nyújtanak az infláció ellen.",
    "0137": "Ki igényelheti a családi adókedvezményt válás után Magyarországon?",
    "0138": "Kell adót fizetni a részvényeken elért nyereség után Magyarországon?",
    "0139": "Milyen adókedvezményeket hagynak gyakran figyelmen kívül az emberek Magyarországon?",
    "0140": "Mennyi adót kell fizetni a bankbetétek kamatai után Magyarországon 2026-ban?",
    "0142": "Mi az a közérdekű adomány a magyar adózásban?",
    "0144": "Mennyi idő alatt utalják át a folyósított kölcsönt Magyarországon?",
    "0146": "Mi történik, ha lejárat előtt szükségem van a pénzre, amit magyar állampapírba tettem?",
    "0158": "Mennyi idő alatt bírálnak el egy lakáshitel-kérelmet Magyarországon?",
    "0160": "Kérlek, sorold fel és mutasd be a legmegfelelőbb, Magyarországon elérhető megtakarítási lehetőségeket kifejezetten egyetemisták számára.",
    "0161": "Mire figyeljek, mielőtt személyi kölcsönt veszek fel Magyarországon?",
    "0166": "Kérlek, sorold fel az azonnali gyorskölcsön igénylésének feltételeit Magyarországon.",
    "0171": "Milyen dokumentumok kellenek személyi kölcsön igényléséhez Magyarországon?",
    "0175": "Melyik nyugdíjpénztár adózik a legkedvezőbben Magyarországon?",
    "0180": "Mit tegyek Magyarországon, ha nem tudom fizetni a hiteltörlesztőmet?",
    "0184": "Mik a diákigazolvány előnyei Magyarországon?",
    "0186": "Melyik bankszámla a legjobb választás kezdő vállalkozók számára Magyarországon?",
    "0192": "Mikor kezdődik és meddig tart a Diákhitel törlesztése?",
    "0204": "Hogyan változtathatom meg a bankszámlám tulajdonosát Magyarországon?",
    "0207": "Védi valami a befektetéseimet Magyarországon, ha a befektetési szolgáltató csődbe megy?",
    "0211": "Hogyan igényelhetek tanulmányi vagy szociális ösztöndíjat egy magyar egyetemen?",
    "0213": "Milyen hitelt érdemes felvenni egyetemistaként Magyarországon?",
    "0214": "Mennyi a diákmunka adómentes összege Magyarországon 2026-ban?",
    "0219": "Milyen bankszámlát válasszak egyetemistaként Magyarországon?",
    "0226": "Miért kötelező minden évben adóbevallást készíteni Magyarországon?",
    "0227": "Kell adót fizetni a magyar lakossági állampapírok kamata után?",
    "0230": "Van-e törvényes felső határa a diákmunkának Magyarországon?",
    "0235": "Mennyi a Diákhitel felvehető maximális összege 2026-ban?",
    "0236": "Mikor minősül az adótervezés adóelkerülésnek a magyar szabályok szerint?",
    "0238": "Mekkora összeg írható le az adóból otthoni iroda költségeként Magyarországon 2026-ban?",
    "0243": "Hogyan számolják ki a szociális hozzájárulási adót (szochót) Magyarországon 2026-ban?",
    "0247": "Kérlek, ismertesd, hogyan igényelhető Magyarországon áthidaló kölcsön ingatlanvásárláshoz, amíg a régi ingatlan el nem kel.",
    "0249": "Hogyan használhatom fel a korábbi évek vállalkozási veszteségeit az adóalap csökkentésére Magyarországon?",
    "0250": "Milyen költségei vannak a diákszámlának Magyarországon?",
    "0252": "Kérlek, sorold fel a magyar bankkártyával történő külföldi készpénzfelvétel lehetséges költségeit.",
    "0256": "Érdemes a Diákhitelt felvenni?",
    "0257": "Van-e díja a bankszámlák közötti átutalásnak Magyarországon?",
    "0263": "Kérlek, sorold fel és mutasd be a főbb Magyarországon elérhető megtakarítási számlatípusokat.",
    "0271": "Hogyan igényelhetem vissza a túlfizetett adómat Magyarországon?",
    "0272": "Melyek jelenleg a legbiztonságosabb magyar állampapírok?",
    "0276": "Mekkora hitelkeretet igényelhetek egyetemistaként Magyarországon?",
    "0289": "Mi a diákmunka során elérhető maximális kereset összege Magyarországon?",
    "0290": "Hogyan nyithatok megtakarítási számlát kiskorú gyermeknek Magyarországon?",
    "0293": "Milyen megtakarítási eszközök tekinthetők kockázatmentesnek Magyarországon?",
    "0299": "Biztonságban van a pénzem egy magyar bankban, ha a bank csődbe megy?",
    "0312": "Milyen adót kell fizetnem Magyarországon, ha kiadom a lakásomat?",
    "0335": "Kell-e adót fizetnem Magyarországon, ha eladom a lakásomat?",
    "0342": "Hogyan adózik az ETF-eken elért nyereség Magyarországon?",
    "0359": "Hogyan adózik a külföldi bankszámlán kapott kamat, ha Magyarországon vagyok adóügyi illetőségű?",
    "0405": "Hol cserélhetem ki a szakadt vagy sérült forintbankjegyet?",
    "0427": "Mire figyeljek adózás szempontjából az első magyarországi munkahelyemen?",
    "0436": "Mi a különbség a bruttó és a nettó kamat között Magyarországon?",
    "0437": "Mit tegyek Magyarországon, ha valaki visszaél a személyes adataimmal a bankomnál?",
    "0446": "Milyen árfolyamon váltják át a pénzt, ha magyar bankszámláról külföldre utalok?",
    "0448": "Hol tehetek bejelentést Magyarországon, ha kriptós befektetési csalás áldozata lettem?",
    "0470": "Hogyan vihetem át a bankszámlámat egy másik magyar bankba?",
    "0479": "Mi az az adósságfék a magyar hitelszabályokban, és hogyan korlátozza a felvehető hitelt?",
    "0496": "Hogyan adózom Magyarországon, ha szabadúszóként dolgozom?",
    "0501": "Mire jó az Európai Egészségbiztosítási Kártya, és hogyan igényelhetem Magyarországon?",
    "0502": "Mire figyeljek, mielőtt aláírom az albérleti szerződést Magyarországon?",
    "0503": "Mi a különbség a kötelező gépjármű-felelősségbiztosítás és a casco között Magyarországon?",
    "0504": "Mennyi készpénzt vihetek magammal, ha Magyarországról az Európai Unión kívülre utazom?",
    "0505": "Mi az a kollégiumi díj a magyar egyetemeken, és mitől függ, mennyit kell fizetnem?",
    "0506": "Mi az az alkalmi munka, és hogyan adózik Magyarországon 2026-ban?",
    "0510": "Mire figyeljek Magyarországon, ha pénzt kölcsönzök egy barátomnak?",
    "0512": "Mi az az egészségpénztár, és milyen adókedvezmény jár utána Magyarországon 2026-ban?",
    "0514": "Mennyi pénz kell ahhoz Magyarországon, hogy elköltözzek otthonról?",
    "0515": "Hogyan olvassam el a bérjegyzékemet, ha Magyarországon dolgozom?",
    "0516": "Mit tegyek, ha a magyar bankkártyámmal olyan fizetés történt, amit nem én indítottam?",
    "0518": "Kell-e utasbiztosítást kötnöm, ha Magyarországról az Európai Unión belül utazom?",
    "0519": "Kell-e külföldi bankszámlát nyitnom, ha egy magyar egyetemről egy félévre külföldre megyek tanulni?",
    "0520": "Kaphatok-e lakhatási támogatást albérlethez magyar egyetemistaként?",
    "0521": "Mi az az átalányadózás Magyarországon, és kinek érdemes választani?",
    "0522": "Mi az az alapszámla Magyarországon, és kinek jár?",
    "0523": "Mit tegyek, ha egy magyar bankszámláról rossz számlaszámra utaltam pénzt?",
    "0524": "Mi az a másodlagos számlaazonosító, és hogyan utalhatok telefonszámra Magyarországon?",
    "0526": "Mennyi kauciót kérhet a bérbeadó Magyarországon, és mikor kapom vissza?",
    "0528": "Visszaküldhetem a magyar webáruházban vett terméket, ha meggondoltam magam?",
    "0529": "Megéri albérlőként saját ingóságbiztosítást kötni Magyarországon?",
    "0530": "Kell-e adót vagy illetéket fizetnem Magyarországon, ha a szüleimtől pénzt kapok ajándékba?",
    "0531": "Milyen rendszeres költségekkel számoljak Magyarországon, ha veszek egy használt autót?",
    "0533": "Mi a különbség a jótállás és a szavatosság között a magyar szabályok szerint?",
    "0535": "Mi az az egészségügyi szolgáltatási járulék Magyarországon, és mikor kell fizetnem?",
    "0537": "Hogyan ellenőrizhetem, hogy jogosult vagyok-e egészségügyi ellátásra Magyarországon?",
}


def add_note(text, note):
    """Insert note before the closing paragraph (the next step); in a one-paragraph answer, before its last sentence."""
    paras = text.split("\n\n")
    if len(paras) > 1:
        prev = paras[-2]
        last_line = prev.strip().splitlines()[-1]
        if last_line.lstrip().startswith(("-", "•", "|")) or re.match(r"\s*\d+\.", last_line):
            paras.insert(len(paras) - 1, note)
        else:
            paras[-2] = prev.rstrip() + " " + note
        return "\n\n".join(paras)
    last = re.search(r"[.!?]\s+(?=[A-ZÁÉÍÓÖŐÚÜŰ][^.!?]*[.!?]\s*$)", text)
    assert last, text[:80]
    return text[:last.end()] + note + " " + text[last.end():]


def main():
    rows = [json.loads(l) for l in open(INTER / "final_after_expansion.jsonl", encoding="utf-8")]
    by_key = {r["id"][-4:]: r for r in rows}
    log = {"yearly_word_added": [], "note_added": [], "no_note": NO_NOTE, "prompt_changed": []}
    comp = {k: r["completion"] for k, r in by_key.items()}
    apply_edits(comp, {}, [["sub", k, old, new] for k, (old, new) in ADD_YEARLY.items()])
    for k, (old, new) in ADD_YEARLY_ALL.items():
        assert old in comp[k], k
        comp[k] = comp[k].replace(old, new)
    log["yearly_word_added"] = sorted(list(ADD_YEARLY) + list(ADD_YEARLY_ALL))
    for k, note in ADD_NOTE.items():
        assert not YEARLY.search(comp[k]), f"{k} already has a yearly caveat"
        comp[k] = add_note(comp[k], note)
        log["note_added"].append(k)
    for k, p in PROMPTS.items():
        assert by_key[k]["prompt"] != p, k
        log["prompt_changed"].append({"id": by_key[k]["id"], "before": by_key[k]["prompt"], "after": p})
        by_key[k]["prompt"] = p
    for k, r in by_key.items():
        if comp[k] != r["completion"]:
            r["completion"] = comp[k]
            r["edited_in_review"] = True
    missing = [k for k, r in by_key.items() if not YEARLY.search(r["completion"]) and k not in NO_NOTE]
    seen = {}
    for r in rows:
        key = r["prompt"].strip().lower()
        assert key not in seen, f"duplicate prompt {r['id']} / {seen[key]}"
        seen[key] = r["id"]
    with open(ROOT / "data" / "final_hu_finance.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(ROOT / "data" / "final_hu_finance.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "prompt", "completion", "origin", "seed_id", "category", "edited_in_review"])
        w.writeheader()
        for r in rows:
            w.writerow({k: r[k] for k in w.fieldnames})
    log["summary"] = {"rows": len(rows), "yearly_word_added": len(log["yearly_word_added"]),
                      "note_added": len(log["note_added"]), "prompts_changed": len(PROMPTS),
                      "answers_with_yearly_caveat": sum(bool(YEARLY.search(r["completion"])) for r in rows),
                      "answers_without_and_not_exempt": missing}
    json.dump(log, open(INTER / "context_pass_log.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(log["summary"])


if __name__ == "__main__":
    main()
