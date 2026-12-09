"""Builds the seed dataset for the Hungarian personal-finance assistant.

All instruction/response pairs were written by hand for this project (original
content, released under CC BY 4.0). Facts that change over time are stated as of
2026 and listed with the source used to check them in the `sources` field.
"""
import csv
import json
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "data"

S_TBSZ = "https://tudastar.money.hu/ismerteto/megtakaritasi-ado-szocho/"
S_KAMATADO = "https://financera.hu/befektetes/kamatado/"
S_ALLAMPAPIR = "https://www.penzcentrum.hu/megtakaritas/20260113/itt-van-feketen-feheren-az-allampapirokrol-ennyit-hoznak-az-inflacios-adatok-utan-megeri-befektetni-1191819"
S_FIXMAP = "https://privatbankar.hu/cikkek/kotveny/fontos-hirt-kaptak-az-allampapirok-szerelmesei.html"
S_PMAP = "https://bankmonitor.hu/mediatar/cikk/hogyan-valtozik-a-premium-magyar-allampapir-kamata-2026-ban/"
S_NYUGDIJ = "https://bankmonitor.hu/mediatar/cikk/20-adojovairas-nyugdijra-kinek-erheti-meg/"
S_NYUGDIJ2 = "https://www.economx.hu/belfold/2026/05/08/nyugdij-allam-adojovairas/"
S_NYUGDIJ3 = "https://bankmonitor.hu/mediatar/cikk/mennyit-kell-meg-iden-befektetned-a-maximalis-adojovairashoz/"
S_25 = "https://nav.gov.hu/print/ado/szja/25-ev-alatti-fiatalok-kedvezmenye"
S_MINBER = "https://njt.jog.gov.hu/jogszabaly/2025-426-20-22"
S_NETTO = "https://biztosdontes.hu/cikkek/minimalber-2026"
S_THM = "https://bank360.hu/blog/juliustol-csokken-a-thm-maximum-olcsobbak-lehetnek-a-hitelek"
S_KHR = "https://biztosdontes.hu/khr-lista"
S_KESZPENZ = "https://tudastar.money.hu/ismerteto/ingyenes-keszpenzfelvetel/"
S_CASHBACK = "https://bank360.hu/blog/ingyenes-keszpenzfelvetel-modositas"
S_KRIPTO = "https://adozona.hu/2022_es_adovaltozasok/Uj_adoszabalyok_a_kriptovalutaugyletekre_81JEZJ"
S_KRIPTO2 = "https://nav.gov.hu/print/sajtoszoba/hirek/Igy_adozunk_iden"
S_DIAKHITEL = "https://tudastar.money.hu/hir/20260604/diakhitel-kamatok-torlesztes-szuneteltetes/"
S_OTTHON = "https://hvg.hu/gazdasag/20250801_otthon-start-3-szazalekos-lakashitel-kormanyrendelet-reszleteit-vannak-ujdonsagok-ebx"
S_OTTHON2 = "https://www.money.hu/otthon-start-hitel"
S_ARFOLYAM = "https://biztosdontes.hu/cikkek/arfolyamnyereseg-adozasa"
S_ALLAMPAPIR_ADO = "https://biztosdontes.hu/cikkek/arfolyamnyereseg-adozasa"
GEN = ""  # general, slow-changing knowledge

ROWS = [
    # ---------------- költségvetés ----------------
    ("koltsegvetes", "Most kaptam meg az első fizetésemet. Hogyan osszam be?",
     "Jó kiindulópont az 50/30/20 szabály: a nettó fizetésed kb. 50%-a menjen a kötelező kiadásokra (lakbér, rezsi, bérlet, étel), 30% a szabadon elkölthető dolgokra, 20% pedig megtakarításra vagy hiteltörlesztésre. Az első hónapokban írd fel minden kiadásodat, mert így látod, hol folyik el a pénz. A megtakarítást rögtön fizetés után utald félre, ne a hónap végén abból, ami maradt.", GEN),
    ("koltsegvetes", "Mi az a háztartási költségvetés, és miért érdemes vezetni?",
     "A költségvetés egy egyszerű terv arról, mennyi pénz jön be egy hónapban, és mire megy el. Azért hasznos, mert előre eldöntöd, mennyit költesz az egyes kategóriákra, és nem a hónap végén lepődsz meg. Elég hozzá egy táblázat vagy a bankod appjának kategóriái: bevételek, fix kiadások, változó kiadások és megtakarítás.", GEN),
    ("koltsegvetes", "Mi a különbség a fix és a változó kiadások között?",
     "A fix kiadások minden hónapban nagyjából ugyanakkorák, és nehéz rajtuk gyorsan változtatni: ilyen a lakbér, a bérlet, az előfizetések vagy a hiteltörlesztő. A változó kiadások hónapról hónapra eltérnek, ilyen az étel, a szórakozás vagy a ruha. Spórolni általában a változó kiadásokon a legkönnyebb, de érdemes időnként a fixeket is átnézni, például a felesleges előfizetéseket.", GEN),
    ("koltsegvetes", "Hogyan tudom követni, mire költöm a pénzem?",
     "A legegyszerűbb, ha egy hónapig minden kiadást felírsz egy táblázatba vagy egy költségkövető appba. Sok banki app automatikusan kategorizálja a kártyás fizetéseket, ezt is használhatod. A hónap végén add össze kategóriánként, és nézd meg, mi lepett meg. Ez alapján tudsz reális keretet szabni a következő hónapra.", GEN),
    ("koltsegvetes", "Mit jelent a nullaalapú költségvetés?",
     "A nullaalapú költségvetésnél a hónap elején minden forintnak feladatot adsz, amíg a bevétel mínusz a tervezett kiadások és megtakarítások nullát nem ad. Ez nem azt jelenti, hogy mindent elköltesz, hanem hogy a megtakarítás is egy előre betervezett tétel. Jól működik, ha szeretnéd tudatosan irányítani a pénzed.", GEN),
    ("koltsegvetes", "Hogyan spóroljak, ha kevés a jövedelmem, például diákként?",
     "Kezdd a nagy tételekkel: lakhatás, közlekedés és étkezés. Közös albérlet, diákbérlet és otthoni főzés sokat számíthat. Nézd át az előfizetéseidet, és mondd le, amit nem használsz. Ha csak havi pár ezer forintot tudsz félretenni, az is számít, mert a szokás kialakítása fontosabb, mint az összeg.", GEN),
    ("koltsegvetes", "Mennyit költsek lakbérre a fizetésemből?",
     "Ökölszabályként a lakhatási költség (lakbér és rezsi együtt) lehetőleg ne vigye el a nettó jövedelmed 30–40%-ánál többet. Ha ennél sokkal több, nehéz lesz megtakarítani és a váratlan kiadásokat kezelni. Budapesten ez sokszor csak lakótárssal vagy kicsit távolabbi környéken jön ki.", GEN),
    ("koltsegvetes", "Hogyan osszuk meg a közös kiadásokat a lakótársammal?",
     "Előre beszéljétek meg, mi számít közös kiadásnak (lakbér, rezsi, internet, tisztítószer), és milyen arányban fizetitek: egyenlően vagy például a szobák mérete szerint. Hasznos egy közös költségmegosztó app vagy táblázat, ahol mindketten látjátok, ki mit fizetett. A rezsit a számlák alapján havonta számoljátok el, ne becslés alapján.", GEN),
    ("koltsegvetes", "Mi az az impulzusvásárlás, és hogyan kerülhetem el?",
     "Impulzusvásárlás az, amikor előre nem tervezett dolgot veszel meg pillanatnyi késztetésből, például akció vagy reklám hatására. Segít a 24 órás szabály: nagyobb vásárlás előtt várj egy napot, és ha még mindig kell, akkor vedd meg. Érdemes kikapcsolni a webshopok értesítéseit és nem elmenteni a kártyaadatokat minden oldalon.", GEN),
    ("koltsegvetes", "Mire figyeljek az előfizetéseknél?",
     "Az előfizetések apránként sokra rúgnak, mert havonta automatikusan levonják őket. Negyedévente nézd át a bankszámlakivonatod, és mondd le, amit nem használsz. Figyelj az ingyenes próbaidőszakokra is: ha nem mondod le időben, fizetős lesz. Az éves előfizetés olcsóbb lehet, de csak akkor éri meg, ha biztosan egész évben használod.", GEN),
    ("koltsegvetes", "Hogyan készüljek fel egy nagyobb kiadásra, például egy új laptopra?",
     "Becsüld meg az árat, és oszd el azzal, hány hónap múlva kell. Ennyit tegyél félre havonta egy külön megtakarítási számlára vagy alszámlára. Így nem kell hitelt vagy részletfizetést felvenned, és közben a pénzed kamatozhat is. Ha 0%-os részletfizetést ajánlanak, nézd meg, van-e mellette díj vagy biztosítás.", GEN),

    # ---------------- bank, kártya, biztonság ----------------
    ("bank", "Milyen bankszámlát válasszak egyetemistaként?",
     "Nézd meg a havi számlavezetési díjat, a kártyadíjat, az utalások díját és azt, hogy van-e diák- vagy fiatal számlacsomag kedvezményes feltételekkel. Fontos a jó mobilapp és az azonnali utalás. Hasonlítsd össze a csomagokat egy független összehasonlító oldalon, és figyelj a feltételekre, például a minimális havi jóváírásra.", GEN),
    ("bank", "Mi a különbség a betéti kártya és a hitelkártya között?",
     "A betéti (debit) kártyával a saját pénzedet költöd, ami a bankszámládon van. A hitelkártyával a bank pénzét költöd, amit később vissza kell fizetned. Ha a türelmi időn belül a teljes összeget visszafizeted, nem fizetsz kamatot, de ha nem, a hitelkártya kamata nagyon magas. Kezdőként a betéti kártya a biztonságosabb.", GEN),
    ("bank", "Hányszor vehetek fel ingyen készpénzt havonta?",
     "2026. február 1-jétől havonta két alkalommal, összesen 300 ezer forintig ingyenes a készpénzfelvétel bármely belföldi ATM-ből és a postán is. Ez személyenként egy bankszámlára érvényes, és jellemzően nyilatkozatot kell tenned a bankodnál, hogy melyik számlán kéred. Boltban, vásárlásnál havonta kétszer összesen 40 ezer forintig vehetsz fel ingyen készpénzt (cashback).", S_KESZPENZ + " ; " + S_CASHBACK),
    ("bank", "Biztonságban van a pénzem a bankban, ha a bank csődbe megy?",
     "A magyarországi bankokban elhelyezett betéteket az Országos Betétbiztosítási Alap (OBA) bankonként és ügyfelenként 100 ezer euróig védi. Ha ennél több pénzed van, érdemes több bank között megosztani. Az állampapírokért a magyar állam felel, ezek nem az OBA alá tartoznak.", GEN),
    ("bank", "Felhívtak a bankomtól, és kérték az SMS-ben kapott kódot. Mit tegyek?",
     "Ne add meg! A bank soha nem kéri telefonon vagy e-mailben a jelszavadat, a teljes kártyaszámodat vagy az SMS-ben kapott jóváhagyó kódot. Ez szinte biztosan csalás. Tedd le a telefont, és hívd vissza a bankodat a kártyád hátoldalán vagy a hivatalos honlapon található számon. Ha már megadtál adatot, azonnal tiltsd le a kártyát az appban.", GEN),
    ("bank", "Hogyan ismerem fel az adathalász e-mailt vagy SMS-t?",
     "Gyanús, ha sürget (például ‘azonnal lépj be, különben letiltjuk a számlád’), ha a feladó címe vagy a link címe furcsa, ha helyesírási hibák vannak benne, vagy ha kártyaadatot, jelszót kér. Soha ne kattints ilyen linkre: a banki oldalt mindig magad írd be a böngészőbe, vagy használd a hivatalos appot.", GEN),
    ("bank", "Mit tegyek, ha elvesztettem a bankkártyámat?",
     "Azonnal tiltsd le a bankod mobilappjában vagy a telefonos ügyfélszolgálaton, ez a legfontosabb. Utána nézd át a legutóbbi tranzakciókat, és ha ismeretlen terhelést látsz, jelezd a banknak. Új kártyát az appban vagy a fiókban igényelhetsz. Érdemes előre beállítani a kártyalimiteket, hogy baj esetén kisebb legyen a kár.", GEN),
    ("bank", "Mi az az azonnali átutalás?",
     "Magyarországon a forintutalások 10 millió forintig a nap 24 órájában néhány másodperc alatt megérkeznek a másik bankba. Utaláshoz használhatsz számlaszámot vagy másodlagos azonosítót (telefonszámot, e-mail-címet), ha a kedvezményezett beállította. Utalás előtt mindig ellenőrizd a nevet, mert egy elküldött azonnali utalást nehéz visszahívni.", GEN),
    ("bank", "Érdemes külföldi fintech appot (például neobankot) használni utazáshoz?",
     "Utazáshoz sokszor kedvezőbb lehet egy olyan app, amely jó árfolyamon vált devizát, de nézd meg a díjakat, a hétvégi felárakat és a készpénzfelvételi limitet. Fontos tudni, hogy a magyar törvényi ingyenes készpénzfelvétel nem minden külföldi szolgáltatóra vonatkozik. Fő számlának érdemes egy hazai bankot is megtartani, például a fizetés fogadására és a csekkek, közüzemi díjak fizetésére.", S_KESZPENZ),
    ("bank", "Miért drága külföldön a kártyás fizetés, és hogyan spórolhatok?",
     "A költséget a devizaváltás okozza: a bank a saját árfolyamán váltja át a forintot, és erre díjat is számolhat. Ha a kártyaterminál felajánlja, hogy forintban fizess, általában utasítsd el, és válaszd a helyi devizát, mert a terminál árfolyama gyakran rosszabb. Használhatsz devizaszámlát vagy olyan kártyát is, amely kedvezően vált.", GEN),
    ("bank", "Mit jelent a számlakivonat, és mit nézzek rajta?",
     "A számlakivonat a bankszámlád forgalmának összesítése egy időszakra: minden jóváírás, terhelés és díj szerepel rajta. Havonta érdemes átfutni, hogy nincs-e ismeretlen tétel, rejtett díj vagy elfelejtett előfizetés. Ha hibás terhelést találsz, minél hamarabb jelezd a bankodnak.", GEN),

    # ---------------- megtakarítás, kamat, infláció ----------------
    ("megtakaritas", "Mennyi pénzt tartsak vésztartalékként?",
     "Általános ajánlás, hogy a vésztartalék 3–6 havi kiadásodat fedezze. Ha bizonytalanabb a jövedelmed (például diákmunka vagy vállalkozás), inkább a felső határ felé célozz. A vésztartalék legyen gyorsan elérhető és alacsony kockázatú helyen, például megtakarítási számlán vagy rövid lejáratú állampapírban, ne részvényekben.", GEN),
    ("megtakaritas", "Mi az a kamatos kamat?",
     "Kamatos kamatnál a kamat is kamatozik: a megtermelt hozam hozzáadódik a tőkéhez, és a következő időszakban már a nagyobb összeg után kapsz kamatot. Például 1 millió forint évi 5%-on 10 év alatt kb. 1 628 895 forintra nő, ha a kamatot mindig újrabefekteted. Minél korábban kezdesz, annál nagyobb a hatása.", GEN),
    ("megtakaritas", "Mi az infláció, és miért fontos a megtakarításaimnál?",
     "Az infláció az árak általános emelkedése, ami miatt ugyanannyi pénzből idővel kevesebbet tudsz venni. Ha a megtakarításod kamata alacsonyabb az inflációnál, a pénzed vásárlóereje csökken, még ha a számlán lévő összeg nő is. Ezért érdemes olyan megtakarítási formát keresni, amely legalább az inflációt kitermeli.", GEN),
    ("megtakaritas", "Mi a különbség a nominális és a reálkamat között?",
     "A nominális kamat az, amit a bank vagy a befektetés papíron fizet. A reálkamat ebből levonja az inflációt, vagyis megmutatja, ténylegesen mennyivel nő a vásárlóerőd. Közelítőleg: reálkamat ≈ nominális kamat − infláció. Ha a betéted 4%-ot fizet és az infláció 5%, a reálkamatod körülbelül −1%.", GEN),
    ("megtakaritas", "Mi az a 72-es szabály?",
     "A 72-es szabály egy fejszámolási trükk: ha a 72-t elosztod az éves hozammal százalékban, megkapod, nagyjából hány év alatt duplázódik meg a pénzed. Például 6%-os hozamnál kb. 12 év, 8%-nál kb. 9 év. Pontos számításra nem jó, de gyors becslésre igen.", GEN),
    ("megtakaritas", "Hol tartsam a rövid távú megtakarításomat?",
     "Ha egy éven belül szükséged lesz a pénzre, a biztonság és az elérhetőség a fontos, nem a magas hozam. Ilyenkor szóba jöhet a megtakarítási számla, a lekötött betét vagy a rövid futamidejű állampapír. Részvényekbe rövid távra nem érdemes tenni, mert egy esés után nem lesz időd kivárni a visszapattanást.", GEN),
    ("megtakaritas", "Mennyit kell félretennem, ha 5 év múlva szeretnék önerőt egy lakáshoz?",
     "Oszd el a célösszeget a hónapok számával: például 6 millió forint 5 év alatt havi 100 ezer forint megtakarítást jelent kamat nélkül. Ha a pénz közben kamatozik, valamivel kevesebb is elég. Mivel ez középtávú cél, alacsony vagy közepes kockázatú megoldást válassz, például állampapírt vagy TBSZ-en tartott, nem túl kockázatos befektetést.", GEN),
    ("megtakaritas", "Lekötött betét vagy állampapír, melyik jobb?",
     "Mindkettő alacsony kockázatú, de az adózás eltér. A 2023 júliusa után lekötött betétek kamatát 15% szja és 13% szocho terheli, összesen 28%, míg a lakossági állampapírok kamata adómentes. Ezért azonos névleges kamatnál az állampapír általában többet hoz. A betét akkor lehet jobb, ha nagyon rövid időre kell parkoltatni a pénzt, vagy ha a bank kiemelt akciós kamatot ad.", S_KAMATADO),
    ("megtakaritas", "Érdemes lakástakarékot kötni?",
     "Az új lakástakarék-pénztári szerződésekhez 2018 óta nem jár állami támogatás, ezért a korábbi legnagyobb előnyük megszűnt. Ma más megtakarítási formák (például állampapír vagy TBSZ) sokszor kedvezőbbek lehetnek. Mielőtt bármilyen lakáscélú megtakarítást kötsz, hasonlítsd össze a hozamot, a díjakat és a kötöttségeket.", GEN),
    ("megtakaritas", "Hogyan kezdjek el rendszeresen megtakarítani?",
     "Állíts be rendszeres átutalást a fizetésed érkezése utáni napra egy külön megtakarítási számlára. Így a megtakarítás automatikus, és nem kell minden hónapban döntened róla. Kezdd kis összeggel, és ha jól megy, emeld fokozatosan, például minden fizetésemeléskor.", GEN),

    # ---------------- állampapírok ----------------
    ("allampapir", "Mi az az állampapír?",
     "Az állampapír egy olyan értékpapír, amellyel pénzt adsz kölcsön a magyar államnak, cserébe az állam kamatot fizet, és a futamidő végén visszafizeti a tőkét. Alacsony kockázatúnak számít, mert az állam a kibocsátó. A lakossági állampapírokat magánszemélyeknek szánják, és megvehetők a Magyar Államkincstárnál, a postán és sok banknál.", GEN),
    ("allampapir", "Kell adót fizetni az állampapírok kamata után?",
     "A 2019. június 1-je után kibocsátott, lakosságnak szánt magyar állampapírok kamata után nem kell sem 15% szja-t, sem 13% szochót fizetni. Ez nagy előny a bankbetétekkel szemben, amelyeknél 28% adót vonnak le a kamatból. Külföldi állampapírokra ez a mentesség nem vonatkozik.", S_ALLAMPAPIR_ADO),
    ("allampapir", "Milyen lakossági állampapírok vannak 2026-ban?",
     "A fő típusok: a fix kamatozású Fix Magyar Állampapír (FixMÁP), a Magyar Állampapír Plusz (MÁP Plusz), az inflációkövető Prémium Magyar Állampapír (PMÁP), a változó kamatozású Bónusz Magyar Állampapír (BMÁP) és a rövid futamidejű Kincstári Takarékjegy. Mindegyik más helyzetre jó: fix hozamra, rugalmasságra, inflációvédelemre vagy kamatemelkedésre. Az aktuális kamatokat mindig az ÁKK lakossági állampapír-oldalán ellenőrizd, mert időnként változnak.", S_ALLAMPAPIR),
    ("allampapir", "Mi a FixMÁP?",
     "A Fix Magyar Állampapír a teljes futamidő alatt előre rögzített, fix kamatot fizet, így pontosan tudod, mennyit hoz. 2026 júliusától az új sorozatok futamideje 3 év. Akkor jó választás, ha lejáratig tartod, és arra számítasz, hogy a kamatok csökkenni fognak. Lejárat előtti eladásnál díjjal kell számolni.", S_FIXMAP),
    ("allampapir", "Mi a MÁP Plusz, és miben más, mint a FixMÁP?",
     "A Magyar Állampapír Plusz fő előnye a rugalmasság: évente egyszer, a kamatfizetés napján névértéken, díj nélkül visszaváltható. Cserébe a hozama valamivel alacsonyabb, mint a FixMÁP-é. Akkor jó, ha nem tudod biztosan, mikor lesz szükséged a pénzre, de szeretnél fix, kiszámítható kamatot.", S_ALLAMPAPIR),
    ("allampapir", "Mi a PMÁP, és mikor éri meg?",
     "A Prémium Magyar Állampapír inflációkövető: a kamata az előző évi átlagos infláció plusz egy kamatprémium. Ez védelmet ad, ha az infláció váratlanul megugrik. Ha viszont az infláció alacsony, a fix kamatozású papírok többet hozhatnak. A jelenleg forgalmazott sorozat futamideje 10 év.", S_PMAP),
    ("allampapir", "Mi a BMÁP?",
     "A Bónusz Magyar Állampapír változó kamatozású: a kamata a rövid lejáratú diszkont kincstárjegyek aukciós hozamához igazodik, plusz egy kamatprémium. Akkor lehet jó választás, ha arra számítasz, hogy a kamatok emelkedni fognak. Ha a kamatok csökkennek, a hozama is lemegy.", S_ALLAMPAPIR),
    ("allampapir", "Hogyan vehetek állampapírt?",
     "Vehetsz a Magyar Államkincstárnál (online a WebKincstárban vagy személyesen), a postán, illetve sok banknál és befektetési szolgáltatónál. A Kincstárnál a számlanyitás és a lakossági állampapírok tartása általában díjmentes. Bankoknál nézd meg a számlavezetési és tranzakciós díjakat, mert ezek csökkentik a hozamot.", GEN),
    ("allampapir", "Mi történik, ha lejárat előtt szükségem van a pénzre, amit állampapírba tettem?",
     "A legtöbb lakossági állampapír futamidő közben is visszaváltható, de ilyenkor jellemzően 1% körüli díjat vagy alacsonyabb visszaváltási árfolyamot kell elfogadnod. A MÁP Plusz kivétel, mert évente egyszer, a kamatfizetéskor díj nélkül visszaváltható. Ezért a vésztartalékot ne olyan papírba tedd, amelyet csak veszteséggel tudsz gyorsan pénzzé tenni.", S_ALLAMPAPIR),
    ("allampapir", "Biztos, hogy nem veszíthetek az állampapíron?",
     "Ha lejáratig tartod, a magyar állam visszafizeti a névértéket és a kamatot, így a nominális veszteség kockázata nagyon alacsony. Kockázatot jelenthet viszont, ha korán, díjjal váltod vissza, vagy ha az infláció magasabb lesz a fix kamatnál, mert akkor reálértékben veszíthetsz. A ‘kockázatmentes’ tehát leginkább a lejáratig tartásra igaz.", GEN),

    # ---------------- befektetés ----------------
    ("befektetes", "Mi a különbség a megtakarítás és a befektetés között?",
     "A megtakarítás az, hogy pénzt teszel félre, általában biztonságos helyre, például bankszámlára. A befektetés az, amikor a pénzed hozamot termelő eszközbe teszed, például részvénybe, kötvénybe vagy alapba, ami magasabb hozamot hozhat, de kockázattal jár. Először érdemes vésztartalékot építeni, és csak utána befektetni.", GEN),
    ("befektetes", "Mi az a részvény?",
     "A részvény egy cég tulajdonrészét jelenti. Ha a cég jól teljesít, a részvény árfolyama nőhet, és a cég osztalékot is fizethet. Ha rosszul megy, az árfolyam eshet, akár nagyot is. Hosszú távon a részvények történelmileg magasabb hozamot hoztak, mint a kötvények vagy a betétek, de rövid távon erősen ingadoznak.", GEN),
    ("befektetes", "Mi az a kötvény?",
     "A kötvény egy hitelviszonyt megtestesítő értékpapír: kölcsönadod a pénzed egy államnak vagy cégnek, ő pedig kamatot fizet, és a lejáratkor visszafizeti a tőkét. A kötvények általában kevésbé kockázatosak, mint a részvények, de a cégkötvényeknél fennáll a csőd kockázata. A kamatok emelkedésekor a már forgalomban lévő kötvények árfolyama csökken.", GEN),
    ("befektetes", "Mi az az ETF?",
     "Az ETF (tőzsdén kereskedett alap) egy olyan befektetési alap, amely egy indexet követ, például a világ nagy cégeinek részvényeit, és a tőzsdén úgy veheted meg, mint egy részvényt. Egyetlen ETF-fel több száz cégbe fektethetsz be egyszerre, ami csökkenti a kockázatot. Általában alacsony a költségük, ezért kezdő befektetőknek is népszerűek.", GEN),
    ("befektetes", "Mi a diverzifikáció?",
     "A diverzifikáció azt jelenti, hogy nem teszel minden tojást egy kosárba: a pénzedet több különböző befektetés között osztod el, például több cég, iparág, ország és eszközosztály (részvény, kötvény) között. Így ha egy befektetés rosszul teljesít, az nem rántja magával az egész portfóliót. Egy széles indexkövető alap már önmagában jól diverzifikált.", GEN),
    ("befektetes", "Mennyi pénzzel lehet elkezdeni befektetni?",
     "Ma már néhány ezer forinttal is el lehet kezdeni, mert sok szolgáltatónál vehetsz részvényt vagy ETF-et törtrészben, vagy indíthatsz kis összegű rendszeres befektetést. Az összegnél fontosabb, hogy legyen vésztartalékod, és olyan pénzt fektess be, amire évekig nincs szükséged. Figyelj a díjakra, mert kis összegnél a fix díjak arányaiban sokat elvihetnek.", GEN),
    ("befektetes", "Mi az a költségátlagolás (rendszeres befektetés)?",
     "Költségátlagolásnál rendszeresen, például havonta ugyanakkora összeget fektetsz be, függetlenül az árfolyamtól. Amikor drága a piac, kevesebb részt veszel, amikor olcsó, többet, így hosszú távon kiegyenlítődik a vételár. Nem kell kitalálnod a legjobb belépési pontot, és a befektetés szokássá válik. Havi 20 ezer forint 5 év alatt 1,2 millió forint befizetést jelent.", GEN),
    ("befektetes", "Mit jelent a befektetési alapok költségmutatója (TER)?",
     "A TER (teljes költségmutató) megmutatja, hogy az alap évente a befektetett pénzed hány százalékát vonja le működési költségként. Egy 1,5%-os TER hosszú távon sokkal többet elvisz, mint egy 0,2%-os, mert a díj minden évben a teljes összegből megy le. Az indexkövető ETF-ek költsége általában jóval alacsonyabb, mint az aktívan kezelt alapoké.", GEN),
    ("befektetes", "Mi a különbség az aktív és a passzív befektetés között?",
     "Aktív befektetésnél egy alapkezelő vagy te magad próbálod kiválasztani a legjobb részvényeket, hogy legyőzd a piacot. Passzív befektetésnél egyszerűen egy indexet követsz, például egy ETF-fel. A kutatások szerint hosszú távon az aktív alapok többsége a díjak után nem tudja megverni az indexet, ezért sok kezdő befektető a passzív utat választja.", GEN),
    ("befektetes", "Mit jelent a kockázat és a hozam kapcsolata?",
     "Általános szabály, hogy a magasabb várható hozamért nagyobb kockázatot kell vállalnod. A biztonságos befektetések, például az állampapírok, kiszámíthatóbb, de alacsonyabb hozamot adnak, a részvények magasabbat, de nagy ingadozással. Ha valaki magas hozamot ígér kockázat nélkül, az szinte biztosan csalás.", GEN),
    ("befektetes", "Hogyan ismerem fel a befektetési csalást?",
     "Gyanús, ha garantált, magas hozamot ígérnek, sürgetnek, hogy azonnal dönts, ismeretlen tanácsadó keres meg közösségi médiában, vagy kriptóban, ajándékkártyával kérik a pénzt. Mindig nézd meg a Magyar Nemzeti Bank honlapján, hogy a szolgáltató rendelkezik-e engedéllyel, és szerepel-e az MNB figyelmeztetései között. Soha ne telepíts távoli hozzáférést adó programot egy ‘tanácsadó’ kérésére.", GEN),
    ("befektetes", "Mi az az osztalék?",
     "Az osztalék a cég nyereségének az a része, amelyet kifizet a részvényeseinek, általában évente vagy negyedévente. Nem minden cég fizet osztalékot: a gyorsan növekvő cégek sokszor visszaforgatják a nyereséget. Magyarországon az osztalék után 15% szja-t kell fizetni, és jellemzően szocho is terheli, kivéve ha TBSZ-en vagy más kedvezményes számlán tartod.", S_ARFOLYAM),
    ("befektetes", "Mi a különbség az értékpapírszámla és a TBSZ között?",
     "Az értékpapírszámla egy sima számla, amelyen részvényeket, kötvényeket és alapokat tarthatsz, és a hozam után a szokásos adót fizeted. A TBSZ (tartós befektetési számla) is értékpapírszámla, de ha öt évig nem veszel ki belőle pénzt, a hozam teljesen adómentes lesz. Hosszú távú befektetésre ezért a TBSZ általában kedvezőbb.", S_TBSZ),
    ("befektetes", "Mi a BUX?",
     "A BUX a Budapesti Értéktőzsde fő részvényindexe, amely a legnagyobb magyar tőzsdei cégek (például bankok, olaj- és gyógyszeripari cégek) árfolyamának alakulását mutatja. Ha a BUX nő, a magyar nagyvállalatok részvényei összességében drágultak. Csak a BUX-ra építeni kevésbé diverzifikált, mert néhány cég nagy súlyt képvisel benne.", GEN),
    ("befektetes", "Mi a devizakockázat a befektetéseimnél?",
     "Ha külföldi devizában (például dollárban vagy euróban) lévő eszközbe fektetsz, a hozamodat az árfolyam is befolyásolja. Ha a forint erősödik, a külföldi befektetésed forintban számolva kevesebbet ér, ha gyengül, többet. Hosszú távon ez kiegyenlítődhet, de rövid távon jelentős ingadozást okozhat.", GEN),
    ("befektetes", "Mi az a CFD vagy tőkeáttételes kereskedés, és érdemes-e kezdőként?",
     "A CFD és más tőkeáttételes termékek lehetővé teszik, hogy kis pénzzel nagy pozíciót nyiss, de a veszteséged is megsokszorozódik, akár a teljes befizetésedet is elveszítheted. A szolgáltatók kötelező figyelmeztetései szerint a lakossági ügyfelek többsége pénzt veszít ezeken. Kezdőként nem ajánlott, inkább hosszú távú, diverzifikált befektetéssel kezdj.", GEN),
    ("befektetes", "Ha nagyot esik a tőzsde, adjam el a befektetéseimet?",
     "Hosszú távú befektetőként egy esés miatti pánikeladás általában a legrosszabb döntés, mert így realizálod a veszteséget, és lemaradhatsz a visszapattanásról. A piacok a történelem során a nagy esések után is helyreálltak, bár ez évekig is eltarthat. Ezért csak olyan pénzt fektess részvénybe, amire évekig nincs szükséged, és legyen mellette vésztartalékod.", GEN),
    ("befektetes", "Mi az a kockázatvállalási kérdőív (MiFID-teszt), amit a bank kitöltet?",
     "Mielőtt befektetési terméket vehetnél, a szolgáltató köteles felmérni a tapasztalatodat, a pénzügyi helyzetedet és a kockázatvállalási hajlandóságodat. Ez azt szolgálja, hogy ne ajánljanak neked a helyzetedhez nem illő, túl kockázatos terméket. Töltsd ki őszintén, mert ettől függ, milyen termékekhez férhetsz hozzá.", GEN),
    ("befektetes", "Védi valami a befektetéseimet, ha a befektetési szolgáltató csődbe megy?",
     "Az értékpapírjaid jogilag a te tulajdonodban vannak, és elkülönítve tartják őket, így a szolgáltató csődje esetén sem a csődvagyon részei. Ha mégis hiány keletkezne, a Befektető-védelmi Alap (BEVA) a magyar szolgáltatóknál ügyfelenként 100 ezer euróig nyújt kártalanítást. Ez nem véd az árfolyamesés ellen, csak a szolgáltató hibája vagy csődje esetén.", GEN),
    ("befektetes", "Milyen időtávra érdemes részvényekbe fektetni?",
     "Részvényekbe általában legalább 5–10 éves időtávra érdemes fektetni, mert rövid távon az árfolyamok nagyot ingadozhatnak. Minél hosszabb az időtáv, annál nagyobb az esély, hogy kiegyenlítődnek a hullámvölgyek. Az 1–3 éven belül szükséges pénzt inkább alacsony kockázatú eszközben tartsd.", GEN),

    # ---------------- adók ----------------
    ("ado", "Igaz, hogy 25 év alatt nem kell szja-t fizetnem?",
     "Igen, a 25 év alatti fiatalok kedvezménye miatt a munkabér, megbízási díj és egyéni vállalkozói jövedelem után egy havi határig nem kell 15% szja-t fizetned. 2026-ban ez a határ havi 715 765 forint, ami legfeljebb havi 107 365 forint adómegtakarítást jelent. A kedvezmény utoljára abban a hónapban jár, amikor betöltöd a 25. életévedet. A 18,5%-os társadalombiztosítási járulékot viszont ilyenkor is levonják.", S_25),
    ("ado", "Mennyi a nettó minimálbér 2026-ban, ha 25 év alatti vagyok?",
     "A bruttó minimálbér 2026-ban 322 800 forint. 25 év alatt szja-t nem vonnak le, csak a 18,5%-os tb-járulékot, így a nettó kb. 263 082 forint. 25 év felett, kedvezmények nélkül a nettó 214 662 forint, mert akkor a 15% szja-t is levonják.", S_MINBER + " ; " + S_NETTO),
    ("ado", "Mennyi adót kell fizetni a bankbetét kamata után?",
     "A kamatjövedelem után 15% személyi jövedelemadót (kamatadót) kell fizetni, és a 2023. július 1-je után lekötött betéteknél ehhez 13% szociális hozzájárulási adó (szocho) is jön, összesen 28%. Az adót a bank automatikusan levonja és befizeti, neked nem kell külön bevallanod. A lakossági állampapírok kamata adómentes.", S_KAMATADO),
    ("ado", "Hogyan adózik a TBSZ 2026-ban?",
     "A TBSZ-en a hozam adója attól függ, mikor veszel ki pénzt a lekötési időszak alatt: 3 éven belül 15% szja és 13% szocho (összesen 28%), a 3. és 5. év között 10% szja és 8% szocho (összesen 18%), az 5 éves lekötés után pedig 0%. Vagyis ha kivárod az 5 évet, a hozam teljesen adómentes.", S_TBSZ),
    ("ado", "Hogyan működik a TBSZ számla?",
     "A TBSZ megnyitásának évében (a gyűjtőévben) fizethetsz be pénzt, utána kezdődik az 5 éves lekötési időszak, amely alatt már nem fizethetsz be. A számlán szabadon vehetsz és adhatsz el befektetéseket, de ha pénzt veszel ki, az a lekötés megszakításának számít. Ha például 2026-ban nyitod, 2031 végén lesz teljesen adómentes. Sokan ezért minden évben új TBSZ-t nyitnak.", S_TBSZ),
    ("ado", "Kell adót fizetni a részvényeken elért nyereség után?",
     "Igen, a részvények eladásán elért árfolyamnyereség után 15% szja-t kell fizetni, és ehhez jellemzően 13% szocho is társul. A veszteségeket bizonyos feltételekkel beszámíthatod a nyereségbe (adókiegyenlítés). Ha a befektetést TBSZ-en tartod öt évig, a nyereség adómentes. A pontos szabályokért nézd meg a NAV tájékoztatóját vagy kérdezz adószakértőt.", S_ARFOLYAM),
    ("ado", "Hogyan kell adózni a kriptovaluták után?",
     "A kriptoeszközökkel végrehajtott ügyletekből származó jövedelem külön adózó jövedelem, amely után 15% szja-t kell fizetni, szochót nem. A jövedelem az adóévben elért ügyleti nyereség, és az igazolt költségek levonhatók. Ezt neked kell bevallanod az éves szja-bevallásban. 2026-tól a korábbi évek bevallott kriptoveszteségét is figyelembe veheted az adókiegyenlítésnél.", S_KRIPTO + " ; " + S_KRIPTO2),
    ("ado", "Mi az a szocho?",
     "A szocho (szociális hozzájárulási adó) egy 13%-os adó, amelyet főleg a munkáltató fizet a bér után, de 2023 óta a legtöbb kamatjövedelmet és befektetési hozamot is terheli a 15% szja mellett. Ezért mondják, hogy a kamatadó gyakorlatilag 28%. Az állampapírok kamatát és az 5 évig tartott TBSZ hozamát nem terheli.", S_KAMATADO),
    ("ado", "Kell adót fizetnem a diákmunka után?",
     "A diákszövetkezeten keresztüli munka bére munkajövedelemnek számít, ezért 25 év alatt a fiatalok kedvezménye miatt a havi határig szja-mentes lehet. A járulékszabályok a diákszövetkezeti munkánál eltérnek a szokásos munkaviszonytól, ezért a pontos levonásokat a szövetkezet bérszámfejtése mutatja. A bérjegyzéken mindig ellenőrizd, mit vontak le.", S_25),
    ("ado", "Mi az az szja-bevallás, és kell-e foglalkoznom vele?",
     "Az szja-bevallás az éves jövedelmed és adód elszámolása a NAV felé. A legtöbb munkavállalónak a NAV elkészíti a bevallási tervezetet, amit az eSZJA felületen ellenőrizni, és ha kell, kiegészíteni kell. Ha van például kriptojövedelmed, külföldi brókernél elért nyereséged, vagy nyugdíjpénztári jóváírást kérsz, ezeket neked kell beírnod.", GEN),
    ("ado", "Kik nem fizetnek szja-t 2026-ban az anyák közül?",
     "2026. január 1-jétől minden 30 év alatti anya szja-mentes a munkával szerzett jövedelme után, a három- és többgyermekes anyák szintén, a két gyermeket nevelő anyák közül pedig 2026-tól a 40 év alattiak. A kétgyermekes anyák köre a következő években fokozatosan bővül. A részletes feltételeket a NAV tájékoztatója tartalmazza.", S_KRIPTO2 + " ; https://nav.gov.hu/ado/szja"),

    # ---------------- nyugdíj ----------------
    ("nyugdij", "Miért kellene már fiatalon a nyugdíjra gondolnom?",
     "Mert a kamatos kamat miatt a korán elkezdett kis befizetések többet érhetnek, mint a később elkezdett nagyobbak. Például 1 millió forint évi 7%-os hozammal 30 év alatt kb. 7,6 millió forintra nőhet. Az állami nyugdíj várhatóan nem fogja teljesen pótolni a fizetésed, ezért érdemes öngondoskodással kiegészíteni.", GEN),
    ("nyugdij", "Milyen államilag támogatott nyugdíj-megtakarítások vannak?",
     "Három fő forma van: az önkéntes nyugdíjpénztár, a nyugdíjbiztosítás és a nyugdíj-előtakarékossági számla (NYESZ). Mindháromnál a befizetés 20%-át visszakaphatod adójóváírásként: önkéntes nyugdíjpénztárnál legfeljebb évi 150 ezer, nyugdíjbiztosításnál 130 ezer, NYESZ-nél 100 ezer forintot. Együtt legfeljebb 280 ezer forint jóváírást kaphatsz egy évben.", S_NYUGDIJ2),
    ("nyugdij", "Mennyit kell befizetnem a nyugdíjpénztárba a maximális adójóváíráshoz?",
     "Az önkéntes nyugdíjpénztárnál évi 750 ezer forint befizetéssel éred el a maximális 150 ezer forintos jóváírást, mert ez a befizetés 20%-a. Fontos, hogy ez a 150 ezres keret közös az egészség- és önsegélyező pénztári befizetésekkel. A jóváírást a következő évi szja-bevallásban kell kérned, és a NAV a pénztári számládra utalja.", S_NYUGDIJ + " ; " + S_NYUGDIJ3),
    ("nyugdij", "25 év alatt szja-mentes vagyok. Kaphatok így adójóváírást a nyugdíjpénztári befizetésemre?",
     "Az adójóváírás a saját befizetett szja-dból jár, ezért ha a 25 év alatti kedvezmény miatt nem fizetsz szja-t, önkéntes nyugdíjpénztárnál és NYESZ-nél általában nem kapsz jóváírást. Nyugdíjbiztosításnál van kiút: a jóváírást egy szja-t fizető családtag is igényelheti, ha te vagy a kedvezményezett. A pénztári befizetés ettől még hasznos lehet, de az állami 20% nem fog járni.", S_NYUGDIJ),
    ("nyugdij", "Mikor férek hozzá a nyugdíjpénztárban lévő pénzemhez?",
     "Az önkéntes nyugdíjpénztárban 10 éves várakozási idő van, ez alatt nem férsz hozzá a pénzedhez. Adómentesen a nyugdíjkorhatár elérésekor veheted fel a teljes összeget. Ha ennél korábban veszel ki pénzt, az a kivét módjától függően adóval és az adójóváírás visszafizetésével járhat, ezért előtte kérdezd meg a pénztáradat. Ezt tehát hosszú távú, nyugdíjcélú megtakarításnak tekintsd.", S_NYUGDIJ3),
    ("nyugdij", "Mi a NYESZ?",
     "A nyugdíj-előtakarékossági számla (NYESZ) lényegében egy értékpapírszámla, amelyen te döntöd el, miben fektetsz be. A befizetések 20%-a, legfeljebb évi 100 ezer forint, adójóváírásként jár. Ha nyugdíjkorhatár előtt veszed ki a pénzt, a kapott jóváírást 20%-kal megnövelve vissza kell fizetned.", S_NYUGDIJ),
    ("nyugdij", "Nyugdíjpénztár vagy nyugdíjbiztosítás, melyik jobb?",
     "Az önkéntes nyugdíjpénztár költségei általában alacsonyabbak, és magasabb a jóváírási keret (150 ezer forint). A nyugdíjbiztosításnak saját, 130 ezres kerete van, kiegészítő biztosítás is járhat hozzá, és a jóváírást családtag is igényelheti, de gyakran magasabbak a költségei. Sokan mindkettőt használják, hogy kihasználják a két keretet. Döntés előtt hasonlítsd össze a díjakat és a hozamokat.", S_NYUGDIJ),

    # ---------------- hitel ----------------
    ("hitel", "Mi az a THM?",
     "A THM (teljes hiteldíj mutató) megmutatja, mennyibe kerül egy hitel évente, a kamaton túl a díjakat és a kötelező költségeket is beleszámítva. Ezért két hitelt mindig a THM alapján érdemes összehasonlítani, nem csak a kamat alapján. Minél magasabb a THM, annál drágább a hitel.", S_THM),
    ("hitel", "Van felső határa a hitelek THM-ének?",
     "Igen. Személyi kölcsönnél a THM nem lehet magasabb a jegybanki alapkamat 24 százalékponttal növelt értékénél, hitelkártyánál, folyószámlahitelnél és áruhitelnél pedig az alapkamat 39 százalékponttal növelt értékénél. A plafon félévente változhat. 2026 második félévében a személyi kölcsönöknél 30,25% a maximum.", S_THM),
    ("hitel", "Mi az a KHR lista, és mikor kerülök fel rá?",
     "A KHR (Központi Hitelinformációs Rendszer) nyilvántartja a hiteleid adatait. A negatív listára akkor kerülsz fel, ha a lejárt tartozásod meghaladja a minimálbér összegét (2026-ban bruttó 322 800 forint), és ez több mint 90 napig folyamatosan fennáll. Negatív státusszal szinte lehetetlen új hitelt kapni, ezért ha fizetési gondod van, minél előbb beszélj a bankkal.", S_KHR),
    ("hitel", "Mit tegyek, ha nem tudom fizetni a hiteltörlesztőmet?",
     "Ne várj, azonnal keresd meg a bankot, mielőtt felhalmozódik a tartozás. Kérhetsz átmeneti fizetési könnyítést, futamidő-hosszabbítást vagy átütemezést. Nézd át a költségvetésedet, és először a legmagasabb kamatú tartozásokat próbáld rendezni. Ne vegyél fel újabb drága hitelt a régi törlesztésére, mert így könnyen adósságspirálba kerülhetsz.", S_KHR),
    ("hitel", "Hogyan működik a hitelkártya türelmi ideje?",
     "A türelmi idő az az időszak, amely alatt nem kell kamatot fizetned a vásárlásaid után, ha a teljes elköltött összeget visszafizeted. Ha csak a minimum összeget fizeted be, a teljes tartozás után magas kamatot számolnak. A készpénzfelvétel hitelkártyával általában nem kamatmentes, és díjat is felszámolnak érte, ezért kerüld.", GEN),
    ("hitel", "Miért veszélyes csak a minimum összeget befizetni a hitelkártyára?",
     "Mert a fennmaradó tartozás után magas kamatot számolnak, így a tartozás nagyon lassan csökken, és sokkal többet fizetsz vissza, mint amennyit elköltöttél. Néhány százezer forintos tartozás is évekig elhúzódhat. Ha lehet, mindig a teljes egyenleget fizesd vissza a türelmi időn belül.", GEN),
    ("hitel", "Mi az a Diákhitel1 és Diákhitel2?",
     "A Diákhitel1 szabad felhasználású, vagyis bármire költheted, és változó kamatozású: a kamatát félévente határozzák meg. A Diákhitel2 csak a képzési díj (önköltség) fizetésére fordítható, ezt nem te kapod meg, hanem közvetlenül az egyetemnek utalják. A törlesztés a tanulmányok után kezdődik. Az aktuális kamatot és feltételeket a Diákhitel Központ oldalán nézd meg.", S_DIAKHITEL),
    ("hitel", "Érdemes diákhitelt felvenni?",
     "Akkor lehet ésszerű, ha a tanulmányaid finanszírozásához vagy a megélhetésedhez valóban szükség van rá, és tudod, mire fordítod. A Diákhitel1 kamata általában alacsonyabb a piaci személyi kölcsönökénél, de ez is hitel, amit kamattal együtt vissza kell fizetni. Ne fogyasztásra vagy befektetésre vedd fel, és csak annyit kérj, amennyire tényleg szükséged van.", S_DIAKHITEL),
    ("hitel", "Mi az Otthon Start program?",
     "Az Otthon Start az első lakás megvásárlását segítő állami program: legfeljebb 50 millió forint lakáshitel, amelynek kamata a teljes futamidő alatt fix 3%, a futamidő pedig legfeljebb 25 év. Házasság vagy gyermekvállalás nem feltétel, egyedül is igényelhető. További feltételek is vannak (például az ingatlanra és a korábbi lakástulajdonra), ezeket a banknál ellenőrizd.", S_OTTHON + " ; " + S_OTTHON2),
    ("hitel", "Mi a különbség a fix és a változó kamatozású hitel között?",
     "A fix kamatú hitelnél a kamat egy meghatározott időre, akár a teljes futamidőre rögzített, így a törlesztőrészleted kiszámítható. A változó kamatú hitelnél a kamat a piaci kamatokkal együtt mozog, így a törlesztő nőhet is. Hosszú távú hitelnél, például lakáshitelnél, a fix kamat nagyobb biztonságot ad.", GEN),
    ("hitel", "Megéri a ‘most vásárolj, később fizess’ (részletfizetés) lehetőség?",
     "Kényelmes lehet, és ha valóban 0% THM-mel, díjak nélkül kapod, akkor nem drágább, mint egyben fizetni. A veszély az, hogy könnyen túlvállalod magad, mert több kis részlet összeadódik. Késedelem esetén díjat és kamatot számolhatnak. Csak akkor használd, ha a részleteket biztosan ki tudod fizetni a költségvetésedből.", GEN),
    ("hitel", "Mire figyeljek, mielőtt személyi kölcsönt veszek fel?",
     "Először gondold át, tényleg szükséges-e, vagy meg tudod oldani megtakarításból. Ha igen, hasonlítsd össze az ajánlatokat a THM, a teljes visszafizetendő összeg és a havi törlesztő alapján. Nézd meg az előtörlesztés feltételeit és a késedelmi díjakat is. A havi törlesztő ne vigye el a jövedelmed túl nagy részét.", S_THM),
    ("hitel", "Mi az a pozitív KHR adatátadás?",
     "Hitelfelvételkor nyilatkozhatsz arról, hogy hozzájárulsz-e, hogy a hitelezők a KHR-ben lássák a hiteleid adatait akkor is, ha rendben fizetsz. Ez segítheti, hogy a bank jobban felmérje a hitelképességedet, és gyorsabban bírálja el a kérelmedet. A negatív adatok a hozzájárulásodtól függetlenül bekerülnek, ha teljesülnek a feltételek.", S_KHR),

    # ---------------- munka, fizetés ----------------
    ("munka", "Mi a különbség a bruttó és a nettó fizetés között?",
     "A bruttó fizetés az az összeg, amit a munkaszerződésed szerint keresel, mielőtt bármit levonnának. A nettó az, ami ténylegesen a számládra érkezik, miután levonták a 15% személyi jövedelemadót és a 18,5% társadalombiztosítási járulékot. Kedvezmények nélkül a nettó a bruttó kb. 66,5%-a. 25 év alatt az szja-mentesség miatt jóval több marad.", S_NETTO),
    ("munka", "Mennyi a minimálbér és a garantált bérminimum 2026-ban?",
     "2026. január 1-jétől a bruttó minimálbér havi 322 800 forint, a garantált bérminimum pedig havi 373 200 forint. A garantált bérminimum azokban a munkakörökben jár, amelyekhez legalább középfokú végzettség vagy szakképzettség szükséges. Részmunkaidőnél ezek az összegek arányosan kevesebbek.", S_MINBER),
    ("munka", "Hogyan tárgyaljam meg a fizetésemet az első munkahelyemen?",
     "Előtte nézz utána, mennyit fizetnek hasonló pozícióban (fizetési felmérések, ismerősök, álláshirdetések). Mondj egy konkrét, megindokolt sávot, és ne csak a bruttó bért nézd, hanem a juttatásokat is (cafeteria, home office, képzés, bónusz). Kérdezd meg, mikor és milyen feltételekkel lehet béremelés.", GEN),
    ("munka", "Mit jelent a cafeteria?",
     "A cafeteria a munkáltató által adott béren kívüli juttatások rendszere, például SZÉP-kártya-támogatás, amelyet kedvezőbb adózással kaphatsz meg, mint a bért. Állásajánlatok összehasonlításánál érdemes a cafeteria értékét is beszámítani. Hogy pontosan mit kínál a munkáltató, és milyen feltételekkel, az cégenként eltér.", GEN),
    ("munka", "Mire figyeljek, ha megbízási szerződéssel dolgozom?",
     "Megbízási szerződésnél nem munkaviszonyban vagy, ezért nincs fizetett szabadságod, és a felmondási szabályok is mások. A megbízási díjból is vonnak le szja-t és járulékot, de 25 év alatt az szja-mentesség erre is vonatkozik a havi határig. Kérdezd meg, ki fizeti a járulékokat, és mennyi lesz a nettó összeg.", S_25),
    ("munka", "Hogyan készüljek fel pénzügyileg, ha munkanélküli leszek?",
     "Ezért fontos a 3–6 havi vésztartalék. Ha munkanélküli leszel, regisztrálj álláskeresőként, és nézd meg, jár-e álláskeresési járadék. Vágd vissza a nem létfontosságú kiadásokat, és ha hiteled van, beszélj a bankkal, mielőtt elmaradnál a törlesztéssel. Ne vegyél fel drága hitelt a megélhetésedre.", GEN),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    seen = set()
    for i, (cat, q, a, src) in enumerate(ROWS, 1):
        assert q not in seen, q
        seen.add(q)
        rows.append({
            "id": f"hu-fin-{i:03d}",
            "instruction": q,
            "response": a,
            "category": cat,
            "sources": src,
        })
    with open(OUT / "seed_hu_finance.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(OUT / "seed_hu_finance.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    print(len(rows), "rows", Counter(r["category"] for r in rows))


if __name__ == "__main__":
    main()
