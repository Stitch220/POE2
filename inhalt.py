# Inhalt der Seite, bewusst kurz: Waystone, Tablets, Beute, Ablauf. Die Preise kommen aus preise.csv und kurs.txt (geholt von preise.py bei poe.ninja).
import csv, json, pathlib, urllib.parse

HIER = pathlib.Path(__file__).resolve().parent
_k = (HIER / "kurs.txt").read_text(encoding="utf-8").strip().split(";")
CHAOS, EX, STAND = float(_k[0]), float(_k[1]), _k[2]        # Chaos und Exalted pro Divine, Zeitpunkt der Preise
MESS_STAND = "28.12.2026"                                   # Tag, an dem die Messwerte abgeschrieben wurden
P, PF = {}, {}                                              # P: nach Name, PF: nach "Name [Basis]" mit Zahl der Angebote
with open(HIER / "preise.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f, delimiter=";"):
        n, x = r["Name"], float(r["Div"])
        P.setdefault(n.split(" [")[0], x)
        PF.setdefault(n, (x, float(r["Umsatz"])))


def de(x, n=1):
    return f"{x:.{n}f}".replace(".", ",")


def geld(d):
    if d >= 20: return f"{d:,.0f} Div".replace(",", ".")
    if d >= 0.5: return f"{de(d)} Div"
    return f"{de(d * CHAOS)} Chaos"


def wert(name):
    return geld(P[name]) if name in P else ""                # fehlt der Preis bei poe.ninja, bleibt das Feld leer


AB = 1                                                      # ab so viel Div kommt ein Item in "seltener" und "Uniques"


def lohnt(n):
    return P.get(n, 0) >= AB


def unique(n):
    """Basis, Preis und Zahl der Angebote der normalen Fassung (nicht Runeforged oder Runemastered)."""
    l = [(k[len(n) + 2:].split("]")[0], *v) for k, v in PF.items() if k.startswith(n + " [")]
    l = [x for x in l if not x[0].startswith("Rune")] or [x for x in l if x[0].startswith("Runic")]
    return min(l, key=lambda x: x[1]) if l else None


FRAG = min(P[a + " Crisis Fragment"] for a in ("Ancient", "Faded", "Weathered"))
SIGNET = min(P[f"Sevira's {a} Signet"] for a in ("First", "Second", "Third"))
DELI_T = PF["Delirium Tablet [Delirium Tablet] Rare"][0]    # Durchschnitt fuer ein seltenes Delirium Tablet

# ---------- Regexe (jede steht wortgleich in regex-geprueft.txt) ----------
AB_W = '"le: 0" "iveness: .(29|[3-9]\\d)"'
AB_T = '"abyss tab" "twice|four add|al depths"'
ABD_W = '"le: 0" "r rarity: .([4-9]|1\\d)\\d" "iveness: .(29|[3-9]\\d)"'      # Abyss + Delirium, besonders gut
ABD_T = '"twice as l|four add|al depths|(2\\d|30)% increased (stack|fract|mirror sh)"'
BR_W = '"le: 0" "iveness: " "m rarity: .[2-9]\\d|iveness: .(39|[4-9]\\d)" "m rarity: .(3[5-9]|[4-9]\\d)|iveness: .(2[6-9]|[3-9]\\d)"'
BR_T = '"breach tab" "spawn 2|([45]\\d|60)% increased quantity of (hive|womb)"'
BR_R = '"breach tab" "spawn 2" "^monsters h|effectiveness of rare b|y of items f"'
MIX_W = '"le: 0" "r rarity: .([4-9]|1\\d)\\d" "iveness: " "m rarity: .[2-9]\\d|iveness: .(39|[4-9]\\d)" "m rarity: .(3[5-9]|[4-9]\\d)|iveness: .(2[6-9]|[3-9]\\d)"'      # Breach + Delirium, besonders gut
MIX_T = '"hes in map spawn [245]|(2\\d|30)% increased (stack|fract|mirror sh)"'
AB_BR_W = '"le: 0" "iveness: .(29|[3-9]\\d)" "m rarity: .[2-9]\\d"'
DE_W = '"le: 0" "r rarity: .([4-9]|1\\d)\\d" "k size: "'
DE_T = '"delirium tab" "(2\\d|30)% (increased (stack|fract|mirror sh)|more l)"'
RI_W = '"le: 0" "k size: .[2-9]\\d" "r rarity: .([2-9]|1\\d)\\d"'
RI_T = '"ritual tab" "w rerolling|[5-7]\\d% increased chance to be o|deferring.*(2[5-9]|30)%"'
EX_W = '"le: 0" "iveness: .(29|[3-9]\\d)" "m rarity: "'
FARM_T = '"irradiated tab" "y of waystones" "^monsters h"'
STASH_W = '"le: 0" "m rarity: .3[5-9]|ss: .[2-9]|r rarity: .[2-9]|rarity: .([4-9]|1\\d\\d)" "ess: |r rarity: .([4-9]|1\\d\\d)|ze: .[2-9]\\d" "m rarity: .[3-9]|ss: .[2-9]|ze: .[2-9]\\d|rarity: .([4-9]|1\\d\\d)" "ess: |r rari" "ss: .(29|[3-9])|r rari|m rarity: .[2-9]"'
STASH_T = '"w rerolling|[5-7]\\d% increased chance to be o|deferring.*(2[5-9]|30)%|hiveb|wombg|hes in map spawn [245]|twice|four add|al depths|(2\\d|30)% increased (stack|fract|mirror sh)|nal (random|crystal|verisium r)|d in ice|^uniq"'
SUCH_1 = '"nal (random|crystal|verisium r)|w rerolling|spawn 2 add|d in ice|^uniq"'            # Mods mit weissem Rahmen
SUCH_2 = '"to be o|sed stack|e bosses|mber of rare|hiveb|ional runic" "d tribute|fract|mirror sh|r rarity|wombg|logb|sentr"'            # zwei gesuchte Mods zusammen
SUCH_3 = '"to be o|d tribute|hiveb|wombg|re breach|sed stack|fract|mirror sh|e bosses|four add|d pit|ave abyssal m|al depths|d from abyss|twice|ional runic|sentr|logb|r markers" "^monsters h|mber of rare|r rarity|y of items f"'            # gesuchter Mod mit Verstaerker

# ---------- Mechaniken ----------
# tabs:  (Anzahl, Icon, Mods die drauf muessen, Mods die gut dazu passen, anderer Name, Preis)
# var:   guenstig und teuer. kosten = Div fuer 10 Maps und gew = Div pro Stunde (nur fuer die Balken), rares = (immer, dazu, vielleicht)
# beute: (Item, Zusatz, anderer Preis), steht immer da
# mehr:  Itemnamen, erscheinen nur ab 1 Div.  uni: Uniques, erscheinen nur ab 1 Div, (Name, Zusatz)
# rx_w / rx_t: (Taste, Beschriftung, Regex). 1 Waystones, 2 guenstige Tablets, 3 teure Tablets, 4 und 5 Mischung mit Delirium.
SPLITTER = "Stack size of Simulacrum Splinters ab 20 %"
SPIEGEL = "increased Fracturing Mirrors ab 20 %"
EFF = "Monsters have increased Effectiveness"
T = lambda n, zusatz="", preis=None: (n, zusatz, preis)
RARES = "spawn 2 additional Rare Monsters"

# Uniques ohne feste Quelle (laut poe2db). Sie koennen im Belohnungsfenster vom Ritual auftauchen. Dahinter der Ritual-Typ, der sie wahrscheinlicher macht.
RITUAL_TYP = {"Mageblood": "Tainted", "Headhunter": "Tainted", "The Fall of the Axe": "Tainted", "Lavianga's Spirits": "Tainted", "Kalandra's Touch": "Sapping", "The Taming": "Sapping",
              "The Vertex": "Smothered", "Astramentis": "Smothered", "The Hallowed Monarch": "Smothered", "The Fallen Formation": "Infested", "The Wanderer": "Infested", "Tabula Rasa": "Infested",
              "Makoto": "Contaminated", "Agnar": "Contaminated", "Benevolence": "Contaminated", "Rathpith Globe": "Contaminated"}
RITUAL_UNI = list(RITUAL_TYP)

# ---------- Atlas ----------
# A(Name, Zahl der Optionen, (Nummer, Text, wann)...). Die Nummer ist der Platz in der Liste im Spiel, von oben gezaehlt (poe2db, Liga-Version 1.0).
# atlas = dict(baum, punkte, wahl: Punkte mit Auswahl, weg: [(ab wann, [Punkte in dieser Reihenfolge])], haupt: Auswahl im Haupt-Baum, master, info)
A = lambda name, von, *opt: (name, von, [(*o, "")[:3] for o in opt])


def teuerste(*opt):
    """Bei den Essence-Punkten zaehlt nur der Preis: nimmt die Option, deren Greater Essence gerade am meisten bringt."""
    preis = lambda o: sum(P.get("Greater Essence of " + n, 0) for n in o[2]) / len(o[2])
    nr, text, _ = max(opt, key=preis)
    return nr, text + ", heute am teuersten"


DOWSING = teuerste((8, "Ruin", ["Ruin"]), (1, "Body", ["the Body"]), (2, "Mind", ["the Mind"]), (3, "Enhancement", ["Enhancement"]), (4, "Abrasion", ["Abrasion"]), (5, "Flames und Insulation", ["Flames", "Insulation"]),
                   (6, "Ice und Thawing", ["Ice", "Thawing"]), (7, "Electricity und Grounding", ["Electricity", "Grounding"]))
MUSTER = teuerste((6, "Opulence", ["Opulence"]), (1, "Battle", ["Battle"]), (2, "Sorcery", ["Sorcery"]), (3, "Haste und Alacrity", ["Haste", "Alacrity"]), (4, "Infinite", ["the Infinite"]), (5, "Seeking", ["Seeking"]), (7, "Command", ["Command"]))
JOURNEY = A("The Journey Ahead", 3, (3, "Rarity"), (2, "Effectiveness", "starker Build"))
NEMESIS = A("Nemesis Rising", 4, (3, "Additional Rare Monster"), (4, "Rarity", "wenn du oft stirbst"))
VIERTES = A("History of the Precursors", 3, (1, "Viertes Tablet in Städten", "teuer"))
GATE, MONO = "Nach dem ersten Gateway und den Enigma Chambers", "Nach dem Burning Monolith"

# Alle 30 Punkte mit Auswahl im Haupt-Baum, gilt ueberall, wo im Kapitel nichts anderes steht
HAUPT = [
    ("Von Anfang an", [A("Essence Dowsing", 8, DOWSING), A("Unseen Rivers", 3, (1, "Primal")), A("Divined Blessing", 3, (1, "Seeking Shrine")), A("Blood on the Stones", 2, (1, "Stärkere Bosse")),
                       A("Craftsman's Creed", 4, (1, "Strength, oder was du trägst")), A("Well-equipped Opponents", 3, (1, "Strength, oder was du trägst"))]),
    (GATE, [JOURNEY, NEMESIS, A("Evolving Throngs", 2, (2, "Magic Pack Size")), A("The Chosen Path", 6, (5, "Essences")), A("Overlord's Domain", 3, (1, "Essence")), A("Overlord's Influence", 3, (1, "Strongbox")),
            A("Fabled Showdown", 2, (2, "Extra Belohnung vom Boss"), (1, "Shrine-Buffs für dich", "wenn du oft stirbst")), A("Crystalline Patterns", 7, MUSTER), A("Legendary Duels", 3, (3, "Jewellery"))]),
    (MONO, [A("Grass Mastery", 3, (3, "Effectiveness")), A("Desert Mastery", 3, (3, "Effectiveness")), A("Forest Mastery", 3, (3, "Rare Monsters")), A("Mountain Mastery", 3, (1, "Tablets")), A("Water Mastery", 3, (1, "Currency")),
            A("Swamp Mastery", 3, (2, "Exalted werden Chaos Orbs")), A("History of the Ezomytes", 2, (1, "Grass")), A("History of the Faridun", 2, (1, "Desert")), A("History of the Vaal", 2, (1, "Forest")),
            A("History of the Precursors", 3, (1, "Viertes Tablet in Städten")), A("Heart of Corruption", 3, (3, "Strongboxes")), A("Gift of the Cleansed", 3, (2, "Summoning Circles")), A("Corrupted Lattices", 4, (3, "Einmal mehr corrupten")),
            A("Sacred Sap", 3, (1, "Mehr Sacred Spirits")), A("On the Wind", 2, (1, "Schnellere Spirits"), (2, "Spirits verschwinden nicht", "wenn du sie verlierst"))]),
]

# ---------- Gesuchte Mods auf Tablets (Kapitel "Tablets farmen") ----------
# Ohne Preise (Wunsch vom 29.12.2026). Auf der Liste steht ein Mod, wenn ihn mindestens zwei Quellen als gut nennen.
# Weisser Rahmen: bringt mindestens 1 Div. Dafuer gibt es entweder einen heutigen Preis (Ritual, Irradiated) oder Maxroll nennt ihn Jackpot (bei Temple das Paar: Preis vom Juni).
# Ohne Rahmen: reicht erst zusammen mit anderen fuer AB_T_CHAOS. Die Tafel zeigt Unique Tablets ab dieser Grenze, deren Preis kommt von poe.ninja.
AB_T_CHAOS = 20
_ST = dict(reroll=120737942, omens=4219853180, defer=1345835998, billig=2282052746, tribute=159726667, gratis=937291386, zufall=588512487, exile=3550168289, eff=2065500219, rares=3793155082, mrar=4142653832,
           waystones=2777224821, mod3=3371085671, breach=3762913035, breff=2895378479, hive=2778285247, womb=472809816, womb2=2889272422, stack=3836551197, fract=551040294, shards=900933517, delboss=3962960008, delpack=3465791711,
           crystal=1940774881, beacon=3937291366, remnant=3653794255, runic=3871299443, logbook=1083387327, marker=1640965354, sentry=1109460697, ice=1183698646,
           vier=2890355696, pit=664606484, abmod=2789248444, abrare=243380454, depths=2722831300, pits2=4256531808, plusab=944630113, desec=1710200734,
           azmeri=775597083, bossq=3119172063, bossr=4255069232, bossw=1457896329)


def handel(typ="", mods=(), name=""):
    """Link zur Handelsseite: diese Sorte, diese Mods, volle 10 uses, billigstes Angebot zuerst."""
    f = [{"id": f"explicit.stat_{_ST[m]}", **({"value": {"min": int(w)}} if w else {})} for m, _, w in (x.partition("=") for x in mods)]
    if mods: f.append({"id": "pseudo.pseudo_number_of_uses_remaining", "value": {"min": 10}})
    q = {"query": {"status": {"option": "securable"}, **({"name": name} if name else {"type": typ}), "stats": [{"type": "and", "filters": f}]}, "sort": {"price": "asc"}}
    return "https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast?q=" + urllib.parse.quote(json.dumps(q, separators=(",", ":")), safe="")


def Z(mods, suche, *tipp):
    """Ein Mod (oder ein Paar, das nur zusammen zaehlt), die Suche dafuer (name oder name=Mindestwert) und der Tipp dazu."""
    return dict(mods=mods if isinstance(mods, list) else [mods], suche=suche.split(), tipp=tipp)


ZUFALL = "1 additional random Modifier"
UNI_MOD = "Unique Monsters have 1 additional Rare Modifier"
T_UNI = {"The Grand Project": ["Hält nur 1 Map und wirkt nur an einem Tower.", "Verkaufen lohnt sich für die meisten mehr als selbst nutzen."], "Anoint in Blood": ["Hält 3 Maps.", "Es gibt nur wenige Angebote, der Preis schwankt."],
         "Visions of Paradise": ["Hält nur 1 Map."], "Unforeseen Consequences": ["Hält nur 1 Map.", "Gesucht für Abyss in Städten."], "Freedom of Faith": ["Hält 5 Maps.", "Gesucht für Ritual."], "Mastered Domain": ["Hält nur 1 Map."],
         "Season of the Hunt": ["Hält 5 Maps."], "Clear Skies": ["Hält 5 Maps."], "Cruel Hegemony": ["Hält 5 Maps."], "Wraeclast Besieged": ["Hält 5 Maps.", "Nur mit 4 oder 5 additional Rare Monsters gesucht."]}
TAFEL = dict(
    titel="Diese Mods willst du",
    rahmen="bringt mindestens 1 Div",
    ohne=f"reicht erst zusammen mit anderen Mods für {AB_T_CHAOS} Chaos",
    beleg="Mit heutigen Preisen geprüft sind nur Ritual und Irradiated. Bei den anderen Sorten kommt die Auswahl aus Guides.",
    rx=[(3, "Mods mit weißem Rahmen", SUCH_1), (4, "Zwei gesuchte Mods", SUCH_2), (5, "Gesuchter Mod mit Verstärker", SUCH_3)],
    jede=("Verstärker für jede Sorte", ["Monsters have increased Effectiveness", "increased number of Rare Monsters", "increased Monster Rarity", "increased Rarity of Items found", ZUFALL],
          "Allein bringen sie wenig. Zusammen mit einem Mod aus der Liste machen sie jedes Tablet teurer."),
    # (Sorte, Mods mit weissem Rahmen, Mods ohne Rahmen, Regel)
    sorten=[
        ("Ritual Tablet",
         [Z("rerolling Favours 1 bis 3 additional times", "reroll", "Schon ein zusätzlicher Reroll reicht, drei sind am besten.", "Hast du nur 1 oder 2, kann ein Divine Orb die Zahl neu würfeln."),
          Z(["increased chance to be Omens", "Deferring costs reduced Tribute"], "omens defer", "Omens rollt von 35 bis 70 %, gut ist es ab 50 %.", "Deferring rollt von 20 bis 30 %.")],
         [Z("increased Tribute", "tribute", "Rollt von 18 bis 30 %."),
          Z("Rerolling costs reduced Tribute", "billig", "Rollt von 20 bis 30 %.", "Nur zusammen mit Deferring bleibt das Tablet unter 20 Chaos."),
          Z("Rerolled Favours chance to cost no Tribute", "gratis", "Rollt von 3 bis 6 %.")],
         "Ohne Reroll sollte immer Omens dabei sein."),
        ("Irradiated Tablet",
         [Z([ZUFALL, "Effectiveness, Rare Monsters oder Rarity of Items"], "zufall eff", "Am meisten bringt Effectiveness, danach Rare Monsters, danach Rarity of Items.", "Gesucht für die Grand Expedition.", "Der Link sucht mit Effectiveness.")],
         [Z("increased Quantity of Waystones found", "waystones", "Rollt von 30 bis 40 %.", "Gesucht zum Farmen von Tablets.")],
         "Ohne random Modifier bleibt es unter 20 Chaos."),
        ("Delirium Tablet", [],
         [Z("Stack size of Simulacrum Splinters", "stack", "Rollt von 15 bis 30 %. Gut ist es ab 20 %."),
          Z("increased Fracturing Mirrors", "fract", "Rollt von 15 bis 30 %. Gut ist es ab 20 %."),
          Z("more likely to spawn Unique Bosses", "delboss", "Rollt von 15 bis 30 %."),
          Z("increased Mirror Shards", "shards", "Rollt von 12 bis 26 %. Gut ist es ab 20 %."),
          Z("Delirium Monsters have increased Pack Size", "delpack", "Rollt von 15 bis 30 %.")],
         "Einzeln sind sie fast nichts wert. Am besten Splinters und Fracturing Mirrors mit einem Verstärker."),
        ("Breach Tablet",
         [Z("spawn 2 additional Rare Monsters when Stabilised", "breach=2", "Achte auf die 2. Mit nur einem Rare Monster ist er kein Treffer.", "Noch teurer mit Effectiveness oder Rarity of Items.")],
         [Z("increased Effectiveness of Rare Breach Monsters", "breff", "Rollt von 5 bis 20 %."),
          Z("increased Quantity of Hiveblood", "hive", "Rollt von 30 bis 60 %. Gut ist es ab 54 %."),
          Z("increased Quantity of Wombgifts", "womb", "Rollt von 30 bis 60 %. Gut ist es ab 54 %."),
          Z("Wombgifts drop one Level higher", "womb2", "Rollt von 10 bis 30 %.")],
         "Hiveblood und Wombgifts reichen einzeln nicht, such beide zusammen."),
        ("Abyss Tablet",
         [Z(["increased number of Rare Monsters", "increased Monster Rarity"], "rares mrar", "Rare Monsters rollt von 25 bis 35 %, Monster Rarity von 15 bis 20 %.", "Mit einem Abyss-Mod dazu wird es noch teurer.")],
         [Z("four additional Abysses", "vier", "Rollt von 20 bis 40 %."),
          Z("Effectiveness for each closed Pit", "pit", "Rollt von 8 bis 12 %."),
          Z("Abyssal monsters have Abyssal Modifiers", "abmod", "Rollt von 20 bis 30 %."),
          Z("additional Rare Monsters from Abysses", "abrare", "Je mehr, desto besser."),
          Z("lead to an Abyssal Depths", "depths", "Rollt von 10 bis 20 %."),
          Z("Pits twice as likely to have Rewards", "pits2", "Rollt immer gleich."),
          Z("Abysses spawn increased Monsters", "plusab", "Rollt von 20 bis 30 %."),
          Z("increased chance for Desecrated Currency", "desec", "Rollt von 20 bis 30 %."),
          Z("1 additional Rogue Exile", "exile", "Auf Abyss Tablets viel gefragter als auf anderen Sorten.")],
         "Abyss-Mods allein bringen fast nichts. Rare Monsters oder Monster Rarity muss dabei sein."),
        ("Expedition Tablet",
         [Z("additional Verisium Remnant", "remnant", "Rollt von 30 bis 40 %.", "Am besten zusammen mit additional Runic Modifier."),
          Z(["1 Additional Boss encased in ice", UNI_MOD], "ice mod3", "Erst beide Mods zusammen machen das Tablet gefragt.")],
         [Z("additional Runic Modifier", "runic", "Rollt von 25 bis 35 %."),
          Z("increased Quantity of Expedition Logbooks", "logbook", "Rollt von 15 bis 25 %."),
          Z("increased number of Runic Monster Markers", "marker", "Rollt von 15 bis 25 %."),
          Z("1 oder 2 Additional Verisium Sentries", "sentry", "Zwei sind besser.")],
         "Ohne weißen Rahmen brauchst du zwei davon und einen Verstärker."),
        ("Temple Tablet",
         [Z("additional Crystal from Vaal Beacons", "crystal", "Rollt von 5 bis 10 %. Höher ist besser."),
          Z([UNI_MOD, "add a Vaal Beacon Unique Monster"], "mod3 beacon", "Der zweite Mod rollt von 10 bis 25 %.", "Mit einem Verstärker dazu wird es noch teurer.")],
         [], "Andere Temple-Mods sind kaum gefragt."),
        ("Overseer Tablet", [],
         [Z("1 oder 2 additional Azmeri Spirits", "azmeri", "Der beste Mod auf dieser Sorte. Zwei sind besser."),
          Z("Quantity of Items dropped by Map Bosses", "bossq", "Rollt von 13 bis 20 %."),
          Z("Rarity of Items dropped by Map Bosses", "bossr", "Rollt von 35 bis 60 %."),
          Z("Quantity of Waystones dropped by Map Bosses", "bossw", "Rollt von 18 bis 30 %.")],
         "Die am wenigsten gefragte Sorte. Dass sie 20 Chaos bringt, ist nicht belegt."),
    ],
)

M = [
    dict(
        id="abyss", name="Abyss", farbe="#0c332e", akzent="#8ff0bf",
        gewinn="24 Div pro Stunde", woher="gemessen in 20 Maps", einsatz="9 Chaos für 10 Maps",
        stein=["T15 mit 6 Mods", "Monster Effectiveness ab 29 %"],
        var=[
            dict(name="Günstig", titel="Amanamu, viele Depths", tabs=[(3, "Abyss Tablet", ["Das billigste reicht"], ["lead to an Abyssal Depths"], "", "je 3 Chaos")],
                 einsatz="9 Chaos", kosten=9 / CHAOS, gewinn="24 Div", gew=24, woher="gemessen in 20 Maps", rx=[(2, "Tablets", AB_T)], info="In einem größeren Test mit über 150 Maps waren es im Schnitt 12 Div pro Stunde."),
            dict(name="Teuer", titel="Ulaman, nur in Städten", tabs=[(1, "Unforeseen Consequences", ["14 bis 18 additional Abysses", "hält nur 1 Map"], [], "", f"{geld(unique('Unforeseen Consequences')[1])} pro Map"), (3, "Irradiated Tablet", ["1 additional Rogue Exile"], [], "andere Sorten, je eine", "je etwa 1 Chaos")],
                 einsatz="17 Div", kosten=17, gewinn="19 Div", gew=19, woher="gemessen in 30 Maps", rx=[(3, "Tablets, teuer", '"nal rogue"')], info="Nimm Rogue Exile nicht auf einem Abyss Tablet, dort ist der Mod viel teurer. Braucht den vierten Platz in Städten und Waystones mit 8 Mods und Monster Rarity ab 30 %."),
        ],
        rx_w=[(1, "Waystones", AB_W)], rx_t=[],
        beute=[T("Kulemak's Invitation", "40 % des Gewinns"), T("Omen of Light", "37 % des Gewinns"), T("Omen of Abyssal Echoes", "19 % des Gewinns")],
        mehr=["Tecrod's Gaze", "Amanamu's Gaze", "Ulaman's Gaze", "Kurgal's Gaze", "Ancient Jawbone", "Ancient Collarbone", "Ancient Rib", "Amanamu's Tithe", "Kurgal's Leash"],
        uni=["The Master's Reach", "Undying Hate", "Darkness Enthroned", "Grip of Kulemak", "The Unborn Lich"], uni_fest=[("Heart of the Well", "Preis hängt an den Mods", "um 1,6 Div")],
        so=["Schließe jede Grube ganz, erst dann kommt die Belohnung.",
            "Geh in jede Abyssal Depths und töte das letzte Rare. Es lässt fast immer ein Omen fallen.",
            "Steht ein Rare in einer schwarzen Wolke, geh raus, lass es nachkommen und töte es draußen.",
            "Töte die Bosse im Lightless Void und in der Dark Domain. Sie geben immer eine Kulemak's Invitation."],
        achtung="Stirbst du in den Depths, kommst du nicht mehr hinein. Dort zählt deine Waystone, die Tablet-Mods wirken nicht.",
        atlas=dict(baum="Abyss-Baum", punkte=35,
                   wahl=[A("Balance of Power", 4, (1, "Amanamu", "günstig"), (3, "Ulaman", "teuer")), A("Vile Treasures", 3, (2, "Omens")), A("Lord of the Pit", 3, (2, "Effectiveness pro Grube")), A("Armaments of Evil", 3, (1, "1 Desecrated Modifier"))],
                   weg=[("Von Anfang an", ["From Below", "Strange Aversions", "Rotting Bones", "Vile Treasures", "Balance of Power", "Dark Depths", "Ghastly Relics", "Lord of the Pit", "Sprawling Rupture", "Abyssal Ire", "Close to the Surface"]),
                        ("Nach den Northern Abyssal Wounds", ["Unholy Influence", "Shadow of Undeath", "Dark Bloodlines", "Blessing of the Source"]), ("Nach den Southern Abyssal Wounds", ["Stir the Swarm", "Endless War"]), ("Zuletzt", ["Armaments of Evil"])],
                   haupt=[VIERTES, A("The Chosen Path", 6, (4, "Rogue Exiles", "teuer")), A("Overlord's Domain", 3, (3, "Rogue Exile", "teuer")), A("Heart of Corruption", 3, (1, "Rogue Exiles", "teuer"))], master="Teuer mit Hilda: Ancient Inscriptions"),
        mix=dict(titel="Abyss mit Delirium", normal=[(2, "Abyss Tablet"), (1, "Delirium Tablet")], nebel=[(3, "Abyss Tablet")],
                 stein="Monster Rarity ab 40 % und Monster Effectiveness ab 29 %",
                 mods=[("Delirium Tablet", "Simulacrum Splinters und Fracturing Mirrors, beide ab 20 %")], rx=[(4, "Waystones", ABD_W), (5, "Tablets", ABD_T)]),
    ),
    dict(
        id="breach", name="Breach", farbe="#35143f", akzent="#ff9ac6",
        gewinn="27 Div pro Stunde", woher="gemessen in 50 Maps", einsatz="34 Chaos für 10 Maps",
        stein=["T15 mit 6 Mods, corrupted", "Item Rarity und Monster Effectiveness zusammen ab 50 %"],
        var=[
            dict(name="Günstig", titel="Hiveblood und Wombgifts", tabs=[(1, "Breach Tablet", ["Quantity of Hiveblood ab 50 %"], [], "", "10 Chaos"), (2, "Breach Tablet", ["Quantity of Wombgifts ab 50 %"], [RARES], "", "je 14 Chaos")],
                 einsatz="34 Chaos", kosten=34 / CHAOS, gewinn="27 Div", gew=27, woher="gemessen in 50 Maps", rares=(4, 0, 4), rx=[(2, "Tablets", BR_T)]),
            dict(name="Teuer", titel="So viele Rares wie möglich", tabs=[(1, "Wraeclast Besieged", ["spawn 4 oder 5 additional Rare Monsters"], []), (2, "Breach Tablet", [RARES], ["Effectiveness of Rare Breach Monsters"], "", "im Juni mehrere Div")],
                 einsatz="geschätzt ab 4 Div", kosten=4, kosten_alt=True, gewinn="26 Div", gew=26, alt=True, woher="gemessen in 50 Maps, aber im Juni vor 1.0", rares=(4, 9, 0), rx=[(3, "Tablets, teuer", BR_R)], info="Nur mit starkem Build. Prüf den Preis der Breach Tablets vor dem Kauf, für 1.0 gibt es keinen verlässlichen Wert."),
        ],
        tab_info="Auf jedes Tablet gehören dazu Monsters have increased Effectiveness und Rarity of Items. Vier Rares hast du mit dem Atlas-Punkt Moment of Risk immer.",
        rx_w=[(1, "Waystones", BR_W)], rx_t=[],
        beute=[T("Breachlord Sac", "39 % des Gewinns"), T("Divine Orb", "28 % des Gewinns"), T("Chaos Orb", "8 % des Gewinns"), T("Perfect Exalted Orb", "5 % des Gewinns"), T("Breachstone")],
        mehr=["Uul-Netol's Embrace", "Tul's Stillness", "Xoph's Pyre", "Esh's Radiance", "Xesht's Reliquary Key", "Breachlord's Rift", "Breachlord's Amalgam", "Esh's Prowess", "Tul's Avalanche",
              "Refined Necrotic Catalyst", "Refined Reaver Catalyst", "Refined Sibilant Catalyst", "Refined Uul-Netol's Catalyst", "Refined Chayula's Catalyst", "Reaver Catalyst", "Sibilant Catalyst"],
        uni=["Controlled Metamorphosis", "Skin of the Loyal", "Choir of the Storm", "The Pandemonius", "Xoph's Blood", "Hand of Wisdom and Action", "Beyond Reach", "Nightfall"],
        loot_info="Aus dem Genesis Tree kommen dazu Absent Amulets, die ab etwa 10 Div verkauft werden.",
        so=["Lauf am Rand im Kreis, bis die Breach stabil ist.",
            "Dann ab in die Mitte. Dort kommen die Rares, je mehr davon, desto mehr Orbs.",
            "Deck mit einer Breachstone ein Stronghold auf. In der Hive Colony gibt es den Breachlord Sac.",
            "300 Breach Splinter ergeben einen Revelatory Wombgift. Daraus kommt die nächste Breachstone."],
        achtung="Gib Hiveblood am Genesis Tree aus, bevor 100.000 voll sind.",
        atlas=dict(baum="Breach-Baum", punkte=32,
                   wahl=[A("Breeding Program", 4, (1, "Lavish Wombgifts")), A("Shape the Chains", 3, (1, "Effectiveness of Rare Breach Monsters")), A("Tear Open the Rift", 2, (1, "Mods auf alle Maps am Stronghold")), A("Sole Purpose", 2, (2, "Mehr Skills von Ailith"))],
                   weg=[("Von Anfang an", ["Breeding Program", "Moment of Risk", "Shape the Chains", "Diverse Control", "Growing Wealth", "Essence Transference", "Reality Wound", "Frantic Invasion", "Study the Chains", "Exquisite Design"]),
                        ("Nach dem ersten Stronghold", ["Swelling Hives", "Provoke the Swarm"]), ("Nach Xesht", ["Tear Open the Rift", "Sole Purpose"]), ("Zuletzt", ["Flesh Flower", "Reactive Hiveseeding"])],
                   haupt=[], master="Jado: Partial Translations", info="Moment of Risk macht aus 2 Rares 4. Hol ihn dir so früh wie möglich."),
        mix=dict(titel="Breach mit Delirium", normal=[(2, "Breach Tablet"), (1, "Delirium Tablet")], nebel=[(3, "Breach Tablet")],
                 stein="Monster Rarity ab 40 %, dazu Item Rarity und Monster Effectiveness zusammen ab 50 %",
                 mods=[("Breach Tablet", RARES), ("Delirium Tablet", "Simulacrum Splinters und Fracturing Mirrors, beide ab 20 %")],
                 rx=[(4, "Waystones", MIX_W), (5, "Tablets", MIX_T)]),
    ),
    dict(
        id="delirium", name="Delirium", farbe="#2c3140", akzent="#dbe4f5",
        gewinn="knapp 3 Div pro Map", woher="Angabe für Delirium mit Abyss", einsatz=f"etwa {de(DELI_T * CHAOS + 6, 0)} Chaos für 10 Maps",
        stein=["T15 mit 6 Mods, corrupted", "Monster Rarity ab 40 %", "Monster Effectiveness ab 29 %"],
        var=[
            dict(name="Günstig", titel="Mit Abyss zusammen", tabs=[(1, "Delirium Tablet", [SPLITTER, SPIEGEL], ["number of Rare Monsters"], "", f"im Schnitt {de(DELI_T * CHAOS, 0)} Chaos"), (2, "Abyss Tablet", ["Das billigste reicht"], [], "", "je 3 Chaos")],
                 einsatz=f"{de(DELI_T * CHAOS + 6, 0)} Chaos", kosten=DELI_T + 6 / CHAOS, gewinn="knapp 3 Div pro Map", gew=None, woher="Angabe aus 70 Maps", rx=[(2, "Tablets", DE_T)]),
            dict(name="Teuer", titel="Nur Delirium", tabs=[(3, "Delirium Tablet", [SPLITTER, SPIEGEL], ["Monster Rarity"], "", f"im Schnitt {de(DELI_T * CHAOS, 0)} Chaos")],
                 einsatz=geld(3 * DELI_T), kosten=3 * DELI_T, gewinn="nicht gemessen", gew=None, woher="Andere Mechaniken kommen dann kaum noch", rx=[(3, "Waystones ohne Abyss", DE_W)], info="Waystone: Monster Rarity ab 40 % und Pack Size."),
        ],
        rx_w=[(1, "Waystones", ABD_W)], rx_t=[],
        beute=[T("Simulacrum", "aus 300 Splittern"), T("Raven's Reflection"), T("Divine Orb", "etwa ein Viertel des Gewinns")],
        mehr=["Raven-Touched Shard", "Tangmazu's Reliquary Key", "Concentrated Liquid Isolation", "Potent Liquid Ferocity", "Concentrated Liquid Suffering", "Concentrated Liquid Fear", "Potent Liquid Contempt", "Liquid Despair"],
        uni=["Voices", "Megalomaniac", "Perfidy", "Collapsing Horizon", "Melting Maelstrom", "Strugglescream", "Assailum", "The Raven's Flock", "Split Personality", "Veilpiercer", "Sadist's Mercy"],
        so=["Geh durch den Spiegel und folge dem Nebel. Er zieht Richtung Boss.",
            "Lauf in jeden Fracturing Mirror auf dem Weg, aber ohne Umwege.",
            "Töte den Boss im Nebel. Nur dann kann ein Grand Mirror kommen.",
            "Leg den Nebel mit dem Grand Mirror auf eine Gegend mit einer Stadt. Lauf die Stadt zuletzt, bei 200 %."],
        achtung="Nach 4 bis 5 Sekunden außerhalb des Nebels ist es vorbei. Hol liegen gebliebene Beute erst nach dem Boss.",
        atlas=dict(baum="Delirium-Baum", punkte=31,
                   wahl=[A("Recurring Nightmares", 2, (2, "Nebel auf 4 weitere Maps"), (1, "+30 % Deliriousness", "starker Build"))],
                   weg=[("Von Anfang an", ["You can't just wake up from this one.", "The mirrors... the mirrors!", "There's nowhere to hide...", "Come on! Face me!"]), ("Nach dem ersten Simulacrum", ["You thought you were free?", "Is this about me... or you?"]),
                        ("Nach dem ersten Grand Mirror", ["You can't scare me anymore!", "I see your true nature now!", "Are you sure you want to do that?", "Is that the best you've got?!"]), ("Nach dem Raven Trickster", ["Recurring Nightmares"]),
                        ("Zuletzt", ["I'm not alone anymore!", "These demons are all your own...", "Get out of my head!"])],
                   haupt=[], info="Mit „Is this about me... or you?“ lassen auch Monster im Nebel Simulacrum Splinters fallen. Lass „I know your childhood fears...“ aus, auch wenn 3 Punkte übrig bleiben: Es macht teure Emotions zu billigen und geht nicht rückgängig."),
        wahl=dict(titel="Simulacrum of Delusion: Was du nach jeder Welle nimmst", karten=[
            ("Immer", "Pure Emotions", "Mehr Monster, am wenigsten Gefahr"),
            ("Nur mit starkem Build", "Apex Predators", "Nach Welle 4 oder 5, wenn Bosse in Sekunden sterben"),
            ("Meiden", "Escalating Threats", "Vor allem mit Penetrates Resistances, weniger maximum Resistances, Extra Damage oder Freeze")],
            info="Diese Wahl gibt es nur mit dem Atlas-Punkt „You can’t just wake up from this one.“"),
    ),
    dict(
        id="ritual", name="Ritual", farbe="#560f17", akzent="#ffb199",
        gewinn="44 Div pro Stunde", woher="gemessen in 10 Maps", einsatz="11 Div für 10 Maps",
        stein=["T15 oder T16 mit 6 Mods, corrupted", "Pack Size ab 20 %", "Monster Rarity ab 20 %"],
        var=[
            dict(name="Günstig", titel="Kette mit Head of the King", tabs=[(1, "Freedom of Faith", ["doppelt so viele Rerolls"], []), (1, "Ritual Tablet", ["Deferring costs reduced Tribute", "Rerolling costs reduced Tribute"], [], "", "11 Chaos"),
                       (1, "Ritual Tablet", ["Deferring costs reduced Tribute", "increased chance to be Omens ab 50 %"], [], "", "1,1 Div")],
                 einsatz="11 Div", kosten=11, gewinn="44 Div", gew=44, woher="gemessen in 10 Maps", rx=[]),
            dict(name="Teuer", titel="In Städten, vier Tablets", tabs=[(1, "Freedom of Faith", ["doppelt so viele Rerolls"], []), (1, "Ritual Tablet", ["rerolling Favours 1 bis 3 additional times"], [], "", "ab 8,5 Div"),
                       (2, "Ritual Tablet", ["Deferring costs reduced Tribute", "Rerolling costs reduced Tribute"], [], "", "je 10 Chaos")],
                 einsatz="22 Div", kosten=22, gewinn="37 Div", gew=37, woher="gemessen in 6 Maps", rx=[]),
        ],
        rx_w=[(1, "Waystones", RI_W)], rx_t=[(2, "Tablets", RI_T), (3, "Tablets, Defer und Reroll", '"ritual tab" "^deferr" "^rerolli"')],
        beute=[T("Omen of Whittling", "30 % des Gewinns"), T("Omen of Sinistral Annulment", "12 % des Gewinns"), T("Omen of Dextral Annulment", "11 % des Gewinns"), T("Omen of Sinistral Erasure"), T("Omen of Dextral Erasure"), T("Omen of Chance")],
        mehr=["Omen of the Hunt", "Omen of Secret Compartments", "Omen of Sanctification", "Omen of Reinforcements", "Omen of the Blessed", "Head of the King", "An Audience with the King", "Call of the Shadows", "Ritualistic Reliquary Key",
              "Carved Majesty", "Carved Tenacity", "Carved Cunning", "Carved Mischief", "Mórrigan's Insight", "Catha's Brilliance"],
        uni=RITUAL_UNI + ["Pragmatism", "Ingenuity", "From Nothing", "The Burden of Shadows", "Forgotten Warden", "Sylvan's Effigy", "Liminal Coil", "Periphery"],
        so=["Setz Head of the King am Ritual-Punkt auf dem Atlas ein. Er öffnet sechs Maps.",
            "Setz ihn neu ein, bis der Weg billigere Rerolls und mehr Tribute zeigt.",
            "Mach alle Altäre der Map fertig und öffne erst danach das Belohnungsfenster.",
            "Sichere jedes Omen ab 4 Div mit Defer und würfle weiter."],
        achtung="Behalte etwa 2.000 Tribute übrig. Sonst kannst du nach dem letzten Reroll nichts mehr sichern.",
        atlas=dict(baum="Ritual-Baum", punkte=36,
                   wahl=[A("Traveller's Woe", 5, (3, "Tainted")), A("Invigorated Sacrifices", 3, (2, "10 % mehr Favours", "günstig"), (3, "Mehr Tribute, zähere Monster", "teuer"))],
                   weg=[("Von Anfang an", ["Tempting Offers", "Patient Devotion", "Reborn in Shadow", "Bring Forth the Unseen", "From the Mists", "Traveller's Woe", "Between Two Worlds", "Ancient Enmities"]),
                        ("Nach The Bodach", ["Spreading Darkness", "Invigorated Sacrifices", "Magnanimous Offerings", "Mysterious Rites"]),
                        ("Nach dem Start vom Rite of the Nameless", ["Royal Tithe", "Hour of the Nameless", "Prayer and Pledge", "Royal Lenience", "Umbral Gathering", "Ongoing Chants"])],
                   haupt=[VIERTES], master="Jado: Partial Translations, Unexpected Missions, Long Days", info="Tainted und Spreading Darkness bringen mehr Gürtel, auch Mageblood und Headhunter."),
    ),
    dict(
        id="expedition", name="Expedition", farbe="#0d2f45", akzent="#8fd8ff",
        gewinn="48 Div pro Stunde", woher="gemessen in 67 Maps", einsatz="15 Div für die Tablets, dann 1,2 Div pro Map",
        stein=["T15 mit 8 Mods", "Monster Effectiveness ab 29 %", "viel Item Rarity"],
        var=[
            dict(name="Günstig", titel="Zum Anfangen", tabs=[(3, "Irradiated Tablet", [EFF, "Rarity of Items found"], [])],
                 einsatz="unter 1 Div", kosten=1, gewinn="gut 5 Div", gew=5, woher="Angabe, nicht gemessen", rx=[(2, "Tablets", '"^monsters h" "y of items f|r of rare"')]),
            dict(name="Teuer", titel="Mehr Mods auf jeder Map", tabs=[(1, "Irradiated Tablet", ["1 additional random Modifier", EFF], [], "", "8,4 Div"), (1, "Irradiated Tablet", ["1 additional random Modifier", "number of Rare Monsters"], [], "", "4,6 Div"),
                       (1, "Irradiated Tablet", ["1 additional random Modifier", "Rarity of Items found"], [], "", "2,5 Div")],
                 einsatz="15 Div", kosten=15, gewinn="48 Div", gew=48, woher="gemessen in 67 Maps", rx=[(3, "Tablets, teuer", '"nal random"')]),
        ],
        rx_w=[(1, "Waystones", EX_W)], rx_t=[],
        beute=[T("Divine Orb", "38 % des Gewinns"), T("Perfect Exalted Orb", "15 % des Gewinns"), T("Perfect Flux", "einmal in 67 Maps"), T("Chaos Orb", "6 % des Gewinns"), T("Perfect Chaos Orb", "3 % des Gewinns"), T("Fracturing Orb")],
        mehr=["Aldur's Legacy", "Uhtred's Exodus", "Uhtred's Augury", "Uhtred's Omen", "Uhtred's Rite", "Vorana's Siege", "Medved's Felling", "Olroth's Hubris", "Olroth's Conviction", "Emergent Vigour", "Emergent Protection", "Emergent Possibility", "Emergent Instinct",
              "Astrid's Creativity", "Cadigan's Epiphany", "Serle's Triumph", "Olroth's Reliquary Key"],
        uni=["Runeseeker's Call", "Twisted Empyrean", "Svalinn", "Olroth's Resolve", "Heroic Tragedy", "Olrovasara", "Keeper of the Arc"],
        so=["Öffne ein Expedition Logbook und reise zu der Grand Expedition, zu der es führt.",
            "Schau zuerst auf die Remnants. Viele Runen und eine lila Rune bedeuten meist gute Beute.",
            "Nichts Gutes dabei? Zünde eine Sprengladung und geh zur nächsten Map.",
            "Nimm jede Mysterious Chest mit und töte Styrn. Er gibt immer ein neues Logbook."],
        achtung="Nutze die teuren Tablets nur in Grand Expeditions, nicht auf dem Weg dorthin.",
        atlas=dict(baum="Expedition-Baum", punkte=24,
                   wahl=[A("Steady Development", 2, (1, "Remnant")), A("Strategic Advantage", 2, (2, "Runic Monsters mit weniger Life", "günstig"), (1, "Nur auf 50 % der Monster warten", "teuer")),
                         A("Expanding Territory", 2, (2, "Mehr Expeditions", "günstig"), (1, "Mehr Remnants", "teuer")), A("Calculated Investment", 3, (3, "Item Quantity pro Runic Modifier")),
                         A("Double or Nothing", 3, (1, "25 % Chance auf einen Runic Modifier mehr"), (2, "Keine Runic Modifiers", "wenn du oft stirbst")), A("Cultivate the Sea", 6, (3, "Grass"))],
                   weg=[("Von Anfang an", ["Steady Development", "Strategic Advantage", "Sown Seeds", "Expanding Territory", "Gaining Traction", "Calculated Investment", "Feeling Lucky?", "Face the Past", "Buried Ambition", "The Quest Continues", "Double or Nothing", "Cultivate the Sea"])],
                   haupt=[A("Grass Mastery", 3, (3, "Effectiveness"))], master="Doryani: Evolutionary Pressure, Improved Calibration"),
    ),
    dict(
        id="temple", name="Vaal Temple", farbe="#4a3208", akzent="#ffd36b",
        gewinn="2 bis 5 Div pro Lauf", woher="Angabe, nicht gemessen", einsatz="ab 3 Chaos für 10 Maps",
        stein=["T15 mit 6 Mods", "Welche Mods, ist egal"],
        tabs=[(3, "Temple Tablet", ["chance to gain an additional Crystal"], ["number of Rare Monsters", EFF])],
        tab_info="Mit dem Crystal-Mod sind sie teurer, ohne ihn kosten sie etwa 1 Chaos. Zum Anfangen reichen die billigen.",
        rx_w=[], rx_t=[(2, "Tablets", '"temple tab" "nal crystal"')],
        beute=[T("Orb of Extraction"), T("Vaal Catalysing Infuser"), T("Architect's Orb", "aus der Corruption Chamber"), T("Vaal Cultivation Orb", "aus der Sacrificial Chamber"), T("Core Destabiliser", "aus dem Alchemy Lab"), T("Crystallised Corruption", "aus Thaumaturgy")],
        mehr=["Atziri's Communion", "Zerphi's Infamy", "Guatelitzi's Thesis", "Jiquani's Thesis", "Quipolatl's Thesis", "Vaal Blacksmith's Infuser", "Kamasa's Orb of Sacrifice"], uni=[],
        so=["Sammle in jeder Map Energized Crystals. Sechs Stück reichen für einen Lauf.",
            "Bau einen geraden Weg nur aus „Path“-Feldern bis zu Atziri.",
            "Leg die guten Räume neben den Weg und bring sie auf Stufe 3.",
            "Besieg den Architect ab Map-Level 75. Danach kommst du zu Atziri."],
        achtung="Nach jedem Lauf zerfallen etwa 10 % der Räume. Leg unwichtige ans Ende, dann trifft es die.",
        atlas=dict(baum="Temple-Baum", punkte=36,
                   wahl=[A("Atziri's Assets", 4, (3, "Temple Currency"))],
                   weg=[("Von Anfang an", ["Stolen Authority", "Training and Preparation", "Power Relays", "Efficient Arteries", "Transcendent Progress", "Xipocado's Machinations", "Protected Treasures", "Expanded Designs", "Offerings to the Queen", "Patrolling Legions", "Military Reinforcements"]),
                        ("Nach dem Architect", ["Secrets of the Ancients", "Royal Prerogative"]), ("Nach Atziri", ["Bloodrite Vestments", "Atziri's Assets", "Riches of the Empire", "The Lost Architect"]), ("Zuletzt", ["Loyal Gatekeepers"])],
                   haupt=[A("History of the Vaal", 2, (1, "Forest")), A("Forest Mastery", 3, (3, "Rare Monsters"))], master="Jado: Partial Translations, Untold Histories", info="Mit Forest kommen in Vaal-Städten mehr Rares."),
    ),
    dict(
        id="essence", name="Essence", farbe="#1c1f5c", akzent="#b7bdff",
        gewinn="9 Div pro Stunde", woher="gemessen in 35 Maps", einsatz="7 Chaos für 10 Maps",
        stein=["Drei Mods reichen", "Damit passen zwei Tablets"],
        tabs=[(1, "Overseer Tablet", ["contains an additional Essence"], []), (1, "Irradiated Tablet", ["contains an additional Essence"], [], "Beliebiges Tablet")],
        rx_w=[], rx_t=[(2, "Tablets", '"nal essence"')],
        beute=[T("Divine Orb", "67 % des Gewinns"), T("Perfect Essence of Battle", "15 % des Gewinns"), T("Essence of Horror", "nur mit Vaal Orb"), T("Essence of Hysteria", "nur mit Vaal Orb"), T("Essence of the Breach"), T("Perfect Essence of Haste")],
        mehr=[], uni=[],
        so=["Nutze eine Vaal Orb auf schlechte Essences wie Ice oder Flames.",
            "Nutze einen Exalted Orb auf alle anderen, dann bekommst du eine mehr.",
            "Tausche drei unbeliebte an der Forgemaster’s Bench gegen eine zufällige."],
        achtung="Der beste Start ohne Geld. Es klappt schon beim Aufdecken des Atlas, auch mit schwachem Build.",
        achtung_titel="Gut zu wissen",
        atlas=dict(wahl=[A("Essence Dowsing", 8, DOWSING), A("Crystalline Patterns", 7, MUSTER), A("Overlord's Domain", 3, (1, "Essence")), A("The Chosen Path", 6, (5, "Essences")), A("Heart of Corruption", 3, (2, "Essences")), A("Corrupted Lattices", 4, (3, "Einmal mehr corrupten"))],
                   weg=[("Von Anfang an", ["Edict's Aftermath", "Multi-Dimensional Lattice", "Essence Dowsing", "Desert Adept"]), (GATE, ["Crystalline Overgrowth", "Crystalline Patterns", "Overlord's Domain", "The Chosen Path", "Irregular Stones"]),
                        (MONO, ["Heart of Corruption", "Intensifying Energies", "Corrupted Lattices"])],
                   haupt=[], info="Overlord’s Domain gibt dir die dritte Essence pro Map."),
    ),
    dict(
        id="bosse", name="Citadels", farbe="#4a1f0c", akzent="#ffb37a",
        gewinn=f"ab {geld(FRAG)} pro Citadel", woher="mindestens ein Fragment", einsatz="nur die Waystone",
        stein=["T15 mit 6 Mods", "Waystone Drop Chance ab 100 %"],
        tabs=[(0, "Overseer Tablet", ["Quantity of Items dropped by Map Bosses", "Rarity of Items dropped by Map Bosses"], [])],
        tab_info="Nur für normale Boss-Maps. In Citadels sind die Tablets fast egal.",
        rx_w=[(1, "Waystones", '"le: 0" "p chance: .\\d\\d\\d"')], rx_t=[(2, "Tablets", '"overseer tab" "y of items d|^uniq"')],
        beute=[T("Ancient Crisis Fragment", "Iron Citadel, blauer Strahl"), T("Faded Crisis Fragment", "Copper Citadel, oranger Strahl"), T("Weathered Crisis Fragment", "Stone Citadel, roter Strahl"),
               T("Origin Core", "aus Origin Spark und Origin Cradle")],
        mehr=["Her Declaration", "Seraph's Heart", "The Arbiter's Reliquary Key"], uni=["Morior Invictus", "Sine Aequo", "Solus Ipse", "Prism of Belief", "Sacred Flame", "Ab Aeterno", "The Ordained", "Immaculate Adherence"],
        so=["Erkunde den Atlas in eine Richtung und nutze die Towers.",
            "Geh zu jedem roten, blauen und orangen Lichtstrahl. Dort steht eine Citadel.",
            "Ein glatter oranger Strahl zeigt die Halls mit Origin Spark und Origin Cradle.",
            "Verkauf die Fragmente."],
        achtung="Kämpf nicht selbst gegen den Arbiter of Ash. Das kostet im Schnitt 11 Div pro Stunde.",
        neben=("Andere Bosse, die sich lohnen", "The Aberration bringt 16 Div pro Stunde, Kulemak 10. Beides ist berechnet, nicht gespielt."),
        atlas=dict(wahl=[A("Fabled Showdown", 2, (2, "Extra Belohnung vom Boss"), (1, "Shrine-Buffs für dich", "wenn du oft stirbst")), A("Overlord's Domain", 3, (1, "Essence")), A("Overlord's Influence", 3, (1, "Strongbox")), A("History of the Precursors", 3, (2, "Stärkerer Citadel-Boss"))],
                   weg=[("Von Anfang an", ["Serle's Legacy", "Eons of Domination", "Swamp Adept"]), (GATE, ["Mutating Monsters", "Fabled Showdown", "Overlord's Domain", "Overlord's Influence"]), (MONO, ["Spires of the Precursors", "History of the Precursors"])],
                   haupt=[], info="Spires of the Precursors deckt an jedem Tower 33 % mehr auf. So findest du die Citadels schneller."),
    ),
    dict(
        id="tablets", name="Tablets farmen", farbe="#37322b", akzent="#ecd6b4",
        gewinn="Ab 20 Chaos pro gutem Tablet", woher="keine Messung pro Stunde", einsatz="ab 6 Chaos für 10 Maps", tafel=TAFEL,
        stein=["T15 mit 6 Mods", "Waystone Drop Chance ab 100 %", "Monster Effectiveness ab 29 %"],
        tabs=[(3, "Irradiated Tablet", ["Quantity of Waystones found ab 30 %", EFF], [])],
        rx_w=[(1, "Waystones", '"le: 0" "p chance: .\\d\\d\\d" "iveness: .(29|[3-9]\\d)"')], rx_t=[(2, "Tablets zum Benutzen", FARM_T)],
        beute=[], mehr=[], uni=[],
        werk=("Das machst du mit jedem Tablet", ["Weißes Tablet: erst Orb of Transmutation, dann Orb of Augmentation.", "Gesuchter Mod dabei? Füll es mit Regal Orb und Exalted Orb auf vier Mods auf.",
                                                "Nichts dabei? Orb of Alchemy löscht die alten Mods und würfelt neue.", "Wieder nichts? Tausch drei der gleichen Sorte an der Forgemaster’s Bench gegen ein neues."],
              "Für den dritten Mod brauchst du im Atlas Environment of the Exceptional, für den vierten auch Divine Power."),
        so=["Räum die Map komplett. Jede Mechanik lässt ihre eigene Tablet-Sorte fallen.",
            "Lass kein Ritual aus. Ritual Tablets kommen von den Monstern am Altar.",
            "Kopier im Stash mit Taste 3, 4 und 5 die Suche. Was leuchtet, vergleichst du mit der Liste oben.",
            "Verkauf Treffer mit vollen 10 uses. Jede benutzte Map senkt den Preis."],
        achtung="Sieh vor dem Verkauf nach, was gleiche Tablets gerade kosten: Mod mit F auswählen, dann R drücken. Setz deinen Preis knapp unter das billigste Angebot.",
        atlas=dict(wahl=[A("Mountain Mastery", 3, (1, "60 % mehr Tablets")), A("History of the Faridun", 2, (2, "Mountain")), A("Cultivate the Sea", 6, (2, "Mountain", "im Expedition-Baum")), NEMESIS],
                   weg=[("Von Anfang an", ["Eons of Domination", "Eons of Contamination", "Eons of Escalation", "Mountain Adept"]), (GATE, ["Nemesis Rising", "Uncommon Alliances"]), (MONO, ["Mountain Mastery", "History of the Faridun", "Environment of the Exceptional"]),
                        ("Nach den Halls und der Fortress", ["Matriarch's Power", "Divine Power"])],
                   haupt=[], master="Jado: Partial Translations, Unexpected Missions", info="Lauf danach vor allem Mountain-Maps."),
    ),
    dict(
        id="castles", name="Castles", farbe="#22303a", akzent="#ff9a90",
        gewinn=f"Signets ab {geld(SIGNET)}", woher="keine Messung pro Stunde", einsatz="Supplies und Gold",
        stein=["T15 mit 6 Mods", "Wenig Supplies? T1 mit 6 Mods kostet nur ein Fünftel"],
        tabs=[(3, "Irradiated Tablet", ["Quantity of Waystones found ab 30 %", EFF], [])],
        rx_w=[], rx_t=[(2, "Tablets", FARM_T)],
        beute=[T("Sevira's First Signet", "Rathmire"), T("Sevira's Second Signet", "Lazarin"), T("Sevira's Third Signet", "Morukoa"), T("Sovereign Iron"), T("Eternal Gold"), T("Undying Hide")],
        mehr=["Silas' Hunger", "Sevira's Devotion", "Hyrri's Draw", "Lundara's Gale", "Auric Gold", "Sanguine Iron", "Bloodvial of Eldra", "Bloodvial of Komaki"], uni=["Pale Sovereign's Demand", "Belmund's Bane", "Cradle of Blood"],
        so=["Greif Felder mit gekreuzten Schwertern an.",
            "Öffne danach mit „Beckon a Warlord“ ein Start-Castle neu. Das klappt bei etwa jedem zweiten Feld, bei brennenden Schwertern immer.",
            "Sind alle drei Castles offen, greif keine weiteren Felder an.",
            "Verkauf die Signets. Der Kampf gegen Sevira lohnt sich nur mit Glück."],
        achtung="Halte deine Army Power bei 3.000 bis 4.000. Mit ihr wachsen auch die Gegner.",
        atlas=dict(wahl=[JOURNEY, NEMESIS, A("Evolving Throngs", 2, (2, "Magic Pack Size"))], weg=[], haupt=[], master="Doryani: Hidden Patterns, Improved Calibration", info="Castles haben keinen eigenen Baum und keine eigenen Punkte."),
    ),
]
KACHEL = {"delirium": "knapp 3 Div pro Map", "tablets": "ab 20 Chaos pro Treffer"}     # kuerzer fuer die Kacheln

# ---------- Idole ----------
IDOLE = dict(
    id="idole", name="Idole", farbe="#2c3a10", akzent="#d6e87c",
    gruppen=[
        ("Vom Bodach, dem Ritual-Boss", ["Carved Majesty", "Carved Tenacity", "Carved Cunning", "Carved Mischief", "Mórrigan's Insight", "Catha's Brilliance"]),
        ("Von Monstern mit Azmeri Spirit", ["Azmeri Reliquary Key", "Idol of Ralakesh", "Bat Idol", "Idol of Greust", "Primate Idol", "Idol of Sirrius", "Rite of Passage"]),
    ],
    so=["Bodach: Fünf Call of the Shadows öffnen den Kampf. Er bringt etwa 7 Div pro Stunde, berechnet.",
        "Azmeri: Lass den Spirit durch die Gruppen fliegen, bis er ein seltenes Monster oder den Boss besetzt.",
        "Töte erst die berührten Monster und das besetzte zum Schluss."],
    achtung="Kauf keine Idole im Belohnungsfenster vom Ritual. Sie sind fast wertlos.",
    atlas=dict(wahl=[A("Unseen Rivers", 3, (1, "Primal")), A("The Chosen Path", 6, (3, "Azmeri Spirits")), A("Overlord's Influence", 3, (3, "Azmeri Spirit")), A("On the Wind", 2, (1, "Schnellere Spirits"), (2, "Spirits verschwinden nicht", "wenn du sie verlierst")),
                     A("Sacred Sap", 3, (3, "Spirits werden schneller stark")), A("Gift of the Cleansed", 3, (3, "Azmeri Spirits"))],
               weg=[("Von Anfang an", ["Delwyn's Tracking", "Light of the Draíocht", "Unseen Rivers", "Grass Adept"]), (GATE, ["Viridi's Sacrifice", "Curious Spirits", "Symbiotic Strongboxes", "The Chosen Path", "Overlord's Influence"]),
                    (MONO, ["Spirit-Touched Spoils", "On the Wind", "Sacred Sap", "Gift of the Cleansed"])],
               haupt=[], info="Spirit-Touched Spoils gibt 50 % mehr Chance auf Idole. Für den Bodach gilt der Ritual-Baum."),
    rx=[(2, "Tablets mit Azmeri Spirits", '"azmeri spir"')],
)

# ---------- Tipps zu den Items ----------
# Name oder "kapitel:Name" -> (woher, [worauf achten], Bild)
_LETZTES = "Meist vom letzten Rare am Ende einer Abyssal Depths. An der Oberfläche selten, von Rares mit Amanamu's Void, Kurgal's Final Gasp oder Ulaman's Legion."
_TRUHE = "Aus der großen Truhe am Ende einer Abyssal Depths."
_KNOCHEN = "Vessel of Kulemak. Jeder Kampf bringt einen von drei Knochen: Jawbone, Rib oder Collarbone. In Maps selten."
_XESHT = "Xesht, der Boss hinter dem Breachlord Sac. Sehr selten."
_HAND = "Ab halbem Leben schlagen fünf Hände nacheinander zu. Dann nur ausweichen, nicht angreifen."
_FAVOUR = "Belohnungsfenster im Ritual, erst ab Map-Level 79."
_DEFER = "Reicht dein Tribute nicht, sichere es mit Defer für etwa 10 %. Es kommt später billiger wieder."
_LIQUID = "Von Kosis und Omniphobia im Nebel und nach jeder Welle im Simulacrum."
_OLROTH = "Olroth, Boss in Expeditions mit Logbook. Selten."
_ABERR = "The Aberration. Sehr selten."
_LOGBUCH = "Olroth's Saga holt Olroth sicher in die nächste Logbook-Region."
_BODACH = "The Bodach, der Ritual-Boss"
_AZMERI = "Von Monstern, die ein Azmeri Spirit berührt oder besetzt hat."
TIPPS = {
    "Omen of Light": (_LETZTES, ["Ein Rare mit Amanamu's Void steht in einer schwarzen Wolke, der Shroud.", "Geh raus, lass es nachkommen und töte es erst draußen. Du triffst es nur, wenn ihr beide drin oder beide draußen seid.",
                      "Halte deine Minions zurück. Stirbt es in der Wolke, kommt nur Omen of the Liege.", "Seit 1.0 ist die Chance auch draußen klein. Wird es zu gefährlich, töte es dort, wo du sicher bist."], "shroud"),
    "Omen of Abyssal Echoes": (_LETZTES, ["Es gilt dieselbe Regel wie bei Omen of Light: Rares mit schwarzer Wolke erst draußen töten."], "shroud"),
    "Kulemak's Invitation": ("Immer von Tasgul im Lightless Void und von Vandroth in der Dark Domain.", ["Beide erscheinen nur in Maps ab Level 78.", "Vandroth macht fast nur Cold Damage, Tasgul Physical, Fire und Chaos.", "Mit dem Waystone-Mod „Abysses lead to an Abyssal Boss“ kommt einer sicher."]),
    "Tecrod's Gaze": (_TRUHE, ["Die Truhe geht erst auf, wenn das letzte Rare tot ist.", "Stirbst du vorher, ist sie weg."]), "Amanamu's Gaze": (_TRUHE, ["Die Truhe geht erst auf, wenn das letzte Rare tot ist."]),
    "Ulaman's Gaze": (_TRUHE, ["Die Truhe geht erst auf, wenn das letzte Rare tot ist."]), "Kurgal's Gaze": (_TRUHE, []), "Amanamu's Tithe": (_TRUHE, ["Lineage Support, sehr selten."]), "Kurgal's Leash": (_TRUHE, ["Lineage Support, sehr selten."]),
    "Ancient Jawbone": (_KNOCHEN, ["Für den Kampf brauchst du eine Kulemak's Invitation."]), "Ancient Collarbone": (_KNOCHEN, []), "Ancient Rib": (_KNOCHEN, []),
    "The Master's Reach": ("Vessel of Kulemak mit voller Kraft. Der seltenste Drop.", ["Stiehl erst allen drei Liches die Kraft und wähle dann „Return the Finger“."]),
    "Undying Hate": ("Vessel of Kulemak, nur mit voller Kraft. Selten.", ["Stiehl erst allen drei Liches die Kraft und wähle dann „Return the Finger“."]),
    "Heart of the Well": ("Rogue Exile, der direkt neben einer Abyss steht und als Lichborn zurückkommt.", ["Hinlocken bringt nichts. Es zählt nur, wer schon dort steht.", "Der Preis hängt stark an den Mods, also einzeln nachsehen."]),

    "breach:Breach Tablet": ("", ["„spawn additional Rare Monsters“ rollt 1 oder 2. Nimm nur 2.", "Auf ein Tablet passen zwei Breach-Mods, zum Beispiel Wombgifts und die Rares."]),
    "Wraeclast Besieged": ("", ["„spawn additional Rare Monsters“ rollt von 2 bis 5. Nimm nur 4 oder 5.", "Die Pack Size rollt von 20 % weniger bis 10 % mehr. Weniger Abzug ist besser."]),
    "Breachlord Sac": ("Tul und Esh in der Hive Colony, manchmal auch in normalen Hives.", ["Lauf direkt zu Tul und Esh, die Hive Fortress kannst du auslassen.", "Verkauf ihn, wenn du nicht gegen Xesht kämpfst."]),
    "Breachstone": ("Aus einem Revelatory Wombgift am Genesis Tree. Den bekommst du für 300 Breach Splinter.", ["Setz sie im Atlas auf eine leere Breach-Gegend. Dort erscheint ein Stronghold."]),
    "breach:Divine Orb": ("Vor allem von den Rares, die in der Mitte kommen, wenn die Breach stabil ist. Dazu aus dem Genesis Tree.", ["Mehr Rares heißt mehr Orbs. Darum lohnt sich „spawn 2 additional Rare Monsters“."]),
    "breach:Perfect Exalted Orb": ("Von den Rares in der Mitte der Breach.", []),
    "Refined Necrotic Catalyst": ("Aus Lavish Wombgifts am Genesis Tree, mit den Punkten für Jewel-Catalysts.", ["Nimm beim Atlas-Punkt Breeding Program Auswahl 1, Lavish Wombgifts."]),
    "Uul-Netol's Embrace": (_XESHT, [_HAND]), "Tul's Stillness": (_XESHT, [_HAND]), "Xoph's Pyre": (_XESHT, [_HAND]), "Esh's Radiance": (_XESHT, [_HAND]), "Xesht's Reliquary Key": (_XESHT, [_HAND]), "Controlled Metamorphosis": ("Xesht, der Boss hinter dem Breachlord Sac. Selten.", [_HAND]),
    "Skin of the Loyal": (_XESHT, []), "Breachlord's Rift": ("Tul und Esh in der Hive Colony. Selten.", []), "Breachlord's Amalgam": ("Tul und Esh in der Hive Colony. Selten.", []), "Esh's Prowess": ("Tul und Esh in der Hive Colony. Selten.", []), "Tul's Avalanche": ("Tul und Esh in der Hive Colony. Selten.", []),

    "Simulacrum": ("300 Simulacrum Splinters. Sie fallen im Nebel, vor allem von Rares und Bossen.", ["Bring den Nebel einer Gegend auf 100 %, dann wird dort eine Map gratis zum Simulacrum."]),
    "Raven's Reflection": ("Sicher nach Welle 7 im Simulacrum, manchmal sogar zwei.", ["Behalte die erste. Du brauchst sie für die Quest."]),
    "Raven-Touched Shard": ("The Raven Trickster, etwa 2,5 % pro Kampf.", ["Jeder Kampf kostet eine Raven's Reflection."]), "Tangmazu's Reliquary Key": ("Simulacrum nach Welle 7, unter 1 %.", []),
    "Voices": ("Simulacrum nach Welle 7, etwa 1 %.", []), "Megalomaniac": ("Simulacrum nach Welle 7.", ["Der Preis gilt für zwei Mods. Mit drei Mods ist er viel seltener und teurer."]),
    "Concentrated Liquid Isolation": (_LIQUID, []), "Potent Liquid Ferocity": (_LIQUID, []), "Concentrated Liquid Suffering": (_LIQUID, []),

    **{n: (_FAVOUR, ["Kostet etwa 10.000 bis 18.000 Tribute.", _DEFER]) for n in ("Omen of Sinistral Annulment", "Omen of Dextral Annulment", "Omen of Sinistral Erasure", "Omen of Dextral Erasure", "Omen of Chance")},
    "Omen of Whittling": (_FAVOUR, ["Kostet etwa 3.500 bis 6.500 Tribute.", _DEFER]),
    "Omen of the Hunt": ("Belohnungsfenster im Ritual.", ["Wird kaum gehandelt. Schau vor dem Verkauf nach dem Preis.", _DEFER]), "Omen of Secret Compartments": ("Belohnungsfenster im Ritual.", ["Wird kaum gehandelt. Schau vor dem Verkauf nach dem Preis.", _DEFER]),
    "Head of the King": ("King in the Mists, immer.", ["Opfere übriges Tribute. Ist der Balken voll, bekommst du An Audience with the King und damit den Kampf."]),
    "Ritualistic Reliquary Key": ("King in the Mists, etwa 0,5 %.", []), "Pragmatism": ("King in the Mists, etwa 6 %.", []),
    "Carved Majesty": (_BODACH + ", etwa 2 % pro Kampf.", ["Fünf Call of the Shadows öffnen den Kampf."]), "Carved Tenacity": (_BODACH + ", etwa 1 % pro Kampf.", []), "Mórrigan's Insight": (_BODACH + ", etwa 5 % pro Kampf.", []),

    "expedition:Divine Orb": ("Belohnung auf Remnants, bis zu 10 auf einmal, und aus den gelben Währungstruhen.", ["Lass keine gelbe Truhe liegen."]),
    "expedition:Perfect Exalted Orb": ("Belohnung auf Remnants und aus Währungstruhen.", []), "Perfect Flux": ("Belohnung auf Remnants, sehr selten.", []),
    "Aldur's Legacy": ("Belohnung auf Remnants mit bestimmten Runen. Sehr selten.", []), "Astrid's Creativity": ("Belohnung auf Remnants.", []), "Cadigan's Epiphany": ("Belohnung auf Remnants.", []),
    "Uhtred's Exodus": (_OLROTH, [_LOGBUCH]), "Uhtred's Augury": (_OLROTH, [_LOGBUCH]), "Uhtred's Omen": (_OLROTH, [_LOGBUCH]), "Olroth's Reliquary Key": (_OLROTH, [_LOGBUCH]), "Svalinn": (_OLROTH, [_LOGBUCH]),
    "Vorana's Siege": ("Medved, Boss in Expeditions mit Logbook. Selten.", []), "Medved's Felling": ("Vorana, Boss in Expeditions mit Logbook. Selten.", []),
    "Emergent Vigour": (_ABERR, []), "Emergent Protection": (_ABERR, []), "Emergent Possibility": (_ABERR, []), "Twisted Empyrean": (_ABERR, ["Für den Kampf brauchst du einen Shattered Triskelion von Olroth."]),
    "Runeseeker's Call": ("Uhtred lässt selten eine Depleted Mana Rune fallen. Lade sie mit 10.000 Mana auf und bring sie zu Farrow.", ["Geht nur einmal pro Charakter."]),

    "Atziri's Communion": ("Atziri im Vaal Temple. Extrem selten.", []), "Zerphi's Infamy": ("Atziris Truhenraum im Vaal Temple, nachdem du sie besiegt hast.", []),
    "Core Destabiliser": ("Alchemy Lab im Tempel, auf Stufe 3.", ["Nutze ihn auf einen Soul Core. Mit Glück wird daraus einer der teuren Thesis Soul Cores."]),
    **{n: ("Entsteht manchmal, wenn du einen Core Destabiliser auf einen Soul Core nutzt.", []) for n in ("Guatelitzi's Thesis", "Jiquani's Thesis", "Quipolatl's Thesis")},
    "Architect's Orb": ("Corruption Chamber im Tempel, auf Stufe 3.", []), "Vaal Cultivation Orb": ("Sacrificial Chamber im Tempel, auf Stufe 3.", []), "Crystallised Corruption": ("Thaumaturgy im Tempel, auf Stufe 3.", []),

    "Essence of Horror": ("Vaal Orb auf ein Essence-Monster. Glückssache.", []), "Essence of Hysteria": ("Vaal Orb auf ein Essence-Monster. Glückssache.", []),
    "Ancient Crisis Fragment": ("Boss der Iron Citadel, blauer Strahl im Atlas.", ["Mehr Waystone Drop Chance gibt eine Chance auf ein zweites."]), "Faded Crisis Fragment": ("Boss der Copper Citadel, oranger Strahl im Atlas.", []), "Weathered Crisis Fragment": ("Boss der Stone Citadel, roter Strahl im Atlas.", []),
    "Origin Core": ("Origin Spark und Origin Cradle zusammengesetzt. Beide gibt es in den Halls, glatter oranger Strahl.", ["Verkauf ihn. Der Kampf gegen den Arbiter of Divinity macht im Schnitt Verlust."]),
    "Her Declaration": ("The Arbiter of Divinity. Sehr selten.", []), "Seraph's Heart": ("The Arbiter of Divinity. Sehr selten.", []), "The Arbiter's Reliquary Key": ("The Arbiter of Ash. Sehr selten.", []), "Morior Invictus": ("The Arbiter of Ash, einer seiner häufigen Drops.", []),

    "Sevira's First Signet": ("Eldra im Castle Rathmire.", []), "Sevira's Second Signet": ("Rithva im Castle Lazarin.", []), "Sevira's Third Signet": ("Laukoto im Castle Morukoa.", []),
    "Hyrri's Draw": ("Laukoto im Castle Morukoa. Selten.", []), "Lundara's Gale": ("Rithva im Castle Lazarin. Selten.", []),
    **{n: ("Sevira, der Boss hinter den drei Signets. Selten.", ["Der Kampf kostet alle drei Signets."]) for n in ("Silas' Hunger", "Sevira's Devotion", "Pale Sovereign's Demand", "Belmund's Bane", "Cradle of Blood")},

    "Azmeri Reliquary Key": (_AZMERI + " Extrem selten.", []), "Rite of Passage": (_AZMERI + " Sehr selten.", ["Lass den Spirit ein Rare oder den Boss besetzen."]),
    **{n: (_AZMERI, ["Töte erst die berührten Monster und das besetzte zum Schluss."]) for n in ("Idol of Ralakesh", "Bat Idol", "Idol of Greust", "Primate Idol", "Idol of Sirrius")},
}
for _n, _t in RITUAL_TYP.items():
    TIPPS[_n] = (f"Zufällig im Belohnungsfenster vom Ritual, am ehesten im {_t}-Ritual. Kann auch überall sonst fallen.", [_DEFER])
TIPPS["Mageblood"] = ("Belohnungsfenster im Tainted-Ritual, extrem selten. Mit dem Atlas-Punkt Hour of the Nameless auch in der Kette mit Head of the King.", ["Behalte immer 2.000 Tribute übrig, damit du ihn mit Defer sichern kannst."])
TIPPS["Headhunter"] = ("Belohnungsfenster im Tainted-Ritual, extrem selten. Kann auch überall sonst fallen.", ["Behalte immer 2.000 Tribute übrig, damit du ihn mit Defer sichern kannst."])

# ---------- Info ----------
# Name, normale Map, Nebel-Gebiet, Waystone, Taste, Regex
MISCHEN = [
    ("Breach + Delirium", [(2, "Breach Tablet"), (1, "Delirium Tablet")], [(3, "Breach Tablet")], "Monster Rarity ab 40 %, Item Rarity und Monster Effectiveness zusammen ab 50 %", 1, MIX_W),
    ("Abyss + Delirium", [(2, "Abyss Tablet"), (1, "Delirium Tablet")], [(3, "Abyss Tablet")], "Monster Rarity ab 40 %, Monster Effectiveness ab 29 %", 2, ABD_W),
    ("Abyss + Breach", [(2, "Abyss Tablet"), (1, "Breach Tablet")], [(2, "Abyss Tablet"), (1, "Breach Tablet")], "Monster Effectiveness ab 29 %, Item Rarity ab 20 %", 3, AB_BR_W),
]
STASH = [
    (4, "Alle Waystones", "Waystone", "Was dunkel bleibt, kann weg. Das gilt nur für Waystones mit 6 Mods, alle anderen bleiben immer dunkel.", STASH_W),
    (5, "Alle Tablets", "Irradiated Tablet", "Leuchtet, was einen gesuchten Mod hat, zum Verkaufen oder zum Benutzen. Dunkle Abyss Tablets kannst du trotzdem benutzen. Gute Kombinationen findest du im Kapitel Tablets mit Taste 4 und 5.", STASH_T),
]

# ---------- Gilt fuer jede Map ----------
GRUND = [
    ("Waystone", "T15 mit 6 Mods", "Mit Exalted Orbs auffüllen, zum Schluss eine Vaal Orb"),
    ("Irradiated Tablet", "Eine Mechanik pro Map", "Höchstens zwei, sonst nehmen sie sich den Platz weg"),
    ("Divine Orb", "Rund 100 % Item Rarity", "Auf der Ausrüstung. Mit weniger verdienst du weniger"),
]

# Items, die in Saetzen ein Icon bekommen (laengere Namen zuerst)
IM_TEXT = ["Kulemak's Invitation", "Breachlord Sac", "Breachstone", "Head of the King", "Expedition Logbook", "Origin Spark", "Origin Cradle",
           "Orb of Transmutation", "Orb of Augmentation", "Orb of Alchemy", "Regal Orb", "Exalted Orbs", "Exalted Orb", "Vaal Orb", "Call of the Shadows"]


def icons_noetig():
    """Alle Itemnamen, fuer die icons.json ein Bild haben muss."""
    s = {"Waystone"} | {x.replace("Orbs", "Orb") for x in IM_TEXT} | {g[0] for g in GRUND} | {x[2] for x in STASH}
    s |= {"Omen of the Liege", "Chaos Orb", "Divine Orb"}
    for m in M:
        s |= {t[1] for v in m.get("var", [m]) for t in v["tabs"]} | {b[0] for b in m["beute"] + m.get("uni_fest", [])}
        s |= {n for n in m["mehr"] if n in P} | {n for n in m["uni"] if unique(n)}
        if m.get("tafel"): s |= {x[0] for x in m["tafel"]["sorten"]} | {n for n in T_UNI if unique(n) and unique(n)[1] * CHAOS >= AB_T_CHAOS}
        if m.get("mix"): s |= {n for _, n in m["mix"]["normal"] + m["mix"]["nebel"]}
    for _, b in IDOLE["gruppen"]: s |= {n for n in b if n in P}
    for _, a, b, *_ in MISCHEN: s |= {n for _, n in a + b}
    return sorted(s)
