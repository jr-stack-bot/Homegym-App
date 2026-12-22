# Homegym 3.30 @ Joschy – t56: Doku passt zum Code
# 1) README: alle eingebundenen Dateien existieren, keine leeren alt-Texte außer bei Schmuck-Icons, nur Mittel, die GitHub darstellt
# 2) Version im README, in den Badges und im Download-Knopf = APP_VER = versionName, APK-Link zeigt auf eine vorhandene Datei, Größe stimmt
# 3) Zahlen im README stimmen mit der laufenden App bzw. den Dateien überein
# 4) docs/screenshots/VERSION = APP_VER, keine unbenutzten Bilder, zusammen < 10 MB, Kurzfilm < 4 MB, Social-Preview 1280×640
# 5) CHANGELOG: oberste Version = APP_VER, alle Sprungmarken haben ein Ziel
# Aufruf: python3 -I tests/t56.py   (baut index.html selbst, Port 9301)
import glob, os, re, subprocess, sys, tempfile, time
from PIL import Image
from playwright.sync_api import sync_playwright

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rd = lambda *p: open(os.path.join(R, *p), encoding='utf-8').read()
fails = []


def chk(c, msg):
    print(('ok   ' if c else 'FAIL ') + msg)
    if not c:
        fails.append(msg)


md, app, cl = rd('README.md'), rd('src', 'app.html'), rd('CHANGELOG.md')
ver = re.search(r'APP_VER\s*=\s*"([^"]+)"', app).group(1)

# 1) Dateien und Markdown
refs = set(re.findall(r'(?:src|srcset|href)="([^"]+)"', md)) | set(re.findall(r'\]\(([^)\s]+)\)', md))
local = {x.split('#')[0] for x in refs if not re.match(r'https?://|#', x)} - {''}
missing = [x for x in local if not os.path.exists(os.path.join(R, x))]
chk(len(local) > 30 and not missing, f'alle {len(local)} eingebundenen Dateien existieren {missing}')
ext = [x for x in refs if x.startswith('http') and '/jr-stack-bot/homegym-app/' not in x]
chk(not ext, f'keine fremden Dienste eingebunden {ext}')
imgs = re.findall(r'<img [^>]+>', md)
noalt = [i for i in imgs if not re.search(r'alt="[^"]{8,}"', i) and 'icon-' not in i]
chk(not noalt, f'jedes Bild hat einen alt-Text {noalt[:3]}')
chk(not re.search(r'<(style|script|div|span)\b|\sstyle=|\sclass=', md), 'kein CSS, JavaScript oder class/style im README')
chk(md.count('<details>') == md.count('</details>') and md.count('<table') == md.count('</table>'), 'details und Tabellen geschlossen')
chk('@ Joschy' in md, '„@ Joschy“ steht im README')

# 2) Version und Download
chk(re.findall(r'^Aktuell: \*\*([\d.]+)\*\*', md, re.M) == [ver], f'README nennt Version {ver}')
chk(re.search(r'^- \*\*([\d.]+)\*\*:', md, re.M).group(1) == ver, 'Versionsliste beginnt mit der aktuellen Version')
apk = re.findall(r'https://github\.com/jr-stack-bot/homegym-app/raw/main/releases/([^"\s)]+)', md)
fn = os.path.join(R, 'releases', f'Homegym-{ver}.apk')
chk(apk and set(apk) == {f'Homegym-{ver}.apk'} and os.path.isfile(fn), f'Download-Link zeigt auf Homegym-{ver}.apk {apk}')
mb = round(os.path.getsize(fn) / 1e6) if os.path.isfile(fn) else 0
yml = rd('android', 'apktool.yml')
chk(f"versionName: '{ver}'" in yml and "minSdkVersion: '24'" in yml, 'versionName passt, Android ab 7 (minSdk 24)')
knopf = rd('docs', 'grafik', 'download.svg')
chk(f'Homegym {ver} ' in knopf and f'Homegym {ver} für Android herunterladen (APK, {mb} MB)' in md, f'Knopf und alt-Text nennen {ver} und {mb} MB')
chk(f'Version: {ver}' in rd('docs', 'grafik', 'badge-version.svg') and f'alt="Version {ver}"' in md, 'Versions-Badge passt')

# 3) Zahlen aus der laufenden App
tmp = tempfile.mkdtemp(prefix='hg-t56-')
subprocess.run([sys.executable, os.path.join(R, 'tools', 'build_html.py'), os.path.join(tmp, 'index.html')], check=True, stdout=subprocess.DEVNULL)
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '9301', '--bind', '127.0.0.1', '-d', tmp], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.goto('http://127.0.0.1:9301/index.html?nosplash=1')
        pg.wait_for_function("typeof EX!=='undefined'&&typeof RGL!=='undefined'")
        n = pg.evaluate("""()=>({ex:Object.keys(EX).length,yoga:Object.keys(YP).length,warm:Object.keys(WX).length,fight:Object.keys(KF).length,gear:GEAR.length,
          themes:THEMES.length,cos:COSL.length,riege:RGL.length,rm:RGL.filter(r=>r[2]==='m').length,blocks:PROGRAM.length,units:PROGRAM.reduce((a,x)=>a+x.days.length,0),yw:YN,hang:HG_KEYS.length})""")
        pg.evaluate("()=>{LIBMODE='warm';go('lib')}")
        dehn = int(re.search(r'davon (\d+) dynamische', pg.inner_text('#v-lib')).group(1))
        b.close()
finally:
    srv.terminate()
tests = len(glob.glob(os.path.join(R, 'tests', 't*.py')))
clips = len(glob.glob(os.path.join(R, 'android', 'assets', 'jai', '*.mp3')))
for name, texts in {
    'Kraftübungen': [f'alt="{n["ex"]} Kraftübungen"', f'**{n["ex"]} animierte Kraft-Übungen**', f'mit {n["ex"]} Kraftübungen'],
    'Yoga': [f'{n["yoga"]} Haltungen und Flows in drei Stufen', f'{n["yoga"]} Yoga-Haltungen', f'{n["yw"]}-Wochen-Plan'],
    'Aufwärmen': [f'{n["warm"]} Aufwärmübungen', f'davon {dehn} dynamische Dehnungen'],
    'Kampf': [f'{n["fight"]} Übungen für Boxen', f'{n["fight"]} Kampf-Übungen'],
    'Geräte': [f'{n["gear"]} Geräte zur Auswahl', f'({n["gear"]} Geräte'],
    'Designs': [f'**{n["themes"]} Designs'], 'Kostüme': [f'{n["cos"]} Kampfsport-Kostüme'],
    'Riege': [f'{n["riege"]} frei erfundene Charaktere ({n["rm"]} Männer, {n["riege"] - n["rm"]} Frauen)'],
    'Plan': [f'{n["blocks"]} Blöcke mit je {n["units"] // n["blocks"]} Einheiten', f'mit {n["units"]} Einheiten'],
    'JAI-Clips': [f'Die {clips} Clips'], 'Testdateien': [f'alt="{tests} Testdateien"']}.items():
    bad = [t for t in texts if t not in md]
    chk(not bad, f'Zahl stimmt: {name} {bad or ""}')
chk(n['hang'] == 4 and 'Vier Stufen bis zum Handtuch-Hang' in md, 'Zahl stimmt: Hang-Stufen')
chk(f'Kraftübungen: {n["ex"]}' in rd('docs', 'grafik', 'badge-uebungen.svg') and f'Testdateien: {tests}' in rd('docs', 'grafik', 'badge-tests.svg'), f'Badges: {n["ex"]} Übungen, {tests} Testdateien')
listed = set(re.findall(r'^- `(t\w+)`:', md, re.M))
have = {os.path.basename(f)[:-3] for f in glob.glob(os.path.join(R, 'tests', 't*.py'))}
chk(listed == have, f'Testliste vollständig {sorted(listed ^ have)}')

# 4) Bilder
chk(rd('docs', 'screenshots', 'VERSION').strip() == ver, f'Screenshots sind von {ver} (sonst: python3 tools/make_screenshots.py)')
pics = [f for f in glob.glob(os.path.join(R, 'docs', '**', '*'), recursive=True) if f.endswith(('.png', '.webp', '.svg', '.gif'))]
unused = [os.path.relpath(f, R) for f in pics if os.path.relpath(f, R) not in local and not f.endswith('social-preview.png')]
chk(not unused, f'keine unbenutzten Bilder in docs/ {unused}')
total = sum(map(os.path.getsize, pics)) / 1e6
chk(total < 10, f'Bilder zusammen {total:.2f} MB (< 10)')
film = os.path.join(R, 'docs', 'grafik', 'ablauf.webp')
chk(os.path.getsize(film) < 4e6 and Image.open(film).n_frames > 50, f'Kurzfilm animiert, {os.path.getsize(film) / 1e6:.2f} MB (< 4)')
chk(Image.open(os.path.join(R, 'docs', 'social-preview.png')).size == (1280, 640), 'Social-Preview 1280×640')

# 5) CHANGELOG
heads = re.findall(r'^## Version (\S+)$', cl, re.M)
chk(heads and heads[0] == ver, f'CHANGELOG beginnt mit {ver}')
chk({f'version-{h.replace(".", "")}' for h in heads} == set(re.findall(r'\(#(version-\d+)\)', cl)), 'CHANGELOG: jede Version hat eine Sprungmarke')

print(f'FAILS: {len(fails)}')
sys.exit(1 if fails else 0)
