# Homegym 3.31 @ Joschy – t57: Zusammenspiel von Verbindungen (link.js) und Coach (coach.js) auf dem Stand 3.30
# 1) Reihenfolge der Module, Version 3.41 / versionCode 56, 12 Berechtigungen, kein INTERNET
# 2) Startseite: genau eine Hinweis-Karte nach Vorrang (leichte Woche → Rückblick → Maßnahme → Auto-Backup gestört → Backup fällig → Plateau),
#    Start-Knopf ohne Scrollen frei (360×780, 412×915), nie zwei Backup-Hinweise, auch bei „Coach: Aus“
# 3) Schlaf: übernommener Bandwert genau, sonst die Eingabe, nie beides (von Hand geändert: t55)
# 4) Rückblick nie beim Zeichnen der Startseite, höchstens eine Woche je Häppchen, nur nach Änderungen
# 5) Übungsliste: nach dem Kategorie-Sprung unter Last keine leeren Vorschaubilder; danach Ruhe
# 6) Bank/Kiste hell, SZ-Stange mit zwei Scheiben
# 7) Update von 3.29, 3.30, 3.31, 3.33, 3.34, 3.35, 3.36, 3.37, 3.38, 3.39 und 3.40 ohne Verlust, alle lesen ein 3.41-Backup
# 8) ganzes Training mit Pulsmesser-Attrappe bis zum Speichern, ohne Fehler
# Aufruf: python3 -I tests/t57.py  (HOMEGYM_OUT = Ordner mit index.html, Standard out/)
import os as _os
_REPO=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_OUTDIR=_os.environ.get('HOMEGYM_OUT',_os.path.join(_REPO,'out'))
_SHOTS=_os.environ.get('HOMEGYM_SHOTS','/tmp/homegym-shots-t57/');_os.makedirs(_SHOTS,exist_ok=True)
import asyncio,subprocess,time,sys,json,re,zipfile,tempfile
from playwright.async_api import async_playwright
_V=tempfile.mkdtemp(prefix='hg-t57-')
for v in('3.29','3.30','3.31','3.33','3.34','3.35','3.36','3.37','3.38','3.39','3.40'):
    _os.makedirs(_os.path.join(_V,v))
    with zipfile.ZipFile(_os.path.join(_REPO,'releases',f'Homegym-{v}.apk')) as z:open(_os.path.join(_V,v,'index.html'),'wb').write(z.read('assets/index.html'))
_os.symlink(_os.path.abspath(_OUTDIR),_os.path.join(_V,'neu'))
srv=subprocess.Popen([sys.executable,'-m','http.server','9221','--bind','127.0.0.1','-d',_V],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
U=lambda v='neu':f'http://127.0.0.1:9221/{v}/index.html?nosplash=1'
rd=lambda *a:open(_os.path.join(_REPO,*a),encoding='utf-8').read()
DATA=rd('tests','t52_data.js')
_t54=rd('tests','t54.py');MOCK=re.search(r'MOCK="""(.*?)"""',_t54,re.S).group(1)  # dieselbe Brücken-Attrappe wie t54
fails=[]
def chk(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg,flush=True);(None if c else fails.append(msg))
DI='2026-12-22T17:35:00+01:00';FR='2026-12-25T17:35:00+01:00'
CHECK={'sl':7.5,'en':4,'mk':2,'wa':4}
SEL='#d2Card,#dlHint,#coCard,#abHint,#bkHint'
FL=[90,92,94,94,93.8,94.1,94,93.9,94,93.9]
PLAT="""(v)=>{const now=Date.now(),n=v.length;S.history=v.map((x,i)=>({date:new Date(now-((n-1-i)*7+3)*864e5).toISOString(),plan:'A',week:1,dur:4000,unit:true,cyc:1,log:[{ex:'bench',z:[5,8],eff:'ok',sets:[1,2,3,4].map(()=>({w:x/1.2,r:6,done:true}))}]}));S.prog={v:1,block:1,done:[],cycle:2,units:n,dlLeft:0,dlAt:0}}"""
ST="""(sel)=>{const k=[...document.querySelectorAll('#v-home '+sel.split(',').join(',#v-home '))].map(e=>e.id+(e.dataset.co?':'+e.dataset.co:''));const s=$('#startBtn').getBoundingClientRect(),t=$('.tabs').getBoundingClientRect();return{k,y:scrollY,frei:s.top>=0&&s.bottom<=t.top,s:Math.round(s.bottom),t:Math.round(t.top)}}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();errs=[]
        async def page(v='neu',w=360,h=780,now=DI,mock=False,clock=True):
            c=await b.new_context(viewport={'width':w,'height':h},locale='de-DE',timezone_id='Europe/Berlin')
            if mock:await c.add_init_script(MOCK)
            q=await c.new_page();q.on('pageerror',lambda e:errs.append(f'{v}: {e}'));q.on('console',lambda m:errs.append(f'{v} {m.type}: {m.text}') if m.type in('error','warning') and 'GPU stall due to ReadPixels' not in m.text and 'favicon' not in m.text and '404' not in m.text and 'willReadFrequently' not in m.text else None)
            if clock:await q.clock.install(time=now)
            await q.goto(U(v));await q.wait_for_timeout(300);return q
        async def ruhig(q):await q.wait_for_function("typeof CO_JOB==='undefined'||!CO_JOB.t",timeout=60000)
        async def put(q,st):
            async with q.expect_navigation():await q.evaluate("(st)=>{window.__hgLock=true;localStorage.setItem(KEY,JSON.stringify(st));location.reload()}",st)
            await q.wait_for_timeout(400);await ruhig(q)
        # ---------- 1) ----------
        a=rd('src','app.html');i=[a.index(m) for m in('/*PLUS*/','/*LINK*/','/*COACH*/','plusBoot();','linkBoot();','coachBoot();')];chk(i==sorted(i),'Module und Start in der Reihenfolge PLUS, LINK, COACH')
        q=await page();v=await q.evaluate("[APP_VER,typeof APP_VER,BK_VER]");y=rd('android','apktool.yml');mf=rd('android','AndroidManifest.xml')
        chk(v==['3.41','string',5] and "versionCode: '56'" in y and "versionName: '3.41'" in y,f'Version 3.41 (Text), versionCode 56, Backup-Format 5 {v}');chk(mf.count('<uses-permission')==12 and 'INTERNET' not in mf,'12 Berechtigungen, kein INTERNET')
        big=await q.evaluate(DATA,{'today':CHECK,'days':120,'block':1,'done':['A']});await q.context.close()
        # ---------- 2) ----------
        for w,h in((360,780),(412,915)):
            T=f'{w}×{h}';q=await page(w=w,h=h,mock=True);await put(q,big)
            # alles auf einmal fällig: rote Tage, Rückblick, Maßnahme, Auto-Backup gestört, Backup alt, Plateau
            await q.evaluate("(v)=>{("+PLAT+")(v);for(let i=1;i<4;i++)dly().days[dkShift(todayKey(),-i)]={sl:4.5,en:1,mk:5};S.bkLast=new Date(Date.now()-60*864e5).toISOString();__L.bk={set:true,name:'Homegym',last:Date.now()-60*864e5,check:'',err:'perm'};co().log=[{g:'squat',m:'range',rr:[10,12],at:new Date(Date.now()-30*864e5).toISOString(),end:new Date(Date.now()-3*864e5).toISOString(),res:'nein',dv:0}];save();appResume();renderHome()}",FL);await ruhig(q)
            seq=[]
            async def step(js,name):
                if js:await q.evaluate(js);await q.wait_for_timeout(60);await ruhig(q)
                r=await q.evaluate(ST,SEL);seq.append(r['k']);chk(len(r['k'])<=1 and r['frei'] and r['y']==0,f'{T} {name}: höchstens eine Karte, Start-Knopf frei {r}')
                if w==360:await q.screenshot(path=f'{_SHOTS}/{len(seq)}_{name}.png')
            await step(None,'alles fällig');await step("$('#d2No').click()",'leichte Woche abgelehnt');await step("$('#coRead').click()",'Rückblick gelesen');await step("$('#coOk').click()",'Maßnahme gesehen')
            two=await q.evaluate("[!!$('#abHint #bkNow'),document.querySelectorAll('#v-home #bkNow').length]");chk(two==[True,1],f'{T}: gestörtes Auto-Backup und altes Backup stehen in einer Karte {two}')
            await step("()=>{delete __L.bk.err;appResume();renderHome()}",'Auto-Backup geht wieder');await step("$('#bkLater').click()",'Backup später')
            await step("$('[data-cono]').click()",'Plateau abgelehnt')
            want=[['d2Card'],['coCard:week'],['coCard:res'],['abHint'],['bkHint'],['coCard:plat'],[]];chk(seq==want,f'{T}: Vorrang {seq}')
            await q.evaluate("()=>{co().off=true;delete S.bkSnooze;__L.bk.err='dir';appResume();save();renderHome()}");r=await q.evaluate(ST,SEL);chk(r['k']==['abHint'],f'{T}: „Coach: Aus“ – Backup-Störung bleibt sichtbar, eine Karte {r["k"]}')
            await q.evaluate("()=>{delete __L.bk.err;__L.bk.last=Date.now()-1e6;appResume();renderHome()}");r=await q.evaluate(ST,SEL);chk(r['k']==[],f'{T}: läuft das Auto-Backup, kommt keine Backup-Erinnerung {r["k"]}')
            await q.evaluate("()=>{S.settings.autoDeload=false;prog().units=40;prog().dlAt=0;delete S.bkLast;__L.bk={set:false,name:'',last:0,check:''};appResume();renderHome()}");r=await q.evaluate(ST,SEL);chk(r['k']==['dlHint'],f'{T}: Entlastung fällig geht vor, nicht zusätzlich das Backup {r["k"]}')
            await q.context.close()
        # Morgen-Check offen: Karte erscheint, ohne das Formular neu zu zeichnen
        q=await page();st=json.loads(json.dumps(big));st['daily']['days'].pop('2026-12-22',None);st['coach']={'v':1};await q.evaluate("(st)=>{window.__hgLock=true;localStorage.setItem(KEY,JSON.stringify(st))}",st);await q.goto(U());r0=await q.evaluate("(()=>{const f=DLY_FORM&&DLY_FORM.root;window.__f=f;f.dataset.probe='1';return!!f})()");await ruhig(q)
        r=await q.evaluate("[__f===DLY_FORM.root&&document.contains(__f)&&__f.dataset.probe==='1',!!$('#coCard')]");chk(r0 and r==[True,True],f'offener Morgen-Check bleibt unberührt, Rückblick-Karte kommt dazu {r}');await q.context.close()
        # ---------- 3) ----------
        q=await page();await put(q,big)
        r=await q.evaluate("""()=>{const ws='2026-12-14',D=dly().days;for(let i=0;i<7;i++)D[dkShift(ws,i)]={sl:8,en:3,mk:2};const m=()=>+coCtx(ws,Date.now()).sl.toFixed(3);const o=[m()];D[ws].slb={m:366,np:40,p:1};o.push(m());for(let i=0;i<7;i++)D[dkShift(ws,i)].slb={m:366,p:1};const c=coCtx(ws,Date.now());o.push(+c.sl.toFixed(3),c.nSl,c.sLow);delete D[ws].sl;o.push(coCtx(ws,Date.now()).nSl);
          for(let i=0;i<21;i++)D[dkShift(todayKey(),-i)]={sl:8,en:3,mk:2,slb:{m:330,p:1}};const F={L:[1,2,3].map(()=>({ex:'bench',l:{sets:[]},t:1})),P:[]};o.push(+coFacts('bench',F,Date.now()).sl.toFixed(2));return o}""")
        chk(r[0]==8 and abs(r[1]-(8*6+6.1)/7)<.01 and r[2]==6.1 and r[3:6]==[7,7,6] and r[6]==5.5,f'Schlaf je Nacht nur einmal: Band (ohne Nickerchen) vor Eingabe, sonst Eingabe {r}');await q.context.close()
        # ---------- 4) ----------
        q=await page();await put(q,big)
        r=await q.evaluate("""async()=>{delete S.coach;CO_RM.k='';CO_JOB.k='';const _b=coBuild;let n=0,syn=0,max=0,t=0;let inR=false;coBuild=function(...a){n++;t++;if(inR)syn++;return _b(...a)};const _to=setTimeout;const w=window.setTimeout;window.setTimeout=(f,ms,...a)=>w(()=>{t=0;f(...a);max=Math.max(max,t)},ms);
          inR=true;renderHome();inR=false;const wait=!$('#coCard')&&!$('#bkHint');await new Promise(r=>{const f=()=>CO_JOB.t?_to(f,20):r();f()});const n1=n,card=!!$('#coCard');for(let i=0;i<5;i++){inR=true;renderHome();inR=false}await new Promise(r=>_to(r,600));window.setTimeout=w;return{n:n1,syn,max,card,wait,idle:n-n1}}""")
        t=await q.evaluate("(()=>{coStore();save();return[/[^\\x00-\\xff]/.test(localStorage.getItem(KEY)),/&#\\d+;/.test($('#coCard').textContent+coLines(coWeek(coDue())))]})()");chk(t==[False,False],f'Rückblick macht den Speicher nicht doppelt so groß, Anzeige ohne Kürzel {t}')
        chk(r['n']>=6 and r['syn']==0 and r['max']==1 and r['card'] and r['wait'] and r['idle']==0,f'Rückblick: nie beim Zeichnen, eine Woche je Häppchen, ohne Änderung keine neue Rechnung {r}');await q.context.close()
        q=await page(now=FR);await put(q,big)
        r=await q.evaluate("()=>{const _b=coBuild;window.__n=0;coBuild=function(...a){window.__n++;return _b(...a)};go('hist');HSUB='bericht';renderHist();return[__n,!!$('#coWait'),!!$('#repCard')]}");await q.wait_for_function("!CO_JOB.r&&!!$('#coRep .coline')",timeout=30000);r+=[await q.evaluate("__n>=6&&!$('#coWait')")]
        chk(r==[0,True,True,True],f'Verlauf → Bericht (Freitag, nichts vorgerechnet): Seite sofort da, Rückblick kommt nach {r}');await q.context.close()
        # ---------- 5) ----------
        q=await page(w=412,h=915,clock=False);await put(q,big);cd=await q.context.new_cdp_session(q);await cd.send('Emulation.setCPUThrottlingRate',{'rate':4})
        r=await q.evaluate("""async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));go('lib');await W(250);const V=()=>[...document.querySelectorAll('[data-mini]')].filter(c=>{const r=c.getBoundingClientRect();return r.bottom>0&&r.top<innerHeight});const o=[];for(const i of[5,2,7]){document.querySelectorAll('[data-cat]')[i].click();let y=-1,s=0;while(s<3){await W(30);s=scrollY===y?s+1:0;y=scrollY}o.push([Math.round(y),V().filter(c=>!c._done).length,V().length])}return o}""")
        chk(all(x[1]==0 and x[2]>5 for x in r),f'Kategorie-Sprung unter Last (4×): am Ziel kein leeres Vorschaubild {r}')
        await cd.send('Emulation.setCPUThrottlingRate',{'rate':1});await q.wait_for_function("[...document.querySelectorAll('[data-mini]')].every(c=>c._done)",timeout=60000)
        r=await q.evaluate("async()=>{const _r=renderCanvas;let n=0;renderCanvas=function(...a){n++;return _r(...a)};await new Promise(r=>setTimeout(r,800));renderCanvas=_r;return[n,rafOn]}");chk(r==[0,False],f'danach Ruhe: nichts wird mehr gezeichnet {r}');await q.context.close()
        # ---------- 6) ----------
        q=await page(clock=False)
        r=await q.evaluate("""()=>{const out={};const dark=(k,thm)=>{applyTheme(thm);const c=document.createElement('canvas');c.style.cssText='position:fixed;left:0;top:0;width:360px;height:300px';document.body.appendChild(c);attachAnim(c,k,{g:'m'});RUN.delete(c);let T=null;const _d=drawFig;drawFig=function(x,d,o,tr,...a){T=tr;return _d(x,d,o,tr,...a)};renderCanvas(c,c._t0+10);drawFig=_d;const e=AN[k].eq.find(e=>e.t==='box');const dpr=T.dpr;const lum=(X,Y)=>{const d=c.getContext('2d').getImageData(Math.round((T.ox+X*T.s)*dpr),Math.round((T.oy-Y*T.s)*dpr),1,1).data;return d[3]<200?-1:Math.round((d[0]+d[1]+d[2])/3)};
            const L=[];for(let i=1;i<12;i++)L.push(lum(e.x+e.w*i/12,e.y-3));c.remove();L.sort((a,b)=>a-b);return L[8]};
          for(const k in AN){const e=(AN[k].eq||[]).find(e=>e.t==='box');if(e&&e.y>10)out[k]=dark(k,'arc')}const day=dark('hipthrust','day');applyTheme('arc');return{n:Object.keys(out).length,low:Object.entries(out).filter(x=>x[1]<75),day}}""")
        chk(r['n']>=38 and not r['low'] and 60<r['day']<190,f'{r["n"]} Übungen mit Bank/Kiste/Stuhl: Polster hell gezeichnet {r}')
        r=await q.evaluate("""()=>{const o={};for(const k in AN)if((AN[k].eq||[]).some(e=>e.t==='ezbar')){const c=document.createElement('canvas');c.style.cssText='position:fixed;left:0;top:0;width:360px;height:300px';document.body.appendChild(c);attachAnim(c,k,{g:'m'});RUN.delete(c);let best=0;for(let f=0;f<8;f++){renderCanvas(c,c._t0+10+f*600);const x=c.getContext('2d'),W=c.width,d=x.getImageData(0,0,W,c.height).data;const g=[];for(let i=0;i<d.length;i+=4)if(d[i+1]>d[i]*1.5&&d[i+1]>d[i+2]*1.15&&d[i+1]>70&&d[i+3]>240)g.push([i/4%W,Math.floor(i/4/W)]);
            /* zusammenhängende grüne Flächen zählen */const S_=new Set(g.map(p=>p[0]+','+p[1]));const sz=[];while(S_.size){const q=[S_.values().next().value];S_.delete(q[0]);let n=0;while(q.length){const[a,b]=q.pop().split(',').map(Number);n++;for(const[u,v]of[[1,0],[-1,0],[0,1],[0,-1],[2,0],[-2,0],[0,2],[0,-2]]){const k=(a+u)+','+(b+v);if(S_.delete(k))q.push(k)}}sz.push(n)}best=Math.max(best,sz.filter(n=>n>150).length)}o[k]=best;c.remove()}return o}""")
        chk(set(r)=={'ezskull','ezcurl'} and all(n>=2 for n in r.values()),f'SZ-Stange: zwei Scheiben {r}');await q.context.close()
        # ---------- 7) ----------
        RB="(t)=>{try{const s=parseBackup(t).st;return{ok:true,n:s.history.length,d:Object.keys(s.daily.days).length}}catch(e){return{e:String(e)}}}"
        for v in('3.29','3.30','3.31','3.33','3.34','3.35','3.36','3.37','3.38','3.39','3.40'):
            o=await page(v);st=await o.evaluate(DATA,{'today':CHECK,'days':90,'block':2,'done':['A']});await put(o,st);await o.evaluate("()=>{S.settings.theme='toxic';save();S.settings.quick=false;startSession('B');save()}");alt=json.loads(await o.evaluate("localStorage.getItem(KEY)"))
            q=await page();await put(q,alt);neu=json.loads(await q.evaluate("localStorage.getItem(KEY)"));dif=[k for k in{*alt,*neu} if alt.get(k)!=neu.get(k)]
            chk(not dif and await q.evaluate("!!S.session&&S.session.plan==='B'"),f'Update {v} → 3.41 mit laufendem Training: Speicher unverändert {dif}')
            await q.evaluate("()=>{S.session=null;linkSet('mx',178);S.history[S.history.length-1].hr={q:'ble',a:120,m:150,n:100,s:900};coStore();save()}");t=await q.evaluate("backupText()");r=await o.evaluate(RB,t);n=await q.evaluate("[S.history.length,Object.keys(S.daily.days).length]");chk(r.get('ok') and [r['n'],r['d']]==n,f'{v} liest ein 3.41-Backup {r}')
            t0=await o.evaluate("()=>{S.session=null;return backupText()}");r=await q.evaluate(RB,t0);chk(r.get('ok') and r['n']==len(alt['history']),f'3.41 liest ein {v}-Backup {r}');await o.context.close();await q.context.close()
        # ---------- 8) ----------
        for w,h in((360,780),(412,915)):
            q=await page(w=w,h=h,mock=True);await put(q,big)
            await q.evaluate("()=>{Object.assign(__L.hr,{perm:true,paired:true,name:'Band'});__L.bk={set:true,name:'Homegym',last:Date.now()-864e5,check:''};__L.fin={a:128,m:164,n:900,s:3000,x:178,z:[600,900,900,500,100],p:[0,110,600,140,1200,150]};linkSet('mx',178);appResume();go('home')}")
            await q.click('#startBtn');await q.wait_for_timeout(1200);a=await q.evaluate("(($('#trainInner .hrbig .hrn')||$('#trainInner .hrmini'))||{}).textContent");chk('132' in (a or ''),f'{w}×{h}: Live-Puls beim Aufwärmen {a}')
            n=await q.evaluate("""async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));if($('#wSkipAll'))$('#wSkipAll').click();let g=0;while(S.session&&S.session.phase!=='done'&&g++<150){if(!$('#rest').hidden){$('#rs').click();await W(20);continue}const e=$('[data-effdone="ok"]');const d=$('#wuNext')||$('#doneSet')||e||$('#holdStop');if(!d)return'stehen geblieben: '+$('#trainInner').innerText.slice(0,200);S.session.wu&&(S.session.wu.skip=true);d.click();await W(950)}return g}""")
            chk(isinstance(n,int) and n<150,f'{w}×{h}: Training bis zum Abschluss durchgeklickt {n}')
            n0=await q.evaluate("S.history.length");await q.click('#saveS');await q.wait_for_timeout(300);r=await q.evaluate("[S.history.length,S.history[S.history.length-1].hr&&S.history[S.history.length-1].hr.a,__L.log.filter(x=>x[0]==='bkWrite').length,S.session,!!$('#doneToday')]")
            chk(r==[n0+1,128,1,None,True],f'{w}×{h}: gespeichert mit Puls, einmal gesichert {r}');await ruhig(q);await q.wait_for_timeout(100);r=await q.evaluate(ST,SEL);chk(len(r['k'])<=1,f'{w}×{h}: danach höchstens eine Karte {r["k"]}');await q.context.close()
        chk(not errs,f'keine Konsolenfehler {errs[:4]}');await b.close()
try:asyncio.run(main())
except Exception as e:chk(False,f'Abbruch {type(e).__name__}: {str(e)[:400]}');raise
finally:
    srv.kill();print('FAILS:',len(fails))
    if fails and sys.exc_info()[0] is None:sys.exit(1)
