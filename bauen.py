# Baut index.html. Aufruf: python bauen.py ZIELORDNER [--web]
# --web: fuer die oeffentliche Seite (ohne Google-Schriften, nicht in Suchmaschinen)
import html, json, pathlib, re, shutil, sys, unicodedata
from inhalt import *
from bilder import BILD

e = html.escape
OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
WEB = "--web" in sys.argv
BILDER = json.loads((HIER / "icons.json").read_text(encoding="utf-8"))      # Itemname -> kleines WebP-Bild

# ---------- Pruefung ----------
geprueft = set((HIER / "regex-geprueft.txt").read_text(encoding="utf-8").split("\n"))
rx_von = lambda m: m["rx_w"] + m["rx_t"] + [x for v in m.get("var", []) for x in v["rx"]] + m.get("mix", {}).get("rx", []) + m.get("tafel", {}).get("rx", [])
alle = [r for m in M for *_, r in rx_von(m)] + [r for *_, r in IDOLE["rx"]] + [x[5] for x in MISCHEN] + [x[4] for x in STASH]
for r in alle:
    assert r in geprueft, "Regex nicht geprueft: " + r
    assert len(r) <= 250, "Regex zu lang"
for m in M:
    t = [x[0] for x in rx_von(m)]
    assert len(t) == len(set(t)) and max(t) <= 5, m["id"] + ": Taste doppelt"
print("Regexe geprueft:", len(alle), "| laengste:", max(map(len, alle)), "| Icons:", len(BILDER))

ohne = [n for n in icons_noetig() if n not in BILDER]
if ohne: print("Ohne Icon, wird ausgelassen:", ohne)
ap = lambda n: n.replace("'", "’")
slug = lambda n: re.sub(r"[^a-z]+", "-", unicodedata.normalize("NFKD", n.lower()).encode("ascii", "ignore").decode())
_im = re.compile("(" + "|".join(map(re.escape, sorted(IM_TEXT, key=len, reverse=True))) + ")")


GENUTZT, TIPP_HTML = set(), {}                               # Icons und Tipps, die auf der Seite wirklich vorkommen


def ic(n, art=""):
    GENUTZT.add(n)
    return f'<span class="ic {art} i-{slug(n)}" aria-hidden="true"></span>'


def tx(s):
    """Text mit Icon vor jedem Itemnamen."""
    return "".join(f'<span class="it">{ic(t.replace("Orbs", "Orb"), "k")}{e(ap(t))}</span>' if t in IM_TEXT else e(ap(t)) for t in _im.split(s))


def knopf(kap, taste, text, regex, kopf=False):
    sicht = "Regex " + (re.sub(r"^(Waystones|Tablets),? ?", "", text) or "kopieren" if kopf else text)
    return f'<button type="button" data-n="{taste}" data-r="{e(regex)}" data-name="{e(kap)}, {e(text)}" aria-label="Regex kopieren: {e(kap)}, {e(text)}, Taste {taste}"><kbd>{taste}</kbd>{e(sicht)}</button>'


def knoepfe(kap, liste):
    return f'<div class="kn">{"".join(knopf(kap, *x) for x in liste)}</div>' if liste else ""


def kopfzeile(titel, kap, liste):
    """Ueberschrift, die Regex-Knoepfe stehen rechts daneben."""
    return f'<div class="kz{" zwei" if len(liste) > 1 else ""}"><h3>{e(titel)}</h3>{"".join(knopf(kap, *x, kopf=True) for x in liste)}</div>'


def slots(liste):
    """Die drei Plaetze fuer Tablets, wie im Spiel nebeneinander."""
    text = ", ".join(f"{n} {t.replace(' Tablet', '')}" for n, t in liste)
    return f'<span class="slots">{"".join(ic(t) * n for n, t in liste)}</span><b>{e(text)}</b>'


def wolke(n):
    """Bild zur Shroud: in der Wolke getoetet und draussen getoetet."""
    bild = lambda x: f'<svg viewBox="0 0 120 56" aria-hidden="true"><path d="M16 44c-9-1-12-10-5-15-3-9 7-16 15-12 5-9 20-9 25 0 9-4 18 4 14 12 7 5 4 14-5 15z" fill="#0a0708" stroke="#8a7690" stroke-width="2"/><path d="m{x} 20 9 10-9 10-9-10z" fill="#ffe14d"/></svg>'
    return f'''<div class="wolke"><div>{bild(38)}<b>In der Wolke getötet</b><span>{ic("Omen of the Liege", "k")}Omen of the Liege, {wert("Omen of the Liege") if P.get("Omen of the Liege", 0) * CHAOS >= 0.5 else "fast wertlos"}</span></div>
<div>{bild(98)}<b>Draußen getötet</b><span>{ic(n, "k")}Chance auf {e(n)}, {wert(n)}</span></div></div>'''


def tipp(kap, n):
    """Attribute fuer ein Item mit Tipp, sonst leer. Der Tipp selbst landet einmal unten auf der Seite."""
    d = TIPPS.get(f"{kap}:{n}") or TIPPS.get(n)
    if not d: return ""
    i = f"t-{kap}{slug(n)}" if f"{kap}:{n}" in TIPPS else f"t-{slug(n)}"
    if i not in TIPP_HTML:
        woher, achten, *bild = d
        TIPP_HTML[i] = f'''<h4>{ic(n, "k")}{e(ap(n))}</h4>{f"<p><b>Kommt von</b>{e(ap(woher))}</p>" if woher else ""}{"<p><b>Achte auf</b></p><ul>" + "".join(f"<li>{e(ap(x))}</li>" for x in achten) + "</ul>" if achten else ""}{wolke(n) if bild else ""}'''
    return f' tabindex="0" data-t aria-describedby="{i}"'


def posten(kap, n, klein="", preis=None):
    zahl = preis or (wert(n) if n not in ("Divine Orb", "Chaos Orb") else "")
    return f'<li{tipp(kap, n)}>{ic(n)}<span><b>{e(ap(n))}</b>{f"<small>{e(klein)}</small>" if klein else ""}</span><strong>{e(zahl)}</strong></li>'


def gruppe(titel, liste, spalten=1):
    return f'<div class="g{spalten}"><h3>{e(titel)}</h3><ul class="beute">{"".join(liste)}</ul></div>' if liste else ""


def loot(m):
    """Drei Gruppen: was fast immer kommt, was selten ist (ab 1 Div) und Uniques (ab 1 Div), jeweils das Teuerste zuerst."""
    k = m["id"]
    fest = [posten(k, n, z, p) for n, z, p in m["beute"]]
    schon = {b[0] for b in m["beute"]}
    mehr = [posten(k, n) for n in sorted((n for n in m["mehr"] if lohnt(n) and n in BILDER and n not in schon), key=lambda n: -P[n])]
    u = sorted(((unique(n), n) for n in m["uni"] if n in BILDER and unique(n) and unique(n)[1] >= AB), key=lambda x: -x[0][1])
    uni = [posten(k, n, x[0] + (f", {RITUAL_TYP[n]}" if k == "ritual" and n in RITUAL_TYP else ""), geld(x[1])) for x, n in u] + [posten(k, *x) for x in m.get("uni_fest", [])]
    breit = lambda l: 2 if len(l) > 8 else 1
    kern = gruppe("Das farmst du", fest)
    if m.get("werk"): kern = f'<div><h3>{e(m["werk"][0])}</h3><ol class="sch">{"".join(f"<li>{tx(x)}</li>" for x in m["werk"][1])}</ol><p class="info">{e(m["werk"][2])}</p></div>'
    if m.get("var"):
        teile = kern + gruppe("Selten, ab 1 Div", mehr, breit(mehr)) + gruppe("Uniques ab 1 Div", uni, breit(uni))
        zahl = 1 + (breit(mehr) if mehr else 0) + (breit(uni) if uni else 0)
        kern = ""
    else:                                                   # kurze Kapitel: der Kern steht oben in der Mitte
        teile, zahl = gruppe("Selten, ab 1 Div", mehr, 2 if uni else 3) + gruppe("Uniques ab 1 Div", uni, 1 if mehr else 3), 3
    info = f'<p class="info">{e(m["loot_info"])}</p>' if m.get("loot_info") else ""
    return kern, (f'<div class="loot s{zahl}">{teile}</div>' if teile else "") + info


def tablet(t, kap=""):
    anzahl, name, muss, gut, *rest = t
    anders, preis = (list(rest) + ["", ""])[:2]
    if not preis and name in ("Freedom of Faith", "Wraeclast Besieged", "Unforeseen Consequences"): preis = ("ab " if name == "Wraeclast Besieged" else "") + geld(unique(name)[1])
    mod = lambda x: f'<mark>{e(x)}</mark>' if x == RARES or "additional Rare Monsters" in x else e(x)
    return f'''<li{tipp(kap, name)}>{ic(name)}<div><h4>{f"{anzahl}× " if anzahl else ""}<b>{e(anders or name)}</b>{f"<em>{e(preis)}</em>" if preis else ""}</h4>{"".join(f"<p>{mod(x)}</p>" for x in muss)}{f'<p class="gut">Gut dazu: {", ".join(map(mod, gut))}</p>' if gut else ""}</div></li>'''


def balken(titel, wert_, anteil, alt=False):
    """Ein Balken, beide Karten nutzen denselben Massstab."""
    b = f'<i{" class=alt" if alt else ""} style="width:{max(anteil * 100, 1.2):.1f}%"></i>' if anteil else ""
    return f'<div class="bal"><span>{e(titel)}</span><b>{e(wert_)}</b>{f"<div>{b}</div>" if b else ""}</div>'


def rares(immer, dazu, vielleicht):
    text = f"{immer + dazu} Rares" + (f", mit dem Rares-Mod auf beiden bis {immer + dazu + vielleicht}" if vielleicht else "")
    return f'<div class="rar" role="img" aria-label="Pro stabiler Breach: {text}"><span>Pro stabiler Breach</span><b>{text}</b><div>{"<i></i>" * (immer + dazu)}{"<i class=off></i>" * vielleicht}</div></div>'


def varianten(m):
    hk, hg = max(v["kosten"] for v in m["var"]), max(v["gew"] or 0 for v in m["var"])
    aus = ""
    for v in m["var"]:
        kn = "".join(re.sub(r"</kbd>.*?</button>", f'</kbd>{"Waystone" if x[1].startswith("Way") else "Tablet"}-Regex</button>', knopf(m["name"], *x)) for x in v["rx"])
        aus += f'''<div class="var"><div class="vk"><h4><em>{e(v["name"])}</em>{e(v["titel"])}</h4>{kn}</div>
{balken("Einsatz für 10 Maps", v["einsatz"], v["kosten"] / hk, v.get("kosten_alt"))}{balken("Gewinn pro Stunde" if v["gew"] else "Gewinn", v["gewinn"], v["gew"] / hg if v["gew"] else 0, v.get("alt"))}<p class="wo">{e(v["woher"])}</p>
{rares(*v["rares"]) if v.get("rares") else ""}<ul class="tabs">{"".join(tablet(x, m["id"]) for x in v["tabs"])}</ul>{f'<p class="info">{e(v["info"])}</p>' if v.get("info") else ""}</div>'''
    return f'<div class="vars">{aus}</div>'


def ablauf(d):
    return f'''<h3>So geht’s schnell</h3><ol class="sch">{"".join(f"<li>{tx(x)}</li>" for x in d["so"])}</ol>
<p class="acht"><b>{e(d.get("achtung_titel", "Achtung"))}</b>{tx(d["achtung"])}</p>{f'<p class="atl"><b>{e(d["neben"][0])}</b>{e(ap(d["neben"][1]))}</p>' if d.get("neben") else ""}'''


def auswahl(w, wo=""):
    """Ein Atlas-Punkt mit Auswahl: alle Nummern als Felder, die richtige ist gefuellt."""
    name, von, opt = w
    felder = lambda nr: f'<span role="img" aria-label="Auswahl {nr} von {von}">{"".join(f"<i{' class=an' if i == nr else ''}>{i}</i>" for i in range(1, von + 1))}</span>'
    return f'<li><h4>{e(ap(name))}{f"<small>{e(wo)}</small>" if wo else ""}</h4>' + "".join(f'<div class="op">{felder(nr)}<p>{f"<em>{e(wann)}</em> " if wann else ""}{e(ap(text))}</p></div>' for nr, text, wann in opt) + "</li>"


def atlas(d):
    """So wird der Atlas fuer diese Mechanik geskillt: Auswahl und Reihenfolge."""
    a = d["atlas"]
    nr = {n: "/".join(str(o[0]) for o in (opt if opt[0][2] else opt[:1])) for n, _, opt in a["wahl"]}      # zwei Nummern nur bei guenstig/teuer
    punkt = lambda n: f'<b>{e(ap(n))}<i>{nr[n]}</i></b>' if n in nr else f"<span>{e(ap(n))}</span>"
    weg = "".join(f'<li><span class="lab">{e(t)}</span><p>{"<s aria-hidden=true>›</s>".join(map(punkt, l))}</p></li>' for t, l in a["weg"])
    unten = [f"<b>Atlas-Master</b> {e(ap(a['master']))}"] if a.get("master") else []
    unten += [e(ap(a["info"]))] if a.get("info") else []
    unten += ['Alles andere steht im <a href="#baum">Haupt-Baum</a>.']
    return f'''<div class="mix atlas"><h3>Atlas: {f"{e(a['baum'])}, {a['punkte']} Punkte" if a.get("baum") else "Punkte im Haupt-Baum"}</h3>
<ul class="aw">{"".join(map(auswahl, a["wahl"]))}{"".join(auswahl(w, "im Haupt-Baum") for w in a["haupt"])}</ul>{f'<h4 class="at">In dieser Reihenfolge</h4><ul class="weg">{weg}</ul>' if weg else ""}<div class="au">{"".join(f"<p>{x}</p>" for x in unten)}</div></div>'''


def mischung(m):
    x = m["mix"]
    return f'''<div class="mix"><h3>{e(x["titel"])}</h3>
<div class="mi"><div><span class="lab">Normale Map</span>{slots(x["normal"])}</div><div><span class="lab">Nebel-Gebiet</span>{slots(x["nebel"])}</div>
<ul><li>{ic("Waystone", "k")}<span>{e(x["stein"])}</span></li>{"".join(f"<li>{ic(n, 'k')}<span>{e(t)}</span></li>" for n, t in x["mods"])}</ul>{knoepfe(x["titel"], x["rx"])}</div></div>'''


def wahl(w):
    return f'<div class="mix"><h3>{e(w["titel"])}</h3><div class="wa">' + "".join(f'<div><span class="lab">{e(a)}</span><b>{e(b)}</b><p>{e(c)}</p></div>' for a, b, c in w["karten"]) + f'</div><p class="info">{e(w["info"])}</p></div>'


def zeile(typ, i, z):
    """Eine Zeile der Tafel: Mods links, Preis und Live-Preis rechts. Der Tipp landet wie bei den Items unten auf der Seite."""
    kennung = f"t-tafel-{slug(typ)}-{i}"
    TIPP_HTML[kennung] = f'<h4>{ic(typ, "k")}{e(ap(z["mods"][0]))}</h4><ul>{"".join(f"<li>{e(ap(x))}</li>" for x in z["tipp"])}</ul><p class="r"><kbd>R</kbd> öffnet den Live-Preis</p>'
    erster, *rest = z["mods"]
    wann, _, zahl = z["preis"].partition(": ") if z["alt"] else ("", "", z["preis"])
    preis = f'<strong class="alt"><small>{e(wann)}</small>{e(zahl)}</strong>' if z["alt"] else f'<strong{"" if zahl else " class=leer"}>{e(zahl or "Preis offen")}</strong>'
    kopf = f"<mark>{e(erster)}</mark>" if not z.get("uni") else f"<b>{e(ap(erster))}</b>"
    return f'''<li tabindex="0" data-t aria-describedby="{kennung}"><div>{ic(erster, "k") if z.get("uni") else ""}<p>{kopf}</p>{"".join(f"<p><i>+</i> {e(x)}</p>" for x in rest)}{f"<small>Noch besser mit {e(z['gut'])}</small>" if z["gut"] else ""}</div><div class="pr">{preis}<a href="{e(z["link"])}" target="_blank" rel="noopener" data-live tabindex="-1">Live-Preis</a></div></li>'''


def tafel(d):
    """Gesuchte Mods pro Tablet-Sorte: oben mit Preis, darunter ohne verlaesslichen Preis, zum Schluss alles unter der Grenze."""
    def karte(typ, zeilen, titel=""):
        return f'<li class="ka"><h4>{ic(typ)}{e(titel or typ)}</h4><ul>{"".join(zeile(typ, f"u{i}" if titel else i, z) for i, z in enumerate(zeilen))}</ul></li>'
    mit_link = lambda typ, l: [dict(z, link=handel(typ, z["suche"])) for z in l]
    uni = sorted((n for n in T_UNI if n in BILDER and unique(n) and unique(n)[1] * CHAOS >= AB_T_CHAOS), key=lambda n: -unique(n)[1])
    uni = [dict(mods=[n], preis=geld(unique(n)[1]), alt=False, gut="", tipp=T_UNI[n], link=handel(name=n), uni=True) for n in uni]
    klein = "".join(f'<li>{ic(t, "k")}<span><b>{e(t.replace(" Tablet", ""))}</b> {e(x)}</span><b>{c} Chaos</b></li>' for t, x, c in d["klein"])
    titel, mod, text, dazu = d["jede"]
    return f'''<div class="tafel"><div class="tk"><div><h3>{e(d["titel"])}</h3><p>{e(d["text"])}</p></div><div class="kn">{"".join(knopf("Tablets farmen", *x) for x in d["rx"])}</div></div>
<h3 class="tz">Preis bekannt <small>vom {MESS_STAND}, Uniques laut poe.ninja</small></h3><ul class="kas">{"".join(karte(t, mit_link(t, l)) for t, l in d["jetzt"])}{karte("Irradiated Tablet", uni, "Unique Tablets") if uni else ""}</ul>
<div class="jede"><b>{e(titel)}: <mark>{e(mod)}</mark></b><p>{e(text)}</p><p>{e(dazu)}</p></div>
<h3 class="tz">Gesucht, aber noch ohne sicheren Preis <small>gestrichelt: Preis aus einer alten Liga, heute kann er ganz anders sein</small></h3><ul class="kas">{"".join(karte(t, mit_link(t, l)) for t, l in d["offen"])}</ul>
<h3 class="tz">Unter {AB_T_CHAOS} Chaos <small>selbst benutzen oder drei gegen ein neues tauschen</small></h3><ul class="klein">{klein}</ul></div>'''


def sektion(m):
    kern, selten = loot(m)
    return f'''<section class="band mech" data-kap="{e(m["name"])}" id="{m["id"]}" style="--f:{m["farbe"]};--a:{m["akzent"]}">
<header><h2>{e(m["name"])}</h2><p><strong>{e(m["gewinn"])}</strong><span>{e(m["woher"])}</span></p><p><strong>{e(m["einsatz"])}</strong><span>Einsatz</span></p></header>
{tafel(m["tafel"]) if m.get("tafel") else ""}<div class="plan{"" if m.get("var") else " kurz"}">{"" if m.get("var") else "<div>"}<div class="stein">{kopfzeile("Waystone", m["name"], m["rx_w"])}<ul class="tabs"><li>{ic("Waystone")}<div>{"".join(f"<p>{e(x)}</p>" for x in m["stein"])}</div></li></ul></div>
<div class="tab">{kopfzeile("Tablets", m["name"], m["rx_t"])}{varianten(m) if m.get("var") else f'<ul class="tabs">{"".join(tablet(x, m["id"]) for x in m["tabs"])}</ul>'}{f'<p class="info">{e(m["tab_info"])}</p>' if m.get("tab_info") else ""}</div>{"" if m.get("var") else "</div>"}
{kern}<div class="abl">{ablauf(m)}</div></div>
{atlas(m)}
{selten}
{mischung(m) if m.get("mix") else ""}{wahl(m["wahl"]) if m.get("wahl") else ""}</section>'''


def idole(d):
    return f'''<section class="band mech" data-kap="{e(d["name"])}" id="{d["id"]}" style="--f:{d["farbe"]};--a:{d["akzent"]}">
<header><h2>{e(d["name"])}</h2></header>
<div class="drei">{"".join(gruppe(t, [posten("idole", n) for n in sorted((n for n in b if lohnt(n) and n in BILDER), key=lambda n: -P[n])]) for t, b in d["gruppen"])}<div>{ablauf(d)}{knoepfe(d["name"], d["rx"])}</div></div>
{atlas(d)}</section>'''


mischen = "".join(f'''<li><h4>{e(n)}</h4><div><span class="lab">Normale Map</span>{slots(a)}</div><div><span class="lab">Nebel-Gebiet</span>{slots(b)}</div><p>{ic("Waystone", "k")}<span>{e(w)}</span></p>{f'<div class="kn">{knopf("Mischen", t, "Waystones " + n, r, True)}</div>'}</li>''' for n, a, b, w, t, r in MISCHEN)
stash = "".join(f'<li>{ic(bild)}<div><h4>{e(n)}</h4><p>{e(x)}</p>{knoepfe("Aufräumen", [(t, n.replace("Alle", "alle"), r)])}</div></li>' for t, n, bild, x, r in STASH)
grund = "".join(f'<li>{ic(b)}<div><h4>{e(t)}</h4><p>{e(x)}</p></div></li>' for b, t, x in GRUND)
kapitel = "".join(map(sektion, M)) + idole(IDOLE)
haupt = "".join(f'<h3>{e(t)}</h3><ul class="aw">{"".join(map(auswahl, l))}</ul>' for t, l in HAUPT)
assert GENUTZT <= set(BILDER), f"Icon fehlt: {GENUTZT - set(BILDER)}"
NAV = [("start", "Start")] + [(m["id"], {"tablets": "Tablets", "temple": "Temple"}.get(m["id"], m["name"])) for m in M] + [("idole", "Idole"), ("baum", "Atlas"), ("info", "Info")]
RAND = {"Abyss": "#4fd08f", "Breach": "#e873b8", "Delirium": "#cfdcf5", "Ritual": "#f0604f", "Irradiated": "#c9a86a", "Overseer": "#ff9a5c", "Temple": "#ffd36b", "Expedition": "#8fd8ff"}

CSS = '''
:root{color-scheme:dark;--bg:#1d1416;--ink:#f6ebe0;--leise:#e0d2c6;--bein:#eadccb;--tinte:#22130f;--blut:#a81c27}
*{box-sizing:border-box;min-width:0}html{scroll-padding-top:44px}
body{margin:0;background:var(--bg);color:var(--ink);font:18px/1.4 "Alegreya Sans",Candara,"Segoe UI",sans-serif;overflow-x:clip}
h1,h2,.tri strong{font-family:"Grenze Gotisch","Grenze",Georgia,serif;font-weight:700;line-height:1.04;margin:0;text-wrap:balance}
h1{font-size:clamp(30px,3.6vw,44px)}h2{font-size:clamp(44px,5.4vw,64px)}
h3{font-size:22px;line-height:1.2;margin:0 0 12px;font-weight:800}h4{font-size:19px;line-height:1.2;margin:0;font-weight:800}
p{margin:0}a{color:inherit}ul,ol{margin:0;padding:0;list-style:none}
.band{padding-block:clamp(28px,3.4vw,46px);padding-inline:max(5vw,16px,calc((100vw - 1280px)/2))}
.kopf{padding-block:22px}.kopf p{margin-top:6px;color:var(--leise)}
.tri{display:grid;grid-template-columns:repeat(5,minmax(0,1fr))}.tri a{position:relative;display:block;height:clamp(200px,16.5vw,240px);overflow:hidden;text-decoration:none}
.tri svg{position:absolute;inset:0;width:100%;height:calc(100% - 70px)}.tri div{position:absolute;inset:auto 0 0;min-height:88px;padding:8px 14px 10px;background:var(--f);color:#fff;line-height:1.25}
.tri strong{display:block;font-size:27px}.tri b{display:block;font-size:18px}.tri span{font-size:15px}
.tri a:focus-visible{outline-offset:-3px;z-index:1}.tri a:focus-visible div,.tri a:hover div{background:#fff;color:#1d1416}
nav{position:sticky;top:0;z-index:5;display:flex;padding:0 max(5vw,16px,calc((100vw - 1280px)/2));background:var(--bein);overflow-x:auto;scrollbar-width:none}nav a:first-child{margin-left:-9px}nav a{flex:none;color:var(--tinte);font-weight:700;font-size:16px;text-decoration:none;padding:11px 9px;min-height:44px}nav a:hover{text-decoration:underline}nav a[aria-current]{background:var(--blut);color:#fff}
.ic{display:inline-block;flex:none;width:56px;height:56px;background:#0f0b0c center/86% auto no-repeat;background-size:contain;background-origin:content-box;padding:3px;border:2px solid #6b5a45}
.ic.k{width:28px;height:28px;padding:1px;border-width:1px}
.it{white-space:nowrap;font-weight:700}.it .ic{vertical-align:-8px;margin-right:5px}
.mech{background:var(--f)}.mech header{display:flex;flex-wrap:wrap;align-items:end;gap:10px 44px;margin-bottom:22px}.mech header p{line-height:1.2;padding-bottom:5px}.mech header strong{display:block;font-size:24px;font-weight:800;color:var(--a)}.mech header p+p strong{color:var(--ink)}.mech header span{color:var(--leise);font-size:16px}
.drei{display:grid;gap:28px 40px;grid-template-columns:repeat(3,minmax(0,1fr))}
.plan{display:grid;gap:20px 40px;grid-template-columns:minmax(0,2.15fr) minmax(0,1fr);grid-template-rows:auto 1fr}.plan .abl{grid-column:2;grid-row:1/3}.plan.kurz{grid-template-columns:repeat(3,minmax(0,1fr));grid-template-rows:auto}.plan.kurz .abl{grid-column:3;grid-row:1}.plan.kurz .tab{margin-top:20px}
.vars{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}.var{background:#00000038;padding:14px 16px 16px;display:flex;flex-direction:column}.var .tabs{margin-top:12px}
.vk{display:flex;flex-wrap:wrap;gap:8px;align-items:flex-start;justify-content:space-between;margin-bottom:12px}.vk h4{font-size:20px;flex:1 1 180px}.vk h4 em{display:block;font-style:normal;color:var(--a);font-size:24px}.vk button{min-height:40px;font-size:16px;padding:0 11px 0 6px;gap:7px}
.bal{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:3px 12px;align-items:baseline;margin-bottom:9px;line-height:1.2}.bal>span,.rar>span,.wo{color:var(--leise);font-size:16px}.bal>b,.rar>b{font-size:20px;font-weight:800;text-align:right}.bal>div{grid-column:1/-1;height:12px;background:#0000004d}.bal i{display:block;height:100%;background:var(--a);border-radius:0 4px 4px 0}.bal i.alt{background:repeating-linear-gradient(135deg,var(--a) 0 5px,transparent 5px 9px)}
.rar{display:grid;grid-template-columns:minmax(0,1fr);gap:3px;margin-top:10px;line-height:1.2}.rar>b{text-align:left;font-size:18px}.rar>div{display:flex;flex-wrap:wrap;gap:9px;padding:5px 3px 3px}.rar i{width:14px;height:14px;transform:rotate(45deg);background:#ffe14d}.rar i.off{background:none;border:2px solid #ffe14d}
mark{background:#22130f;color:#ffe14d;padding:1px 6px 2px;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.loot{display:grid;gap:26px 40px;margin-top:30px;padding-top:24px;border-top:2px solid #ffffff2e}.loot.s4{grid-template-columns:repeat(4,minmax(0,1fr));column-gap:30px}.loot.s3{grid-template-columns:repeat(3,minmax(0,1fr))}.loot.s2{grid-template-columns:repeat(2,minmax(0,1fr))}.g2{grid-column:span 2}.g3{grid-column:1/-1}.g2 .beute{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));column-gap:30px}.g3 .beute{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));column-gap:40px}
[data-t]{cursor:help;scroll-margin:70px}[data-t] span>b,[data-t] h4>b{text-decoration:underline dotted 2px;text-underline-offset:4px;text-decoration-color:var(--a)}.tabs [data-t] h4>b{text-decoration-color:#22130f}[data-t].an{background:#ffffff1f}.tabs [data-t].an{background:#e6d8c7}[data-t]:focus-visible{outline-offset:1px}.tabs [data-t]:focus-visible{outline:0;background:#fff;box-shadow:none}
#tipp{position:fixed;z-index:8;width:min(400px,calc(100vw - 16px));max-height:calc(100vh - 16px);overflow:auto;background:#120c0d;color:var(--ink);border:2px solid #e6d8c7;padding:13px 16px 15px;font-size:17px;line-height:1.3;box-shadow:0 8px 30px #000c}#tipp h4{display:flex;gap:9px;align-items:center;margin-bottom:8px}#tipp p{margin-top:7px}#tipp p b{display:block;color:#ffd36b;font-size:16px}#tipp ul{display:grid;gap:5px}#tipp ul li{position:relative;padding-left:16px}#tipp ul li::before{content:"";position:absolute;left:1px;top:.5em;width:7px;height:7px;background:#ffd36b;transform:rotate(45deg)}
.wolke{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin-top:12px}.wolke>div{background:#2a2023;padding:8px 10px 10px}.wolke svg{display:block;width:100%;height:56px}.wolke b{display:block;margin:4px 0}.wolke span:not(.ic){display:flex;gap:8px;align-items:center;font-size:16px;line-height:1.2}
.plan:not(.kurz) .stein li div{display:flex;flex-wrap:wrap;gap:2px 26px}.plan:not(.kurz) .kz.zwei h3{flex-basis:auto}.tabs em{white-space:nowrap}.leg{margin-top:18px}.leg b{text-decoration:underline dotted 2px;text-underline-offset:4px}
.tabs{display:grid;gap:8px}.tabs li{display:flex;gap:14px;align-items:center;background:#cbb9a5;color:#22130f;padding:12px 16px 15px 12px;clip-path:polygon(0 9px,2.5% 0,97.5% 0,100% 9px,100% calc(100% - 8px),98% 100%,2% 100%,0 calc(100% - 8px));box-shadow:inset 0 -6px #a08c78,inset 0 4px #e6d8c7}
.tabs p{font-weight:700;line-height:1.25;margin-top:3px}.tabs .gut{font-weight:500;font-size:16px}.tabs em{font-style:normal;font-weight:500;margin-left:8px;font-size:16px}
.kz{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:10px}.kz h3{margin:0;flex:1 0 auto}.kz button{min-height:40px;font-size:16px;padding:0 11px 0 6px;gap:7px}.kz.zwei h3{flex-basis:100%}.tabs+.kz,.info+.kz{margin-top:20px}.info{color:var(--leise);margin-top:10px;font-size:17px}
.beute li{display:grid;grid-template-columns:44px minmax(0,1fr) auto;gap:12px;align-items:center;padding:5px 0;min-height:55px;line-height:1.15;border-top:1px solid #ffffff26}.beute .ic{width:44px;height:44px}.beute small{display:block;font-size:16px;font-weight:500;color:var(--leise)}.beute strong{font-size:19px;font-weight:800;color:var(--a);white-space:nowrap;font-variant-numeric:tabular-nums}
.sch{counter-reset:s}.sch li{counter-increment:s;position:relative;padding-left:42px;margin-bottom:12px;min-height:30px}.sch li::before{content:counter(s);position:absolute;left:0;top:-1px;width:29px;height:29px;display:grid;place-items:center;background:var(--a);color:#1d1416;font-weight:800}
.acht b,.atl b{display:block;font-weight:800}.acht{background:var(--a);color:#1d1416;padding:11px 16px 13px;margin-top:16px;font-weight:500}.atl{margin-top:12px;padding:0 16px}.atl b{color:var(--a)}
.kn{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}button{display:flex;gap:9px;align-items:center;min-height:44px;padding:0 14px 0 8px;border:0;background:var(--a,var(--blut));color:#1d1416;font:800 17px/1.1 "Alegreya Sans","Segoe UI",sans-serif;cursor:pointer;text-align:left}button:hover{filter:brightness(1.1)}
kbd{display:inline-grid;flex:none;place-items:center;width:28px;height:28px;background:#1d1416;color:#fff;font:700 15px/1 "Fira Mono",Consolas,monospace}
:focus-visible{outline:3px solid #fff;outline-offset:3px}
.mix{background:#00000038;padding:18px 20px 20px;margin-top:26px}.mi{display:grid;grid-template-columns:auto auto minmax(0,1fr) auto;gap:14px 34px;align-items:center}.mi .kn{margin:0;flex-direction:column}.mi li{display:flex;gap:10px;align-items:center;margin:5px 0;line-height:1.25}
.at{margin:0 0 10px}.aw+.at{margin-top:22px}.aw{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px 28px}.aw h4 small{font-size:16px;font-weight:500;color:var(--leise);margin-left:8px}.aw li{border-top:1px solid #ffffff2e;padding-top:9px}.op{display:flex;gap:11px;align-items:flex-start;margin-top:7px;line-height:1.2}.op>span{display:flex;flex:none;flex-wrap:wrap;gap:3px;max-width:115px}.op i,.weg i{font-variant-numeric:lining-nums}.op i{display:grid;place-items:center;width:26px;height:30px;border:1px solid #ffffff4d;color:var(--leise);font:500 16px/1 "Alegreya Sans","Segoe UI",sans-serif}.op i.an{background:var(--a,var(--blut));border-color:transparent;color:#1d1416;font-size:21px;font-weight:800}.op p{padding-top:4px}.op em{display:block;font-style:normal;font-weight:800;color:var(--a,var(--blut))}
.weg{display:grid;gap:9px}.weg li{display:grid;grid-template-columns:210px minmax(0,1fr);gap:2px 24px;line-height:1.35}.weg .lab{margin:0}.weg b{color:var(--a)}.weg b i{display:inline-block;margin-left:5px;padding:0 6px;background:var(--a);color:#1d1416;font-style:normal;line-height:1.2}.weg s{text-decoration:none;color:var(--leise);margin:0 7px}.au{display:grid;gap:5px;margin-top:16px}.au b{color:var(--a)}
.bein .aw{margin-bottom:28px}.bein .aw li{border-color:#22130f40}.bein .op i{border-color:#22130f66;color:#5b463b}.bein .op i.an{color:#fff}.leg .op{display:inline-flex;vertical-align:-9px;margin:0 6px 0 0}
.lab{display:block;color:var(--leise);font-size:16px;margin-bottom:5px}.slots{display:flex;gap:5px;margin-bottom:4px}.slots .ic{width:50px;height:50px}
.wa{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px 34px}.wa b{font-size:22px;line-height:1.2;color:var(--a)}
.bein{background:var(--bein);color:var(--tinte)}.bein button{background:var(--blut);color:#fff}.bein :focus-visible,nav :focus-visible{outline-color:#22130f}nav :focus-visible{outline-offset:-3px}.bein h2{font-size:clamp(36px,4.6vw,52px);margin-bottom:20px}.bein .lab{color:#5b463b}
.fakt{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px 40px}.fakt.zwei{grid-template-columns:repeat(2,minmax(0,1fr))}.fakt li{display:flex;gap:14px;align-items:flex-start;line-height:1.3}
.mis li{display:grid;grid-template-columns:minmax(0,.8fr) 172px 172px minmax(0,1.2fr) minmax(0,1.1fr);gap:14px 26px;align-items:center;padding:14px 0;border-top:1px solid #22130f40}.mis p{display:flex;gap:10px;align-items:center;line-height:1.25}.mis .kn{margin:0}.mis+p{margin:6px 0 34px}
.tast{display:flex;flex-wrap:wrap;gap:8px 30px;margin-top:24px}.tast div{display:flex;gap:9px;align-items:center}.tast span{display:flex;gap:4px}
.tafel{margin-bottom:34px}.tk{display:flex;flex-wrap:wrap;gap:10px 30px;align-items:end;justify-content:space-between}.tk h3{font-size:28px;margin:0 0 2px}.tk .kn{margin:0}.tk p{color:var(--leise)}
.tz{margin:24px 0 10px}.tz small{font-size:16px;font-weight:500;color:var(--leise);margin-left:8px}
.kas{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}.ka{background:#00000045;padding:12px 14px 6px}.ka h4{display:flex;gap:12px;align-items:center;font-size:23px;margin-bottom:10px}.ka h4 .ic{width:46px;height:46px}
.ka li{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:4px 14px;padding:10px 0 9px;border-top:1px solid #ffffff2e;line-height:1.3}.ka li p{font-weight:700}.ka li p+p{margin-top:4px}.ka li i{font-style:normal;color:var(--a);font-weight:800}.ka small{display:block;margin-top:5px;font-size:16px;line-height:1.2;color:var(--leise)}.ka li div:first-child:has(.ic){display:flex;gap:10px;align-items:center}
.ka [data-t] mark,.ka [data-t] p b{text-decoration:underline dotted 2px;text-underline-offset:4px;text-decoration-color:var(--a)}
.pr{text-align:right}.pr strong{display:block;font-size:24px;line-height:1.1;font-weight:800;color:var(--a);white-space:nowrap}.pr strong.alt{font-size:16px;line-height:1.2;font-weight:700;color:var(--ink);border:2px dashed var(--leise);padding:3px 8px 5px}.pr strong.alt small{margin:0;font-size:15px;font-weight:500}.pr strong.leer{font-size:17px;font-weight:500;color:var(--leise)}.pr a{display:inline-block;padding:6px 0 4px;font-size:16px;white-space:nowrap}
.jede{margin-top:16px;padding:12px 16px 14px;background:#00000045;border-left:6px solid #ffe14d}.jede>b{font-size:20px}.jede p{margin-top:5px}.klein{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0 30px}.klein li{display:grid;grid-template-columns:28px minmax(0,1fr) auto;gap:10px;align-items:center;padding:7px 0;border-top:1px solid #ffffff26;line-height:1.2}.klein b{white-space:nowrap}
#tipp p.r{color:var(--leise);font-size:16px}#tipp p.r kbd{background:#ecd6b4;color:#1d1416;width:24px;height:24px;margin-right:4px}
.fuss{padding-block:20px;font-size:16px;color:var(--leise)}
#meld{position:fixed;left:50%;bottom:20px;transform:translateX(-50%);background:#fff;color:#1d1416;font-weight:800;padding:12px 20px;width:max-content;max-width:calc(100vw - 32px);z-index:9;box-shadow:0 4px 24px #000a;overflow-wrap:anywhere}#meld:empty{display:none}
@media(max-width:1120px){.kas,.klein{grid-template-columns:repeat(2,minmax(0,1fr))}.drei,.loot.s3,.loot.s4{grid-template-columns:repeat(2,minmax(0,1fr))}.drei>:last-child{grid-column:1/-1}.plan{grid-template-columns:minmax(0,1fr);grid-template-rows:none}.plan .abl{grid-column:auto;grid-row:auto}.plan.kurz{grid-template-columns:repeat(2,minmax(0,1fr))}.plan.kurz .abl{grid-column:1/-1;grid-row:auto}.loot.s2 .g2{grid-column:1/-1}.g3 .beute{grid-template-columns:repeat(2,minmax(0,1fr))}.mi{grid-template-columns:auto minmax(0,1fr)}.mi ul{grid-column:1/-1}.mi .kn{grid-column:1/-1;flex-direction:row}.mis li{grid-template-columns:172px minmax(0,1fr)}.mis h4,.mis p,.mis .kn{grid-column:1/-1}.aw{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:900px){.tri{grid-template-columns:repeat(2,minmax(0,1fr))}.tri a{height:210px}.fakt,.fakt.zwei{grid-template-columns:minmax(0,1fr)}.aw{grid-template-columns:repeat(2,minmax(0,1fr))}.weg li{grid-template-columns:minmax(0,1fr)}}
@media(max-width:700px){.kas,.klein{grid-template-columns:minmax(0,1fr)}.tk .kn{width:100%}.drei,.wa,.vars,.loot.s2,.loot.s3,.loot.s4,.plan.kurz,.g2 .beute,.g3 .beute,.aw{grid-template-columns:minmax(0,1fr)}.g2,.drei>:last-child{grid-column:auto}.mix{padding:16px 14px}.mi,.mis li{gap:14px 20px}.mi>div:nth-child(2) .slots,.slots{gap:3px}.slots .ic{width:44px;height:44px}.mis li{grid-template-columns:auto minmax(0,1fr)}.mech header{gap:8px 28px}.mech header h2{width:100%}}
'''
CSS += "".join(f'.i-{slug(n)}{{background-image:url(data:image/webp;base64,{b})}}' for n, b in BILDER.items() if n in GENUTZT)
CSS += "\n" + "".join(f'.i-{slug(n + " Tablet")}{{border-color:{f}}}' for n, f in RAND.items())

JS = '''{
const meld=document.getElementById('meld');let uhr;
const sag=(t,ms=2600)=>{meld.textContent=t;clearTimeout(uhr);uhr=setTimeout(()=>meld.textContent='',ms)};
const alt2=t=>{const f=document.createElement('textarea');f.value=t;f.style.position='fixed';f.style.opacity=0;document.body.append(f);f.select();let ok=false;try{ok=document.execCommand('copy')}catch{}f.remove();return ok};
const kopiere=async b=>{const t=b.dataset.r;let ok=true;try{await navigator.clipboard.writeText(t)}catch{ok=alt2(t);b.focus({preventScroll:true})}
ok?sag('Kopiert: '+b.dataset.name):sag('Bitte selbst kopieren: '+t,20000)};
document.querySelectorAll('button[data-n]').forEach(b=>b.addEventListener('click',()=>kopiere(b)));
const kap=[...document.querySelectorAll('[data-kap]')],nav=document.querySelector('nav');
const jetzt=()=>{let a=-1;kap.forEach((k,i)=>{if(k.getBoundingClientRect().top<Math.min(200,innerHeight*.4))a=i});
if(scrollY>0&&innerHeight+scrollY>=document.documentElement.scrollHeight-4)a=kap.length-1;return a};
let alt=-2;const zeige=()=>{const a=jetzt();if(a===alt)return;alt=a;nav.querySelectorAll('a').forEach(l=>{const an=a>=0&&l.hash==='#'+kap[a].id;if(an){l.setAttribute('aria-current','true');nav.scrollLeft=l.offsetLeft-nav.clientWidth/2+l.offsetWidth/2}else l.removeAttribute('aria-current')})};
addEventListener('scroll',zeige,{passive:true});addEventListener('resize',zeige);zeige();
const geh=i=>{const k=kap[Math.max(0,Math.min(kap.length-1,i))];k.scrollIntoView();zeige();sag(k.dataset.kap)};
const tipp=document.getElementById('tipp');let auf=null,weg=0,mx=0,my=0;
const zu=()=>{clearTimeout(weg);weg=0;tipp.hidden=true;if(auf)auf.classList.remove('an');auf=null};
const stell=()=>{if(!auf)return;const r=auf.getBoundingClientRect(),b=document.documentElement.clientWidth,h=innerHeight;if(r.bottom<44||r.top>h)return zu();
const w=tipp.offsetWidth,k=tipp.offsetHeight;let x=Math.max(8,Math.min(r.left,b-w-8)),y=r.bottom+8;
if(y+k>h-8){y=r.top-k-8;if(y<8){y=Math.max(8,h-k-8);if(r.right+w+16<b)x=r.right+8;else if(r.left-w-8>8)x=r.left-w-8}}tipp.style.left=x+'px';tipp.style.top=y+'px'};
const zeig=el=>{clearTimeout(weg);weg=0;if(auf===el)return;zu();auf=el;el.classList.add('an');tipp.innerHTML=document.getElementById(el.getAttribute('aria-describedby')).innerHTML;tipp.hidden=false;tipp.scrollTop=0;stell()};
document.addEventListener('pointermove',ev=>{if(ev.pointerType==='touch'||(ev.clientX===mx&&ev.clientY===my))return;mx=ev.clientX;my=ev.clientY;const el=ev.target.closest('[data-t]');
if(el)zeig(el);else if(ev.target.closest('#tipp'))clearTimeout(weg),weg=0;else if(auf&&auf!==document.activeElement&&!weg)weg=setTimeout(()=>{weg=0;zu()},160)});
document.addEventListener('focusin',ev=>{const el=ev.target.closest('[data-t]');el?zeig(el):zu()});
document.addEventListener('click',ev=>{const el=ev.target.closest('[data-t]');if(el)zeig(el);else if(!ev.target.closest('#tipp'))zu()});
addEventListener('scroll',stell,{passive:true});addEventListener('resize',stell);
const blaetter=v=>{const o=document.activeElement.closest('[data-t]')||document.activeElement,r=o.matches('[data-t]')&&o.getBoundingClientRect(),da=r&&r.bottom>44&&r.top<innerHeight,k=da?o.closest('[data-kap]'):kap[Math.max(0,jetzt())],l=[...k.querySelectorAll('[data-t]')];
if(!l.length)return sag(k.dataset.kap+' hat keine Item-Tipps');const i=l.indexOf(o),z=l[i<0?(v>0?0:l.length-1):(i+v+l.length)%l.length];z.focus({preventScroll:true});
const q=z.getBoundingClientRect();if(q.top<60||q.bottom>innerHeight-120)z.scrollIntoView({block:'center'});zeig(z);stell()};
addEventListener('keydown',ev=>{if(ev.key==='Escape')return zu();if(ev.ctrlKey||ev.altKey||ev.metaKey)return;const t=ev.key.toLowerCase();
if(t==='w'||t==='s'){ev.preventDefault();scrollBy({top:(t==='s'?1:-1)*innerHeight*.3});return}
if(t==='d'||t==='f'){ev.preventDefault();blaetter(t==='f'?1:-1);return}
if(ev.repeat)return;const a=jetzt();
if(t==='r'){ev.preventDefault();const l=auf&&auf.querySelector('a[data-live]');l?l.click():sag('Such erst mit F einen Tablet-Mod aus, dann öffnet R den Live-Preis');return}
if(t==='e')geh(a+1);else if(t==='q')geh(a>0&&kap[a].getBoundingClientRect().top<-80?a:a-1);else if(t==='a')scrollTo(0,0);
else if(/^[1-5]$/.test(t)){const b=a>=0&&kap[a].querySelector('button[data-n="'+t+'"]');if(b)kopiere(b);else sag(a>=0?kap[a].dataset.kap+' hat keine Regex auf Taste '+t:'Geh erst mit E zu einem Kapitel')}
else return;ev.preventDefault()});
}'''

SCHRIFT = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya+Sans:wght@400;500;700;800&family=Fira+Mono:wght@400;700&family=Grenze+Gotisch:wght@700&display=swap">' if not WEB else ('<link rel="stylesheet" href="schriften/schriften.css">' if (HIER / "schriften").exists() else "")
taste = lambda k, t: f'<div><span>{"".join(f"<kbd>{x}</kbd>" for x in k)}</span>{t}</div>'
seite = f'''<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8"><title>Farming-Plan Path of Exile 2</title>
<meta name="claude:search" content="Kurzer Farming-Plan für Path of Exile 2 (Liga Conquerors of Wraeclast) mit Item-Icons: Abyss, Breach, Delirium, Ritual, Expedition, Vaal Temple, Essence, Citadels, Tablets, Castles und Idole. Pro Mechanik nur Waystone, Tablets, Beute mit Preisen in Divine und Chaos, Ablauf in vier Schritten, Atlas-Baum mit der richtigen Auswahl und Regex zum Kopieren per Taste. Dazu Breach und Abyss mit Delirium mischen, Simulacrum of Delusion, Stash aufräumen. Dunkle, illustrierte Seite. Auch: Farming Guide, Spickzettel, Cheat Sheet.">
<meta name="viewport" content="width=device-width,initial-scale=1">
{'<meta name="robots" content="noindex">' if WEB else ""}{SCHRIFT}
<style>{CSS}</style></head><body>
<header class="band kopf"><h1>Fang mit Abyss an und arbeite dich zur Grand Expedition hoch</h1><p>Path of Exile 2, Preise vom {STAND}</p></header>
<div class="tri">{"".join(f'<a href="#{m["id"]}" style="--f:{m["farbe"]}">{BILD[m["id"]]}<div><strong>{e(m["name"])}</strong><b>{e(KACHEL.get(m["id"], m["gewinn"]))}</b><span>{e(m["einsatz"].split(", dann")[0])}</span></div></a>' for m in M)}</div>
<nav aria-label="Abschnitte">{"".join(f'<a href="#{i}">{e(n)}</a>' for i, n in NAV)}</nav>
<section class="band bein" id="start" data-kap="Start"><h2>Gilt für jede Map</h2><ul class="fakt">{grund}</ul>
<div class="tast">{taste("1", "Regex für Waystones kopieren")}{taste("2", "Regex für günstige Tablets")}{taste("3", "Regex für teure Tablets")}{taste("QE", "Kapitel wechseln")}{taste("WS", "Scrollen")}{taste("A", "Nach oben")}{taste("DF", "Item-Tipps durchblättern")}{taste("R", "Live-Preis bei Tablets")}</div><p class="leg">Items mit <b>gepunkteter Linie</b> haben einen Tipp: wer sie droppt und worauf du achten musst. Fahr darüber, tippe darauf oder blättere mit D und F.</p>
<p class="leg"><span class="op"><span role="img" aria-label="Beispiel: Auswahl 2 von 3"><i>1</i><i class="an">2</i><i>3</i></span></span>Bei Atlas-Punkten mit Auswahl nimmst du die gefüllte Nummer, im Spiel von oben gezählt. Wechseln kannst du jederzeit kostenlos, ausgegebene Punkte bleiben aber fest.</p></section>
{kapitel}
<section class="band bein" id="baum" data-kap="Atlas"><h2>Haupt-Baum</h2><p style="margin-bottom:24px">Diese Auswahl gilt immer, außer im Kapitel steht etwas anderes. Am Ende hast du alle 75 Punkte, die Reihenfolge ist dann egal.</p>{haupt}</section>
<section class="band bein" id="info" data-kap="Info"><h2>Mischen und Stash aufräumen</h2>
<h3>Welche Tablets du beim Mischen nimmst</h3><ul class="mis">{mischen}</ul><p>Im Nebel-Gebiet nie ein Delirium Tablet, der Nebel ist dort schon da. Bei drei Delirium Tablets kommen keine Breaches und Abysses mehr.</p>
<h3>Stash aufräumen</h3><p style="margin-bottom:18px">Hol zuerst mit Taste 1 bis 3 die besten Waystones heraus. Den Rest prüfst du hiermit:</p><ul class="fakt zwei">{stash}</ul></section>
<footer class="band fuss"><p>Preise: <a href="https://poe.ninja/poe2/economy">poe.ninja</a>, {STAND}{", jede Stunde neu" if WEB else ""}. Messwerte: <a href="https://farmofexile.com/poe2">Farm of Exile</a>, {MESS_STAND}. Atlas: <a href="https://poe2db.tw/us/atlas-skill-tree/">poe2db</a>, <a href="https://metabot.gg/en/path-of-exile-2/atlas-tree/choices">MetaBot</a>, <a href="https://rankedboost.com/path-of-exile-2/atlas-tree/">RankedBoost</a> und <a href="https://maxroll.gg/poe2">Maxroll</a>. Gesuchte Tablet-Mods: <a href="https://maxroll.gg/poe2/currency/tablet-farming-strategy">Maxroll</a> und <a href="https://ninthskygames.com/en/poe2/guides/poe2-tablet-guide">9SKY</a>, alte Preise: <a href="https://www.mmoexp.com/News/path-of-exile-2-tablet-farming-guide-how-i-made-500-divines-in-a-single-day.html">MMOExp</a> (Juni) und <a href="https://timesaver.gg/blog/poe2-tablet-prices-which-mods-worth-divines-0-5-5">Timesaver</a> (Oktober). Die Grenzwerte für Waystones sind selbst festgelegt, die Regexe gelten für den englischen Client. Item-Icons: Grinding Gear Games. Diese Seite gehört nicht zu Grinding Gear Games.</p></footer>
<div hidden>{"".join(f'<div id="{i}">{h}</div>' for i, h in TIPP_HTML.items())}</div><div id="tipp" hidden></div><div id="meld" role="status"></div><script>{JS}</script></body></html>'''
seite = re.sub(r"(\d) %", "\\1\u00a0%", re.sub(r"\bab (?=\d)", "ab\u00a0", seite))                # Zahl und Prozentzeichen nie trennen
if WEB:
    seite = re.sub(r'<meta name="claude:search"[^>]*>\n', '', seite)
    if (HIER / "schriften").exists(): shutil.copytree(HIER / "schriften", OUT / "schriften", dirs_exist_ok=True)
(OUT / "index.html").write_text(seite, encoding="utf-8")
print("index", (OUT / "index.html").stat().st_size)
