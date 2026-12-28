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

Die gesuchten Tablet-Mods stehen in `inhalt.py` (`TAFEL`), bewusst ohne Preise. Ein Mod kommt auf die Liste, wenn ihn mindestens zwei Quellen als gut nennen. Der weiße Rahmen heißt: bringt mindestens 1 Div. Die Unique Tablets darunter kommen mit Preis von poe.ninja und erscheinen ab `AB_T_CHAOS`.
