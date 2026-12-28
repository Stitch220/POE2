# Farming-Plan als Webseite

- `inhalt.py`: alle Texte, Regexe, Tablet-Empfehlungen und Tipps zu den Items
- `bilder.py`: die Zeichnungen
- `icons.json`: die kleinen Item-Icons (gehören Grinding Gear Games)
- `preise.py`: holt die Preise von poe.ninja
- `bauen.py`: baut daraus die fertige Seite
- `.github/workflows/seite.yml`: macht das bei GitHub jede Stunde von allein

Klappt der Abruf einmal nicht, bleibt die letzte Seite online. Items ohne neuen Preis behalten den letzten bekannten.

Stündlich neu sind nur die Preise. Die Gewinne pro Stunde sind Messwerte von Farm of Exile und ändern sich erst, wenn jemand `inhalt.py` anpasst.

Bei „Selten“ und „Uniques“ erscheint ein Item nur, wenn es gerade mindestens 1 Div wert ist. Die Grenze steht in `inhalt.py` (`AB`). Neue Items brauchen dort einen Eintrag und ein Bild in `icons.json`, sonst werden sie ausgelassen.

Die Atlas-Angaben stehen in `inhalt.py` bei `atlas` und `HAUPT`. Die Nummer ist der Platz der Option in der Liste im Spiel (Quelle: poe2db). Bei Essence Dowsing und Crystalline Patterns rechnet die Seite die Nummer aus den aktuellen Preisen aus.

Die Preise der gesuchten Tablet-Mods stehen fest in `inhalt.py` (`TAFEL`), weil poe.ninja nur ganze Tablets kennt. Sie werden von Hand nachgetragen, die Grenze steht in `AB_T_CHAOS`.
