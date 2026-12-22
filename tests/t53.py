# Homegym 3.30 @ Joschy – t53: Leistung und Sauberkeit
# 0) Version 3.30 (Text) / versionCode 45, Backup-Format 5, 8 Berechtigungen, WebView und Sprachausgabe werden beim Beenden freigegeben
# 1) Start-Animation: Hose und Beine bleiben beim Hüpfen in jedem Schritt (1/120 s) verbunden – Geometrie und gezeichnete Pixel; Hände fest an der Stange
# 2) Figuren-Schleife steht: Startseite, unter Pause/Übungsblatt, aus dem Bild gescrollt, Hintergrund, Mini-Fenster – und läuft danach an derselben Stelle weiter
# 3) 120 Hz: gleichmäßig jedes zweite Bild (60/s), 60/90 Hz jedes Bild; Bewegung hängt nur an der Zeit
# 4) keine liegenbleibenden Timer: nach Training, Yoga, Kampf und freiem Timer läuft auf der Startseite kein Intervall
# 5) Zwischenspeicher: nach Training, Bearbeiten, Löschen, Import und Tageswechsel gleiche Anzeige wie nach einem Neustart
# 6) Abnahme 3.29: Start-Knopf bei langer Pause und bei Grün mit harten Aktivitäten über der Leiste (360×780), Pfeil neben „Wasser · Trainingstag“ in derselben Zeile
# 7) Fehler werden aufgezeichnet statt verschluckt, unlesbarer Speicher bleibt als Kopie, „Satz erledigt“ speichert einmal
# Aufruf: python3 -I tests/t53.py  (HOMEGYM_OUT = Ordner mit index.html, Standard out/)
import os as _os
_REPO=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_OUTDIR=_os.environ.get('HOMEGYM_OUT',_os.path.join(_REPO,'out'))
_SHOTS=_os.environ.get('HOMEGYM_SHOTS','/tmp/homegym-shots-t53/');_os.makedirs(_SHOTS,exist_ok=True)
import asyncio,subprocess,time,sys,json,io
from PIL import Image
from playwright.async_api import async_playwright
srv=subprocess.Popen([sys.executable,'-m','http.server','8953','-d',_OUTDIR],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
B='http://127.0.0.1:8953/index.html';U=B+'?nosplash=1'
DATA=open(_os.path.join(_REPO,'tests','t52_data.js'),encoding='utf-8').read()
fails=[]
def chk(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg,flush=True);(None if c else fails.append(msg))
DI='2026-12-22T17:35:00+01:00';OK={'sl':7,'en':4,'mk':2,'wa':4}
IV="""(()=>{const I=setInterval.bind(window),C=clearInterval.bind(window);window.__iv=new Map();window.setInterval=(f,ms,...a)=>{const id=I(f,ms,...a);__iv.set(id,ms);return id};window.clearInterval=id=>{__iv.delete(id);C(id)};
 window.__raf=0;const R=requestAnimationFrame.bind(window);window.requestAnimationFrame=f=>R(t=>{window.__raf++;f(t)});window.__set=0;const s=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(this===localStorage&&k==='homegym.v1')window.__set++;return s.call(this,k,v)}})()"""
HOOK="()=>{window.__c=[];const r=renderCanvas;renderCanvas=window.renderCanvas=(c,n)=>{__c.push(c);return r(c,n)}}"
WORK="S.settings.sound=false;S.settings.voiceMode='off';startSession('A');S.session.phase='work';if(S.session.wu)S.session.wu.skip=true;openTrain();"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();errs=[]
        async def page(w=360,h=780,url=U,now=None,init=None,**kw):
            c=await b.new_context(viewport={'width':w,'height':h},locale='de-DE',timezone_id='Europe/Berlin',**kw);await c.add_init_script(IV)
            if init:await c.add_init_script(init)
            q=await c.new_page();q.on('pageerror',lambda e:errs.append(str(e)))
            if now:await q.clock.install(time=now)
            await q.goto(url);await q.wait_for_timeout(400);return q
        async def put(q,st):
            async with q.expect_navigation():await q.evaluate("st=>{window.__hgLock=true;localStorage.setItem(KEY,JSON.stringify(st));location.reload()}",st)
            await q.wait_for_timeout(500)
        rd=lambda *a:open(_os.path.join(_REPO,*a),encoding='utf-8').read()
        # ---------- 0 ----------
        q=await page();v=await q.evaluate("[APP_VER,typeof APP_VER,BK_VER]");y=rd('android','apktool.yml');mf=rd('android','AndroidManifest.xml')
        chk(v==['3.30','string',5] and "versionCode: '45'" in y and "versionName: '3.30'" in y,f'Version 3.30 (Text), versionCode 45, Backup-Format 5 {v}')
        J=rd('java','de','joschy','homegym','MainActivity.java');od=J[J.index('void onDestroy()'):J.index('dispatchKeyEvent(')]
        chk(mf.count('<uses-permission')==8 and 'INTERNET' not in mf and '.destroy()' in od and 'bridge.close()' in od and od.index('web = null')<od.index('.destroy()'),'keine neue Berechtigung; WebView und Sprachausgabe werden beim Beenden freigegeben')
        await q.context.close()
        # ---------- 1 Intro ----------
        q=await page(412,915,B,init="const _st=setTimeout;window.setTimeout=(f,ms,...a)=>ms===7800?0:_st(f,ms,...a)",device_scale_factor=2);await q.wait_for_selector('#splash.run')
        await q.evaluate("()=>{window.__an=document.getAnimations();__an.forEach(a=>a.pause());window.__at=t=>__an.forEach(a=>{a.currentTime=t})}")
        r=await q.evaluate("""()=>{const R=s=>document.querySelector('#splash '+s).getBoundingClientRect();const out=[];for(let t=1900;t<3700;t+=1000/120){__at(t);const s=R('#hgUpper > path'),l=R('#hgLegL > path'),sh=R('#hgLegL > rect'),h=R('#hgHands'),a=R('#hgBar');out.push([t,s.bottom-l.top,h.top-a.top,h.left-a.left,sh.bottom,s.bottom])}return out}""")
        bad=[x for x in r if x[1]<1];st=[]
        for x in bad:
            if st and x[0]-st[-1][1]<20:st[-1][1]=x[0]
            else:st.append([x[0],x[0]])
        chk(len(r)>200 and not bad,f'Intro: Beine reichen in allen {len(r)} Schritten in die Hose; Lücken: {[[round(a),round(c)] for a,c in st]} ms')
        g=[x for x in r if x[0]<3500]# danach hängen die Funkel-Sterne an der Stange
        chk(max(x[2] for x in g)-min(x[2] for x in g)<.05 and max(x[3] for x in g)-min(x[3] for x in g)<.05,'Intro: Hände bleiben fest an der Stange')
        up=[x[5] for x in r];chk(max(up)-up[0]>8 and up[0]-min(up)>8,f'Intro: Hocke und Hüpfer sind weiter da (Hose {max(up)-up[0]:.1f} px tief, {up[0]-min(up):.1f} px hoch)')
        await q.evaluate("""()=>{const f=document.querySelector('#splash #hgFig');const keep=new Set(f.querySelectorAll('*'));for(let e=f;e;e=e.parentElement)keep.add(e);for(const e of document.querySelectorAll('body *'))if(!keep.has(e)&&!e.closest('defs'))e.style.setProperty('visibility','hidden','important');
          for(let e=f.parentElement;e;e=e.parentElement){e.style.setProperty('background','#00ff00','important');e.style.filter='none'}}""")
        await q.evaluate("__at(2000)");bx=await q.evaluate("(()=>{const s=document.querySelector('#splash #hgUpper > path').getBoundingClientRect();return[s.left,s.top,s.width,s.height]})()");gaps=[]
        for i in range(46):
            t=2000+i*1000/30;await q.evaluate("t=>__at(t)",t);im=Image.open(io.BytesIO(await q.screenshot(clip={'x':bx[0]-4,'y':bx[1]-24,'width':bx[2]+8,'height':90}))).convert('RGB');W,H=im.size;px=im.load();free=0
            # Zeilen, in denen unterhalb der Hosen-Oberkante und oberhalb der Schuhe gar nichts gezeichnet ist
            rows=[all(px[x,yy][1]>200 and px[x,yy][0]<90 and px[x,yy][2]<90 for x in range(0,W,2)) for yy in range(H)];f=rows.index(False) if False in rows else 0;l=H-1-rows[::-1].index(False);free=sum(rows[f:l+1])
            if free:gaps.append((round(t),free))
        chk(not gaps,f'Intro: keine leere Pixelzeile zwischen Kopf und Schuhen {gaps[:6]}');await q.context.close()
        # ---------- 2 Schleife ----------
        q=await page();await put(q,await q.evaluate(DATA,{'today':OK}));await q.evaluate(HOOK)
        CNT="async(ms)=>{const n=__c.length,r=__raf;await new Promise(x=>setTimeout(x,ms));const s=new Set(__c.slice(n));return{n:__c.length-n,raf:__raf-r,at:[...s].map(c=>(c.closest('#sheet,#rest,#train,#yoga,#fight,#v-lib')||{}).id||'?')}}"
        for t in('lib','hist','set','home'):await q.evaluate(f"go('{t}')");await q.wait_for_timeout(500)
        x=await q.evaluate(CNT,800);chk(x['n']==0 and x['raf']==0,f'Startseite nach allen Reitern: keine Zeichenschleife {x}')
        await q.evaluate(WORK);await q.wait_for_timeout(500);x=await q.evaluate(CNT,800);chk(x['n']>3 and x['at']==['train'],f'Satz-Bildschirm: Figur läuft {x}')
        await q.evaluate("openExSheet('bench')");await q.wait_for_timeout(500);x=await q.evaluate(CNT,800);chk(x['n']>3 and x['at']==['sheet'],f'Übungsblatt darüber: nur die Figur im Blatt {x}')
        await q.evaluate("closeSheet()");await q.wait_for_timeout(300);x=await q.evaluate(CNT,600);chk(x['n']>3 and x['at']==['train'],f'Blatt zu: Figur im Training läuft weiter {x}')
        ph=await q.evaluate("""async()=>{const c=[...RUN].find(c=>c.closest('#train'));const P=()=>performance.now()-c._t0;const a=P(),t=performance.now();openExSheet('bench');await new Promise(r=>setTimeout(r,1500));closeSheet();await new Promise(r=>setTimeout(r,250));return{ruhe:performance.now()-t,weiter:P()-a}}""")
        chk(ph['weiter']<ph['ruhe']-900,f'Bewegung geht nach der Ruhe an derselben Stelle weiter {ph}')
        await q.evaluate("document.querySelector('#doneSet').click()");await q.wait_for_timeout(500);x=await q.evaluate(CNT,800);chk('train' not in x['at'],f'Pause: Figur darunter steht {x}')
        await q.evaluate("document.querySelector('#rs').click();window.__sp=document.createElement('div');__sp.style.height='4000px';const t=document.querySelector('#train .stage').parentElement;t.insertBefore(__sp,t.firstChild)");await q.wait_for_timeout(600)
        x=await q.evaluate(CNT,700);chk(x['n']==0 and x['raf']==0,f'aus dem Bild gescrollt: steht {x}')
        await q.evaluate("__sp.remove()");await q.wait_for_timeout(500);x=await q.evaluate(CNT,600);chk(x['n']>3,f'wieder im Bild: läuft {x}')
        await q.evaluate("()=>{Object.defineProperty(document,'hidden',{get:()=>true,configurable:true});document.dispatchEvent(new Event('visibilitychange'))}");await q.wait_for_timeout(300);x=await q.evaluate(CNT,700);chk(x['n']==0 and x['raf']==0,f'App im Hintergrund: steht {x}')
        await q.evaluate("()=>{delete document.hidden;document.dispatchEvent(new Event('visibilitychange'))}");await q.wait_for_timeout(400);x=await q.evaluate(CNT,600);chk(x['n']>3,f'zurück im Vordergrund: läuft {x}')
        await q.evaluate("appPip(true)");await q.wait_for_timeout(300);x=await q.evaluate(CNT,600);chk(x['n']==0,f'Mini-Fenster: Figur steht {x}');await q.evaluate("appPip(false)");await q.wait_for_timeout(300);x=await q.evaluate(CNT,600);chk(x['n']>3,'nach dem Mini-Fenster läuft sie wieder')
        x=await q.evaluate("()=>{const a=__set;document.querySelector('#doneSet').click();const n=__set-a;document.querySelector('#rs').click();return n}");chk(x==1,f'„Satz erledigt“ speichert genau einmal ({x})')
        # ---------- 3 Zeichenrate ----------
        x=await q.evaluate("""()=>{const o=window.requestAnimationFrame;const c=[...RUN].find(c=>c.closest('#train'));const res={};window.requestAnimationFrame=()=>0;for(const hz of[60,90,120]){const n0=__c.length;const T=performance.now()+1e5*hz;c._last=0;const D=[];let l=0;for(let i=0;i<hz;i++){const n=__c.length;loop(T+i*1000/hz);if(__c.length>n){if(l)D.push(Math.round((i*1000/hz-l)*10)/10);l=i*1000/hz}}res[hz]=[__c.length-n0,[...new Set(D)]]}window.requestAnimationFrame=o;rafOn=false;c._last=0;c._t0=performance.now();if(typeof animKick==='function'){animT=-1e9;animKick()}else{rafOn=true;o(loop)}return res}""")
        chk(x['60'][0]==60 and x['90'][0]==90 and x['120'][0]==60 and len(x['120'][1])==1,f'Bilder je Sekunde bei 60/90/120 Hz: {x["60"][0]}/{x["90"][0]}/{x["120"][0]}, Abstand bei 120 Hz gleichmäßig {x["120"][1]} ms')
        # ---------- 4 Timer ----------
        LEFT="[...__iv.values()]"
        await q.evaluate("()=>{while(S.session.phase==='work'){const it=S.session.log[S.session.ei];for(const s of it.sets)s.done=true;S.session.ei++;if(S.session.ei>=S.session.items.length)S.session.phase='done'}renderTrain();document.querySelector('#saveS').click()}");await q.wait_for_timeout(400)
        x=await q.evaluate(LEFT);chk(x==[] and await q.evaluate("S.session===null&&TAB==='home'"),f'nach dem Training läuft kein Intervall {x}')
        await q.evaluate("yStart('quick')");await q.wait_for_timeout(300);a=await q.evaluate(LEFT);await q.evaluate("S.yrun=null;yClose()");x=await q.evaluate(LEFT);chk(a and x==[],f'nach Yoga kein Intervall {a} → {x}')
        await q.evaluate("kfStart({})");await q.wait_for_timeout(300);a=await q.evaluate(LEFT);await q.evaluate("S.frun=null;kfClose()");x=await q.evaluate(LEFT);chk(a and x==[],f'nach Kämpfen kein Intervall {a} → {x}')
        await q.evaluate("ftStart(30)");a=await q.evaluate(LEFT);await q.evaluate("ftToggle()");m=await q.evaluate(LEFT);await q.evaluate("ftToggle()");n=await q.evaluate(LEFT);await q.evaluate("ftCancel()");x=await q.evaluate(LEFT);chk(a==[250] and m==[] and n==[250] and x==[],f'freier Timer: tickt nur, wenn er läuft {a}/{m}/{n}/{x}')
        await q.evaluate("ftStart(30)");await q.reload();await q.wait_for_timeout(500);x=await q.evaluate("[[...__iv.values()],!!S.timer.run]");chk(x==[[250],True],f'freier Timer läuft nach einem Neustart weiter {x}');await q.evaluate("ftCancel()")
        await q.evaluate(WORK);await q.wait_for_timeout(300);x=await q.evaluate("(()=>{const e=document.querySelector('#ftimer');return e&&!e.hidden})()");chk(x,'freier Timer erscheint im Training sofort');await q.evaluate("S.session=null;save();closeTrain()");await q.wait_for_timeout(200);chk(await q.evaluate("document.querySelector('#ftimer').hidden"),'… und verschwindet auf der Startseite');await q.context.close()
        # ---------- 5 Zwischenspeicher ----------
        q=await page(now=DI);await put(q,await q.evaluate(DATA,{'days':120,'today':OK}))
        SNAP="""()=>{const R={};for(const k of HSUBS.map(s=>s[0])){HSUB=k;go('hist');const f=document.querySelector('#photoCard');if(f)f.remove();/* Fotos laden asynchron */R[k]=document.querySelector('#v-hist').innerText}go('home');R.home=document.querySelector('#v-home').innerText;R.exp=expFile('all','sets',Date.now()).text;R.stats=JSON.stringify([gapDays()>1,doneUnits().length,mgWeeks(9)],(k,v)=>v instanceof Map?[...v]:v instanceof Set?[...v]:v);R.n=S.history.length;return R}"""
        async def same(l):
            await q.clock.set_fixed_time(await q.evaluate("Date.now()/1000"));a=await q.evaluate(SNAP);await q.evaluate("save()");await q.reload();await q.wait_for_timeout(500);c=await q.evaluate(SNAP);d=[k for k in a if a[k]!=c[k]];chk(not d,f'{l}: Anzeige wie nach einem Neustart ({a["n"]} Einheiten) {d}');return a
        s0=await same('Ausgangsstand')
        await q.evaluate(WORK+"for(const l of S.session.log)for(const s of l.sets){s.done=true;s.w=s.w?s.w+20:0}S.session.phase='done';renderTrain();document.querySelector('#saveS').click()");s1=await same('nach einem Training');chk(s1['n']==s0['n']+1 and s1['home']!=s0['home'] and s1['kraft']!=s0['kraft'] and s1['kalender']!=s0['kalender'],'… und die neue Einheit ist überall drin')
        await q.evaluate("openHist(3);const n=document.querySelector('#hNote');n.value='Schulter t53';n.oninput();closeSheet()");s2=await same('nach dem Bearbeiten (Notiz)');chk('Schulter t53' in s2['exp'] or await q.evaluate("S.history[3].note==='Schulter t53'"),'… Notiz ist gespeichert')
        await q.evaluate("openHist(S.history.length-1);document.querySelector('#delH').click();[...document.querySelectorAll('#sheet button')].find(b=>b.textContent==='Löschen').click()");s3=await same('nach dem Löschen der letzten Einheit');chk(s3['n']==s0['n'] and s3['kraft']==s0['kraft'],'… Bestwerte wie vor dem Training')
        await q.evaluate("openHist(10);document.querySelector('#delH').click();[...document.querySelectorAll('#sheet button')].find(b=>b.textContent==='Löschen').click()");s4=await same('nach dem Löschen mitten im Verlauf');chk(s4['n']==s0['n']-1 and s4['alltag']!=None and s4['exp']!=s3['exp'],'… Einheit ist weg')
        bk=await q.evaluate("(st)=>{const k=JSON.parse(backupText());k.state?k.state.history.splice(0,5):0;return JSON.stringify(k)}",None)
        async with q.expect_navigation(timeout=15000):await q.evaluate("t=>{importBackupText(t);[...document.querySelectorAll('#sheet button')].find(b=>b.textContent==='Wiederherstellen').click()}",bk)
        await q.wait_for_timeout(600);await same('nach dem Backup-Import')
        await q.evaluate("go('home')");h=await q.evaluate("document.querySelector('#v-home').innerText");await q.clock.set_fixed_time('2026-12-23T06:10:00+01:00');await q.evaluate("appResume()");h2=await q.evaluate("document.querySelector('#v-home').innerText");chk(h!=h2 and 'speichern' in h2.lower(),'Tageswechsel: neuer Morgen-Check erscheint beim Zurückkehren');await same('nach dem Tageswechsel');await q.context.close()
        # ---------- 6 Abnahme 3.29 ----------
        for w,h in((360,780),(412,800),(412,915)):
            q=await page(w,h,now=DI);res=[]
            for z in('pause','hart','pause+hart','nach'):
                await put(q,await q.evaluate(DATA,{'done':['A'],'today':OK}))
                r=await q.evaluate("""z=>{for(const k in dly().days)if(k!==todayKey()&&k>dkShift(todayKey(),-8)){dly().days[k].sl=6.5;dly().days[k].en=3;delete dly().days[k].act}
                  if(/pause/.test(z)){const sh=16*864e5-(Date.now()-new Date(S.history[S.history.length-1].date));for(const x of S.history)x.date=new Date(new Date(x.date).getTime()-sh).toISOString()}
                  if(/hart/.test(z)){dlyPut(dkShift(todayKey(),-1),{act:[{k:'kampf',min:90,h:4},{k:'sonst',min:45,h:3}]});dlyPut(todayKey(),{act:[{k:'lauf',min:45,h:4},{k:'yoga',min:60,h:3}]})}
                  if(z==='nach')S.history[S.history.length-1].date=new Date(Date.now()-36e5).toISOString();renderHome();const $=s=>document.querySelector(s);const l=$('#hWaFold .label'),c=$('#hWaFold .chev').getBoundingClientRect(),rg=document.createRange();rg.selectNodeContents(l.firstChild);const t=rg.getBoundingClientRect();
                  return{btn:$('#startBtn').getBoundingClientRect().bottom,bar:$('.tabs').getBoundingClientRect().top,gap:!!$('#gapHint'),act:!!$('#ampAct'),lab:l.textContent.trim(),zeile:c.top<t.bottom&&c.bottom>t.top&&t.height<30}}""",z)
                res.append((z,round(r['btn']),round(r['bar'])));
                if z!='nach':chk(r['btn']<=r['bar'] and (r['gap'] or 'pause' not in z) and (r['act'] or 'hart' not in z),f'{w}×{h} {z}: Start-Knopf {r["btn"]:.0f} über der Leiste {r["bar"]:.0f}')
                else:chk('Trainingstag' in r['lab'] and r['zeile'],f'{w}×{h}: Pfeil in derselben Zeile wie „{r["lab"]}“')
                await q.screenshot(path=f'{_SHOTS}t53_{w}x{h}_{z}.png')
            await q.context.close()
        # ---------- 7 Fehler sichtbar ----------
        BR="window.Android=new Proxy({},{get:(t,k)=>k==='trainingState'||k==='widgetPush'?()=>{throw new Error('Brücke kaputt')}:k==='widgetPull'?()=>'{}':undefined})"
        q=await page(init=BR);await put(q,await q.evaluate(DATA,{'today':OK}));await q.evaluate(WORK+"S.session=null;save();closeTrain()");await q.wait_for_timeout(600);r=await q.evaluate("({l:hgErr.l.map(x=>x.w),toast:!document.querySelector('#toast').hidden})")
        chk('Trainings-Benachrichtigung' in r['l'] and 'Widget aktualisieren' in r['l'] and not r['toast'],f'Fehler der Brücke werden aufgezeichnet, ohne Meldung {sorted(set(r["l"]))}')
        await q.evaluate("go('set')");x=await q.evaluate("(()=>{const e=document.querySelector('#errBtn');if(!e)return null;e.click();return document.querySelector('#sheet').innerText})()");chk(bool(x) and 'Brücke kaputt' in x,'… und stehen in den Einstellungen zum Nachlesen');await q.context.close()
        q=await page();x=await q.evaluate("(()=>{go('set');return[hgErr.l.length,!!document.querySelector('#errBtn')]})()");chk(x==[0,False],f'ohne Fehler keine Zeile {x}')
        await q.evaluate("window.__hgLock=true;localStorage.setItem(KEY,'{kaputt')");await q.reload();await q.wait_for_timeout(500);x=await q.evaluate("[localStorage.getItem(KEY+'.defekt'),hgErr.l.length]");chk(x==['{kaputt',1],f'unlesbarer Speicher bleibt als Kopie {x}');await q.context.close()
        chk(not errs,f'keine JavaScript-Fehler {errs[:3]}');await b.close()
    print('FAILS:',len(fails));print('ALL OK' if not fails else 'NICHT OK');return 1 if fails else 0
rc=1
try:rc=asyncio.run(main())
finally:srv.kill()
sys.exit(rc)
