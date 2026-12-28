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
alle = [r for m in M for *_, r in m["rx_w"] + m["rx_t"] + m.get("mix", {}).get("rx", [])] + [r for *_, r in IDOLE["rx"]] + [x[5] for x in MISCHEN] + [x[4] for x in STASH]
for r in alle:
    assert r in geprueft, "Regex nicht geprueft: " + r
    assert len(r) <= 250, "Regex zu lang"
for m in M:
    t = [x[0] for x in m["rx_w"] + m["rx_t"] + m.get("mix", {}).get("rx", [])]
    assert len(t) == len(set(t)) and max(t) <= 5, m["id"] + ": Taste doppelt"
fehlt = [n for n in icons_noetig() if n not in BILDER]
assert not fehlt, f"Icon fehlt: {fehlt}"
print("Regexe geprueft:", len(alle), "| laengste:", max(map(len, alle)), "| Icons:", len(BILDER))

ap = lambda n: n.replace("'", "’")
slug = lambda n: re.sub(r"[^a-z]+", "-", unicodedata.normalize("NFKD", n.lower()).encode("ascii", "ignore").decode())
_im = re.compile("(" + "|".join(map(re.escape, sorted(IM_TEXT, key=len, reverse=True))) + ")")


def ic(n, art=""):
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


def beute(liste):
    aus = ""
    for n, zusatz, preis in liste:
        aus += f'<li>{ic(n)}<span>{e(ap(n))}{f"<small>{e(zusatz)}</small>" if zusatz else ""}</span><strong>{e(preis or wert(n)) if n not in ("Divine Orb", "Chaos Orb") else ""}</strong></li>'
    return f'<ul class="beute">{aus}</ul>'


def tablet(t):
    anzahl, name, muss, gut, *rest = t
    preis = f'<em>{wert(name)}</em>' if name == "Freedom of Faith" else ""
    return f'''<li>{ic(name)}<div><h4>{f"{anzahl}× " if anzahl else ""}{e(rest[0] if rest else name)}{preis}</h4>{"".join(f"<p>{e(x)}</p>" for x in muss)}{f'<p class="gut">Gut dazu: {e(", ".join(gut))}</p>' if gut else ""}</div></li>'''


def ablauf(d):
    return f'''<h3>So geht’s schnell</h3><ol class="sch">{"".join(f"<li>{tx(x)}</li>" for x in d["so"])}</ol>
<p class="acht"><b>{e(d.get("achtung_titel", "Achtung"))}</b>{tx(d["achtung"])}</p><p class="atl"><b>{e(d.get("atlas_titel", "Atlas"))}</b>{e(ap(d["atlas"]))}</p>'''


def mischung(m):
    x = m["mix"]
    return f'''<div class="mix"><h3>{e(x["titel"])}</h3>
<div class="mi"><div><span class="lab">Normale Map</span>{slots(x["normal"])}</div><div><span class="lab">Nebel-Gebiet</span>{slots(x["nebel"])}</div>
<ul><li>{ic("Waystone", "k")}<span>{e(x["stein"])}</span></li>{"".join(f"<li>{ic(n, 'k')}<span>{e(t)}</span></li>" for n, t in x["mods"])}</ul>{knoepfe(x["titel"], x["rx"])}</div></div>'''


def wahl(w):
    return f'<div class="mix"><h3>{e(w["titel"])}</h3><div class="wa">' + "".join(f'<div><span class="lab">{e(a)}</span><b>{e(b)}</b><p>{e(c)}</p></div>' for a, b, c in w["karten"]) + f'</div><p class="info">{e(w["info"])}</p></div>'


def sektion(m):
    return f'''<section class="band mech" data-kap="{e(m["name"])}" id="{m["id"]}" style="--f:{m["farbe"]};--a:{m["akzent"]}">
<header><h2>{e(m["name"])}</h2><p><strong>{e(m["gewinn"])}</strong><span>{e(m["woher"])}</span></p><p><strong>{e(m["einsatz"])}</strong><span>Einsatz</span></p></header>
<div class="drei"><div>
{kopfzeile("Waystone", m["name"], m["rx_w"])}<ul class="tabs"><li>{ic("Waystone")}<div>{"".join(f"<p>{e(x)}</p>" for x in m["stein"])}</div></li></ul>
{kopfzeile("Tablets", m["name"], m["rx_t"])}<ul class="tabs">{"".join(map(tablet, m["tabs"]))}</ul>{f'<p class="info">{e(m["tab_info"])}</p>' if m.get("tab_info") else ""}
</div><div><h3>Das farmst du</h3>{beute(m["beute"])}</div><div>{ablauf(m)}</div></div>
{mischung(m) if m.get("mix") else ""}{wahl(m["wahl"]) if m.get("wahl") else ""}</section>'''


def idole(d):
    return f'''<section class="band mech" data-kap="{e(d["name"])}" id="{d["id"]}" style="--f:{d["farbe"]};--a:{d["akzent"]}">
<header><h2>{e(d["name"])}</h2></header>
<div class="drei">{"".join(f"<div><h3>{e(t)}</h3>{beute(b)}</div>" for t, b in d["gruppen"])}<div>{ablauf(d)}{knoepfe(d["name"], d["rx"])}</div></div></section>'''


mischen = "".join(f'''<li><h4>{e(n)}</h4><div><span class="lab">Normale Map</span>{slots(a)}</div><div><span class="lab">Nebel-Gebiet</span>{slots(b)}</div><p>{ic("Waystone", "k")}<span>{e(w)}</span></p>{f'<div class="kn">{knopf("Mischen", t, "Waystones " + n, r, True)}</div>'}</li>''' for n, a, b, w, t, r in MISCHEN)
stash = "".join(f'<li>{ic(bild)}<div><h4>{e(n)}</h4><p>{e(x)}</p>{knoepfe("Aufräumen", [(t, n.replace("Alle", "alle"), r)])}</div></li>' for t, n, bild, x, r in STASH)
grund = "".join(f'<li>{ic(b)}<div><h4>{e(t)}</h4><p>{e(x)}</p></div></li>' for b, t, x in GRUND)
NAV = [("start", "Start")] + [(m["id"], {"tablets": "Tablets", "temple": "Temple"}.get(m["id"], m["name"])) for m in M] + [("idole", "Idole"), ("info", "Info")]
RAND = {"Abyss": "#4fd08f", "Breach": "#e873b8", "Delirium": "#cfdcf5", "Ritual": "#f0604f", "Irradiated": "#c9a86a", "Overseer": "#ff9a5c", "Temple": "#ffd36b"}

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
.drei{display:grid;gap:28px 40px;grid-template-columns:minmax(0,1.1fr) minmax(0,.95fr) minmax(0,1.05fr)}
.tabs{display:grid;gap:8px}.tabs li{display:flex;gap:14px;align-items:center;background:#cbb9a5;color:#22130f;padding:12px 16px 15px 12px;clip-path:polygon(0 9px,2.5% 0,97.5% 0,100% 9px,100% calc(100% - 8px),98% 100%,2% 100%,0 calc(100% - 8px));box-shadow:inset 0 -6px #a08c78,inset 0 4px #e6d8c7}
.tabs p{font-weight:700;line-height:1.25;margin-top:3px}.tabs .gut{font-weight:500;font-size:16px}.tabs em{font-style:normal;font-weight:500;margin-left:8px;font-size:16px}
.kz{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:10px}.kz h3{margin:0;flex:1 0 auto}.kz button{min-height:40px;font-size:16px;padding:0 11px 0 6px;gap:7px}.kz.zwei h3{flex-basis:100%}.tabs+.kz,.info+.kz{margin-top:20px}.info{color:var(--leise);margin-top:10px;font-size:17px}
.beute li{display:grid;grid-template-columns:56px minmax(0,1fr) auto;gap:14px;align-items:center;padding:6px 0;line-height:1.2;border-top:1px solid #ffffff26}.beute li:first-child{border:0;padding-top:0}.beute span:not(.ic){font-weight:700}.beute small{display:block;font-size:16px;font-weight:500;color:var(--leise)}.beute strong{font-size:20px;font-weight:800;color:var(--a);white-space:nowrap;font-variant-numeric:tabular-nums}
.sch{counter-reset:s}.sch li{counter-increment:s;position:relative;padding-left:42px;margin-bottom:12px;min-height:30px}.sch li::before{content:counter(s);position:absolute;left:0;top:-1px;width:29px;height:29px;display:grid;place-items:center;background:var(--a);color:#1d1416;font-weight:800}
.acht b,.atl b{display:block;font-weight:800}.acht{background:var(--a);color:#1d1416;padding:11px 16px 13px;margin-top:16px;font-weight:500}.atl{margin-top:12px;padding:0 16px}.atl b{color:var(--a)}
.kn{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}button{display:flex;gap:9px;align-items:center;min-height:44px;padding:0 14px 0 8px;border:0;background:var(--a,var(--blut));color:#1d1416;font:800 17px/1.1 "Alegreya Sans","Segoe UI",sans-serif;cursor:pointer;text-align:left}button:hover{filter:brightness(1.1)}
kbd{display:inline-grid;flex:none;place-items:center;width:28px;height:28px;background:#1d1416;color:#fff;font:700 15px/1 "Fira Mono",Consolas,monospace}
:focus-visible{outline:3px solid #fff;outline-offset:3px}
.mix{background:#00000038;padding:18px 20px 20px;margin-top:26px}.mi{display:grid;grid-template-columns:auto auto minmax(0,1fr) auto;gap:14px 34px;align-items:center}.mi .kn{margin:0;flex-direction:column}.mi li{display:flex;gap:10px;align-items:center;margin:5px 0;line-height:1.25}
.lab{display:block;color:var(--leise);font-size:16px;margin-bottom:5px}.slots{display:flex;gap:5px;margin-bottom:4px}.slots .ic{width:50px;height:50px}
.wa{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px 34px}.wa b{font-size:22px;line-height:1.2;color:var(--a)}
.bein{background:var(--bein);color:var(--tinte)}.bein button{background:var(--blut);color:#fff}.bein :focus-visible,nav :focus-visible{outline-color:#22130f}nav :focus-visible{outline-offset:-3px}.bein h2{font-size:clamp(36px,4.6vw,52px);margin-bottom:20px}.bein .lab{color:#5b463b}
.fakt{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px 40px}.fakt.zwei{grid-template-columns:repeat(2,minmax(0,1fr))}.fakt li{display:flex;gap:14px;align-items:flex-start;line-height:1.3}
.mis li{display:grid;grid-template-columns:minmax(0,.8fr) 172px 172px minmax(0,1.2fr) minmax(0,1.1fr);gap:14px 26px;align-items:center;padding:14px 0;border-top:1px solid #22130f40}.mis p{display:flex;gap:10px;align-items:center;line-height:1.25}.mis .kn{margin:0}.mis+p{margin:6px 0 34px}
.tast{display:flex;flex-wrap:wrap;gap:8px 30px;margin-top:24px}.tast div{display:flex;gap:9px;align-items:center}.tast span{display:flex;gap:4px}
.fuss{padding-block:20px;font-size:16px;color:var(--leise)}
#meld{position:fixed;left:50%;bottom:20px;transform:translateX(-50%);background:#fff;color:#1d1416;font-weight:800;padding:12px 20px;width:max-content;max-width:calc(100vw - 32px);z-index:9;box-shadow:0 4px 24px #000a;overflow-wrap:anywhere}#meld:empty{display:none}
@media(max-width:1120px){.drei{grid-template-columns:repeat(2,minmax(0,1fr))}.drei>:last-child{grid-column:1/-1}.mi{grid-template-columns:auto minmax(0,1fr)}.mi ul{grid-column:1/-1}.mi .kn{grid-column:1/-1;flex-direction:row}.mis li{grid-template-columns:172px minmax(0,1fr)}.mis h4,.mis p,.mis .kn{grid-column:1/-1}}
@media(max-width:900px){.tri{grid-template-columns:repeat(2,minmax(0,1fr))}.tri a{height:210px}.fakt,.fakt.zwei{grid-template-columns:minmax(0,1fr)}}
@media(max-width:700px){.drei,.wa{grid-template-columns:minmax(0,1fr)}.mix{padding:16px 14px}.mi,.mis li{gap:14px 20px}.mi>div:nth-child(2) .slots,.slots{gap:3px}.slots .ic{width:44px;height:44px}.mis li{grid-template-columns:auto minmax(0,1fr)}.mech header{gap:8px 28px}.mech header h2{width:100%}}
'''
CSS += "".join(f'.i-{slug(n)}{{background-image:url(data:image/webp;base64,{b})}}' for n, b in BILDER.items() if n in icons_noetig())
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
addEventListener('keydown',ev=>{if(ev.ctrlKey||ev.altKey||ev.metaKey)return;const t=ev.key.toLowerCase();
if(t==='w'||t==='s'){ev.preventDefault();scrollBy({top:(t==='s'?1:-1)*innerHeight*.3});return}
if(ev.repeat)return;const a=jetzt();
if(t==='e')geh(a+1);else if(t==='q')geh(a>0&&kap[a].getBoundingClientRect().top<-80?a:a-1);else if(t==='a')scrollTo(0,0);
else if(/^[1-5]$/.test(t)){const b=a>=0&&kap[a].querySelector('button[data-n="'+t+'"]');if(b)kopiere(b);else sag(a>=0?kap[a].dataset.kap+' hat keine Regex auf Taste '+t:'Geh erst mit E zu einem Kapitel')}
else return;ev.preventDefault()});
}'''

SCHRIFT = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya+Sans:wght@400;500;700;800&family=Fira+Mono:wght@400;700&family=Grenze+Gotisch:wght@700&display=swap">' if not WEB else ('<link rel="stylesheet" href="schriften/schriften.css">' if (HIER / "schriften").exists() else "")
taste = lambda k, t: f'<div><span>{"".join(f"<kbd>{x}</kbd>" for x in k)}</span>{t}</div>'
seite = f'''<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8"><title>Farming-Plan Path of Exile 2</title>
<meta name="claude:search" content="Kurzer Farming-Plan für Path of Exile 2 (Liga Conquerors of Wraeclast) mit Item-Icons: Abyss, Breach, Delirium, Ritual, Expedition, Vaal Temple, Essence, Citadels, Tablets, Castles und Idole. Pro Mechanik nur Waystone, Tablets, Beute mit Preisen in Divine und Chaos, Ablauf in vier Schritten und Regex zum Kopieren per Taste. Dazu Breach und Abyss mit Delirium mischen, Simulacrum of Delusion, Stash aufräumen. Dunkle, illustrierte Seite. Auch: Farming Guide, Spickzettel, Cheat Sheet.">
<meta name="viewport" content="width=device-width,initial-scale=1">
{'<meta name="robots" content="noindex">' if WEB else ""}{SCHRIFT}
<style>{CSS}</style></head><body>
<header class="band kopf"><h1>Fang mit Abyss an und arbeite dich zur Grand Expedition hoch</h1><p>Path of Exile 2, Preise vom {STAND}</p></header>
<div class="tri">{"".join(f'<a href="#{m["id"]}" style="--f:{m["farbe"]}">{BILD[m["id"]]}<div><strong>{e(m["name"])}</strong><b>{e(KACHEL.get(m["id"], m["gewinn"]))}</b><span>{e(m["einsatz"].split(", dann")[0])}</span></div></a>' for m in M)}</div>
<nav aria-label="Abschnitte">{"".join(f'<a href="#{i}">{e(n)}</a>' for i, n in NAV)}</nav>
<section class="band bein" id="start" data-kap="Start"><h2>Gilt für jede Map</h2><ul class="fakt">{grund}</ul>
<div class="tast">{taste("1", "Regex für Waystones kopieren")}{taste("2", "Regex für Tablets kopieren")}{taste("QE", "Kapitel wechseln")}{taste("WS", "Scrollen")}{taste("A", "Nach oben")}</div></section>
{"".join(map(sektion, M))}
{idole(IDOLE)}
<section class="band bein" id="info" data-kap="Info"><h2>Mischen und Stash aufräumen</h2>
<h3>Welche Tablets du beim Mischen nimmst</h3><ul class="mis">{mischen}</ul><p>Im Nebel-Gebiet nie ein Delirium Tablet, der Nebel ist dort schon da. Bei drei Delirium Tablets kommen keine Breaches und Abysses mehr.</p>
<h3>Stash aufräumen</h3><p style="margin-bottom:18px">Hol zuerst mit Taste 1 bis 3 die besten Waystones heraus. Den Rest prüfst du hiermit:</p><ul class="fakt zwei">{stash}</ul></section>
<footer class="band fuss"><p>Preise: <a href="https://poe.ninja/poe2/economy">poe.ninja</a>, {STAND}{", jede Stunde neu" if WEB else ""}. Messwerte: <a href="https://farmofexile.com/poe2">Farm of Exile</a>, {MESS_STAND}. Die Grenzwerte für Waystones sind selbst festgelegt, die Regexe gelten für den englischen Client. Item-Icons: Grinding Gear Games. Diese Seite gehört nicht zu Grinding Gear Games.</p></footer>
<div id="meld" role="status"></div><script>{JS}</script></body></html>'''
seite = re.sub(r"(\d) %", "\\1\u00a0%", re.sub(r"\bab (?=\d)", "ab\u00a0", seite))                # Zahl und Prozentzeichen nie trennen
if WEB:
    seite = re.sub(r'<meta name="claude:search"[^>]*>\n', '', seite)
    if (HIER / "schriften").exists(): shutil.copytree(HIER / "schriften", OUT / "schriften", dirs_exist_ok=True)
(OUT / "index.html").write_text(seite, encoding="utf-8")
print("index", (OUT / "index.html").stat().st_size)
