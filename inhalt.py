# Inhalt der Seite. Die Preise kommen aus preise.csv und kurs.txt (geholt von preise.py bei poe.ninja).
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
SPL = P["Simulacrum Splinter"]
DELI_T = PF["Delirium Tablet [Delirium Tablet] Rare"][0]    # Durchschnitt fuer ein seltenes Delirium Tablet
DELI3 = 3 * DELI_T
RR = wert("Raven's Reflection")
DELI_MAP = (26 * P["Simulacrum"] + 73 * SPL + 31) / 50 - DELI3 / 10   # Beute aus 50 Maps in 0.5.5 zu heutigen Preisen

EXP_W = '"le: 0" "iveness: .(29|[3-9]\\d)" "m rarity: "'
MIX_W = '"le: 0" "r rarity: .([4-9]|1\\d)\\d" "iveness: " "m rarity: .[2-9]\\d|iveness: .(39|[4-9]\\d)" "m rarity: .(3[5-9]|[4-9]\\d)|iveness: .(2[6-9]|[3-9]\\d)"'      # Breach + Delirium, besonders gut
ABD_W = '"le: 0" "r rarity: .([4-9]|1\\d)\\d" "iveness: .(29|[3-9]\\d)"'      # Abyss + Delirium, besonders gut
ABD_TAB = '"twice as l|four add|al depths|(2\\d|30)% increased (stack|fract|mirror sh)"'
STASH_W = '"le: 0" "m rarity: .3[5-9]|ss: .[2-9]|r rarity: .[2-9]|rarity: .([4-9]|1\\d\\d)" "ess: |r rarity: .([4-9]|1\\d\\d)|ze: .[2-9]\\d" "m rarity: .[3-9]|ss: .[2-9]|ze: .[2-9]\\d|rarity: .([4-9]|1\\d\\d)" "ess: |r rari" "ss: .(29|[3-9])|r rari|m rarity: .[2-9]"'
STASH_T = '"g favours [23]|[5-7]\\d% increased chance to be o|deferring.*(2[5-9]|30)%|hiveb|hes in map spawn [245]|twice|four add|al depths|(2\\d|30)% increased (stack|fract|mirror sh)"'
DELI_T1 = '"delirium tab" "(2\\d|30)% (increased (stack|fract|mirror sh)|more l)"'
MIX_TAB = '"hes in map spawn [245]|(2\\d|30)% increased (stack|fract|mirror sh)"'
DELI_TOP = '"delirium tab" "(2\\d|30)% increased stack" "(2\\d|30)% (increased (fract|mirror sh)|more l)"'
BREACH_TAB = '"breach tab" "spawn 2|([45]\\d|60)% increased quantity of (hive|womb)"'
BREACH_RARES = '"breach tab" "spawn 2" "^monsters h|effectiveness of rare b|y of items f"'
AB_W = '"le: 0" "iveness: .(29|[3-9]\\d)"'
BR_W = '"le: 0" "iveness: " "m rarity: .[2-9]\\d|iveness: .(39|[4-9]\\d)" "m rarity: .(3[5-9]|[4-9]\\d)|iveness: .(2[6-9]|[3-9]\\d)"'
RI_W = '"le: 0" "k size: .[2-9]\\d" "r rarity: .([2-9]|1\\d)\\d"'
DE_W = '"le: 0" "r rarity: .([4-9]|1\\d)\\d" "k size: "'
AB_BR_W = '"le: 0" "iveness: .(29|[3-9]\\d)" "m rarity: .[2-9]\\d"'
FARM_T = '"irradiated tab" "y of waystones" "^monsters h"'

M = [
    dict(
        id="abyss", name="Abyss", kachel="24 Div pro Stunde", farbe="#0c332e", akzent="#8ff0bf",
        satz="Das beste Verhältnis von Einsatz zu Gewinn: Drei billige Tablets reichen für 24 Div pro Stunde.",
        varianten=[
            dict(titel="Günstig: Amanamu", einsatz="9 Chaos für 10 Maps", gewinn="24 Div pro Stunde", basis="gemessen in 1.0: 20 Maps von MisoxShiru",
                 stein=["T15 mit 6 Mods", "Monster Effectiveness ab 29 %", "Mods der Waystone wirken auch in den Depths"],
                 tabs=[("Drei Abyss Tablets, je 3 Chaos", ["Mods fast egal, die Anzahl zählt", "Suffix, wenn es nicht mehr kostet: lead to an Abyssal Depths"])]),
            dict(titel="Teuer: Städte mit Ulaman", einsatz="17 Div für 10 Maps", gewinn="20 Div pro Stunde", basis="gemessen in 1.0: 30 Maps von Redviles",
                 stein=["T15 mit 8 Mods, gekauft", "Monster Rarity ab 30 %"],
                 tabs=[(f"Unforeseen Consequences (Unique), {wert('Unforeseen Consequences')}", ["14 bis 18 additional Abysses"]),
                       ("Drei Tablets von drei anderen Typen", ["Präfix: 1 additional Rogue Exile", "ab etwa 1 Chaos, nur Abyss Tablets sind teurer"])]),
        ],
        rat="Nimm die günstige Variante. Bei heutigen Preisen bringt die teure sogar weniger pro Stunde.",
        lauf=[
            "Schließe jede Grube ganz. Erst dann erscheint die Belohnung.",
            "Das Geld liegt unten: Geh in jede Abyssal Depths. Mit Amanamu öffnen sich auch Lightless Voids und Dark Domains.",
            "Der Boss im Lightless Void und in der Dark Domain lässt immer eine Kulemak’s Invitation fallen.",
            "Mit Ulaman: Öffne jede Truhe. Das Monster am Ende der Depths kommt ein- bis dreimal, jedes kann ein Omen haben.",
            "Nimm Abyssal Ravines auf dem Atlas mit. Ihre Boni stapeln sich von Map zu Map.",
        ],
        atlas=["Balance of Power: Amanamu (günstig) oder Ulaman (teuer)", "Vile Treasures: Omens", "Teuer: alle Punkte für Rogue Exiles", "Atlas-Master teuer: Hilda", "Ancient Inscriptions, Breeding Season"],
        loot=["Tecrod's Gaze", "Omen of Light", "Ulaman's Gaze", "Amanamu's Gaze", "Ancient Jawbone", "Kulemak's Invitation", "Ancient Collarbone",
              "Ancient Rib", "Omen of Abyssal Echoes", "Heart of the Well", "Omen of Sinistral Necromancy", "Omen of Dextral Necromancy"],
        loot_info=[
            "Günstig: 40 % Kulemak’s Invitation, 39 % Omen of Light, 18 % Omen of Abyssal Echoes.",
            "Teuer: 39 % Divine Orbs, 31 % Omen of Light, 16 % Heart of the Well.",
            "In 1.0 fallen Omen an der Oberfläche fast nie.",
        ],
        jackpot=None,
        regex=[("Waystones", AB_W),
               ("Tablets", '"abyss tab" "twice|four add|al depths"'),
               ("Tablets mit Rogue Exile", '"nal rogue"'),
               ("Waystones mit Delirium, besonders gut", ABD_W), ("Tablets mit Delirium", ABD_TAB)],
        tiefe=[
            dict(titel="Welche Mods auf ein Abyss Tablet gehören", kopf=["Mod", "Mögliche Werte", "Nehmen?"], zeilen=[
                ["lead to an Abyssal Depths", "10 bis 20 %", "Ja, wenn es nicht mehr kostet. In den Depths liegen die Omen."],
                ["twice as likely to have Rewards", "fester Wert", "Ja, vor allem mit Ulaman wegen der Währungstruhen."],
                ["four additional Abysses", "20 bis 40 % Chance", "Ja, mehr Gruben und mehr Truhen."],
                ["2 to 3 additional Rare Monsters, Abyssal Modifiers", "2 bis 3, 20 bis 30 %", "Nur wenn du die Oberfläche ganz räumst und dein Build stark ist."],
                ["Präfix: Rarity of Items found in Map", "8 bis 12 %", "Ja, für die Truhen."],
                ["Präfix: 1 additional Rogue Exile", "fester Wert", "Nur für die Jagd auf Heart of the Well."],
            ], info="Tablet-Mods wirken nur an der Oberfläche. In den Depths zählt deine Waystone, und jedes Abyss Tablet macht die Monster dort stärker, egal was draufsteht. Darum reichen billige Tablets. Mit Delirium zusammen nimmst du zwei Abyss Tablets und ein Delirium Tablet, mehr dazu im Kapitel Info."),
        ],
    ),
    dict(
        id="breach", name="Breach", kachel="27 Div pro Stunde", farbe="#35143f", akzent="#ff9ac6",
        satz="Jetzt auch in 1.0 gemessen: 27 Div pro Stunde mit wenig Einsatz. Dafür musst du dich um mehr Dinge kümmern als bei Abyss.",
        varianten=[
            dict(titel="Hives und Breachlord Sacs", einsatz="34 Chaos für 10 Maps", gewinn="27 Div pro Stunde", basis="gemessen in 1.0: 50 Maps von ImSidVicious, im Schnitt 2,7 Div pro Map",
                 stein=["T15 mit 6 Mods, corrupted", "Item Rarity und Monster Effectiveness zusammen ab etwa 50 %, im Test reichten 40 %", "Monster Effectiveness muss dabei sein"],
                 tabs=[("Ein Breach Tablet, 10 bis 14 Chaos", ["Suffix: Quantity of Hiveblood ab 50 %", "Präfixe: Rarity of Items, Effectiveness"]),
                       ("Zwei Breach Tablets, 10 bis 14 Chaos", ["Suffix: Quantity of Wombgifts ab 50 %", "Präfixe: Rarity of Items, Effectiveness"])]),
            dict(titel="Katalysatoren in Städten", einsatz="wenige Chaos pro Tablet", gewinn="21 Div für 10 Maps", basis="Angabe von Conquest Capped aus 1.0: 10 Stadt-Maps in 50 Minuten. Mit ganz einfachen Tablets waren es genauso viel.",
                 stein=["T15 mit 6 Mods, corrupted", "Monster Effectiveness zuerst, dann Item Rarity"],
                 tabs=[("Ein Breach Tablet", ["Suffixe: Quantity of Hiveblood ab 50 %, Quantity of Wombgifts ab 40 %"]),
                       ("Zwei Breach Tablets, mit viertem Platz drei", ["Suffixe: spawn 2 additional Rare Monsters, Quantity of Wombgifts ab 40 %"])]),
            dict(titel="Viele seltene Monster", einsatz="etwa 1 bis 2 Div für 10 Maps", gewinn="keine Messung", basis="Maxroll nennt den Gewinn gut. Nur für Charaktere, die zehn seltene Monster auf einmal schaffen.",
                 stein=["T15 mit 6 Mods, corrupted", "Item Rarity und Monster Effectiveness zusammen ab etwa 50 %", "Monster Effectiveness muss dabei sein"],
                 tabs=[(f"Wraeclast Besieged (Unique), ab {wert('Wraeclast Besieged')}", ["spawn 5 additional Rare Monsters"]),
                       ("Zwei Breach Tablets", ["Suffixe: spawn 2 additional Rare Monsters, Effectiveness of Rare Breach Monsters", "Präfixe: Monsters have increased Effectiveness, Rarity of Items"])]),
        ],
        rat="Nimm Hiveblood nur auf ein Tablet. Wombgifts gehen dir zuerst aus, nicht das Hiveblood.",
        lauf=[
            "Lauf in der Breach am Rand im Kreis, bis sie stabil ist. Geh dann in die Mitte, dort kommen die seltenen Monster in Wellen zu je fünf.",
            "Zieh auf dem Atlas in eine Richtung und such leere Breach-Gebiete. Eine Breachstone deckt dort ein Stronghold auf.",
            "Im Stronghold zuerst zur Hive Colony. Tul und Esh können dort je einen Breachlord Sac fallen lassen, das waren 38 % des Gewinns.",
            "300 Breach Splinter ergeben einen Revelatory Wombgift. Daraus schlüpft die nächste Breachstone.",
            "Gib Hiveblood am Genesis Tree aus, bevor 100.000 voll sind. Im Test waren die Punkte auf Divine und Chaos Orbs gesetzt.",
        ],
        atlas=["Zuerst Moment of Risk: 2 seltene Monster mehr pro Breach", "Shape the Chains: Effectiveness of Rare Breach Monsters", "Breeding Program: Lavish Wombgift", "Tear Open the Rift: zwei Breachstones, bessere Strongholds", "Atlas-Master: im Test meist Doryani (Volatile Connection, Stitch the Flesh)", "Für Katalysatoren: Jado (Partial Translations)"],
        loot=["Breachlord Sac", "Breachstone", "Reaver Catalyst", "Refined Necrotic Catalyst", "Refined Reaver Catalyst", "Refined Xoph's Catalyst",
              "Refined Chayula's Catalyst", "Refined Tul's Catalyst", "Refined Esh's Catalyst", "Sibilant Catalyst"],
        loot_info=["Im Test: 38 % Breachlord Sac, 28 % Divine Orbs, 8 % Chaos Orbs, 6 % Perfect Exalted Orbs.",
                   f"300 Breach Splinter sind zusammen etwa {de(P['Breach Splinter'] * 300)} Div wert.",
                   "Wüste ist seit Patch 1.0.0c schlechter: Desert Adept verdoppelt die Effectiveness nicht mehr. Ältere Guides sagen noch das Gegenteil."],
        jackpot=("Uul-Netol's Embrace", "vom Boss Xesht, extrem selten"),
        regex=[("Waystones", BR_W),
               ("Tablets", BREACH_TAB), ("Tablets für viele seltene Monster", BREACH_RARES),
               ("Waystones mit Delirium, besonders gut", MIX_W), ("Tablets mit Delirium", MIX_TAB)],
        tiefe=[
            dict(titel="Welche Mods auf ein Breach Tablet gehören", kopf=["Mod", "Mögliche Werte", "Nehmen?"], zeilen=[
                ["spawn additional Rare Monsters when Stabilised", "1 oder 2", "Ja, aber nur mit 2. Der beste Mod für Beute."],
                ["Quantity of Wombgifts", "30 bis 60 %", "Ja, ab 40 %. Wombgifts gehen dir zuerst aus."],
                ["Quantity of Hiveblood", "30 bis 60 %", "Nur auf ein Tablet pro Map, dann ab 50 %."],
                ["Effectiveness of Rare Breach Monsters", "5 bis 20 %", "Ja, als Partner zu den 2 additional Rare Monsters. Macht sie auch härter."],
                ["Wombgifts drop one Level higher", "10 bis 30 %", "Nur wenn du Ringe, Belts und Amulette ausbrütest."],
                ["Breaches have increased Pack Size", "5 bis 15 %", "Nur für Erfahrung."],
                ["increased chance to contain Vruun", "20 bis 50 %", "Nein. Seine Beute ist meistens billig."],
                ["Präfix: Monsters have increased Effectiveness", "10 bis 15 %", "Ja, das wichtigste Präfix."],
                ["Präfix: Rarity of Items found in Map", "8 bis 12 %", "Ja, das zweite Präfix."],
                ["Präfix: number of Rare Monsters", "25 bis 35 %", "Für die Breach fast egal. Die Gruppe am Ende hat eine feste Größe."],
            ], info="Auf ein Tablet passen höchstens zwei Präfixe und zwei Suffixe. Alle Breach-Mods sind Suffixe, also verteilst du sie auf mehrere Tablets."),
            dict(id="mischung", titel="Breach mit Delirium: Brauchst du ein Delirium Tablet?", text="Nur solange in der Map kein Nebel ist, und dann genau eins. Im Nebel-Gebiet läufst du nur Breach Tablets.", kopf=["Wo du läufst", "Welche Tablets", "Warum"], zeilen=[
                ["Normale Map", "Zwei Breach Tablets und ein Delirium Tablet", "Das Delirium Tablet stellt den Spiegel in die Map, eins reicht dafür. Bei drei Delirium Tablets kommt keine Breach mehr."],
                ["Map im Nebel-Gebiet", "Drei Breach Tablets, kein Delirium Tablet", "Dort liegt der Nebel schon auf jeder Map, ohne Spiegel und ohne Zeitlimit. Ein Delirium Tablet brächte nur noch seine Mods."],
                ["Stadt im Nebel-Gebiet", "Vier Breach Tablets, eins davon mit Hiveblood", "Den vierten Platz gibt der Atlas-Punkt History of the Precursors. Lauf Städte zuletzt, bei 200 % Nebel."],
            ]),
            dict(titel="So sehen die Tablets für die Mischung aus", kopf=["Tablet", "Suffixe", "Präfixe"], zeilen=[
                ["Breach Tablet", "Pflicht: spawn 2 additional Rare Monsters. Dazu Effectiveness of Rare Breach Monsters.", "Monsters have increased Effectiveness und Rarity of Items"],
                ["Delirium Tablet, nur in normalen Maps", "Stack size of Simulacrum Splinters ab 20 % und increased Fracturing Mirrors ab 20 %", "number of Rare Monsters und Monster Rarity"],
                [f"Wraeclast Besieged, ab {wert('Wraeclast Besieged')}", "spawn 5 additional Rare Monsters", "Unique. Kommt statt eines Breach Tablets, nur mit starkem Build."],
            ], info="Baust du den Nebel erst auf, nimm auf den Breach Tablets lieber das Präfix number of Rare Monsters. Jedes seltene Monster treibt den Nebel im ganzen Gebiet hoch."),
            dict(titel="So läufst du die Mischung", punkte=[
                "Waystone: Monster Rarity ab 40 %, dazu Item Rarity und Monster Effectiveness zusammen ab etwa 50 %. Rechnerisch ist nur jede 50. mit 6 Mods so gut.",
                "Geh in normalen Maps zuerst durch den Spiegel und nimm die Breaches auf dem Weg zum Boss mit. Während einer Breach pausiert der Nebel laut Spielern.",
                "Töte den Map-Boss, solange der Nebel noch da ist. Nur so kann ein Grand Mirror erscheinen.",
                "Leg den Nebel mit dem Grand Mirror auf eine Gegend mit einer Stadt. Wie das geht, steht im Kapitel Delirium.",
                "Rechne nicht mit viel mehr Gewinn: In der einzigen Angabe aus 1.0 brachten 20 Stadt-Maps mit Nebel 54 Div und ohne Nebel 48. Teste es erst mit einer billigen Waystone.",
            ]),
        ],
    ),
    dict(
        id="delirium", name="Delirium", kachel="knapp 3 Div pro Map mit Abyss", farbe="#2c3140", akzent="#dbe4f5",
        satz=f"Ein Simulacrum ist heute {wert('Simulacrum')} wert. Am besten belegt ist ein Delirium Tablet zusammen mit Abyss. Reines Delirium hat in 1.0 noch niemand sauber gemessen.",
        varianten=[
            dict(titel="Mit Abyss zusammen", einsatz=f"etwa {de(DELI_T * CHAOS + 6, 0)} Chaos für 10 Maps", gewinn="knapp 3 Div pro Map", basis="Angabe von Conquest Capped aus 1.0: etwa 200 Div in 70 Maps, davon 50 Divine Orbs direkt vom Boden",
                 stein=["T15 mit 6 Mods, corrupted", "Monster Rarity ab 40 %", "Monster Effectiveness ab 29 %"],
                 tabs=[("Ein Delirium Tablet", ["Suffixe: Stack size of Simulacrum Splinters, increased Fracturing Mirrors", "Präfixe: number of Rare Monsters, Monster Rarity"]),
                       ("Zwei Abyss Tablets, je 3 Chaos", ["Suffix, wenn möglich: lead to an Abyssal Depths", "Im Nebel-Gebiet drei davon und kein Delirium Tablet"])]),
            dict(titel="Delirium allein", einsatz=f"ab {de(DELI3)} Div für 10 Maps", gewinn=f"rechnerisch bis {DELI_MAP:.0f} Div pro Map",
                 basis="Beute aus 50 Maps von DeadRabb1t in 0.5.5, mit heutigen Preisen. Wahrscheinlich zu hoch.",
                 stein=["T15 mit 6 Mods, corrupted", "Monster Rarity ab 40 %", "Pack Size muss dabei sein", "Offene, gerade Maps wie Bluff"],
                 tabs=[(f"Drei Delirium Tablets, im Schnitt je {de(DELI_T * CHAOS, 0)} Chaos", ["Suffixe: Stack size of Simulacrum Splinters, increased Fracturing Mirrors", "Präfixe: number of Rare Monsters, Monster Rarity"])]),
            dict(titel="Delirium allein, in Städten mit 200 % Nebel", einsatz="etwa 20 Div für vier Tablets, Preis aus 0.5.5", gewinn="580 Splitter pro Map", basis="15 Maps von DeadRabb1t in 0.5.5. In 1.0 hat das noch niemand nachgemessen.",
                 stein=["T15 mit 6 Mods, corrupted", "Monster Rarity ab 60 %"],
                 tabs=[("Vier Delirium Tablets", ["Suffixe: Stack size of Simulacrum Splinters, increased Fracturing Mirrors", "Präfixe: number of Rare Monsters, Monster Rarity", "Mehrere zusammen machen den Nebel stärker"])]),
        ],
        rat=f"Zähl nach 10 Maps deine Splitter. 100 Splitter sind {de(100 * SPL)} Div wert. Mit drei Delirium Tablets kommen kaum noch andere Mechaniken in die Map, also nimm sonst nur eins.",
        lauf=[
            "Bereite alles vor und geh dann durch den Spiegel. Folge dem Nebel, er zieht immer Richtung Boss.",
            "Lauf in jeden Fracturing Mirror auf deinem Weg, geh dafür aber keine Umwege.",
            "Bist du länger als 4 bis 5 Sekunden draußen, ist es vorbei. Hol liegen gebliebene Beute nach dem Boss.",
            "Splitter fallen seit 1.0 sofort beim Töten. Einige Guides sagen noch, sie kämen erst am Ende.",
            "Töte den Boss im Nebel. Nur dann kann ein Grand Mirror erscheinen.",
        ],
        atlas=[
            "Zuerst: „You can’t just wake up from this one.“, „Come on! Face me!“ und „The mirrors... the mirrors!“",
            "Nach dem ersten Grand Mirror: „You can’t scare me anymore!“ und „I see your true nature now!“",
            "Für Splitter Pflicht: „Is this about me... or you?“ Geht erst nach deinem ersten Simulacrum.",
            "Recurring Nightmares: +4 Maps zum Farmen, +30 % Nebel für ein schnelles Simulacrum. Geht erst nach dem Raven Trickster.",
            "Weglassen: „I know your childhood fears...“ Es macht teure Emotions zu billigen Ancient-Versionen, und Punkte in diesem Baum kannst du nicht zurücknehmen.",
            "Allgemein Nemesis Rising. Atlas-Master Jado: Partial Translations, Unexpected Missions",
        ],
        loot=["Simulacrum", "Concentrated Liquid Isolation", "Raven's Reflection", "Potent Liquid Ferocity", "Concentrated Liquid Suffering", "Concentrated Liquid Fear", "Liquid Despair", "Potent Liquid Contempt"],
        loot_info=[
            f"300 Splitter ergeben ein Simulacrum. Einzeln bringen sie zusammen {de(300 * SPL)} Div.",
            "Drei gleiche Emotions tauschst du an der Forgemaster’s Bench gegen eine der nächsten Stufe. Prüf vorher, ob die mehr wert ist als drei alte.",
            "Emotions wirken nicht auf Waystones. Ältere Guides behaupten das noch.",
            "Verkauf deine erste Raven’s Reflection nicht. Du brauchst sie für die Quest und für Recurring Nightmares.",
        ],
        jackpot=("Voices", "aus dem Simulacrum, etwa 1 % pro Lauf"),
        regex=[("Waystones für Delirium allein", DE_W), ("Waystones mit Abyss zusammen, besonders gut", ABD_W), ("Tablets", DELI_T1), ("Tablets, sehr gut", DELI_TOP), ("Waystones fürs Simulacrum", '"le: 0" "p chance: .\\d\\d\\d"')],
        tiefe=[
            dict(titel="Welche Werte auf die Waystone gehören", kopf=["Wert", "Ab wann", "Warum"], zeilen=[
                ["Monster Rarity", "ab 40 %", "Der wichtigste Wert. Mehr seltene Monster heißt mehr Splitter, und sie treiben den Nebel im ganzen Gebiet hoch."],
                ["Pack Size", "allein immer dabei, je mehr, desto besser", "Mehr Monster im Nebel, also mehr von allem."],
                ["Monster Effectiveness", "allein nur Zugabe, mit Abyss ab 29 %", "Bessere Beute pro Monster. Im Nebel werden sie aber schnell zu hart."],
                ["Map-Level", "ab 75", "Darunter fallen gar keine Splitter. Das entspricht T11."],
                ["Waystone Drop Chance", "ab 100 %, nur fürs Simulacrum", "Spieler berichten damit öfter von zwei Raven’s Reflections. Bestätigt ist das nicht."],
            ]),
            dict(titel="Welche Mods aufs Delirium Tablet gehören", kopf=["Mod", "Mögliche Werte", "Nehmen?"], zeilen=[
                ["Stack size of Simulacrum Splinters", "15 bis 30 %", "Ja, immer. Der beste Mod für Splitter."],
                ["increased Fracturing Mirrors", "15 bis 30 %", "Ja. Jeder Spiegel ist eine Monstergruppe mehr."],
                ["increased Mirror Shards", "12 bis 26 %", "Ja. Mehr besondere Symbole auf der Leiste."],
                ["increased Pack Size (Delirium Monsters)", "15 bis 30 %", "Ja, für Splitter und Emotions."],
                ["more likely to spawn Unique Bosses", "15 bis 30 %", "Ja, wenn du Bosse schnell tötest. Jeder bringt Splitter und eine Emotion."],
                ["increased Deliriousness to Players", "15 bis 30 %", "Nur mit starkem Build."],
                ["additional seconds, dissipates slower, pauses the Timer", "mehr Zeit", "Nur wenn dir der Nebel davonläuft. Mehr Beute bringen sie nicht."],
                ["number of Rare Monsters, Monster Rarity", "25 bis 35 %, 15 bis 20 %", "Die besten Präfixe für Delirium."],
            ], info="Alle Delirium-Mods sind Suffixe, also passen höchstens zwei auf ein Tablet. Die Regex auf Taste 4 zeigt nur Tablets, bei denen beide Suffixe gut sind."),
            dict(titel="So baust du ein Nebel-Gebiet auf", schritte=[
                f"Nimm auf billigen Reise-Maps das Unique Tablet Clear Skies, etwa {wert('Clear Skies')}. Damit verschwindet der Nebel nicht, und du erreichst den Boss sicher noch im Nebel.",
                "Töte Map-Bosse im Nebel, bis die Meldung für einen Grand Mirror kommt. Tippe dann „Grand Mirror“ in die Atlas-Suche.",
                "Besiege dort beide Bosse, das Original und das Spiegelbild. Klick danach den großen Spiegel an.",
                "Wähl eine Gegend mit Maps, die du magst, am besten mit einer Stadt. Der Nebel legt sich auf 10 Maps, mit Recurring Nightmares auf 14.",
                "Das Gebiet startet bei 10 %. Lauf erst billige Maps mit vielen seltenen Monstern. Jedes davon und jeder Boss treibt den Nebel im ganzen Gebiet hoch.",
                "Bei 100 % wird eine der Maps gratis zum Simulacrum of Delusion.",
                "Bis 200 % kommen keine zusätzlichen Monstergruppen mehr dazu, aber die Beute wird besser und die Monster härter. Reicht dein Build nicht, hör bei 100 % auf.",
                "Lauf Städte und deine besten Waystones zuletzt, bei 200 %.",
            ], info="Nicht wählbar sind fertige Maps und solche, die Atlas-Punkte geben. Ein einzelnes Delirium Tablet bringt im Nebel-Gebiet nur noch seine Mods."),
            dict(titel="Was die Symbole auf der Leiste bedeuten", kopf=["Symbol", "Was passiert", "Hingehen?"], zeilen=[
                ["Escalation, lila", "Alle weiteren Spiegel bringen härtere Gruppen mit besserer Beute", "Ja, wenn du gut mitkommst"],
                ["Andere Escalation-Symbole", "Seltene Monster bekommen einen Mod mehr, oder der Nebel pausiert", "Ja"],
                ["Orange", "Kosis oder Omniphobia erscheint", "Ja, bringt Splitter und mindestens eine Emotion"],
                ["Rot", "Portal in den Loathsome Mire", "Nur für das Amulett. Lauf dem Blut nach, Monster dort geben nichts"],
                ["Capricious", "Ein Boss mehr oder ein sicherer Grand Mirror", "Immer. Braucht den Punkt „I see your true nature now!“"],
            ]),
            dict(id="simulacrum", titel="Simulacrum of Delusion: Was du zwischen den Wellen nimmst", text="Nach jeder der ersten sechs Wellen brichst du eine von drei Scherben. Ihre Wirkung gilt für alle restlichen Wellen. Du brauchst dafür den Atlas-Punkt „You can’t just wake up from this one.“", kopf=["Nach Welle", "Nimm", "Warum"], zeilen=[
                ["1 bis 3", "Pure Emotions", "Mehr Monstergruppen und am wenigsten zusätzliche Gefahr. Früh genommen wirkt es am längsten."],
                ["4 und 5", "Pure Emotions. Apex Predators nur, wenn der letzte Boss in wenigen Sekunden lag", "Ab hier kommen Kosis und Omniphobia öfter. Apex Predators bringt in jeder weiteren Welle noch einen Boss, dafür auch bessere Emotions."],
                ["6", "Pure Emotions. Escalating Threats nur, wenn Welle 6 leicht war", "Escalating Threats gilt jetzt nur noch für Welle 7. Apex Predators lieber nicht mehr: Ein zweiter Boss bei 200 % ist das größte Risiko."],
            ], info="Unsicher? Dann nimm sechsmal Pure Emotions. Manchmal bleiben die anderen Scherben stehen, dann darfst du mehr als eine nehmen."),
            dict(titel="Welche Mods bei Escalating Threats und in den Wellen gefährlich sind", text="Jede Welle bringt eigene Mods mit, am Ende bis zu fünf. Die kannst du nicht neu würfeln. Lies sie, bevor du die nächste Welle startest.", kopf=["Mod", "Warum gefährlich", "Was hilft"], zeilen=[
                ["Penetrates Elemental Resistances", "Deine Resistances zählen weniger. In späten Wellen der tödlichste Mod.", "Resistances über 75 %, mehr maximum Resistance"],
                ["Reduced maximum Resistances", "Wirkt wie Penetration, bei jedem Treffer", "Mehr maximum Resistance"],
                ["Damage as Extra Element", "Jeder Treffer wird härter, vor allem von seltenen Monstern", "Mehr Life oder Energy Shield"],
                ["Freeze Buildup, Ignite, Shock", "Eingefroren bei 200 % heißt meistens tot", "Thawing Charm, Ailment Threshold"],
                ["Additional Projectiles", "Der Bildschirm ist voller Geschosse", "Erst die Fernkämpfer töten, in Bewegung bleiben"],
            ], info="Bei Escalating Threats gilt: Lies den Mod, bevor du die Scherbe brichst. Ist es einer der ersten vier, nimm eine andere."),
            dict(titel="Vor dem Simulacrum", punkte=[
                "Du brauchst eine Waystone ab T14. Nimm beim ersten Mal eine mit wenigen Mods, denn von ihr kommen deine Wiederbelebungen. Mit 6 Mods hast du keine.",
                "Mehr Mods auf der Waystone verbessern die Beute der Monster, aber nicht die Uniques am Ende. Delirium Tablets wirken dort nicht.",
                "Heb alles auf, bevor du die nächste Welle startest. Was liegen bleibt, ist weg.",
                "Monster hinterlassen keine Leichen, und Effekte beim Töten lösen nicht aus. Builds, die damit räumen, werden dort langsamer.",
                "Töte Kosis vor Omniphobia, wenn beide da sind, und geh sofort aus seinem schwarzen Strahl.",
                "Im engen Gang bleib am Eingang und lass die Monster zu dir kommen.",
                f"Laufen oder verkaufen? Das Item bringt sicher {wert('Simulacrum')}. Schaffst du alle sieben Wellen, bekommst du sicher eine Raven’s Reflection ({RR}) und Emotions. Der Rest ist Glück. Das Simulacrum aus dem Nebel ist gratis, das läufst du immer.",
            ]),
        ],
    ),
    dict(
        id="ritual", name="Ritual", kachel="45 Div pro Stunde", farbe="#560f17", akzent="#ffb199",
        satz="Du kaufst Omen mit Tribute. Schon die günstige Kette mit Head of the King zahlt richtig gut.",
        varianten=[
            dict(titel="Günstig: Kette mit Head of the King", einsatz="11 Div für 10 Maps", gewinn="45 Div pro Stunde", basis="gemessen in 1.0: 10 Maps von Warlug",
                 stein=["T16, corrupted", "Pack Size ab 20 %", "Monster Rarity ab 20 %"],
                 tabs=[(f"Freedom of Faith (Unique), {wert('Freedom of Faith')}", ["Reroll Favours twice as many times"]),
                       ("Ritual Tablet, etwa 11 Chaos", ["Suffixe: Deferring costs reduced Tribute, Rerolling costs reduced Tribute"]),
                       ("Ritual Tablet, etwa 1,1 Div", ["Suffixe: Deferring costs reduced Tribute, increased chance to be Omens"])]),
            dict(titel="Teuer: Ritual in Städten", einsatz="22 Div für 10 Maps", gewinn="38 Div pro Stunde", basis="gemessen in 1.0: 6 Maps von FGKorbyn21",
                 stein=["T15 mit 6 Mods, corrupted", "Pack Size ab 20 %", "Monster Rarity ab 20 %"],
                 tabs=[(f"Freedom of Faith (Unique), {wert('Freedom of Faith')}", ["Reroll Favours twice as many times"]),
                       ("Ritual Tablet, etwa 8,5 Div", ["Suffix: rerolling Favours 3 additional times"]),
                       ("Zwei Ritual Tablets, je 10 Chaos", ["Suffixe: Deferring costs reduced Tribute, Rerolling costs reduced Tribute"])]),
        ],
        rat="Teurer hieß hier nicht besser. Bleib bei der günstigen Kette. T16-Waystones kosten inzwischen etwa 12 Chaos pro Stück, eigene sparen also am meisten.",
        lauf=[
            f"Kauf Head of the King ({wert('Head of the King')}) und setz ihn am Ritual-Punkt auf dem Atlas ein. Er öffnet einen Weg aus sechs Maps.",
            "Setz ihn neu ein, bis der Weg billigere Rerolls und mehr Tribute zeigt. Nimm Foretold Proliferations früh, sie gelten für alle folgenden Maps.",
            "Mach alle Altäre der Map fertig und öffne erst danach das Belohnungsfenster.",
            "Sichere jedes gute Omen mit Defer und würfle weiter. Gesicherte Sachen werden mit der Zeit billiger.",
            "Behalte etwa 2.000 Tribute übrig, damit du nach dem letzten Reroll noch etwas sichern kannst.",
            "Pass auf Stun auf. Daran ist der Tester mehrmals gescheitert.",
        ],
        atlas=["Traveller’s Woe: Tainted und Spreading Darkness", "10 % mehr Favours", "Atlas-Master: Jado", "Unexpected Missions, Long Days, Partial Translations", "In Städten: History of the Precursors, Cartography (viertes Tablet)"],
        loot=["Omen of the Hunt", "Carved Majesty", "Omen of Secret Compartments", "Omen of Chance", "Omen of Sinistral Annulment", "Omen of Sinistral Erasure", "Omen of Dextral Annulment", "Omen of Dextral Erasure", "Omen of Whittling",
              "Head of the King", "An Audience with the King", "Omen of Sanctification", "Omen of Dextral Crystallisation", "Omen of Sinistral Crystallisation"],
        loot_info=[
            "Alle Omen ab 4 Div immer nehmen oder mit Defer sichern.",
            "Omen of Whittling war im Test mit 30 % der größte Posten.",
            "Omen of the Hunt und Omen of Secret Compartments werden kaum gehandelt. Ihr Preis ist unsicher.",
            "Carved Majesty ist ein Idol und kommt vom Ritual-Boss, dem Bodach. Mehr dazu im Kapitel Idole.",
        ],
        jackpot=("Mageblood", f"oder Headhunter ({wert('Headhunter')}), aus Tainted-Ritualen, extrem selten"),
        regex=[("Waystones", RI_W),
               ("Tablets", '"ritual tab" "g favours [23]|[5-7]\\d% increased chance to be o|deferring.*(2[5-9]|30)%"'),
               ("Tablets, Defer und Reroll billiger", '"ritual tab" "^deferr" "^rerolli"')],
        tiefe=[
            dict(titel="Welche Mods auf ein Ritual Tablet gehören", kopf=["Mod", "Mögliche Werte", "Nehmen?"], zeilen=[
                ["increased chance to be Omens", "35 bis 70 %", "Ja, ab 50 %. Der wichtigste Mod für Omen."],
                ["rerolling Favours additional times", "1 bis 3", "Ja, mit 3. Teuer, also heb es für die letzten zwei oder drei Maps einer Kette auf."],
                ["Rerolling costs reduced Tribute", "20 bis 30 %", "Ja, sobald du viele Rerolls hast."],
                ["Deferring costs reduced Tribute", "20 bis 30 %", "Ja. Zwei Tablets ab 25 % machen Defer mit dem Atlas-Punkt Patient Devotion gratis."],
                ["Sacrificed Monsters grant increased Tribute", "18 bis 30 %", "Ja, ein guter zweiter Mod."],
                ["Favours reappear sooner, Rerolls cost no Tribute, Revived Monsters", "kleine Werte", "Nur wenn sie nebenbei drauf sind."],
                ["Präfix: Pack Size", "5 bis 7 %", "Das nützlichste Präfix. Die übrigen kannst du ignorieren."],
            ], info="Jagst du Headhunter oder Mageblood, lass den Omen-Mod weg. Jedes zusätzliche Omen nimmt einem möglichen Belt den Platz."),
        ],
    ),
    dict(
        id="expedition", name="Expedition", kachel="49 Div pro Stunde", farbe="#0d2f45", akzent="#8fd8ff",
        satz="Grand Expeditions bringen in 1.0 am meisten. Du kannst fast ohne Einsatz anfangen und später teuer ausbauen.",
        varianten=[
            dict(titel="Günstig", einsatz="unter 1 Div", gewinn="gut 5 Div pro Stunde", basis="Angabe von Fubgun aus 1.0: über 20 Div in 3 bis 4 Stunden, nur Währungstruhen",
                 stein=["T15, mit Orb of Alchemy selten gemacht"],
                 tabs=[("Am Anfang keins, danach drei billige Irradiated Tablets", ["Präfixe: Monsters have increased Effectiveness, Rarity of Items found"])]),
            dict(titel="Teuer", einsatz="Set 15 Div, dann 1,2 Div pro Map", gewinn="49 Div pro Stunde", basis="gemessen in 1.0: 67 Maps von efrything, mit 127 % Item Rarity auf der Ausrüstung",
                 stein=["T15 mit 8 Mods", "viel Monster Effectiveness und Item Rarity"],
                 tabs=[("Irradiated Tablet, 8 Div", ["Suffix: 1 additional random Modifier", "Präfix: Monsters have increased Effectiveness"]),
                       ("Irradiated Tablet, 4,5 Div", ["Suffix: 1 additional random Modifier", "Präfix: number of Rare Monsters"]),
                       ("Irradiated Tablet, 2,5 Div", ["Suffix: 1 additional random Modifier", "Präfix: Rarity of Items found"])]),
        ],
        rat="Die teuren Tablets nur in Grand Expeditions einsetzen. Auf dem Weg dorthin reichen die billigen.",
        lauf=[
            "Öffne ein Expedition Logbook und reise zu der Grand Expedition, zu der es führt.",
            "Schau dir zuerst die Remnants an. Viele Runen und eine lila Rune bedeuten meist bessere Beute, aber auch mehr Wellen.",
            "Hat ein Remnant nur drei Plätze, würfle ihn mit Liquid Verisium neu.",
            "Nichts Gutes dabei? Zünde eine Sprengladung und geh zur nächsten Map.",
            "Mysterious Chests immer mitnehmen. Der Boss Styrn lässt immer ein neues Logbook fallen.",
        ],
        atlas=["Gras-Bonus nehmen, Wüste geht auch", "Atlas-Master: Doryani", "Evolutionary Pressure, Improved Calibration, Volatile Connection, Stitch the Flesh"],
        loot=["Perfect Flux", "Perfect Exalted Orb", "Perfect Chaos Orb", "Fracturing Orb", "Astrid's Creativity", "Orb of Annulment", "Celestial Alloy", "Greater Chaos Orb", "Expedition Logbook"],
        loot_info=["Im Test kamen 37 % des Gewinns von Divine Orbs und 16 % von Perfect Exalted Orbs. Perfect Flux fiel in 67 Maps einmal."],
        jackpot=None,
        regex=[("Waystones", EXP_W), ("Tablets, günstig", '"^monsters h" "y of items f|r of rare"'), ("Tablets, teuer", '"nal random"')],
    ),
    dict(
        id="temple", name="Vaal Temple", kachel="2 bis 5 Div pro Lauf", farbe="#4a3208", akzent="#ffd36b",
        satz="Kostet fast nichts. Die Kristalle sammelst du nebenbei in jeder Map, der Tempel braucht aber Geduld beim Bauen.",
        varianten=[
            dict(titel=None, einsatz="etwa 3 Chaos für 10 Maps", gewinn="2 bis 5 Div pro Tempel-Lauf", basis="Angaben aus 1.0, nicht gemessen. Fervor nennt 3 bis 5 Div, Spud the King zeigt zehn Läufe mit etwa 20 Div.",
                 stein=["T15 mit 6 Mods", "Mods sonst egal, das Map-Level zählt"],
                 tabs=[("Drei Temple Tablets, je 1 Chaos", ["chance to gain an additional Crystal", "Präfixe: number of Rare Monsters, Effectiveness"])]),
        ],
        rat="Ein Lauf kostet 6 Energized Crystals. Drei Temple Tablets bringen drei Vaal Beacons pro Map.",
        lauf=[
            "Bau zuerst einen geraden Weg nur aus „Path“-Feldern bis zu Atziri. Lass den Architect dabei in Ruhe, wenn er nicht im Weg steht.",
            "Leg übrige Räume ans Ende und neben den Weg. Nach jedem Lauf zerfallen etwa 10 % der Räume, nach einem Boss etwa 30 %. So trifft es die richtigen.",
            "Besieg den Architect ab Map-Level 75. Dann bekommst du die Royal Access Chamber, die zu Atziri führt.",
            "Rechne danach mit Atziri etwa in jedem zweiten Lauf.",
        ],
        atlas=["Forest Mastery", "Industrial Improvements (viertes Tablet in Städten)", "Atlas-Master: Jado", "Partial Translations, Untold Histories"],
        loot=["Vaal Catalysing Infuser", "Orb of Extraction", "Architect's Orb", "Vaal Cultivation Orb", "Core Destabiliser", "Vaal Blacksmith's Infuser", "Crystallised Corruption", "Kamasa's Orb of Sacrifice"],
        loot_info=["Gute Räume auf Stufe 3: Sacrificial Chamber (Vaal Cultivation Orb), Corruption Chamber (Architect’s Orb), Alchemy Lab (Core Destabiliser), Thaumaturgy (Crystallised Corruption)."],
        jackpot=("Atziri's Communion", "von Atziri, extrem selten"),
        regex=[("Tablets", '"temple tab" "nal crystal"')],
    ),
    dict(
        id="essence", name="Essence", kachel="9 Div pro Stunde", farbe="#1c1f5c", akzent="#b7bdff",
        satz="Der beste Start ohne Geld. Es klappt schon, während du den Atlas aufdeckst, und ein starker Charakter ist nicht nötig.",
        varianten=[
            dict(titel=None, einsatz="7 Chaos für 10 Maps, vor allem Vaal Orbs", gewinn="9 Div pro Stunde", basis="gemessen in 1.0: 35 Maps von ImSidVicious. Die Zeit pro Map ist geschätzt.",
                 stein=["Drei Mods reichen", "Damit passen zwei Tablets"],
                 tabs=[("Overseer Tablet", ["Präfix: contains an additional Essence"]), ("Beliebiges Tablet", ["Präfix: contains an additional Essence"])]),
        ],
        rat="Mit dem Overseer Tablet und dem Punkt Overlord’s Domain kommst du auf drei Essences pro Map.",
        lauf=[
            "Nutze auf schlechte Essences eine Vaal Orb, zum Beispiel auf Ice oder Flames. Ziel ist Perfect Essence of Battle.",
            "Nutze auf alle anderen einen Exalted Orb, dann bekommst du eine Essence mehr.",
            "Tausche drei unbeliebte Essences an der Forgemaster’s Bench gegen eine zufällige.",
        ],
        atlas=["Overlord’s Domain", "300 % mehr Chance auf Essences", "Bei der Wahl: Essence of Battle und Greater Essence of Ruin"],
        loot=["Essence of Hysteria", "Essence of Horror", "Essence of the Breach", "Greater Essence of Opulence", "Perfect Essence of Battle", "Perfect Essence of Haste", "Essence of Delirium", "Perfect Essence of Enhancement"],
        loot_info=["Hysteria, Horror und Delirium entstehen nur durch Vaal Orbs.", "Im Test kamen 69 % des Gewinns von Divine Orbs. Essences sind seitdem billiger geworden."],
        jackpot=None,
        regex=[("Tablets", '"nal essence"')],
    ),
    dict(
        id="bosse", name="Citadels und Bosse", kachel=f"ab {geld(FRAG)} pro Citadel", farbe="#4a1f0c", akzent="#ffb37a",
        satz=f"Citadels nimmst du unterwegs mit: Jede bringt mindestens ein Fragment für etwa {geld(FRAG)}. Bei anderen Bossen lohnt sich nur ein Teil.",
        varianten=[
            dict(titel=None, einsatz="nur die Waystone", gewinn=f"etwa {geld(FRAG)} pro Citadel", basis="Eine Zahl pro Stunde gibt es nicht. Maxroll stuft Citadels als sehr gut ein.",
                 stein=["Für Citadels: Waystone Drop Chance ab 100 %", "Mehr Drop Chance gibt eine Chance auf weitere Fragmente"],
                 tabs=[("Für Citadels", ["1 additional random Modifier, falls du schon welche hast"]),
                       ("Für normale Boss-Maps: Overseer Tablet, 1 Chaos", ["Rarity of Items dropped by Map Bosses", "Quantity of Items dropped by Map Bosses"])]),
        ],
        rat="Seit 1.0 zählt für Fragmente nur noch die Drop Chance auf der Waystone. Der Tablet-Mod „Quantity of Waystones“ hilft hier nicht mehr.",
        lauf=[
            "Erkunde den Atlas in eine Richtung und nutze die Towers.",
            "Achte auf Lichtstrahlen: rot ist die Stone Citadel, blau die Iron Citadel, orange die Copper Citadel.",
            "Ein glatter oranger Strahl zeigt die Halls. Dort gibt es Origin Spark und Origin Cradle, zusammen ein Origin Core.",
            "Verkauf die Fragmente. Den Arbiter of Ash selbst zu machen kostet im Schnitt Geld.",
        ],
        atlas=["Weg vor allem durch neue Gebiete planen", "Städte und Citadels gibt es nicht im Ozean unten rechts"],
        loot=["The Arbiter's Reliquary Key", "Origin Core", "Ancient Crisis Fragment", "Faded Crisis Fragment", "Weathered Crisis Fragment", "Origin Spark", "Origin Cradle"],
        loot_info=["Ancient kommt aus der Iron, Faded aus der Copper und Weathered aus der Stone Citadel."],
        jackpot=None,
        bosse=[
            ("The Aberration", "4,6 Chaos", "18 Div pro Stunde", "ja"),
            ("The Raven Trickster", geld(P["Raven's Reflection"]), "15 Div pro Stunde", "nur mit vielen Kämpfen. Fast alles hängt am Raven-Touched Shard, und der kommt etwa alle 40 Kämpfe."),
            ("Kulemak, mit voller Kraft", geld(P["Kulemak's Invitation"]), "14 Div pro Stunde", "ja, aber nur 20 % Spielraum"),
            ("The Bodach", "2,3 Chaos", "7 Div pro Stunde", "ja, für den Anfang und wegen der Idole"),
            ("The Arbiter of Ash", "9,2 Div", "5 Div Verlust pro Stunde", "nein, Fragmente verkaufen"),
        ],
        regex=[("Waystones für Citadels", '"le: 0" "p chance: .\\d\\d\\d"'), ("Overseer Tablets", '"overseer tab" "y of items d|^uniq"')],
    ),
    dict(
        id="tablets", name="Tablets farmen", kachel="gute Mods: 2,5 bis 8 Div", farbe="#37322b", akzent="#ecd6b4",
        satz="Du sammelst Tablets, verbesserst die guten und verkaufst sie. Wenig Einsatz, aber viel Sortieren.",
        varianten=[
            dict(titel=None, einsatz="ab 6 Chaos für 10 Maps, mit guten Mods mehr", gewinn="keine Messung", basis="Maxroll nennt den Gewinn gut und den Aufwand hoch (22. Dezember).",
                 stein=["T15 mit 6 Mods, am besten gekauft", "Waystone Drop Chance ab 100 %", "Monster Effectiveness ab 29 %"],
                 tabs=[("Drei Irradiated Tablets", ["Suffix: 30 bis 40 % Quantity of Waystones found", "Präfix: Monsters have increased Effectiveness"])]),
        ],
        rat="Nimm Irradiated Tablets. Tablets einer Mechanik senken nämlich die Chance, genau diese Sorte zu finden.",
        lauf=[
            "Räum die Map komplett und nimm jede Mechanik mit. Jede lässt ihre eigene Tablet-Sorte fallen.",
            "Nutze auf normale Tablets erst Transmutation und Augmentation. Ist ein guter Mod dabei, fülle mit Regal und Exalted Orbs auf vier Mods auf.",
            "Drei schlechte Tablets tauschst du an der Forgemaster’s Bench gegen ein neues.",
            "Prüf den Preis jedes Treffers einzeln. Nur seltene Kombinationen sind viel wert.",
        ],
        atlas=["Mountain Mastery: 50 % mehr Tablets", "Cultivate the Sea: Ozean zählt auch als Berg", "Nemesis Rising", "Atlas-Master: Jado", "Partial Translations, Unexpected Missions"],
        loot=["The Grand Project", "Visions of Paradise", "Unforeseen Consequences", "Freedom of Faith"],
        loot_info=["Bei Tablets mit gewürfelten Mods zählt die Kombination. „1 additional random Modifier“ mit guten Präfixen lag im Expedition-Test bei 2,5 bis 8 Div.",
                   "Ein Ritual Tablet mit zusätzlichen Rerolls lag bei etwa 8,5 Div."],
        jackpot=None,
        regex=[("Waystones", '"le: 0" "p chance: .\\d\\d\\d" "iveness: .(29|[3-9]\\d)"'), ("Tablets zum Benutzen", FARM_T),
               ("Tablets zum Verkaufen", '"nal random|nal rogue|nal crystal|s 3 additional t|spawn 2 add|d in ice|nal verisium r"')],
    ),
    dict(
        id="castles", name="Castles", kachel=f"Liga-Mechanik, Signets ab {geld(SIGNET)}", farbe="#22303a", akzent="#ff9a90",
        satz="Die neue Liga-Mechanik lohnt sich, wenn du deine drei Start-Castles immer wieder angreifst.",
        varianten=[
            dict(titel=None, einsatz="Supplies und Gold für Truppen", gewinn="keine Messung", basis="Maxroll nennt den Gewinn gut und den Einsatz niedrig (22. Dezember).",
                 stein=["T15 mit 6 Mods", "Für Kämpfe mit wenig Supplies: T1 mit 6 Mods, kostet nur ein Fünftel"],
                 tabs=[("Drei Irradiated Tablets", ["Suffix: 30 bis 40 % Quantity of Waystones found", "Präfix: Monsters have increased Effectiveness"])]),
        ],
        rat="Seit dem 17. Dezember kosten Truppen im Endgame nur noch halb so viel Gold.",
        lauf=[
            "Greif Felder mit gekreuzten Schwertern an. Bei etwa jedem zweiten kannst du danach mit „Beckon a Warlord“ ein Start-Castle neu öffnen. Bei brennenden Schwertern klappt es immer.",
            "Ein bestimmter Warlord als Ziel: Öffne alle drei Castles, schließ nur seins ab und lass die anderen zwei offen. Dann kommt immer er zurück.",
            "Sind alle drei Castles offen, greif keine weiteren Felder an.",
            "Halte deine Army Power bei 3.000 bis 4.000. Mit ihr wachsen auch die Gegner.",
        ],
        atlas=["Atlas-Master: Doryani", "Hidden Patterns, Improved Calibration"],
        loot=["Eternal Gold", "Undying Hide", "Sovereign Iron", "Sevira's Second Signet", "Sevira's Third Signet", "Sevira's First Signet", "Auric Gold", "Sanguine Iron", "Bloodvial of Komaki", "Incurable Hide", "Bloodvial of Eldra"],
        loot_info=["Verkauf die Signets. Der Kampf gegen Sevira lohnt sich nur mit Glück."],
        jackpot=("Pale Sovereign's Demand", "von Sevira, selten"),
        regex=[("Tablets", FARM_T)],
    ),
]

# ---------- Info: Mischen und Stash ----------
MISCHEN = [
    ["Breach + Delirium", "2 Breach, 1 Delirium", "3 Breach, kein Delirium", "Monster Rarity ab 40 %, Item Rarity und Monster Effectiveness zusammen ab etwa 50 %"],
    ["Abyss + Delirium", "2 Abyss, 1 Delirium", "3 Abyss, kein Delirium", "Monster Rarity ab 40 %, Monster Effectiveness ab 29 %"],
    ["Abyss + Breach", "2 Abyss, 1 Breach", "genauso", "Monster Effectiveness ab 29 %, Item Rarity ab 20 %"],
]
REZEPTE = [
    ["Breach", "spawn 2 additional Rare Monsters und Quantity of Wombgifts ab 40 %", "Monsters have increased Effectiveness und Rarity of Items"],
    ["Breach, eins pro Map", "Quantity of Hiveblood ab 50 % und Quantity of Wombgifts ab 40 %", "Monsters have increased Effectiveness und Rarity of Items"],
    ["Breach, zusammen mit Delirium", "spawn 2 additional Rare Monsters und Effectiveness of Rare Breach Monsters", "Monsters have increased Effectiveness und Rarity of Items"],
    ["Delirium", "Stack size of Simulacrum Splinters ab 20 % und increased Fracturing Mirrors ab 20 %", "number of Rare Monsters und Monster Rarity"],
    ["Abyss", "lead to an Abyssal Depths und twice as likely to have Rewards", "Rarity of Items. Für Omen reicht aber jedes Abyss Tablet."],
    ["Ritual", "increased chance to be Omens ab 50 % und Rerolling costs reduced Tribute", "Pack Size"],
]
STASH_WEG = [
    "Hol zuerst die besonders guten Waystones für die Mischungen heraus: Taste 1, 2 und 3.",
    "Sortier den Rest nach Mechanik. Dafür nimmst du Taste 1 in den Kapiteln Abyss, Breach, Delirium und Ritual.",
    "Drück zum Schluss hier Taste 4. Was dunkel bleibt, taugt für keine der vier und kann weg. Rechnerisch ist das etwa jede dritte Waystone mit 6 Mods.",
    "Für Tablets nimmst du Taste 5. Dunkle haben keinen der gesuchten Mods. Dunkle Abyss Tablets kannst du trotzdem behalten, bei ihnen zählt vor allem die Anzahl.",
]
STASH_ACHTUNG = "Vorsicht: Waystones mit weniger als 6 Mods bleiben immer dunkel, auch wenn sie noch brauchbar sind."
INFO_RX = [
    ("Waystones, Breach + Delirium", "Besonders gut, rechnerisch jede 50. mit 6 Mods.", MIX_W),
    ("Waystones, Abyss + Delirium", "Besonders gut, rechnerisch jede 44. mit 6 Mods.", ABD_W),
    ("Waystones, Abyss + Breach", "Rechnerisch etwa jede zehnte mit 6 Mods.", AB_BR_W),
    ("Aufräumen, alle Waystones", "Leuchtet, was für Abyss, Breach, Ritual oder Delirium taugt.", STASH_W),
    ("Aufräumen, alle Tablets", "Leuchtet, was mindestens einen gesuchten Mod für eine der vier hat.", STASH_T),
]

# Name, Kapitel, Einsatz (Text), Gewinn Div/h, Test
GEMESSEN = [
    ("Grand Expedition, teuer", "expedition", "12 Div", 49.1, "67 Maps"),
    ("Ritual, Kette mit Head of the King", "ritual", "11 Div", 45.2, "10 Maps"),
    ("Ritual in Städten", "ritual", "22 Div", 38.1, "6 Maps"),
    ("Breach, Hives und Breachlord Sacs", "breach", "34 Chaos", 26.7, "50 Maps"),
    ("Abyss mit Amanamu", "abyss", "9 Chaos", 24.2, "20 Maps"),
    ("Abyss, Städte mit Ulaman", "abyss", "17 Div", 19.8, "30 Maps"),
    ("Boss The Aberration", "bosse", "4,6 Chaos pro Kampf", 17.9, "berechnet"),
    ("Boss The Raven Trickster", "bosse", geld(P["Raven's Reflection"]) + " pro Kampf", 14.6, "berechnet"),
    ("Boss Kulemak", "bosse", geld(P["Kulemak's Invitation"]) + " pro Kampf", 13.6, "berechnet"),
    ("Essence", "essence", "7 Chaos", 8.8, "35 Maps"),
    ("Boss The Bodach", "idole", "2,3 Chaos pro Kampf", 7.0, "berechnet"),
]
ANGABEN = [
    ("Vaal Temple", "30 bis 40 Div pro Stunde (Fervor)", "Angabe aus 1.0"),
    ("Grand Expedition, günstig", "gut 5 Div pro Stunde (Fubgun)", "Angabe aus 1.0"),
    ("Delirium + Abyss", "etwa 200 Div in 70 Maps (Conquest Capped)", "Angabe aus 1.0"),
    ("Breach + Delirium", "54 Div in 20 Maps, ohne Nebel 48 (Conquest Capped)", "Angabe aus 1.0"),
    ("Delirium allein", f"rechnerisch bis {DELI_MAP:.0f} Div pro Map", "Beute aus 0.5.5, Preise von heute"),
    ("Citadels, Tablets, Castles", "keine Zahl gefunden", "nur Einschätzung von Maxroll"),
]
STUFEN = [
    ("Ohne Startgeld", "Essence", "essence", "9 Div pro Stunde, schon beim Aufdecken des Atlas"),
    ("Unter 1 Div", "Abyss mit Amanamu", "abyss", "24 Div pro Stunde, der beste Einstieg"),
    ("Ab 11 Div", "Ritual-Kette", "ritual", "45 Div pro Stunde, viele kleine Entscheidungen"),
    ("Ab 15 Div", "Grand Expedition", "expedition", "49 Div pro Stunde, nur mit starkem Build"),
]

# ---------- Idole ----------
AZ_T = '"azmeri spir"'
_gross = {"Primate Idol", "Bat Idol", "Idol of Ralakesh", "Idol of Sirrius", "Idol of Greust", "Rabbit Idol", "Idol of Eeshta", "Idol of Maxarius", "Fox Idol"}
_klein = [n for n in P if ("Idol" in n) and n not in _gross and n not in ("Idol of the Sycophant", "Idol of the Martyr", "Idol of the Pharisee")]
KLEIN_MAX = max(P[n] for n in _klein)
IDOL_BODACH = ["Carved Majesty", "Mórrigan's Insight", "Carved Tenacity", "Carved Cunning", "Carved Mischief"]
IDOL_QUEEN = ["Idol of the Sycophant", "Idol of the Martyr", "Idol of the Pharisee"]
IDOL_AZMERI = sorted(_gross, key=lambda n: -P[n])
IDOL_BODACH.sort(key=lambda n: -P[n])
IDOLE = dict(
    id="idole", name="Idole", farbe="#2c3a10", akzent="#d6e87c",
    h2="Lohnen sich die Idole?",
    satz=f"Ja, aber nur wenige. Carved Majesty vom Ritual-Boss bringt {wert('Carved Majesty')}, das Idol of Ralakesh {wert('Idol of Ralakesh')} und das Bat Idol {wert('Bat Idol')}. Die Idole aus dem Belohnungsfenster im Ritual sind fast wertlos.",
    karten=[
        dict(titel="Vom Bodach, dem Ritual-Boss", liste=IDOL_BODACH, punkte=[
            "Fünf Call of the Shadows öffnen den Kampf in Caer Tarth. Zusammen kosten sie gut 2 Chaos.",
            "Chance pro Kampf: Carved Majesty etwa 2 %, Mórrigan’s Insight (ein Unique, kein Idol) 5 %, Tenacity 1 %, Mischief 6 %.",
            "Die Hälfte der Spieler hat nach etwa 35 Kämpfen ein Carved Majesty, 9 von 10 nach etwa 120.",
            "Im Schnitt bleiben 7 Chaos pro Kampf übrig, das sind 7 Div pro Stunde.",
        ]),
        dict(titel="Von Monstern mit Azmeri Spirit", liste=IDOL_AZMERI, punkte=[
            f"Alle anderen Idole aus dieser Quelle liegen unter {de(KLEIN_MAX * CHAOS + 0.5, 0)} Chaos.",
            f"Dieselben Monster können Rite of Passage ({geld(PF['Rite of Passage [Golden Charm]'][0])}) und den Azmeri Reliquary Key ({wert('Azmeri Reliquary Key')}) fallen lassen. Beides ist sehr selten.",
            "Wie viel das pro Stunde bringt, hat noch niemand gemessen. Nimm es als Zusatz und nicht als eigene Strategie.",
        ]),
        dict(titel="Von der Queen, im Belohnungsfenster", liste=IDOL_QUEEN, punkte=[
            "Queen’s Ritual kommt über den Atlas-Punkt Mysterious Rites, mit 8 % Chance.",
            "Gib dafür kein Tribute aus. Interessant sind die zehn zusätzlichen Omen auf der ersten Seite.",
        ]),
    ],
    lauf=[
        "Lass den Spirit erst durch die Monstergruppen fliegen und dann ein seltenes Monster oder den Boss besetzen.",
        "Töte zuerst die Monster, die er berührt hat. Das macht das besetzte Monster stärker und seine Beute besser.",
        "Töte das besetzte Monster zum Schluss und schau dir den Boden genau an.",
        f"Omen of the Hunt lieber verkaufen als benutzen. Zuletzt stand es bei {wert('Omen of the Hunt')}, wird aber kaum gehandelt.",
    ],
    atlas=[
        "Spirit-Touched Spoils: 50 % mehr Chance auf Idole und Rite of Passage, ab Map-Level 75",
        "Light of the Draíocht: Spirits können den Map-Boss besetzen",
        "Für Ritual-Maps Ancient Enmities: Spirits erscheinen eher im Ritual-Kreis, besetzte Monster geben 25 % mehr Tribute",
        f"Tablets: Season of the Hunt ({wert('Season of the Hunt')}) oder seltene Tablets mit „additional Azmeri Spirits“",
    ],
    regex=[("Tablets mit Azmeri Spirits", AZ_T)],
)

GRUND = [
    "Nimm T15-Waystones mit 6 Mods. Fülle sie mit normalen Exalted Orbs auf und nutze zum Schluss eine Vaal Orb.",
    "Mit 6 Mods hast du keine Wiederbelebung. Stirbst du, ist die Map weg. Sortiere also Waystones aus, deren Mods dein Build nicht schafft.",
    "Bleib bei einer Mechanik pro Map, höchstens zwei. Welche Tablets du beim Mischen brauchst, steht im Kapitel Info.",
    "Fast alle Tests liefen mit viel Item Rarity auf der Ausrüstung. Maxroll empfiehlt rund 100 %. Mit weniger verdienst du weniger.",
]

for m in M:
    m["loot"].sort(key=lambda n: -P[n])
