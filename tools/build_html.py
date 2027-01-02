#!/usr/bin/env python3
"""Baut die eigenständige index.html aus src/app.html + src/icon.svg + src/program.js + src/yoga.js + src/hang.js + src/kraft.js + src/costume.js + src/warm.js + src/fight.js + src/daily.js + src/plus.js + src/link.js + src/coach.js + src/mini.js und bettet die Schriften ein.

Aufruf: python3 tools/build_html.py <ausgabe.html>
Schriften: Ordner mit den entpackten npm-Paketen @fontsource/rajdhani, @fontsource/orbitron,
@fontsource/instrument-sans (Umgebungsvariable FONTS_DIR, Standard: tools/.cache).
"""
import base64, glob, os, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.environ.get('FONTS_DIR', os.path.join(REPO, 'tools', '.cache'))


def face(fam, pkg, w, extra=''):
    hits = glob.glob(os.path.join(FONTS, f'fontsource-{pkg}-*', 'package', 'files', f'{pkg}-latin-{w}-normal.woff2'))
    if not hits:
        sys.exit(f'Schrift fehlt: {pkg} {w}. Erst tools/build.sh fonts ausführen oder FONTS_DIR setzen.')
    b = base64.b64encode(open(hits[0], 'rb').read()).decode()
    return f"@font-face{{font-family:'{fam}';font-style:normal;font-weight:{w};font-display:swap;src:url(data:font/woff2;base64,{b}) format('woff2'){extra}}}"


fonts = [face('Rajdhani', 'rajdhani', w) for w in (600, 700)]
fonts += [face('HG Zahl', 'rajdhani', w, ';size-adjust:114%') for w in (600, 700)]  # 3.38: gut lesbare Ziffern, etwas größer als Rajdhani
fonts += [face('Orbitron', 'orbitron', w) for w in (600, 700, 800)]
fonts += [face('Instrument Sans', 'instrument-sans', w) for w in (400, 600)]

src = open(os.path.join(REPO, 'src', 'app.html'), encoding='utf-8').read().replace('/*FONTS*/', '\n'.join(fonts))
prog = open(os.path.join(REPO, 'src', 'program.js'), encoding='utf-8').read()
assert src.count('/*PROGRAM*/') == 1, 'Marker /*PROGRAM*/ fehlt in app.html'
src = src.replace('/*PROGRAM*/', prog)
yoga = open(os.path.join(REPO, 'src', 'yoga.js'), encoding='utf-8').read()
assert src.count('/*YOGA*/') == 1, 'Marker /*YOGA*/ fehlt in app.html'
src = src.replace('/*YOGA*/', yoga)
hang = open(os.path.join(REPO, 'src', 'hang.js'), encoding='utf-8').read()
assert src.count('/*HANG*/') == 1, 'Marker /*HANG*/ fehlt in app.html'
src = src.replace('/*HANG*/', hang)
kraft = open(os.path.join(REPO, 'src', 'kraft.js'), encoding='utf-8').read()
assert src.count('/*KRAFT*/') == 1, 'Marker /*KRAFT*/ fehlt in app.html'
src = src.replace('/*KRAFT*/', kraft)
costume = open(os.path.join(REPO, 'src', 'costume.js'), encoding='utf-8').read()
assert src.count('/*COSTUME*/') == 1, 'Marker /*COSTUME*/ fehlt in app.html'
src = src.replace('/*COSTUME*/', costume)
warm = open(os.path.join(REPO, 'src', 'warm.js'), encoding='utf-8').read()
assert src.count('/*WARM*/') == 1, 'Marker /*WARM*/ fehlt in app.html'
src = src.replace('/*WARM*/', warm)  # 3.14: Kategorie Aufwärmen
fight = open(os.path.join(REPO, 'src', 'fight.js'), encoding='utf-8').read()
assert src.count('/*FIGHT*/') == 1, 'Marker /*FIGHT*/ fehlt in app.html'
src = src.replace('/*FIGHT*/', fight)  # 3.15: Kategorie Kämpfen
daily = open(os.path.join(REPO, 'src', 'daily.js'), encoding='utf-8').read()
assert src.count('/*DAILY*/') == 1, 'Marker /*DAILY*/ fehlt in app.html'
src = src.replace('/*DAILY*/', daily)  # 3.24: Morgen-Check, Ampel, leichte Woche, Handy weg, Gewichtsziel, Alltag
plus_js = open(os.path.join(REPO, 'src', 'plus.js'), encoding='utf-8').read()
assert src.count('/*PLUS*/') == 1, 'Marker /*PLUS*/ fehlt in app.html'
src = src.replace('/*PLUS*/', plus_js)  # 3.28: Widget, leichte Woche bei Bedarf, Kraftziele, Bericht als Bild, Fotos, Abend-Hinweis, Kalender
link_js = open(os.path.join(REPO, 'src', 'link.js'), encoding='utf-8').read()
assert src.count('/*LINK*/') == 1, 'Marker /*LINK*/ fehlt in app.html'
src = src.replace('/*LINK*/', link_js)  # LINK: Auto-Backup, Health Connect, Live-Puls
coach_js = open(os.path.join(REPO, 'src', 'coach.js'), encoding='utf-8').read()
assert src.count('/*COACH*/') == 1, 'Marker /*COACH*/ fehlt in app.html'
src = src.replace('/*COACH*/', coach_js)  # COACH-HAKEN: Sonntags-Rückblick, Plateau-Hilfe, Hänge-Ziel
mini_js = open(os.path.join(REPO, 'src', 'mini.js'), encoding='utf-8').read()
assert src.count('/*MINI*/') == 1, 'Marker /*MINI*/ fehlt in app.html'
src = src.replace('/*MINI*/', mini_js)  # 3.31: Training minimieren
for _m, _f in (('/*ZEIT*/', 'zeit.js'), ('/*HAKEN*/', 'haken.js'), ('/*GRUPPEN*/', 'gruppen.js'), ('/*KOERPER3D*/', 'koerper3d.js'), ('/*KOERPER*/', 'koerper.js'), ('/*BEWEGUNG*/', 'bewegung.js'), ('/*K3*/', 'k3.js'), ('/*UEBUNG3D*/', 'uebung3d.js'), ('/*LOOK*/', 'look.js')):  # 3.33: Zeitwahl beim Start, tägliche Häkchen · 3.34: Einstellungen in Gruppen
    assert src.count(_m) == 1, 'Marker ' + _m + ' fehlt in app.html'
    src = src.replace(_m, open(os.path.join(REPO, 'src', _f), encoding='utf-8').read())
# 3.21 (@ Joschy): neue JAI-Clips (manifest.json Gruppe "neu321") nur aktivieren, wenn die Datei schon in android/assets/jai liegt
import json as _json
_man = _json.load(open(os.path.join(REPO, 'jai', 'manifest.json'), encoding='utf-8'))
_jd = os.path.join(REPO, 'android', 'assets', 'jai')
_ids = [e['id'] for g in ('neu321', 'riege322') for e in _man['groups'].get(g, []) if os.path.isfile(os.path.join(_jd, e['id'] + '.mp3'))]  # 3.22: + Riege-Namen
assert src.count('/*JAI321*/') == 1, 'Marker /*JAI321*/ fehlt in app.html'
src = src.replace('/*JAI321*/', ' '.join(_ids))
icon = open(os.path.join(REPO, 'src', 'icon.svg'), encoding='utf-8').read().strip()
assert src.count('<!--ICON-->') == 1, 'Marker <!--ICON--> fehlt in app.html'
src = src.replace('<!--ICON-->', icon)  # 3.7: App-Icon für die Start-Animation
page = ('<!doctype html><html lang="de"><head><meta charset="utf-8">'
        '<title>Homegym @ Joschy</title><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover,user-scalable=no">'
        '<meta name="theme-color" content="#03060b"></head><body>' + src + '</body></html>')
open(sys.argv[1], 'w', encoding='utf-8').write(page)
print('geschrieben', sys.argv[1], len(page), 'Zeichen')
