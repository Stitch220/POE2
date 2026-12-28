# Holt die Preise von poe.ninja und schreibt preise.csv und kurs.txt.
# poe.ninja erlaubt diese Economy-Abfragen, bittet aber um wenige Anfragen. Neue Daten gibt es dort etwa stuendlich.
import csv, datetime, json, pathlib, sys, time, urllib.parse, urllib.request

HIER = pathlib.Path(__file__).resolve().parent
LIGA = "Conquerors of Wraeclast"
BASIS = "https://poe.ninja/poe2/api/economy"
TAUSCH = "Currency Fragments Abyss UncutGems LineageSupportGems Essences SoulCores Idols Runes Ritual Expedition Delirium Breach Verisium Forgemarks".split()
STASH = "UniqueTablets PrecursorTablets UniqueSanctumRelics UniqueWeapons UniqueArmours UniqueAccessories UniqueJewels UniqueFlasks UniqueCharms".split()


def hole(pfad, art):
    url = f"{BASIS}/{pfad}?" + urllib.parse.urlencode({"league": LIGA, "type": art})
    for versuch in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "poe2-farmplan/1.0 (hobby page, hourly)"}), timeout=30) as r:
                return json.load(r)
        except Exception as f:
            print("Versuch", versuch + 1, art, f); time.sleep(5)
    sys.exit(f"{art} nicht erreichbar, die alte Seite bleibt stehen")


neu, kurs = {}, None
for art in TAUSCH:
    r = hole("exchange/current/overview", art); namen = {i["id"]: i["name"] for i in r["items"]}
    if art == "Currency":
        kurs = r["core"]["rates"]["chaos"], r["core"]["rates"]["exalted"]
        assert r["core"]["primary"] == "divine", "poe.ninja rechnet nicht mehr in Divine"
    for x in r["lines"]:
        if x.get("primaryValue") and x["id"] in namen: neu.setdefault(namen[x["id"]], (round(x["primaryValue"], 5), round(x.get("volumePrimaryValue") or 0, 1)))
    time.sleep(0.5)
for art in STASH:
    r = hole("stash/current/item/overview", art)
    for x in r["lines"]:
        if x.get("primaryValue"): neu.setdefault(f"{x['name']} [{x.get('baseType')}] {x.get('variant') or ''}".strip(), (x["primaryValue"], x.get("listingCount") or 0))
    time.sleep(0.5)
assert len(neu) > 500 and 1 < kurs[0] < 10000, f"Unplausible Daten: {len(neu)} Preise, Kurs {kurs}"

# Was gerade niemand handelt, behaelt den letzten bekannten Preis.
datei, alt = HIER / "preise.csv", {}
if datei.exists():
    with open(datei, encoding="utf-8") as f: alt = {r["Name"]: (float(r["Div"]), float(r["Umsatz"])) for r in csv.DictReader(f, delimiter=";")}
fehlt = [n for n in alt if n not in neu]
with open(datei, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter=";"); w.writerow(["Name", "Div", "Umsatz"])
    for n, (p, u) in {**neu, **{n: alt[n] for n in fehlt}}.items(): w.writerow([n, p, u])
try:
    from zoneinfo import ZoneInfo
    jetzt = datetime.datetime.now(ZoneInfo("Europe/Berlin"))
except Exception:
    jetzt = datetime.datetime.now()
(HIER / "kurs.txt").write_text(f"{kurs[0]};{kurs[1]};{jetzt:%d.%m.%Y, %H:%M} Uhr", encoding="utf-8")
print(f"{len(neu)} Preise, {len(fehlt)} vom letzten Mal | 1 Div = {kurs[0]:.0f} Chaos = {kurs[1]:.0f} Exalted | {jetzt:%d.%m.%Y %H:%M}")
