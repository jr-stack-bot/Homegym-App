#!/usr/bin/env python3
"""Homegym @ Joschy – erzeugt alle Bilder in docs/screenshots/ neu.

    python3 tools/make_screenshots.py            # alle Bilder
    python3 tools/make_screenshots.py satz pause # nur einzelne Motive (zum Ausprobieren)

Ablauf: index.html aus src/ bauen (tools/build_html.py) -> lokaler Server auf Port 9300 ->
erfundene Demo-Daten (8 Wochen, ohne Namen) -> Playwright/Chromium, 412x915, Faktor 2.
Festes Datum, feste Zufallszahlen und feste Animationsphase: gleicher Stand = gleiche Bilder.

Voraussetzungen: Python-Playwright mit Chromium, Pillow, Schriften ("tools/build.sh fonts",
anderer Ordner per FONTS_DIR). Die App wird wo möglich über ihre eigenen Funktionen gesteuert,
damit kleine Änderungen an der Oberfläche nichts kaputt machen. Scheitert ein Motiv, laufen die
anderen weiter; dann bleibt docs/screenshots unverändert und das Skript endet mit Fehler.
"""
import asyncio, base64, io, os, re, shutil, subprocess, sys, tempfile, time, urllib.request

from PIL import Image, ImageDraw
from playwright.async_api import async_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = os.path.join(REPO, 'docs', 'screenshots')
PORT = 9300
URL = f'http://127.0.0.1:{PORT}/index.html?nosplash=1'
DAY = '2026-12-22'                       # Dienstag
MORNING, EVENING = DAY + 'T06:10:00+01:00', DAY + 'T17:30:00+01:00'
W, H = 412, 915
PHASE = 900                              # ms in der Bewegung, bei denen alle Figuren stehen bleiben
THEMES = ['arc', 'ironman', 'toxic', 'cyber', 'sunset', 'ice', 'stealth', 'day']
CHECK = {'sl': 6, 'en': 3, 'mk': 3, 'wa': 5}       # ergibt eine gelbe Ampel
GOOD = {'sl': 7.5, 'en': 4, 'mk': 1, 'wa': 6}

# Math.random mit festem Startwert (Hintergrund-Effekte, Sprüche in der Pause)
SEED_JS = """(()=>{let s=4711;Math.random=()=>{s=(s*9301+49297)%233280;return s/233280}})()"""

# 8 Wochen erfundene Daten. o: today (Morgen-Check oder null), theme, block, done, gear
DATA_JS = """(o)=>{let seed=23;const rnd=()=>{seed=(seed*9301+49297)%233280;return seed/233280};const dk0=todayKey();
 const gear=o.gear||["barbell","rack","bench","db","pullbar","band","grips","bag","tread","cross"];
 const st={settings:{...DEF.settings,voiceMode:'off',goal:3,theme:o.theme||'arc',quick:false},history:[],next:0,session:null,protein:{d:dk0,g:o.today?55:0,log:o.today?[25,30]:[]},body:[],
  profile:{name:'Sportler',gear,gearV:3,preset:'custom',db37:1,db318:1,weights:{db:[4,6,8,10,12,14,16,18,20,22,24],kb:[],band:[]}},daily:{v:1,cfg:{gLo:80,gHi:81},days:{}},plan327:1};
 const W0={bench:60,benchpause:52.5,ohpdb:14,lateral:6,ohext:12,chestrow:18,dbrow:22,curl:10,bbcurl:25,hammer:10,squat:70,pausesquat:60,deadlift:90,rdl:60,revlunge:12,calf:22,hipthrust:60,goblet:22,stepup:10,row:45,dbbench:20,incline:18};
 const days=st.daily.days,P='ABC',done=[];let u=0,block=1,cyc=1,short=false;const N=56;
 for(let i=N;i>=1;i--){const k=dkShift(dk0,-i),wd=wdOf(k);const sl=short?5.5:Math.round((6.4+rnd()*1.7)*2)/2;short=false;
  days[k]={sl,en:Math.max(1,Math.min(5,Math.round(sl-3.4+rnd()*1.1))),mk:1+Math.floor(rnd()*3),wa:Math.floor(6+rnd()*7),t:dT(k)+6.2*36e5};
  if(wd===6)days[k].act=[{k:'kampf',min:90,h:4}];if(wd===7&&rnd()<.5)days[k].act=[{k:'yoga',min:25,h:2}];
  if(wd===1)st.body.push({d:k,kg:Math.round((78.4+(N-i)*.022+rnd()*.3)*10)/10});
  if(wd===1||wd===3||wd===5){if(wd===3&&rnd()<.25)continue;const p=P[u%3];const late=rnd()<.3;const end=new Date(dT(k));end.setHours(late?21:18,Math.floor(rnd()*45),0,0);if(late)short=true;
   const good=sl>=7;const log=planItems(p,false,block).map(it=>{const e=EX[it.ex];const base=(W0[it.ex]!=null?W0[it.ex]:10)*(1+u*.009);
     const w=e.type==='bw'||e.type==='time'||e.type==='band'?0:wNear(it.ex,base*(block===4?.6:1));
     const sets=[];for(let s=0;s<it.sets;s++)sets.push({w,r:e.type==='time'?it.lo:Math.max(it.lo-1,Math.round(it.hi-s*.8-rnd()*(good?.6:2))),done:true});
     const q=rnd();return{ex:it.ex,sets,z:[it.lo,it.hi],eff:q<.12?'easy':q<(good?.82:.5)?'ok':'hard'}});
   const rec={date:end.toISOString(),plan:p,day:p,week:block,dur:3600+Math.floor(rnd()*420),unit:true,cyc,log};if(block===4)rec.deload=true;st.history.push(rec);
   u++;done.push(p);if(done.length>=3){done.length=0;block=block%4+1;if(block===1)cyc++}}}
 if(o.today)days[dk0]={...o.today,t:dT(dk0)+6*36e5};
 st.prog={v:1,block:o.block||block,done:o.done||done.slice(),cycle:cyc,units:u,dlLeft:0,dlAt:0};
 st.plus={v:1,goals:{bench:100,squat:125,deadlift:145},d2:{},cal:{days:[1,3,5],t:'17:30',wk:4}};
 st.bkLast=new Date(Date.now()-6*864e5).toISOString();st.hang={v:1,tests:[{d:dkShift(dk0,-57),s:18},{d:dkShift(dk0,-29),s:27},{d:dkShift(dk0,-1),s:36}],pauses:[]};
 return st}"""

# Alle Figuren an derselben Stelle der Bewegung anhalten
FREEZE_JS = """(ph)=>{for(const c of [...RUN]){if(!c.isConnected){RUN.delete(c);continue}RUN.delete(c);c._t0=0;c._done=false;renderCanvas(c,ph)}
 const t=document.querySelector('#toast');if(t)t.hidden=true}"""


class Shots:
    def __init__(self, browser, tmp):
        self.b, self.tmp, self.errors, self.ctx = browser, tmp, [], None

    async def open(self, when=EVENING, data=None, h=H):
        """Frische Seite zur Zeit `when` mit Demo-Daten (data = Optionen für DATA_JS)."""
        if self.ctx:
            await self.ctx.close()
        self.ctx = await self.b.new_context(viewport={'width': W, 'height': h}, device_scale_factor=2,
                                            locale='de-DE', timezone_id='Europe/Berlin')
        await self.ctx.add_init_script(SEED_JS)
        pg = await self.ctx.new_page()
        pg.on('pageerror', lambda e: self.errors.append(str(e)))
        await pg.clock.install(time=when)
        await pg.clock.pause_at(when.replace(':00+', ':05+'))
        await pg.goto(URL)
        await pg.clock.run_for(800)
        st = await pg.evaluate(DATA_JS, {'today': GOOD, **(data or {})})
        async with pg.expect_navigation():
            await pg.evaluate("(st)=>{window.__hgLock=true;localStorage.setItem(KEY,JSON.stringify(st));location.reload()}", st)
        await pg.evaluate("document.fonts.ready")
        await pg.clock.run_for(1200)
        self.pg = pg
        return pg

    async def js(self, code, arg=None, ms=600):
        r = await self.pg.evaluate(code, arg)
        await self.pg.clock.run_for(ms)
        return r

    async def png(self, **kw):
        await self.js(FREEZE_JS, PHASE, 50)
        data = await self.pg.screenshot(animations='disabled', caret='hide', **kw)
        return Image.open(io.BytesIO(data)).convert('RGB')

    def save(self, img, name):
        # 256 Farben: deutlich kleiner, auf den dunklen Flächen nicht zu sehen
        img.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(
            os.path.join(self.tmp, name + '.png'), optimize=True)

    async def shot(self, name, **kw):
        self.save(await self.png(**kw), name)

    async def scroll_to(self, sel, top=16, box=None):
        """Element an den oberen Rand holen (in der Seite oder in einem Overlay wie #train)."""
        await self.js("""([sel,top,box])=>{const e=document.querySelector(sel);if(!e)throw new Error('fehlt: '+sel);
          const b=box?document.querySelector(box):null;const y=e.getBoundingClientRect().top-top;if(b)b.scrollTop+=y;else window.scrollBy(0,y)}""",
                      [sel, top, box], 100)


# ---------------------------------------------------------------- Motive
async def morgencheck(s):
    await s.open(MORNING, {'today': None})
    await s.js("()=>{const c=(k,v)=>{const b=document.querySelector(`[data-d${k}=\"${v}\"]`);if(b)b.click()};c('en',3);c('mk',3)}")
    await s.shot('morgencheck')


async def start(s):
    await s.open(data={'today': CHECK})
    await s.shot('start')


async def ampel(s):
    await s.open(data={'today': CHECK})
    await s.js("()=>ampStart(nextUnit(),()=>{})")
    await s.shot('ampel')


async def to_work(s, plan, item=0, data=None):
    """Krafttraining starten und direkt zur Übung `item` (Nummer oder ID) springen."""
    await s.open(data=data)
    await s.js("""([plan,item])=>{startSession(plan);openTrain();const ss=S.session;const i=typeof item==='number'?item:ss.items.findIndex(x=>x.ex===item);
      if(i<0)throw new Error('Übung nicht im Plan: '+item);ss.phase='work';ss.ei=i;ss.si=0;renderTrain()}""", [plan, item])


async def satz(s):
    await to_work(s, 'A', 'bench')
    await s.shot('satz')


async def steigerung(s):
    await to_work(s, 'C', 0)
    await s.js("()=>{const t=document.querySelector('#train');t.scrollTop=t.scrollHeight}", None, 200)
    await s.shot('steigerung')


async def pause(s):
    await to_work(s, 'A', 'bench')
    await s.js("()=>{const w=document.querySelector('#wuSkip');if(w)w.click()}")
    await s.js("()=>document.querySelector('#doneSet').click()", None, 33000)
    await s.shot('pause')


async def alltag(s):
    await s.open()
    await s.js("()=>{go('hist');HSUB='alltag';renderHist()}")
    await s.shot('alltag')
    await s.scroll_to('#dInsCard')
    await s.shot('zusammenhaenge')


async def zyklusplan(s):
    await s.open(data={'block': 2, 'done': ['A']}, h=1100)
    await s.js("()=>openMonth()")
    await s.shot('zyklusplan')


async def kraftziele(s):
    await s.open()
    await s.js("()=>{go('hist');HSUB='kraft';renderHist()}")
    await s.scroll_to('#goalCard')
    await s.shot('kraftziele')


async def monatsbericht(s):
    await s.open()
    url = await s.js("()=>repPng(todayKey().slice(0,7)).url")
    img = Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB')
    s.save(img.resize((720, round(img.height * 720 / img.width)), Image.LANCZOS), 'monatsbericht')


async def export(s):
    await s.open()
    await s.js("()=>{go('hist');window.Android={shareFile:()=>true,saveFile:()=>{}};openExport()}")
    await s.shot('export')


async def widget(s):
    # Vorschaubild, das auch Android in der Widget-Auswahl zeigt, auf dunklem Hintergrund
    w = Image.open(os.path.join(REPO, 'android', 'res', 'drawable-nodpi', 'wg_preview.png')).convert('RGBA')
    bg = Image.new('RGBA', (w.width + 96, w.height + 96), (29, 39, 51, 255))
    bg.alpha_composite(w, (48, 48))
    s.save(bg.convert('RGB'), 'widget')


async def uebungen(s):
    await s.open()
    await s.js("()=>go('lib')")
    await s.shot('uebungen')


async def yoga(s):
    await s.open()
    await s.js("()=>{LIBMODE='yoga';go('lib')}")
    await s.shot('yoga_bibliothek')
    await s.js("()=>{yStart('quick')}", None, 14000)
    await s.shot('yoga')


async def aufwaermen(s):
    await s.open()
    await s.js("()=>{LIBMODE='warm';go('lib')}")
    await s.shot('aufwaermen')


async def kaempfen(s):
    await s.open()
    await s.js("()=>{LIBMODE='fight';go('lib')}")
    await s.shot('kaempfen')


async def auswertung(s):
    await s.open()
    await s.js("()=>{go('hist');HSUB='kraft';renderHist()}")
    await s.shot('auswertung')


async def hang_test(s):
    await s.open()
    await s.js("()=>{go('hist');HSUB='kraft';renderHist()}")
    sel = await s.js("()=>{const c=[...document.querySelectorAll('#hsub .card')].find(e=>/Hang-Test/i.test(e.querySelector('.label')?.textContent||''));if(!c)throw new Error('Hang-Test-Karte fehlt');c.id=c.id||'shotHang';return '#'+c.id}")
    await s.scroll_to(sel, 90)
    await s.shot('hang_test')


async def griffkraft(s):
    await s.open()
    await s.js("""()=>{startSession('B');openTrain();const ss=S.session;const i=ss.items.findIndex(x=>x.blk);if(i<0)throw new Error('kein Griffkraft-Block');ss.phase='work';ss.ei=i;ss.si=0;renderTrain()}""")
    await s.shot('griffkraft')


async def ohne_geraete(s):
    await s.open(data={'gear': []})
    await s.js("""()=>{startSession('A');openTrain();const ss=S.session;let i=ss.items.findIndex(x=>/Wasserflasche/.test(EX[x.ex].n));if(i<0)i=0;ss.phase='work';ss.ei=i;ss.si=0;renderTrain()}""")
    await s.shot('ohne_geraete')


async def geraete(s):
    await s.open()
    await s.js("()=>{go('set');SET_OPEN.add('gear');renderSet()}")
    await s.scroll_to('#gearCard', 12)
    await s.shot('geraete')


async def designs(s):
    await s.open()
    await s.js("()=>go('set')")
    await s.scroll_to('#themeCard', 110)
    await s.shot('designs')
    frames = []
    for t in THEMES:
        await s.open(data={'theme': t, 'today': CHECK})
        frames.append((await s.png()).resize((W // 2, H // 2), Image.LANCZOS))
    row = Image.new('RGB', (4 * (W // 2 + 12) + 12, 2 * (H // 2 + 12) + 12), (90, 96, 104))
    for i, f in enumerate(frames):
        row.paste(f, (12 + i % 4 * (W // 2 + 12), 12 + i // 4 * (H // 2 + 12)))
    s.save(row, 'designs_vergleich')


# Eigene Tafel über der App: die Figuren zeichnet dieselbe Engine wie im Training
GALLERY_JS = """([title,cols,h,cells,z])=>{const o=document.createElement('div');o.id='shotGallery';
 o.style.cssText='position:fixed;inset:0;z-index:999;background:var(--bg);padding:20px 14px;overflow:hidden';
 o.innerHTML=`<h1 style="font-size:28px;margin:0 0 12px">${title}</h1><div style="display:grid;grid-template-columns:repeat(${cols},1fr);gap:8px">`+
  cells.map((c,i)=>`<div class="card" style="padding:6px;gap:2px;margin:0"><div class="label">${c.l}</div><div style="height:${h}px;overflow:hidden;position:relative"><canvas data-i="${i}" style="position:absolute;width:${z*100}%;height:${h*z}px;left:${(1-z)*50}%;top:${(1-z)*(z>1?72:50)}%;display:block"></canvas></div></div>`).join('')+
  `</div><p class="muted" style="text-align:center;font-size:12px">@ Joschy</p>`;document.body.appendChild(o);
 for(const cv of o.querySelectorAll('canvas')){const c=cells[+cv.dataset.i];cv._cos={[c.g]:null};cv._chr={[c.g]:c.chr||null};attachAnim(cv,c.key,{g:c.g,still:1})}}"""


async def figuren(s):
    await s.open()
    cells = [{'l': 'Mann · Langhantel', 'g': 'm', 'key': 'squat'}, {'l': 'Frau · Langhantel', 'g': 'f', 'key': 'squat'},
             {'l': 'Mann · Drücken', 'g': 'm', 'key': 'bench'}, {'l': 'Frau · Drücken', 'g': 'f', 'key': 'bench'},
             {'l': 'Mann · Kreuzheben', 'g': 'm', 'key': 'deadlift'}, {'l': 'Frau · Kreuzheben', 'g': 'f', 'key': 'deadlift'}]
    await s.js("(c)=>{for(const x of c)x.key=(EX[x.key]&&animOf(x.key))||x.key}", cells, 0)
    await s.js(GALLERY_JS, ['Mann &amp; Frau', 2, 232, cells, 1.2])
    await s.shot('figuren')


async def riege(s):
    await s.open()
    cells = await s.js("""()=>{S.extras=Object.assign(exS(),{u:1});/* Freischaltung nur im Speicher dieser Wegwerf-Seite */
      return RGL.map(r=>({l:r[1],g:r[2],chr:r[0]}))}""")
    cells.sort(key=lambda c: c['g'] != 'm')
    # Grundhaltung mit freien Händen, damit Frisur und Outfit gut zu sehen sind
    stand = await s.js("()=>Object.keys(AN).find(k=>/stand|tadasana|berg/i.test(k))||'squat'")
    for c in cells:
        c['key'] = stand
    await s.js(GALLERY_JS, ['Die Riege', 2, 122, [cells[i // 2 + 5 * (i % 2)] for i in range(10)], 1.9])
    await s.shot('riege')


MOTIFS = [morgencheck, start, ampel, satz, steigerung, pause, alltag, zyklusplan, kraftziele, monatsbericht, export, widget,
          uebungen, yoga, aufwaermen, kaempfen, auswertung, hang_test, griffkraft, ohne_geraete, geraete, designs, figuren, riege]


def banner(tmp):
    """Vier Bildschirme als Handys nebeneinander."""
    names = ['start', 'satz', 'pause', 'alltag']
    pw, ph, gap = 390, 866, 30
    img = Image.new('RGB', (len(names) * pw + (len(names) + 1) * gap, ph + 2 * gap), (3, 6, 11))
    mask = Image.new('L', (pw, ph), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, pw - 1, ph - 1), 28, fill=255)
    for i, n in enumerate(names):
        x = gap + i * (pw + gap)
        img.paste(Image.open(os.path.join(tmp, n + '.png')).convert('RGB').resize((pw, ph), Image.LANCZOS), (x, gap), mask)
        ImageDraw.Draw(img).rounded_rectangle((x - 1, gap - 1, x + pw, gap + ph), 29, outline=(40, 110, 135), width=2)
    img.quantize(colors=256, dither=Image.Dither.NONE).save(os.path.join(tmp, 'banner.png'), optimize=True)


def app_version():
    src = open(os.path.join(REPO, 'src', 'app.html'), encoding='utf-8').read()
    return re.search(r'APP_VER\s*=\s*"([^"]+)"', src).group(1)


async def run(only, tmp):
    failed = []
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--font-render-hinting=none', '--force-color-profile=srgb', '--disable-gpu'])
        s = Shots(b, tmp)
        for f in MOTIFS:
            if only and f.__name__ not in only:
                continue
            try:
                await f(s)
                print('ok    ', f.__name__, flush=True)
            except Exception as e:
                failed.append(f.__name__)
                print('FEHLER', f.__name__, str(e).split('\n')[0], flush=True)
        await b.close()
    if s.errors:
        failed.append('JavaScript: ' + '; '.join(sorted(set(s.errors))[:3]))
    return failed


def main():
    only = set(sys.argv[1:])
    build, tmp = tempfile.mkdtemp(prefix='hg-build-'), tempfile.mkdtemp(prefix='hg-shots-')
    subprocess.run([sys.executable, os.path.join(REPO, 'tools', 'build_html.py'), os.path.join(build, 'index.html')], check=True)
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1', '-d', build],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            time.sleep(.1)
            if srv.poll() is not None:
                sys.exit(f'Server startet nicht – ist Port {PORT} belegt?')
            try:
                urllib.request.urlopen(f'http://127.0.0.1:{PORT}/index.html').close()
                break
            except OSError:
                pass
        failed = asyncio.run(run(only, tmp))
    finally:
        srv.terminate()
        srv.wait()
        shutil.rmtree(build, ignore_errors=True)
    if only:
        sys.exit(f'Nur Probe, Bilder liegen in {tmp}' + (f' – Fehler: {failed}' if failed else ''))
    if failed:
        sys.exit(f'Nicht alles erzeugt, docs/screenshots bleibt unverändert. Fehler: {failed} (Teilergebnis: {tmp})')
    banner(tmp)
    os.makedirs(DEST, exist_ok=True)
    for n in os.listdir(DEST):               # alte Motive entfernen
        if n.endswith('.png'):
            os.remove(os.path.join(DEST, n))
    for n in sorted(os.listdir(tmp)):
        shutil.move(os.path.join(tmp, n), os.path.join(DEST, n))
    shutil.rmtree(tmp, ignore_errors=True)
    with open(os.path.join(DEST, 'VERSION'), 'w', encoding='utf-8') as f:
        f.write(app_version() + '\n')
    pngs = [n for n in os.listdir(DEST) if n.endswith('.png')]
    size = sum(os.path.getsize(os.path.join(DEST, n)) for n in pngs)
    print(f'{len(pngs)} Bilder, {size / 1e6:.2f} MB, Version {app_version()}')


if __name__ == '__main__':
    main()
