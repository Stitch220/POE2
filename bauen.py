# Baut index.html. Aufruf: python bauen.py ZIELORDNER [--web]
# --web: fuer die eigene Domain (ohne Google-Schriften, nicht in Suchmaschinen)
import html, pathlib, re, shutil, sys
from inhalt import *
from bilder import BILD

e = html.escape
OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
WEB = "--web" in sys.argv

# ---------- Pruefung: jede Regex ist wortgleich geprueft worden ----------
geprueft = set((HIER / "regex-geprueft.txt").read_text(encoding="utf-8").split("\n"))
alle = [r for m in M for _, r in m["regex"]] + [r for *_, r in INFO_RX] + [r for _, r in IDOLE["regex"]]
for r in alle:
    assert r in geprueft, "Regex nicht geprueft: " + r
    assert len(r) <= 250, "Regex zu lang"
print("Regexe geprueft:", len(alle), "| laengste:", max(map(len, alle)))
for m in M:
    w = [P[n] for n in m["loot"]]
    assert w == sorted(w, reverse=True), m["id"] + ": Beute nicht nach Wert sortiert"
    assert len(m["regex"]) <= 5

ap = lambda n: n.replace("'", "’")
li = lambda xs: "".join(f"<li>{e(x)}</li>" for x in xs)


def rxs(paare):
    """Regex-Kaesten eines Kapitels. Die Tasten 1 bis 5 gelten immer fuer das Kapitel auf dem Bildschirm."""
    aus = ""
    for i, (titel, text, regex) in enumerate(paare, 1):
        aus += f'''<div class="rx"><div><h4>{e(titel)}</h4>{f"<p>{e(text)}</p>" if text else ""}</div><button type="button" data-n="{i}" aria-label="{e(titel)} kopieren, Taste {i}"><kbd>{i}</kbd><span>Kopieren</span></button><pre tabindex="0"><code>{e(regex)}</code></pre></div>'''
    return f'<div class="rxs">{aus}</div>'


def variante(v, einzeln):
    mod = lambda x: re.sub(r"^((?:Suffix|Präfix)e?)(, wenn[^:]*)?:", r"<b>\1</b>\2:", e(x))
    tabs = "".join(f'<li><h5>{e(t)}</h5>{"".join(f"<p>{mod(x)}</p>" for x in s)}</li>' for t, s in v["tabs"])
    return f'''<article class="vk"><h3>{e(v["titel"] or "Das brauchst du")}</h3>
<dl><div><dt>Einsatz</dt><dd>{e(v["einsatz"])}</dd></div><div><dt>Gewinn</dt><dd>{e(v["gewinn"])}</dd></div></dl>
<p class="info">{e(v["basis"][0].upper() + v["basis"][1:])}</p>
<h4>Waystone</h4><ul class="p">{li(v["stein"])}</ul>
<h4>Tablets</h4><ol class="tabs{" breit" if einzeln else ""}">{tabs}</ol></article>'''


def sektion(m):
    mx = P[m["loot"][0]]
    beute = "".join(f'<li><span>{e(ap(n))}</span><i><b style="width:{max(1.2, P[n] / mx * 100):.1f}%"></b></i><strong>{wert(n)}</strong></li>' for n in m["loot"])
    jack = f'<p class="jack"><strong>{wert(m["jackpot"][0])}</strong><span>Jackpot: {e(ap(m["jackpot"][0]))} {e(m["jackpot"][1])}</span></p>' if m["jackpot"] else ""
    einzeln = len(m["varianten"]) == 1
    boss = ""
    if m.get("bosse"):
        boss = '<h3>Welche Bosse sich lohnen</h3><table class="bt"><thead><tr><th scope="col">Boss</th><th scope="col">Einsatz pro Kampf</th><th scope="col">Pro Stunde</th><th scope="col">Lohnt es sich?</th></tr></thead><tbody>' + "".join(f'<tr><th scope="row">{e(a)}</th><td data-t="Einsatz">{e(ap(b))}</td><td data-t="Pro Stunde">{e(c.replace(" pro Stunde", ""))}</td><td data-t="Lohnt sich">{e(d)}</td></tr>' for a, b, c, d in m["bosse"]) + '</tbody></table><p class="info">Von Farm of Exile aus Beute-Chancen berechnet, nicht gespielt.</p>'
    return f'''<section class="band mech" data-kap="{e(m["name"])}" id="{m["id"]}" style="--f:{m["farbe"]};--a:{m["akzent"]}">
<header><h2>{e(m["name"])}</h2><p>{e(m["satz"])}</p></header>
{rxs([(f'{m["name"]}, {t}', "", r) for t, r in m["regex"]])}
<div class="var{" eins" if einzeln else " drei" if len(m["varianten"]) == 3 else ""}">{"".join(variante(v, einzeln) for v in m["varianten"])}</div>
<p class="rat">{e(m["rat"])}</p>
<div class="zwei"><div>
<h3>So läufst du es</h3><ul class="p">{li(m["lauf"])}</ul>
<h3>Atlas</h3><ul class="p">{li(m["atlas"])}</ul>
</div><div>
<h3>Das willst du haben</h3><ol class="beute">{beute}</ol>{jack}<ul class="p info">{li(m["loot_info"])}</ul>
</div></div>{boss}{"".join(tiefer(b) for b in m.get("tiefe", []))}
</section>'''


def tafel(k, zeilen, art="x"):
    return '<table class="' + art + '"><thead><tr>' + "".join(f'<th scope="col">{e(x)}</th>' for x in k) + '</tr></thead><tbody>' + "".join(f'<tr><th scope="row"><span class="mob">{e(k[0])}: </span>{e(z[0])}</th>' + "".join(f'<td data-t="{e(n)}">{e(x)}</td>' for n, x in zip(k[1:], z[1:])) + '</tr>' for z in zeilen) + '</tbody></table>'


def tiefer(b):
    """Zusatzblock am Ende eines Kapitels: Tabelle, Schritte oder Punkte."""
    aus = f'<h3{f" id={b[chr(105) + chr(100)]}" if b.get("id") else ""}>{e(b["titel"])}</h3>' + (f'<p>{e(b["text"])}</p>' if b.get("text") else "")
    if b.get("zeilen"): aus += tafel(b["kopf"], b["zeilen"])
    if b.get("schritte"): aus += '<ol class="sch">' + "".join(f"<li>{e(x)}</li>" for x in b["schritte"]) + "</ol>"
    if b.get("punkte"): aus += f'<ul class="p">{li(b["punkte"])}</ul>'
    return f'<div class="tief">{aus}{f"""<p class="info">{e(b["info"])}</p>""" if b.get("info") else ""}</div>'


def karte(k):
    mx = max(P[n] for n in k["liste"])
    beute = "".join(f'<li><span>{e(ap(n))}</span><i><b style="width:{max(1.2, P[n] / mx * 100):.1f}%"></b></i><strong>{wert(n)}</strong></li>' for n in k["liste"])
    return f'<article class="vk"><h3>{e(k["titel"])}</h3><ol class="beute">{beute}</ol><ul class="p" style="margin-top:16px">{li(k["punkte"])}</ul></article>'


def idole(d):
    a, b, c = d["karten"]
    return f'''<section class="band mech" data-kap="{e(d["name"])}" id="{d["id"]}" style="--f:{d["farbe"]};--a:{d["akzent"]}">
<header><h2>{e(d["h2"])}</h2><p>{e(d["satz"])}</p></header>
<div class="var"><div class="stapel">{karte(a)}{karte(c)}</div><div class="stapel">{karte(b)}{rxs([(x, "", y) for x, y in d["regex"]])}</div></div>
<div class="zwei"><div><h3>So läufst du Azmeri Spirits</h3><ul class="p">{li(d["lauf"])}</ul></div>
<div><h3>Atlas und Tablets dafür</h3><ul class="p">{li(d["atlas"])}</ul></div></div>
</section>'''


MAXG = max(g for *_, g, _ in GEMESSEN)
reihen = "".join(f'<tr><th scope="row"><a href="#{k}">{e(n)}</a></th><td data-t="Einsatz">{e(a)}</td><td data-t="Gewinn pro Stunde"><i><b style="width:{g / MAXG * 100:.0f}%"></b></i>{g:.0f} Div</td><td data-t="Test">{e(t)}</td></tr>' for n, k, a, g, t in GEMESSEN)
angaben = "".join(f'<tr><th scope="row">{e(n)}</th><td data-t="Zahl">{e(z)}</td><td data-t="Woher">{e(w)}</td></tr>' for n, z, w in ANGABEN)
stufen = "".join(f'<li><a href="#{k}"><span>{e(b)}</span><strong>{e(n)}</strong><em>{e(t)}</em></a></li>' for b, n, k, t in STUFEN)
NAV = [("start", "Start")] + [(m["id"], {"bosse": "Citadels", "tablets": "Tablets", "temple": "Temple"}.get(m["id"], m["name"])) for m in M] + [("idole", "Idole"), ("info", "Info")]

CSS = '''
:root{color-scheme:dark;--bg:#1d1416;--ink:#f6ebe0;--leise:#e0d2c6;--bein:#eadccb;--tinte:#22130f;--blut:#a81c27}
*{box-sizing:border-box;min-width:0}html{scroll-padding-top:46px}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.5 "Alegreya Sans",Candara,"Segoe UI",sans-serif;overflow-x:clip}
h1,h2,.tri strong,.stufen strong{font-family:"Grenze Gotisch","Grenze",Georgia,serif;font-weight:700;line-height:1.04;margin:0;text-wrap:balance}
h1{font-size:clamp(36px,5.4vw,56px)}h2{font-size:clamp(40px,7vw,68px)}
h3{font-size:22px;line-height:1.2;margin:34px 0 12px;font-weight:800}h4,h5{font-size:17px;line-height:1.3;margin:0;font-weight:800}
p{margin:0;max-width:68ch}a{color:inherit}ul,ol,dl,dd{margin:0;padding:0;list-style:none}
.band{padding-block:clamp(32px,5vw,64px);padding-inline:max(5vw,16px,calc((100vw - 1240px)/2))}
.kopf{padding-block:clamp(24px,4vw,40px)}.kopf p{font-size:19px;margin-top:12px;color:var(--leise)}
.tri{display:grid;grid-template-columns:repeat(5,minmax(0,1fr))}.tri a{position:relative;display:block;height:clamp(220px,22vw,320px);overflow:hidden;text-decoration:none}
.tri svg{position:absolute;inset:0;width:100%;height:calc(100% - 56px)}.tri div{position:absolute;inset:auto 0 0;min-height:86px;padding:10px 14px 12px;background:var(--f);color:#fff}
.tri strong{display:block;font-size:clamp(22px,2.1vw,31px)}.tri span{font-size:15px;line-height:1.25;display:block}
.tri a:focus-visible{outline-offset:-3px;z-index:1}.tri a:focus-visible div,.tri a:hover div{background:#fff;color:#1d1416}
nav{position:sticky;top:0;z-index:5;display:flex;padding:0 max(5vw,16px,calc((100vw - 1240px)/2));background:var(--bein);overflow-x:auto;scrollbar-width:none}nav a:first-child{margin-left:-9px}nav a{flex:none;color:var(--tinte);font-weight:700;font-size:16px;text-decoration:none;padding:11px 9px;min-height:44px}nav a:hover{text-decoration:underline}nav a[aria-current]{background:var(--blut);color:#fff}
.zwei{display:grid;gap:0 56px;grid-template-columns:repeat(2,minmax(0,1fr))}
.p li{position:relative;padding-left:20px;margin-bottom:8px;max-width:68ch}.p li::before{content:"";position:absolute;left:2px;top:.55em;width:8px;height:8px;background:var(--a,var(--blut));transform:rotate(45deg)}
.mech{background:var(--f)}.mech header{display:grid;gap:10px;margin-bottom:26px}.mech header p{font-size:20px;line-height:1.4}
.info{color:var(--leise)}ul.info,table+.info{margin-top:14px}
.var{display:grid;gap:14px;align-items:start;grid-template-columns:repeat(2,minmax(0,1fr));margin-top:14px}.var.eins{grid-template-columns:minmax(0,1fr)}.var.drei{grid-template-columns:repeat(3,minmax(0,1fr))}.drei dl{grid-template-columns:minmax(0,1fr)}
.vk{background:#00000038;padding:22px 22px 26px}.vk h3{margin:0 0 14px;font-size:24px}.vk h4{margin:20px 0 10px}
dl{display:grid;gap:12px 28px;grid-template-columns:repeat(2,minmax(0,1fr));margin-bottom:12px}dt{color:var(--leise)}dd{font-size:21px;line-height:1.2;font-weight:800;color:var(--a)}
.tabs{display:grid;gap:12px}.tabs.breit{grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr))}.tabs li{background:#cbb9a5;color:#22130f;padding:20px 20px 20px;clip-path:polygon(0 12px,5% 0,95% 0,100% 12px,100% calc(100% - 9px),97% 100%,3% 100%,0 calc(100% - 9px));box-shadow:inset 0 -7px #a08c78,inset 0 5px #e6d8c7}
.tabs p{margin-top:7px;padding-top:7px;border-top:2px solid #8d7863;line-height:1.3;font-weight:500}
.rat{background:var(--a);color:#1d1416;font-size:20px;line-height:1.35;font-weight:700;padding:16px 22px;margin-top:14px;max-width:none}
.beute li{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr) 6.3em;gap:12px;align-items:center;padding:7px 0;line-height:1.25}
i{display:block;height:12px;background:#00000040}i b{display:block;height:100%;background:var(--a,var(--blut))}
.beute strong{text-align:right;font-variant-numeric:tabular-nums}.beute li:nth-child(-n+3) strong{color:var(--a);font-size:20px}
.jack{display:flex;gap:18px;align-items:center;margin-top:16px;padding:14px 18px;border:2px solid var(--a);line-height:1.3}.jack strong{font:700 34px/1 "Grenze Gotisch",Georgia,serif;flex:none;color:var(--a)}
.rxs{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(min(100%,330px),1fr))}
.rx{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:10px 14px;align-content:start;align-items:center;background:#00000052;padding:16px}.rx pre{grid-column:1/-1;margin:0;white-space:pre-wrap}.rx code{font:14px/1.5 "Fira Mono",Consolas,monospace;overflow-wrap:anywhere}.rx p{line-height:1.35;margin-top:3px}
button{display:flex;gap:10px;align-items:center;min-height:44px;padding:0 14px 0 8px;border:0;background:var(--a,var(--blut));color:#1d1416;font:800 16px/1 "Alegreya Sans","Segoe UI",sans-serif;cursor:pointer}button:hover{filter:brightness(1.1)}
kbd{display:inline-grid;place-items:center;width:28px;height:28px;background:#1d1416;color:#fff;font:700 15px/1 "Fira Mono",Consolas,monospace}
:focus-visible{outline:3px solid #fff;outline-offset:3px}
.bein{background:var(--bein);color:var(--tinte)}.bein .rx{background:#22130f14}.bein button{background:var(--blut);color:#fff}.bein :focus-visible,nav :focus-visible{outline-color:#22130f}nav :focus-visible{outline-offset:-3px}
.bein h2{font-size:clamp(34px,5vw,48px);margin-bottom:18px}.bein .info{color:#5b463b}
.stufen{display:grid;gap:12px;grid-template-columns:repeat(4,minmax(0,1fr));margin-bottom:14px}.stufen a{display:grid;align-content:start;gap:4px;height:100%;padding:18px 18px 20px;background:var(--tinte);color:var(--ink);text-decoration:none}.stufen a:hover{background:var(--blut)}.stufen strong{font-size:32px}.stufen em{font-style:normal;line-height:1.35}
table{width:100%;border-collapse:collapse;margin-top:6px}th,td{text-align:left;padding:11px 18px 11px 0;border-top:1px solid #22130f40;vertical-align:top;line-height:1.35}thead th{border:0;font-weight:500}tbody th{font-weight:800}.mech th,.mech td{border-color:#ffffff38}thead th{border:0!important}
.tief{margin-top:14px}.tief h3{scroll-margin-top:76px}.tief>p{margin-bottom:10px}.tief .info{margin:14px 0 0}.x th:first-child{width:27%}.x td:nth-child(2){width:27%}.mob{display:none;font-weight:500}\n.sch{counter-reset:s}.sch li{counter-increment:s;position:relative;padding-left:44px;margin-bottom:12px;max-width:72ch;min-height:30px}.sch li::before{content:counter(s);position:absolute;left:0;top:-1px;width:30px;height:30px;display:grid;place-items:center;background:var(--a);color:#1d1416;font-weight:800}\n.stw{margin-bottom:22px}.stw li::before{background:#a31f26!important;color:#fff!important}.stapel{display:grid;gap:14px}.i4 th:first-child{width:18%}.i4 td:nth-child(2),.i4 td:nth-child(3){width:21%}.tabs p b{font-weight:800}.fuss{padding-block:22px}.fuss p{max-width:none;font-size:16px;color:var(--leise)}
.g th:first-child{width:32%}.g td:nth-child(3){width:34%;font-weight:800}.bein i{background:#22130f1c;margin-bottom:6px}
.a th:first-child{width:32%}.a td:nth-child(2){width:36%}.pr{white-space:nowrap;font-weight:800}
.tast{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px 40px;margin-top:4px}.tast div{display:flex;gap:12px;align-items:center;line-height:1.3}.tast span{flex:none;display:flex;gap:4px;width:96px}
#meld{position:fixed;left:50%;bottom:20px;transform:translateX(-50%);background:#fff;color:#1d1416;font-weight:800;padding:12px 20px;width:max-content;max-width:calc(100vw - 32px);z-index:9;box-shadow:0 4px 24px #000a}#meld:empty{display:none}
@media(max-width:1080px){.var.drei{grid-template-columns:minmax(0,1fr)}.drei dl{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:900px){.tri{grid-template-columns:repeat(2,minmax(0,1fr))}.tri a{height:230px}.tri strong{font-size:26px}.stufen{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:760px){.zwei,.var,.tast{grid-template-columns:minmax(0,1fr)}.vk{padding:18px 16px 20px}.beute li{grid-template-columns:minmax(0,1fr) auto}.beute i{grid-column:1/-1;order:3;height:7px}
table,tbody{display:block}thead{display:none}.mob{display:inline}tbody tr{display:block;padding:14px 0;border-top:1px solid #22130f40}.mech tbody tr{border-color:#ffffff38}tbody th,tbody td{display:block;border:0;padding:2px 0;width:auto!important}tbody th{font-size:19px}td[data-t]::before{content:attr(data-t) ": ";font-weight:500}td i{margin-top:6px}}
@media(max-width:480px){.stufen{grid-template-columns:minmax(0,1fr)}}
'''

JS = '''{
const meld=document.getElementById('meld');let uhr;
const sag=t=>{meld.textContent=t;clearTimeout(uhr);uhr=setTimeout(()=>meld.textContent='',2800)};
const kopiere=async b=>{const box=b.closest('.rx'),code=box.querySelector('code'),name=box.querySelector('h4').textContent;
try{await navigator.clipboard.writeText(code.textContent);sag('Kopiert: '+name)}
catch{const r=document.createRange();r.selectNodeContents(code);const s=getSelection();s.removeAllRanges();s.addRange(r);sag('Markiert, jetzt Strg + C: '+name)}};
document.querySelectorAll('button[data-n]').forEach(b=>b.addEventListener('click',()=>kopiere(b)));
const kap=[...document.querySelectorAll('[data-kap]')],nav=document.querySelector('nav');
const jetzt=()=>{let a=-1;kap.forEach((k,i)=>{if(k.getBoundingClientRect().top<innerHeight*.4)a=i});
if(scrollY>0&&innerHeight+scrollY>=document.documentElement.scrollHeight-4)a=kap.length-1;return a};
let alt=-2;const zeige=()=>{const a=jetzt();if(a===alt)return;alt=a;nav.querySelectorAll('a').forEach(l=>{const an=a>=0&&l.hash==='#'+kap[a].id;if(an){l.setAttribute('aria-current','true');nav.scrollLeft=l.offsetLeft-nav.clientWidth/2+l.offsetWidth/2}else l.removeAttribute('aria-current')})};
addEventListener('scroll',zeige,{passive:true});addEventListener('resize',zeige);zeige();
const geh=i=>{const k=kap[Math.max(0,Math.min(kap.length-1,i))];k.scrollIntoView();sag(k.dataset.kap)};
addEventListener('keydown',ev=>{if(ev.ctrlKey||ev.altKey||ev.metaKey)return;const t=ev.key.toLowerCase();
if(t==='w'||t==='s'){ev.preventDefault();scrollBy({top:(t==='s'?1:-1)*innerHeight*.3});return}
if(ev.repeat)return;const a=jetzt();
if(t==='e')geh(a+1);else if(t==='q')geh(a>0&&kap[a].getBoundingClientRect().top<-80?a:a-1);else if(t==='a')scrollTo(0,0);
else if(/^[1-5]$/.test(t)){const b=a>=0&&kap[a].querySelector('button[data-n="'+t+'"]');if(b)kopiere(b);else sag(a>=0?kap[a].dataset.kap+' hat keine Regex auf Taste '+t:'Geh erst mit E zu einem Kapitel')}
else return;ev.preventDefault()});
}'''

SCHRIFT = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya+Sans:wght@400;500;700;800&family=Fira+Mono:wght@400;700&family=Grenze+Gotisch:wght@700&display=swap">' if not WEB else ('<link rel="stylesheet" href="schriften/schriften.css">' if (HIER / "schriften").exists() else "")
T = lambda k, t: f'<div><span>{"".join(f"<kbd>{x}</kbd>" for x in k)}</span>{t}</div>'
seite = f'''<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8"><title>Farming-Plan Path of Exile 2</title>
<meta name="claude:search" content="Farming-Plan für Path of Exile 2 (Liga Conquerors of Wraeclast) mit zehn Strategien: Abyss, Breach, auch mit Delirium gemischt, Delirium, Ritual, Expedition, Vaal Temple, Essence, Citadels und Bosse, Tablets, Castles. Günstige und teure Varianten, Messwerte aus 1.0, Idole aus Ritual, Bodach und Azmeri Spirits mit Preisen, Präfixe und Suffixe für jedes Tablet, Regex zum Stash-Aufräumen, gesuchte Mods auf Waystones und Tablets, Simulacrum of Delusion mit Auswahl zwischen den Wellen, Regex zum Kopieren per Taste, Beute mit Preisen in Divine und Chaos. Dunkle, illustrierte Seite. Auch: Farming Guide, Spickzettel, Cheat Sheet.">
<meta name="viewport" content="width=device-width,initial-scale=1">
{'<meta name="robots" content="noindex">' if WEB else ""}{SCHRIFT}
<style>{CSS}</style></head><body>
<header class="band kopf"><h1>Fang mit Abyss an und arbeite dich zur Grand Expedition hoch</h1><p>Dein Farming-Plan für Path of Exile 2 mit zehn Strategien, Messwerten aus 1.0 und Preisen vom {STAND}. Neu: <a href="#mischung">Breach mit Delirium</a> und <a href="#info">die richtigen Tablets beim Mischen</a>.</p></header>
<div class="tri">{"".join(f'<a href="#{m["id"]}" style="--f:{m["farbe"]}">{BILD[m["id"]]}<div><strong>{e(m["name"])}</strong><span>{e(m["kachel"])}</span></div></a>' for m in M)}</div>
<nav aria-label="Abschnitte">{"".join(f'<a href="#{i}">{e(n)}</a>' for i, n in NAV)}</nav>
<section class="band bein" id="start" data-kap="Überblick"><h2>Womit du anfängst, hängt von deinem Startgeld ab</h2>
<ol class="stufen">{stufen}</ol>
<h3>In 1.0 gemessen</h3>
<table class="g"><thead><tr><th scope="col">Strategie</th><th scope="col">Einsatz für 10 Maps</th><th scope="col">Gewinn pro Stunde</th><th scope="col">Test</th></tr></thead><tbody>{reihen}</tbody></table>
<h3>Noch nicht gemessen</h3>
<table class="a"><thead><tr><th scope="col">Strategie</th><th scope="col">Was behauptet wird</th><th scope="col">Woher die Zahl kommt</th></tr></thead><tbody>{angaben}</tbody></table>
<h3>Gilt für jede Map</h3><ul class="p">{li(GRUND)}</ul>
<h3>Alles mit der Tastatur</h3><p style="margin-bottom:14px">Klick einmal auf die Seite oder drück Tab, dann gelten diese Tasten:</p>
<div class="tast">{T("123", "Regex aus dem Kapitel kopieren, das du gerade siehst")}{T("QE", "Voriges oder nächstes Kapitel")}{T("WS", "Hoch oder runter scrollen")}{T("A", "Zurück ganz nach oben")}</div></section>
{"".join(sektion(m) for m in M)}
{idole(IDOLE)}
<section class="band bein" id="info" data-kap="Info"><h2>Info: Mischen, Tablets und Stash</h2>
<h3>Welche Tablets du beim Mischen nimmst</h3>
<p>Ein Delirium Tablet brauchst du nur, solange in der Map kein Nebel ist, und dann genau eins.</p>
{tafel(["Mischung", "Tablets in normalen Maps", "Tablets im Nebel-Gebiet", "Waystone, T15 mit 6 Mods"], MISCHEN, "i4")}
<ul class="p info"><li>Bei drei Delirium Tablets kommen keine Breaches und Abysses mehr.</li><li>In Städten mit viertem Platz nimmst du ein Breach oder Abyss Tablet mehr.</li><li>Abyss mit Breach habe ich aus den Guides abgeleitet, dafür gibt es keinen Test.</li></ul>
<h3>Was auf welches Tablet gehört</h3>
<p>Jedes Tablet hat höchstens zwei Präfixe und zwei Suffixe. Die Mods der Mechaniken sind alle Suffixe. Mehr dazu steht in den Kapiteln.</p>
{tafel(["Tablet", "Suffixe", "Präfixe"], REZEPTE)}
<h3>So räumst du den Stash auf</h3>
<ol class="sch stw">{li(STASH_WEG)}</ol><p style="margin-bottom:22px">{e(STASH_ACHTUNG)}</p>{rxs(INFO_RX)}</section>
<footer class="band fuss"><p>Preise: <a href="https://poe.ninja/poe2/economy">poe.ninja</a>, {STAND}{", jede Stunde neu" if WEB else ""}. Messwerte: <a href="https://farmofexile.com/poe2">Farm of Exile</a>, {MESS_STAND}. Die Grenzwerte für Waystones sind selbst festgelegt, die Regexe gelten für den englischen Client. Diese Seite gehört nicht zu Grinding Gear Games.</p></footer>
<div id="meld" role="status"></div><script>{JS}</script></body></html>'''
seite = re.sub(r"(\d) %", "\\1\u00a0%", seite)                # Zahl und Prozentzeichen nie trennen
if WEB:
    seite = re.sub(r'<meta name="claude:search"[^>]*>\n', '', seite)
    if (HIER / "schriften").exists(): shutil.copytree(HIER / "schriften", OUT / "schriften", dirs_exist_ok=True)
(OUT / "index.html").write_text(seite, encoding="utf-8")
print("index", (OUT / "index.html").stat().st_size)
