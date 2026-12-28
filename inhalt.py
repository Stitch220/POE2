# Inhalt der Seite, bewusst kurz: Waystone, Tablets, Beute, Ablauf. Die Preise kommen aus preise.csv und kurs.txt (geholt von preise.py bei poe.ninja).
import csv, pathlib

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
    return geld(P[name])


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
MIX_W = '"le: 0" "r rarity: .([4-9]|1\\d)\\d" "iveness: " "m rarity: .[2-9]\\d|iveness: .(39|[4-9]\\d)" "m rarity: .(3[5-9]|[4-9]\\d)|iveness: .(2[6-9]|[3-9]\\d)"'      # Breach + Delirium, besonders gut
MIX_T = '"hes in map spawn [245]|(2\\d|30)% increased (stack|fract|mirror sh)"'
AB_BR_W = '"le: 0" "iveness: .(29|[3-9]\\d)" "m rarity: .[2-9]\\d"'
DE_W = '"le: 0" "r rarity: .([4-9]|1\\d)\\d" "k size: "'
DE_T = '"delirium tab" "(2\\d|30)% (increased (stack|fract|mirror sh)|more l)"'
RI_W = '"le: 0" "k size: .[2-9]\\d" "r rarity: .([2-9]|1\\d)\\d"'
RI_T = '"ritual tab" "g favours [23]|[5-7]\\d% increased chance to be o|deferring.*(2[5-9]|30)%"'
EX_W = '"le: 0" "iveness: .(29|[3-9]\\d)" "m rarity: "'
FARM_T = '"irradiated tab" "y of waystones" "^monsters h"'
STASH_W = '"le: 0" "m rarity: .3[5-9]|ss: .[2-9]|r rarity: .[2-9]|rarity: .([4-9]|1\\d\\d)" "ess: |r rarity: .([4-9]|1\\d\\d)|ze: .[2-9]\\d" "m rarity: .[3-9]|ss: .[2-9]|ze: .[2-9]\\d|rarity: .([4-9]|1\\d\\d)" "ess: |r rari" "ss: .(29|[3-9])|r rari|m rarity: .[2-9]"'
STASH_T = '"g favours [23]|[5-7]\\d% increased chance to be o|deferring.*(2[5-9]|30)%|hiveb|hes in map spawn [245]|twice|four add|al depths|(2\\d|30)% increased (stack|fract|mirror sh)"'

# ---------- Mechaniken ----------
# tabs:  (Anzahl, Icon, Mods die drauf muessen, Mods die gut dazu passen, anderer Name)
# beute: (Item, Zusatz, anderer Preis)
# rx_w / rx_t: (Taste, Beschriftung, Regex). Taste 1 ist immer Waystones, Taste 2 immer Tablets.
SPLITTER = "Stack size of Simulacrum Splinters ab 20 %"
SPIEGEL = "increased Fracturing Mirrors ab 20 %"
EFF = "Monsters have increased Effectiveness"
T = lambda n, zusatz="", preis=None: (n, zusatz, preis)

M = [
    dict(
        id="abyss", name="Abyss", farbe="#0c332e", akzent="#8ff0bf",
        gewinn="24 Div pro Stunde", woher="gemessen in 20 Maps", einsatz="9 Chaos für 10 Maps",
        stein=["T15 mit 6 Mods", "Monster Effectiveness ab 29 %"],
        tabs=[(3, "Abyss Tablet", ["Das billigste reicht"], ["lead to an Abyssal Depths"])],
        rx_w=[(1, "Waystones", AB_W)], rx_t=[(2, "Tablets", AB_T)],
        beute=[T("Kulemak's Invitation", "40 % des Gewinns"), T("Omen of Light", "39 % des Gewinns"), T("Omen of Abyssal Echoes", "18 % des Gewinns"),
               T("Tecrod's Gaze"), T("Amanamu's Gaze"), T("Ancient Jawbone")],
        so=["Schließe jede Grube ganz, erst dann kommt die Belohnung.",
            "Geh in jede Abyssal Depths. Dort liegt das Geld.",
            "Töte die Bosse im Lightless Void und in der Dark Domain. Sie geben immer eine Kulemak's Invitation."],
        achtung="In den Depths zählt deine Waystone, die Tablet-Mods wirken dort nicht.",
        atlas="Balance of Power: Amanamu, Vile Treasures: Omens",
        mix=dict(titel="Abyss mit Delirium", normal=[(2, "Abyss Tablet"), (1, "Delirium Tablet")], nebel=[(3, "Abyss Tablet")],
                 stein="Monster Rarity ab 40 % und Monster Effectiveness ab 29 %",
                 mods=[("Delirium Tablet", "Simulacrum Splinters und Fracturing Mirrors, beide ab 20 %")], rx=[(3, "Waystones", ABD_W), (4, "Tablets", ABD_T)]),
    ),
    dict(
        id="breach", name="Breach", farbe="#35143f", akzent="#ff9ac6",
        gewinn="27 Div pro Stunde", woher="gemessen in 50 Maps", einsatz="34 Chaos für 10 Maps",
        stein=["T15 mit 6 Mods, corrupted", "Item Rarity und Monster Effectiveness zusammen ab 50 %"],
        tabs=[(1, "Breach Tablet", ["Quantity of Hiveblood ab 50 %"], []), (2, "Breach Tablet", ["Quantity of Wombgifts ab 50 %"], [])],
        tab_info="Gut auf allen dreien: Rarity of Items und Monster Effectiveness.",
        rx_w=[(1, "Waystones", BR_W)], rx_t=[(2, "Tablets", BR_T)],
        beute=[T("Breachlord Sac", "38 % des Gewinns"), T("Divine Orb", "28 % des Gewinns"), T("Chaos Orb", "8 % des Gewinns"),
               T("Refined Necrotic Catalyst"), T("Breachstone"), T("Reaver Catalyst")],
        so=["Lauf am Rand im Kreis, bis die Breach stabil ist. Dann ab in die Mitte.",
            "Deck mit einer Breachstone ein Stronghold auf.",
            "Such dort zuerst in der Hive Colony nach einem Breachlord Sac.",
            "300 Breach Splinter ergeben einen Revelatory Wombgift. Daraus kommt die nächste Breachstone."],
        achtung="Gib Hiveblood am Genesis Tree aus, bevor 100.000 voll sind.",
        atlas="Moment of Risk, danach Shape the Chains",
        mix=dict(titel="Breach mit Delirium", normal=[(2, "Breach Tablet"), (1, "Delirium Tablet")], nebel=[(3, "Breach Tablet")],
                 stein="Monster Rarity ab 40 %, dazu Item Rarity und Monster Effectiveness zusammen ab 50 %",
                 mods=[("Breach Tablet", "spawn 2 additional Rare Monsters"), ("Delirium Tablet", "Simulacrum Splinters und Fracturing Mirrors, beide ab 20 %")],
                 rx=[(3, "Waystones", MIX_W), (4, "Tablets", MIX_T)]),
    ),
    dict(
        id="delirium", name="Delirium", farbe="#2c3140", akzent="#dbe4f5",
        gewinn="knapp 3 Div pro Map", woher="Angabe für Delirium mit Abyss", einsatz=f"etwa {de(DELI_T * CHAOS + 6, 0)} Chaos für 10 Maps",
        stein=["T15 mit 6 Mods, corrupted", "Monster Rarity ab 40 %", "Mit Abyss: Monster Effectiveness ab 29 %", "Ohne Abyss: Pack Size"],
        tabs=[(1, "Delirium Tablet", [SPLITTER, SPIEGEL], ["number of Rare Monsters"]), (2, "Abyss Tablet", ["Das billigste reicht"], [])],
        tab_info="Nur Delirium? Dann drei Delirium Tablets mit denselben Mods.",
        rx_w=[(1, "Waystones mit Abyss", ABD_W), (3, "Waystones ohne Abyss", DE_W)], rx_t=[(2, "Tablets", DE_T)],
        beute=[T("Simulacrum", "aus 300 Splittern"), T("Raven's Reflection"), T("Concentrated Liquid Isolation"), T("Potent Liquid Ferocity"), T("Concentrated Liquid Suffering"), T("Divine Orb", "etwa ein Viertel des Gewinns")],
        so=["Geh durch den Spiegel und folge dem Nebel. Er zieht Richtung Boss.",
            "Lauf in jeden Fracturing Mirror auf dem Weg, aber ohne Umwege.",
            "Töte den Boss im Nebel. Nur dann kann ein Grand Mirror kommen.",
            "Leg den Nebel mit dem Grand Mirror auf eine Gegend mit einer Stadt. Lauf die Stadt zuletzt, bei 200 %."],
        achtung="Nach 4 bis 5 Sekunden außerhalb des Nebels ist es vorbei. Hol liegen gebliebene Beute erst nach dem Boss.",
        atlas="„Is this about me... or you?“ für Splitter. Nie „I know your childhood fears...“, das geht nicht rückgängig.",
        wahl=dict(titel="Simulacrum of Delusion: Was du nach jeder Welle nimmst", karten=[
            ("Immer", "Pure Emotions", "Mehr Monster, am wenigsten Gefahr"),
            ("Nur mit starkem Build", "Apex Predators", "Nach Welle 4 oder 5, wenn Bosse in Sekunden sterben"),
            ("Meiden", "Escalating Threats", "Vor allem mit Penetrates Resistances, weniger maximum Resistances, Extra Damage oder Freeze")],
            info="Diese Wahl gibt es nur mit dem Atlas-Punkt „You can’t just wake up from this one.“"),
    ),
    dict(
        id="ritual", name="Ritual", farbe="#560f17", akzent="#ffb199",
        gewinn="45 Div pro Stunde", woher="gemessen in 10 Maps", einsatz="11 Div für 10 Maps",
        stein=["T15 oder T16 mit 6 Mods, corrupted", "Pack Size ab 20 %", "Monster Rarity ab 20 %"],
        tabs=[(1, "Freedom of Faith", ["Unique, doppelt so viele Rerolls"], []),
              (1, "Ritual Tablet", ["Deferring costs reduced Tribute", "Rerolling costs reduced Tribute"], []),
              (1, "Ritual Tablet", ["Deferring costs reduced Tribute", "increased chance to be Omens ab 50 %"], [])],
        rx_w=[(1, "Waystones", RI_W)], rx_t=[(2, "Tablets", RI_T)],
        beute=[T("Omen of Whittling", "30 % des Gewinns"), T("Omen of Chance"), T("Omen of Sinistral Annulment"), T("Omen of Sinistral Erasure"), T("Omen of Dextral Annulment"), T("Omen of Dextral Erasure")],
        so=["Setz Head of the King am Ritual-Punkt auf dem Atlas ein. Er öffnet sechs Maps.",
            "Setz ihn neu ein, bis der Weg billigere Rerolls und mehr Tribute zeigt.",
            "Mach alle Altäre der Map fertig und öffne erst danach das Belohnungsfenster.",
            "Sichere jedes Omen ab 4 Div mit Defer und würfle weiter."],
        achtung="Behalte etwa 2.000 Tribute übrig. Sonst kannst du nach dem letzten Reroll nichts mehr sichern.",
        atlas="Traveller’s Woe: Tainted und Spreading Darkness",
    ),
    dict(
        id="expedition", name="Expedition", farbe="#0d2f45", akzent="#8fd8ff",
        gewinn="49 Div pro Stunde", woher="gemessen in 67 Maps", einsatz="15 Div für die Tablets, dann 1,2 Div pro Map",
        stein=["T15 mit 8 Mods", "Monster Effectiveness ab 29 %", "viel Item Rarity"],
        tabs=[(3, "Irradiated Tablet", ["1 additional random Modifier"], ["je einmal Effectiveness, number of Rare Monsters und Rarity of Items"])],
        tab_info="Unter 1 Div: drei Irradiated Tablets nur mit Monster Effectiveness und Rarity of Items. Das bringt gut 5 Div pro Stunde.",
        rx_w=[(1, "Waystones", EX_W)], rx_t=[(2, "Tablets, teuer", '"nal random"'), (3, "Tablets, günstig", '"^monsters h" "y of items f|r of rare"')],
        beute=[T("Divine Orb", "37 % des Gewinns"), T("Perfect Exalted Orb", "16 % des Gewinns"), T("Perfect Flux", "sehr selten"), T("Fracturing Orb"), T("Perfect Chaos Orb"), T("Astrid's Creativity")],
        so=["Öffne ein Expedition Logbook und reise zu der Grand Expedition, zu der es führt.",
            "Schau zuerst auf die Remnants. Viele Runen und eine lila Rune bedeuten meist gute Beute.",
            "Nichts Gutes dabei? Zünde eine Sprengladung und geh zur nächsten Map.",
            "Nimm jede Mysterious Chest mit und töte Styrn. Er gibt immer ein neues Logbook."],
        achtung="Nutze die teuren Tablets nur in Grand Expeditions, nicht auf dem Weg dorthin.",
        atlas="Evolutionary Pressure und Improved Calibration, Atlas-Master Doryani",
    ),
    dict(
        id="temple", name="Vaal Temple", farbe="#4a3208", akzent="#ffd36b",
        gewinn="2 bis 5 Div pro Lauf", woher="Angabe, nicht gemessen", einsatz="3 Chaos für 10 Maps",
        stein=["T15 mit 6 Mods", "Welche Mods, ist egal"],
        tabs=[(3, "Temple Tablet", ["chance to gain an additional Crystal"], ["number of Rare Monsters", EFF])],
        rx_w=[], rx_t=[(2, "Tablets", '"temple tab" "nal crystal"')],
        beute=[T("Orb of Extraction"), T("Vaal Catalysing Infuser"), T("Architect's Orb", "aus der Corruption Chamber"), T("Vaal Cultivation Orb", "aus der Sacrificial Chamber"), T("Core Destabiliser", "aus dem Alchemy Lab"), T("Crystallised Corruption", "aus Thaumaturgy")],
        so=["Sammle in jeder Map Energized Crystals. Sechs Stück reichen für einen Lauf.",
            "Bau einen geraden Weg nur aus „Path“-Feldern bis zu Atziri.",
            "Leg die guten Räume neben den Weg und bring sie auf Stufe 3.",
            "Besieg den Architect ab Map-Level 75. Danach kommst du zu Atziri."],
        achtung="Nach jedem Lauf zerfallen etwa 10 % der Räume. Leg unwichtige ans Ende, dann trifft es die.",
        atlas="Forest Mastery, Atlas-Master Jado",
    ),
    dict(
        id="essence", name="Essence", farbe="#1c1f5c", akzent="#b7bdff",
        gewinn="9 Div pro Stunde", woher="gemessen in 35 Maps", einsatz="7 Chaos für 10 Maps",
        stein=["Drei Mods reichen", "Damit passen zwei Tablets"],
        tabs=[(1, "Overseer Tablet", ["contains an additional Essence"], []), (1, "Irradiated Tablet", ["contains an additional Essence"], [], "Beliebiges Tablet")],
        rx_w=[], rx_t=[(2, "Tablets", '"nal essence"')],
        beute=[T("Divine Orb", "69 % des Gewinns"), T("Essence of Horror", "nur mit Vaal Orb"), T("Essence of Hysteria", "nur mit Vaal Orb"), T("Essence of the Breach"), T("Perfect Essence of Battle"), T("Perfect Essence of Haste")],
        so=["Nutze eine Vaal Orb auf schlechte Essences wie Ice oder Flames.",
            "Nutze einen Exalted Orb auf alle anderen, dann bekommst du eine mehr.",
            "Tausche drei unbeliebte an der Forgemaster’s Bench gegen eine zufällige."],
        achtung="Der beste Start ohne Geld. Es klappt schon beim Aufdecken des Atlas, auch mit schwachem Build.",
        achtung_titel="Gut zu wissen",
        atlas="Overlord’s Domain, dann hast du drei Essences pro Map",
    ),
    dict(
        id="bosse", name="Citadels", farbe="#4a1f0c", akzent="#ffb37a",
        gewinn=f"ab {geld(FRAG)} pro Citadel", woher="mindestens ein Fragment", einsatz="nur die Waystone",
        stein=["T15 mit 6 Mods", "Waystone Drop Chance ab 100 %"],
        tabs=[(0, "Overseer Tablet", ["Quantity of Items dropped by Map Bosses", "Rarity of Items dropped by Map Bosses"], [])],
        tab_info="Nur für normale Boss-Maps. In Citadels sind die Tablets fast egal.",
        rx_w=[(1, "Waystones", '"le: 0" "p chance: .\\d\\d\\d"')], rx_t=[(2, "Tablets", '"overseer tab" "y of items d|^uniq"')],
        beute=[T("Ancient Crisis Fragment", "Iron Citadel, blauer Strahl"), T("Faded Crisis Fragment", "Copper Citadel, oranger Strahl"), T("Weathered Crisis Fragment", "Stone Citadel, roter Strahl"),
               T("Origin Core", "aus Origin Spark und Origin Cradle"), T("The Arbiter's Reliquary Key", "sehr selten")],
        so=["Erkunde den Atlas in eine Richtung und nutze die Towers.",
            "Geh zu jedem roten, blauen und orangen Lichtstrahl. Dort steht eine Citadel.",
            "Ein glatter oranger Strahl zeigt die Halls mit Origin Spark und Origin Cradle.",
            "Verkauf die Fragmente."],
        achtung="Kämpf nicht selbst gegen den Arbiter of Ash. Das kostet im Schnitt 5 Div pro Stunde.",
        atlas="The Aberration bringt 18 Div pro Stunde, Kulemak 14. Beides ist berechnet, nicht gespielt.", atlas_titel="Andere Bosse, die sich lohnen",
    ),
    dict(
        id="tablets", name="Tablets farmen", farbe="#37322b", akzent="#ecd6b4",
        gewinn="2,5 bis 8 Div pro gutem Tablet", woher="keine Messung pro Stunde", einsatz="ab 6 Chaos für 10 Maps",
        stein=["T15 mit 6 Mods", "Waystone Drop Chance ab 100 %", "Monster Effectiveness ab 29 %"],
        tabs=[(3, "Irradiated Tablet", ["Quantity of Waystones found ab 30 %", EFF], [])],
        rx_w=[(1, "Waystones", '"le: 0" "p chance: .\\d\\d\\d" "iveness: .(29|[3-9]\\d)"')],
        rx_t=[(2, "Tablets zum Benutzen", FARM_T), (3, "Tablets zum Verkaufen", '"nal random|nal rogue|nal crystal|s 3 additional t|spawn 2 add|d in ice|nal verisium r"')],
        beute=[T("Ritual Tablet", "mit 3 zusätzlichen Rerolls", "um 8,5 Div"), T("Irradiated Tablet", "mit 1 additional random Modifier", "2,5 bis 8 Div"), T("The Grand Project"), T("Visions of Paradise"), T("Unforeseen Consequences")],
        so=["Räum die Map komplett. Jede Mechanik lässt ihre eigene Tablet-Sorte fallen.",
            "Nutze auf normale Tablets Orb of Transmutation und Orb of Augmentation.",
            "Guter Mod dabei? Dann Regal Orb und Exalted Orb, bis vier Mods drauf sind.",
            "Tausche drei schlechte an der Forgemaster’s Bench gegen ein neues."],
        achtung="Prüf den Preis bei jedem Treffer. Nur seltene Kombinationen sind viel wert.",
        atlas="Mountain Mastery: 50 % mehr Tablets",
    ),
    dict(
        id="castles", name="Castles", farbe="#22303a", akzent="#ff9a90",
        gewinn=f"Signets ab {geld(SIGNET)}", woher="keine Messung pro Stunde", einsatz="Supplies und Gold",
        stein=["T15 mit 6 Mods", "Wenig Supplies? T1 mit 6 Mods kostet nur ein Fünftel"],
        tabs=[(3, "Irradiated Tablet", ["Quantity of Waystones found ab 30 %", EFF], [])],
        rx_w=[], rx_t=[(2, "Tablets", FARM_T)],
        beute=[T("Sovereign Iron"), T("Eternal Gold"), T("Undying Hide"), T("Sevira's Second Signet"), T("Sevira's Third Signet"), T("Sevira's First Signet")],
        so=["Greif Felder mit gekreuzten Schwertern an.",
            "Öffne danach mit „Beckon a Warlord“ ein Start-Castle neu. Das klappt bei etwa jedem zweiten Feld, bei brennenden Schwertern immer.",
            "Sind alle drei Castles offen, greif keine weiteren Felder an.",
            "Verkauf die Signets. Der Kampf gegen Sevira lohnt sich nur mit Glück."],
        achtung="Halte deine Army Power bei 3.000 bis 4.000. Mit ihr wachsen auch die Gegner.",
        atlas="Hidden Patterns und Improved Calibration, Atlas-Master Doryani",
    ),
]
KACHEL = {"delirium": "knapp 3 Div pro Map", "tablets": "2,5 bis 8 Div pro Treffer"}     # kuerzer fuer die Kacheln

# ---------- Idole ----------
IDOLE = dict(
    id="idole", name="Idole", farbe="#2c3a10", akzent="#d6e87c",
    gruppen=[
        ("Vom Bodach, dem Ritual-Boss", [T("Carved Majesty", "etwa 2 % pro Kampf"), T("Carved Tenacity", "etwa 1 % pro Kampf"), T("Mórrigan's Insight", "etwa 5 % pro Kampf"), T("Carved Cunning")]),
        ("Von Monstern mit Azmeri Spirit", [T("Idol of Ralakesh"), T("Bat Idol"), T("Idol of Greust"), T("Primate Idol"), T("Idol of Sirrius")]),
    ],
    so=["Bodach: Fünf Call of the Shadows öffnen den Kampf. Er bringt etwa 7 Div pro Stunde, berechnet.",
        "Azmeri: Lass den Spirit durch die Gruppen fliegen, bis er ein seltenes Monster oder den Boss besetzt.",
        "Töte erst die berührten Monster und das besetzte zum Schluss."],
    achtung="Kauf keine Idole im Belohnungsfenster vom Ritual. Sie sind fast wertlos.",
    atlas="Spirit-Touched Spoils: 50 % mehr Chance auf Idole",
    rx=[(2, "Tablets mit Azmeri Spirits", '"azmeri spir"')],
)

# ---------- Info ----------
# Name, normale Map, Nebel-Gebiet, Waystone, Taste, Regex
MISCHEN = [
    ("Breach + Delirium", [(2, "Breach Tablet"), (1, "Delirium Tablet")], [(3, "Breach Tablet")], "Monster Rarity ab 40 %, Item Rarity und Monster Effectiveness zusammen ab 50 %", 1, MIX_W),
    ("Abyss + Delirium", [(2, "Abyss Tablet"), (1, "Delirium Tablet")], [(3, "Abyss Tablet")], "Monster Rarity ab 40 %, Monster Effectiveness ab 29 %", 2, ABD_W),
    ("Abyss + Breach", [(2, "Abyss Tablet"), (1, "Breach Tablet")], [(2, "Abyss Tablet"), (1, "Breach Tablet")], "Monster Effectiveness ab 29 %, Item Rarity ab 20 %", 3, AB_BR_W),
]
STASH = [
    (4, "Alle Waystones", "Waystone", "Was dunkel bleibt, kann weg. Das gilt nur für Waystones mit 6 Mods, alle anderen bleiben immer dunkel.", STASH_W),
    (5, "Alle Tablets", "Irradiated Tablet", "Leuchtet, was einen gesuchten Mod für Abyss, Breach, Delirium oder Ritual hat. Dunkle Abyss Tablets kannst du trotzdem benutzen.", STASH_T),
]

# ---------- Gilt fuer jede Map ----------
GRUND = [
    ("Waystone", "T15 mit 6 Mods", "Mit Exalted Orbs auffüllen, zum Schluss eine Vaal Orb"),
    ("Irradiated Tablet", "Eine Mechanik pro Map", "Höchstens zwei, sonst nehmen sie sich den Platz weg"),
    ("Divine Orb", "Rund 100 % Item Rarity", "Auf der Ausrüstung. Mit weniger verdienst du weniger"),
]

# Items, die in Saetzen ein Icon bekommen (laengere Namen zuerst)
IM_TEXT = ["Kulemak's Invitation", "Breachlord Sac", "Breachstone", "Head of the King", "Expedition Logbook", "Origin Spark", "Origin Cradle",
           "Orb of Transmutation", "Orb of Augmentation", "Regal Orb", "Exalted Orbs", "Exalted Orb", "Vaal Orb", "Call of the Shadows"]


def icons_noetig():
    """Alle Itemnamen, fuer die icons.json ein Bild haben muss."""
    s = {"Waystone"} | {x.replace("Orbs", "Orb") for x in IM_TEXT} | {g[0] for g in GRUND} | {x[2] for x in STASH}
    for m in M:
        s |= {t[1] for t in m["tabs"]} | {b[0] for b in m["beute"]}
        if m.get("mix"): s |= {n for _, n in m["mix"]["normal"] + m["mix"]["nebel"]}
    for _, b in IDOLE["gruppen"]: s |= {x[0] for x in b}
    for _, a, b, *_ in MISCHEN: s |= {n for _, n in a + b}
    return sorted(s)
