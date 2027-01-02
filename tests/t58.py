# Homegym 3.31 @ Joschy – t58: Training minimieren (src/mini.js)
# 3.34: die Einstellungen sind in Gruppen eingeklappt – der Test klappt sie vorher auf (setOpenAll, wie „Alle aufklappen“); geprüft wird dasselbe wie vorher.
# 1) Knopf „Minimieren“ in Aufwärmen, Satz, Pause, Halten, Yoga, Kampf: ≥ 44 px, aria-label, getrennt vom Beenden-X, nichts läuft über
# 2) Balken über den Reitern in allen Reitern, verdeckt keinen Knopf (360×780, 412×915), Antippen führt an dieselbe Stelle zurück; je 10× in Satz und Pause
# 3) Pause läuft weiter, Benachrichtigung und Bild-in-Bild wie bisher; Ende im Menü: „Pause vorbei – weiter“, kein Umspringen. Zeit-Übungen angehalten, gehen erst auf Tippen weiter
# 4) Gewicht, Wiederholungen, Notiz bleiben
# 5) Figur, Kostüm, Design, Stimme, Töne gelten nach der Rückkehr sofort
# 6) Sperren: zweite Einheit, Backup einspielen, Löschen, Entlastung; Geräte erst ab dem nächsten Training
# 7) Zurück-Taste, Lauter-Taste  8) Neustart durch Android  9) keine Hinweis-Karten
# 10) Ruhe: Figur zeichnet nicht, Balken höchstens 1× je Sekunde  11) Ergebnis eines Trainings mit und ohne Minimieren ist gleich
# Aufruf: python3 -I tests/t58.py  (HOMEGYM_OUT = Ordner mit index.html, Standard out/)
import os as _os
_REPO=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_OUTDIR=_os.environ.get('HOMEGYM_OUT',_os.path.join(_REPO,'out'))
_SHOTS=_os.environ.get('HOMEGYM_SHOTS','/tmp/homegym-shots-t58/');_os.makedirs(_SHOTS,exist_ok=True)
import asyncio,subprocess,time,sys,json,re
from playwright.async_api import async_playwright
srv=subprocess.Popen([sys.executable,'-m','http.server','9231','--bind','127.0.0.1','-d',_OUTDIR],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
U='http://127.0.0.1:9231/index.html?nosplash=1'
rd=lambda *a:open(_os.path.join(_REPO,*a),encoding='utf-8').read()
DATA=rd('tests','t52_data.js');LINK=re.search(r'MOCK="""(.*?)"""',rd('tests','t54.py'),re.S)[1]
NAT="""window.__nat=[];window.__vol=[];window.Android={trainingState:j=>__nat.push(JSON.parse(j)),isVisible:()=>true,restEnd:()=>0,wasPlayed:()=>false,setVolKey:v=>__vol.push(v),setSystemBars:()=>{},exit:()=>{window.__exit=1},saveBackup:()=>{},openBackup:()=>{window.__open=1}};"""
fails=[]
def chk(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg,flush=True);(None if c else fails.append(msg))
T0='2026-12-23T17:35:00+01:00';CHECK={'sl':7.5,'en':4,'mk':2,'wa':4}
BTN="""(root)=>{const R=document.querySelector(root),b=R.querySelector('.miniBtn');if(!b)return'fehlt';const r=b.getBoundingClientRect(),x=R.querySelector('#tClose,#yX,#kfX'),q=x&&x.getBoundingClientRect();const over=[...R.querySelectorAll('.tbar *')].filter(e=>e.getBoundingClientRect().right>innerWidth+1).length;
 return r.width>=43.5&&r.height>=43.5&&/minimieren/i.test(b.getAttribute('aria-label'))&&(!q||r.left>=q.right+40)&&r.right<=innerWidth&&!over&&document.elementFromPoint(r.x+r.width/2,r.y+r.height/2).closest('.miniBtn')===b?'ok':[r.width,r.height,r.left,q&&q.right,over].join()}"""
BAR="()=>{const b=$('#miniBar');return[miniOn()&&!b.hidden&&b.getBoundingClientRect().height>=44,$('#miA').textContent,$('#miB').textContent,$('#miT').textContent,$('#miL').textContent]}"
POS="()=>{const s=S.session;return JSON.stringify([s.phase,s.wi,s.ei,s.si,s.restEnd,s.log,$('#train').hidden,$('#rest').hidden])}"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();errs=[]
        async def page(w=360,h=780,st=None,link=False,o=None):
            c=await b.new_context(viewport={'width':w,'height':h},locale='de-DE',timezone_id='Europe/Berlin')
            await c.add_init_script("addEventListener('DOMContentLoaded',()=>{U3.off=true})")# 3.40: gestellte Uhr zeichnet sehr viele Bilder, ohne Grafikchip je fast 100 ms; 3D prüft t70
            await c.add_init_script(NAT)
            if link:await c.add_init_script(LINK)
            q=await c.new_page();q.on('pageerror',lambda e:errs.append(str(e)));q.on('console',lambda m:errs.append(m.text) if m.type in('error','warning') and 'GPU stall due to ReadPixels' not in m.text and '404' not in m.text else None)
            await q.clock.install(time=T0);await q.goto(U);await q.wait_for_timeout(200)
            if st is None:st=await q.evaluate(DATA,{'today':CHECK,'days':60,'block':1,'done':[],**(o or {})})
            async with q.expect_navigation():await q.evaluate("(st)=>{window.__hgLock=true;localStorage.setItem(KEY,JSON.stringify(st));location.reload()}",st)
            await q.wait_for_timeout(300);return q
        async def pause(q):await q.clock.pause_at((await q.evaluate("Date.now()"))/1000+1)
        go_="()=>{S.settings.voiceMode='off';startSession('A');}"
        work="()=>{S.session.phase='work';S.session.wu=null;save();renderTrain()}"
        for w,h in((360,780),(412,915)):
            T=f'{w}×{h}';q=await page(w,h);await pause(q)
            await q.click('#startBtn');await q.clock.run_for(500);chk(await q.evaluate(BTN,'#train')=='ok',f'{T} Aufwärmen: Knopf „Minimieren“ {await q.evaluate(BTN,"#train")}')
            # Aufwärm-Timer = Zeit-Übung
            await q.click('#wStart');await q.clock.run_for(20000);await q.click('#train .miniBtn');await q.clock.run_for(60000);r=await q.evaluate("[S.session.warmEnd,Math.round(S.session._pausedLeft),S.session.wi]");i=await q.evaluate(BAR)
            chk(r==[None,280,0] and i[0] and 'angehalten' in i[1],f'{T} Aufwärm-Timer angehalten, Balken sagt es {r} {i}')
            await q.click('#miniBar');await q.clock.run_for(3000);r=await q.evaluate("[$('#wTime').textContent,$('#wStart').textContent,S.session.warmEnd]");chk(r==['4:40','Timer fortsetzen',None],f'{T} zurück: Restzeit steht da, läuft erst auf Tippen weiter {r}')
            await q.click('#wStart');await q.clock.run_for(5000);chk(await q.evaluate("$('#wTime').textContent")=='4:35',f'{T} Aufwärm-Timer läuft ab 4:40 weiter');await q.click('#wSkipAll');await q.evaluate(work)
            # Satz: Werte, 10×
            await q.click('[data-w="1"]');await q.click('[data-r="1"]');await q.click('[data-r="1"]');chk(await q.evaluate(BTN,'#train')=='ok',f'{T} Satz: Knopf');await q.screenshot(path=f'{_SHOTS}/{w}_satz.png')
            p0=await q.evaluate(POS);same=[]
            for n in range(10):
                await q.click('#train .miniBtn');tab=['home','lib','hist','tips','set'][n%5];await q.click(f'[data-tab={tab}]');await q.clock.run_for(1000);i=await q.evaluate(BAR);await q.click('#miniBar');same.append(await q.evaluate(POS)==p0 and i[0] and i[1]=='Training läuft' and 'Bankdrücken · Satz 1 von' in i[2] and await q.evaluate("!miniOn()&&$('#miniBar').hidden"))
            chk(all(same),f'{T} Satz: 10× hin und her, Stand, Gewicht und Wiederholungen unverändert {same.count(True)}')
            # Balken verdeckt nichts
            await q.click('#train .miniBtn');cov=[]
            for tab in('home','lib','hist','tips','set'):
                await q.click(f'[data-tab={tab}]');await q.evaluate("setOpenAll&&TAB==='set'&&setOpenAll()");cov+=await q.evaluate("""()=>{const bar=$('#miniBar').getBoundingClientRect(),t=$('.tabs').getBoundingClientRect();if(Math.abs(bar.bottom-t.top)>2)return['Lücke '+(t.top-bar.bottom)];scrollTo(0,1e6);const L=[...document.querySelectorAll('#v-'+TAB+' button,#v-'+TAB+' input,#v-'+TAB+' summary')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height).slice(-6);return L.filter(e=>e.getBoundingClientRect().bottom>bar.top).map(e=>TAB+' '+(e.id||e.textContent).slice(0,20))}""")
            chk(not cov,f'{T} Balken liegt direkt über den Reitern, ganz unten bleibt jeder Knopf frei {cov}')
            await q.evaluate("scrollTo(0,0)");await q.click('[data-tab=set]');await q.screenshot(path=f'{_SHOTS}/{w}_einstellungen.png');await q.click('#miniBar')
            # Pause
            await q.click('#doneSet');await q.clock.run_for(2000);chk(await q.evaluate(BTN,'#rest')=='ok',f'{T} Pause: Knopf {await q.evaluate(BTN,"#rest")}');p0=await q.evaluate(POS);same=[]
            for n in range(10):
                l0=await q.evaluate("(S.session.restEnd-Date.now())/1000");await q.click('#rest .miniBtn');await q.clock.run_for(2000);i=await q.evaluate(BAR);await q.click('#miniBar');l1=await q.evaluate("(S.session.restEnd-Date.now())/1000");same.append(await q.evaluate(POS)==p0 and abs(l0-2-l1)<.3 and i[4]=='Pause' and re.match(r'\d:\d\d$',i[3]) is not None and await q.evaluate("$('#rt').textContent")!='' )
            chk(all(same),f'{T} Pause: 10× hin und her, die Zeit läuft weiter, gleiche Stelle {same.count(True)}')
            await q.click('#rest .miniBtn');n0=await q.evaluate("__nat[__nat.length-1]");chk(n0['active'] and n0['phase']=='rest' and n0['pip'],f'{T} Benachrichtigung und Bild-in-Bild melden die Pause weiter {n0.get("phase")}')
            r=await q.evaluate("()=>{appPip(true);const o=[$('#pipView').textContent.includes('Pause'),getComputedStyle($('#miniBar')).display];appPip(false);return o}");chk(r==[True,'none'],f'{T} Bild-in-Bild zeigt die Pause {r}')
            await q.click('[data-tab=hist]');await q.clock.run_for(240000);i=await q.evaluate(BAR);r=await q.evaluate("[TAB,miniOn(),$('#rest').hidden,S.session.si,$('#miniBar').classList.contains('over'),S.session.log[0].sets[1].rp>100]")
            chk(i[1]=='Pause vorbei – weiter' and r==['hist',True,True,1,True,True],f'{T} Pausenende im Menü: Balken sagt es deutlich, nichts springt um {i} {r}');await q.screenshot(path=f'{_SHOTS}/{w}_vorbei.png')
            await q.click('#miniBar');chk(await q.evaluate("[!!$('#doneSet'),$('#train').hidden,S.session.ei,S.session.si]")==[True,False,0,1],f'{T} danach direkt beim nächsten Satz');await q.context.close()
        # ---------- Halten ----------
        q=await page();await pause(q);await q.evaluate(go_);await q.evaluate("()=>{const s=S.session;s.phase='work';s.wu=null;const i=s.items.findIndex(x=>EX[x.ex].type==='time');if(i<0){s.items[0]={ex:'plank',sets:3,lo:30,hi:45,slot:0};s.log[0]={ex:'plank',sets:[1,2,3].map(()=>({w:0,r:30,done:false}))};s.ei=0}else s.ei=i;s.si=0;save();renderTrain()}")
        await q.click('#holdBtn');sec=await q.evaluate("HOLD.sec");await q.clock.run_for(10000);await q.click('#hMini');await q.clock.run_for(90000);i=await q.evaluate(BAR);r=await q.evaluate("[Math.round(HOLD.left),HOLD.end]");chk(r==[sec-10,None] and i[1]=='Halten angehalten',f'Halten: beim Minimieren angehalten {r} {i}')
        await q.click('#miniBar');await q.clock.run_for(5000);r=await q.evaluate("[$('#hT').textContent,!!$('#hGo')]");chk(r==[str(sec-10),True],f'Halten: zurück an derselben Sekunde, geht erst auf Tippen weiter {r}')
        await q.click('#hGo');await q.clock.run_for(5000);await q.click('#hStop');r=await q.evaluate("[curItem().ex,S.session.log[S.session.ei].sets[S.session.si].r,HOLD]");chk(r[1]==15 and r[2] is None,f'Halten: Pausen zählen nicht mit {r}')
        await q.click('#holdBtn');await q.clock.run_for(3000);await q.evaluate("appBack()");r=await q.evaluate("[miniOn(),Math.round(HOLD.left)]");chk(r==[True,sec-3],f'Halten: Zurück-Taste hält an, statt abzubrechen {r}')
        # Aufwärmsatz-Pause und freier Timer
        await q.click('#miniBar');await q.click('#hStop');await q.evaluate("ftStart(60)");await q.click('#train .miniBtn');await q.clock.run_for(10000);i=await q.evaluate(BAR);chk(i[3]=='0:50' and i[4]=='Timer' and await q.evaluate("$('#ftimer').hidden"),f'freier Timer läuft weiter und steht im Balken {i}');await q.context.close()
        # ---------- Yoga, Kampf ----------
        q=await page();await pause(q)
        for nm,start,root,run,btn in(('Yoga',"yStart('quick')",'#yoga','S.yrun','#yP'),('Kampf',"kfStart({quick:true})",'#fight','S.frun','#kfP')):
            await q.evaluate(start);await q.clock.run_for(20000);chk(await q.evaluate(BTN,root)=='ok',f'{nm}: Knopf {await q.evaluate(BTN,root)}');a=await q.evaluate(f"({{i:{run}.i,ph:{run}.ph}})")
            await q.click(root+' .miniBtn');l=await q.evaluate(run+'.left');await q.clock.run_for(120000);i=await q.evaluate(BAR);z=await q.evaluate(f"({{i:{run}.i,ph:{run}.ph}})");chk(a==z and i[0] and 'angehalten' in i[1] and await q.evaluate(run+'.left')==l,f'{nm}: angehalten, Balken {i[1:3]}')
            chk(await q.evaluate("(()=>{go('home');const b=$('#startBtn');return b.textContent})()")=='Weiter trainieren',f'{nm}: Start-Knopf führt zurück');await q.click('#startBtn');await q.clock.run_for(3000);chk(await q.evaluate(f"[!miniOn(),{run}.paused,{run}.left]")==[True,True,l],f'{nm}: gleiche Stelle, weiter erst auf Tippen')
            await q.click(btn);await q.clock.run_for(2000);chk(await q.evaluate(f"!{run}.paused&&({run}.end-Date.now())/1000<{l}"),f'{nm}: läuft weiter');await q.evaluate("appBack()");chk(await q.evaluate("miniOn()"),f'{nm}: Zurück-Taste minimiert');await q.evaluate("appBack()");await q.evaluate("()=>{S.yrun=null;S.frun=null;save();yClose();kfClose()}")
        await q.context.close()
        # ---------- Einstellungen, Sperren, Tasten, Karten, Ruhe ----------
        q=await page(link=True,o={'bkDays':60});await pause(q);await q.evaluate(go_);await q.evaluate(work);await q.clock.run_for(600)
        await q.evaluate("()=>{S.settings.fig='m';renderTrain()}");g0=await q.evaluate("[$('#cv')._g,getComputedStyle(document.documentElement).getPropertyValue('--arc').trim(),!!$('#cv')._cos]");await q.click('#train .miniBtn');await q.click('[data-tab=set]');await q.evaluate("setOpenAll()")
        await q.evaluate("setOpenAll()");await q.evaluate("()=>{const b=document.querySelector('[data-fig=f]');b?b.click():(S.settings.fig='f',save())}");await q.evaluate("()=>{const t=document.querySelector('[data-theme-k=toxic],[data-th=toxic],[data-thk=toxic]');t?t.click():applyTheme('toxic');S.settings.sound=false;save()}");await q.click('#miniBar');await q.clock.run_for(300)
        g1=await q.evaluate("[$('#cv')._g,getComputedStyle(document.documentElement).getPropertyValue('--arc').trim(),S.settings.sound,__nat[__nat.length-1].sound]");chk(g0[0]=='m' and g1[0]=='f' and g1[1]!=g0[1] and g1[2:]==[False,False],f'Figur, Design und Töne gelten sofort {g0} → {g1}')
        await q.click('#train .miniBtn');s0=await q.evaluate("JSON.stringify([S.session,S.prog,S.settings.deload,S.settings.autoDeload,S.history.length])")
        r=await q.evaluate("""()=>{const o=[];const T=()=>$('#toast').textContent;const f=(n,fn)=>{$('#toast').textContent='';fn();o.push([n,T(),$('#sheetBg').hidden,$('#yoga').hidden,$('#fight').hidden])};go('home');f('Kraft',()=>startSession('B'));f('Yoga',()=>yStart('quick'));f('Kampf',()=>kfStart({quick:true}));f('Hang',()=>hgRun('pause'));f('Backup',()=>importBackup());f('Datei',()=>importBackupText(backupText()));
          go('set');setOpenAll();f('Löschen',()=>$('#reset').click());f('Entlastung',()=>document.querySelector('[data-deload="1"]').click());f('Woche 4',()=>document.querySelector('[data-adl="0"]').click());return o}""")
        chk(all('Training' in x[1] and x[2] and x[3] and x[4] for x in r) and len(r)==9 and not await q.evaluate("window.__open") and await q.evaluate("JSON.stringify([S.session,S.prog,S.settings.deload,S.settings.autoDeload,S.history.length])")==s0,f'gesperrt mit kurzem Hinweis, Training unverändert {[(x[0],x[1]) for x in r]}')
        r=await q.evaluate("()=>{const a=JSON.stringify(S.session.items);S.profile.gear=['db'];const c=adaptSession();const b=JSON.stringify(S.session.items);S.session.min;return[c,a===b,JSON.stringify(planItems('A',false,1))!==a]}");chk(r==[False,True,True],f'Geräte: laufendes Training bleibt, gilt ab dem nächsten {r}')
        r=await q.evaluate("()=>{go('home');return[$('#startBtn').textContent,volArmed(),hgVolKey('up'),S.session.log[0].sets.filter(x=>x.done).length,__vol[__vol.length-1],document.querySelectorAll('#v-home #coCard,#v-home #bkHint,#v-home #abHint,#v-home #d2Card,#v-home #dlHint').length]}");chk(r==['Weiter trainieren',False,False,0,False,0],f'„Weiter trainieren“, Lauter-Taste im Menü ohne Wirkung, keine Hinweis-Karten {r}')
        r=await q.evaluate("()=>{const o=[];go('set');setOpenAll();appBack();o.push([miniOn(),TAB,$('#train').hidden]);o.push([volArmed(),__vol[__vol.length-1]]);appBack();o.push([miniOn(),!!S.session,$('#sheetBg').hidden]);openMonth();appBack();o.push([miniOn(),$('#sheetBg').hidden]);appBack();o.push([miniOn(),!!window.__exit]);return o}");chk(r==[[False,'set',False],[True,True],[True,True,True],[True,True],[False,False]],f'Zurück: Menü → Training → minimiert; Blatt schließt zuerst; beendet nie {r}')
        await q.click('#doneSet');await q.evaluate("appBack()");chk(await q.evaluate("[miniOn(),!!S.session.restEnd]")==[True,True],'Zurück in der Pause minimiert, die Pause läuft weiter')
        await q.clock.resume();r=await q.evaluate("""async()=>{go('home');const _r=renderCanvas;let n=0,m=0;renderCanvas=function(...a){n++;return _r(...a)};const o=new MutationObserver(()=>m++);o.observe($('#miniBar'),{subtree:true,childList:true,characterData:true});await new Promise(r=>setTimeout(r,4000));renderCanvas=_r;return[n,m]}""");chk(r[0]<=3 and 2<=r[1]<=5,f'minimiert: Figur ruht (nur das Standbild der Startseite wird gezeichnet), Balken höchstens 1× je Sekunde {r}')
        r=await q.evaluate("[__L.log.filter(x=>x[0]==='hrStop').length,S.session.start<Date.now()]");chk(r==[0,True],f'Live-Puls und Gesamtdauer laufen weiter {r}')
        # Neustart durch Android
        async with q.expect_navigation():await q.evaluate("location.reload()")
        await q.wait_for_timeout(500);i=await q.evaluate(BAR);r=await q.evaluate("[miniOn(),TAB,!!S.session.restEnd,S.session.log[0].sets[0].done]");chk(i[0] and i[4]=='Pause' and r==[True,'home',True,True],f'Neustart in der Pause: Balken und Pause sind wieder da {i} {r}')
        await pause(q);st=await q.evaluate("(()=>{S.session.restEnd=Date.parse('2026-12-23T17:34:55+01:00');return JSON.parse(JSON.stringify(S))})()");await q.context.close();q=await page(st=st);i=await q.evaluate(BAR);await q.click('#miniBar');r=await q.evaluate("[!!$('#doneSet'),S.session.si,S.session.min]");chk(i[1]=='Pause vorbei – weiter' and r==[True,1,None],f'Neustart nach dem Pausenende: Hinweis, dann nächster Satz {i} {r}');await q.context.close()
        # ---------- Live-Puls: Test, „Anderer“, erstes Verbinden im Menü ----------
        q=await page(link=True);LOG="__L.log.filter(x=>/^hr(Start|Stop|Scan|Clear|Pair)/.test(x[0])).map(x=>x.slice(0,2).join(':'))"
        await q.evaluate(go_);await q.evaluate(work);K=await q.evaluate("'t'+S.session.start");HRV="()=>[HR.key,__L.hr.st,!!HR.t,/132/.test(($('#trainInner .hrmini')||{}).textContent||''),HR.test]"
        async def suche():
            await q.evaluate("go('set')");await q.evaluate("setOpenAll()");await q.click('#hrNew');await q.wait_for_selector('[data-hrp="0"]')
        await q.click('#train .miniBtn');await suche();await q.click('[data-hrp="0"]');await q.wait_for_timeout(200);v0=await q.evaluate("[HR.key,__L.hr.st]");await q.click('#miniBar');await q.wait_for_timeout(100)
        r=await q.evaluate(HRV);chk(v0==[K,'on'] and r==[K,'on',True,True,0],f'erstes Verbinden im minimierten Training: Puls läuft danach von selbst {v0} {r}')
        await q.click('#train .miniBtn');await q.evaluate("go('set');setOpenAll()");await q.evaluate("__L.log.length=0");await q.click('#hrTest');await q.wait_for_timeout(300);a=await q.evaluate(LOG);await q.click('#hrTest');await q.wait_for_timeout(100);b_=await q.evaluate(LOG);r=await q.evaluate("[HR.key,__L.hr.st,!!HR.t]")
        chk(a==['hrStart:'+K] and 'hrStop' not in b_ and 'hrClear' not in b_ and r==[K,'on',True],f'„Jetzt testen“ im Training: dieselbe Aufzeichnung und Verbindung laufen durch {b_} {r}')
        await q.click('#hrTest');await q.click('#miniBar');await q.wait_for_timeout(100);r=await q.evaluate(HRV);chk(r==[K,'on',True,True,0],f'Rückkehr mitten im Test: Puls läuft weiter {r}')
        await q.click('#train .miniBtn');await suche();v=await q.evaluate("__L.hr.st");await q.evaluate("__L.log.length=0");await q.evaluate("closeSheet()");await q.wait_for_timeout(900);l=await q.evaluate(LOG);r=await q.evaluate("[HR.key,__L.hr.st]");chk(v=='off' and r==[K,'on'] and l.count('hrStart:'+K)==1 and 'hrClear' not in l,f'„Anderer“ abgebrochen: einmal neu verbunden, Kurve bleibt {l}')
        await suche();await q.click('[data-hrp="0"]');await q.wait_for_timeout(200);await q.click('#miniBar');await q.wait_for_timeout(100);r=await q.evaluate(HRV);chk(r==[K,'on',True,True,0],f'„Anderer“ gewählt: Puls läuft weiter {r}')
        await q.evaluate("()=>{S.session=null;save();closeTrain();go('set');setOpenAll()}");await q.evaluate("__L.log.length=0");await q.click('#hrTest');await q.wait_for_timeout(100);await q.click('#hrTest');l=await q.evaluate(LOG);chk(l==['hrStart:','hrStop'],f'ohne Training: Test verbindet und trennt wie bisher {l}');await q.context.close()
        # ---------- gleiches Ergebnis, Notiz ----------
        RES=[]
        base=None
        for mini in(False,True):
            q=await page(st=base)
            if base is None:base=await q.evaluate("JSON.parse(localStorage.getItem(KEY))")
            await q.clock.pause_at('2026-12-23T18:00:00+01:00')
            await q.evaluate("()=>{S.settings.voiceMode='off';Math.random=()=>.3;renderCanvas=()=>{};/* Zeichnen kostet hier nur Zeit, geprüft wird das Ergebnis */startSession('A');S.session.phase='work';save();renderTrain()}");k=0
            async def hop(tab):
                if mini:await q.evaluate("(t)=>{appBack();go(t)}",tab);await q.clock.run_for(3000);await q.evaluate("miniBack()")
                else:await q.clock.run_for(3000)
            while await q.evaluate("S.session.phase")!='done' and k<120:
                k+=1;tab=['set','hist','lib','home','tips'][k%5];await hop(tab)
                if await q.evaluate("!$('#rest').hidden"):
                    if k%3==0:await q.clock.fast_forward(400000)
                    else:await q.evaluate("$('#rs').click()")
                    continue
                await q.clock.run_for(2000);await q.evaluate("(k)=>{if(k%4===0){const b=document.querySelector('[data-w=\"1\"]');b&&b.click()}if(k%5===0){const b=document.querySelector('[data-r=\"-1\"]');b&&b.click()}($('#wuNext')||document.querySelector('[data-effdone=\"ok\"]')||$('#doneSet')).click()}",k)
            await q.fill('#sNote','Schulter gut');await hop('home');note=await q.evaluate("$('#sNote').value");await q.click('#saveS');RES.append(await q.evaluate("[S.history[S.history.length-1],S.prog,S.session,miniOn()]"));chk(note=='Schulter gut' and k<120,f'{"mit" if mini else "ohne"} Minimieren zu Ende geführt, Notiz bleibt ({k} Schritte)');await q.context.close()
        chk(RES[0]==RES[1] and RES[0][2] is None and RES[1][3] is False,f'Ergebnis mit und ohne Minimieren gleich: {len(RES[0][0]["log"])} Übungen, {sum(len(l["sets"]) for l in RES[0][0]["log"])} Sätze, {RES[0][0]["dur"]} s')
        if RES[0]!=RES[1]:print(json.dumps(RES[0])[:1500]);print(json.dumps(RES[1])[:1500])
        chk(not errs,f'keine Konsolenfehler {errs[:4]}');await b.close()
try:asyncio.run(main())
except Exception as e:chk(False,f'Abbruch {type(e).__name__}: {str(e)[:500]}');raise
finally:
    srv.kill();print('FAILS:',len(fails))
    if fails and sys.exc_info()[0] is None:sys.exit(1)
