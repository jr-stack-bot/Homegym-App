# Homegym 3.30 @ Joschy – t53: Leistung und Sauberkeit
# 0) Version 3.41 (Text) / versionCode 56, Backup-Format 5, 12 Berechtigungen, WebView und Sprachausgabe werden beim Beenden freigegeben
# 1) Start-Animation: zwei richtige Langhantel-Kniebeugen (Füße fest, Hüfte bis unter Kniehöhe, kein Hüpfen, Stange senkrecht), keine Lücken am Körper, Hände fest an der Stange,
#    Stange geht nur nach oben aus den Haken und nie hindurch, Haken stehen still; danach tritt die Figur sichtbar vor (größer, tiefer im Bild) und nichts verdeckt Hantel oder Figur
# 2) Figuren-Schleife steht: Startseite, unter Pause/Übungsblatt, aus dem Bild gescrollt, Hintergrund, Mini-Fenster – und läuft danach an derselben Stelle weiter
# 3) 120 Hz: gleichmäßig jedes zweite Bild (60/s), 60/90 Hz jedes Bild; Bewegung hängt nur an der Zeit
# 4) keine liegenbleibenden Timer: nach Training, Yoga, Kampf und freiem Timer läuft auf der Startseite kein Intervall
# 5) Zwischenspeicher: nach Training, Bearbeiten, Löschen, Import und Tageswechsel gleiche Anzeige wie nach einem Neustart
# 6) Abnahme 3.29: Start-Knopf bei langer Pause und bei Grün mit harten Aktivitäten über der Leiste (360×780), Pfeil neben „Wasser · Trainingstag“ in derselben Zeile
# 7) Fehler werden aufgezeichnet statt verschluckt, unlesbarer Speicher bleibt als Kopie, „Satz erledigt“ speichert einmal
# 8) Bank-Übungen: Schultern und Gesäß (bzw. Brust) liegen auf dem Polster, Polster hebt sich in allen Designs vom Hintergrund ab, Unterarm unten senkrecht,
#    zweites Bein versetzt mit flachem Fuß, Langhantel mit zwei Scheiben, Bank steht still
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
HOOK="()=>{window.__c=[];const r=figDraw;figDraw=window.figDraw=(c,n)=>{__c.push(c);return r(c,n)}}"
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
        chk(v==['3.41','string',5] and "versionCode: '56'" in y and "versionName: '3.41'" in y,f'Version 3.41 (Text), versionCode 56, Backup-Format 5 {v}')
        J=rd('java','de','joschy','homegym','MainActivity.java');od=J[J.index('void onDestroy()'):J.index('dispatchKeyEvent(')]
        chk(mf.count('<uses-permission')==12 and 'INTERNET' not in mf and '.destroy()' in od and 'bridge.close()' in od and od.index('web = null')<od.index('.destroy()'),'keine neue Berechtigung; WebView und Sprachausgabe werden beim Beenden freigegeben')
        await q.context.close()
        # ---------- 1 Intro ----------
        q=await page(412,915,B,init="const _st=setTimeout;window.setTimeout=(f,ms,...a)=>ms>7000&&ms<12000?0:_st(f,ms,...a)",device_scale_factor=2);await q.wait_for_selector('#splash.run');await q.wait_for_timeout(700)# die Kniebeugen kommen kurz nach dem App-Aufbau dazu
        await q.evaluate("()=>{window.__an=document.getAnimations();__an.forEach(a=>a.pause());window.__at=t=>__an.forEach(a=>{a.currentTime=t})}")
        r=await q.evaluate("""()=>{const S=document.querySelector('#splash'),Q=s=>[...S.querySelectorAll(s)],R=e=>{const b=e.getBoundingClientRect();return[b.left,b.top,b.right,b.bottom]};const bar=S.querySelector('#hgBar > rect'),hand=S.querySelector('#hgHandL'),head=S.querySelector('#hgHead'),pants=S.querySelector('#hgUpper > path');
          const shoe=Q('.sqShoe').length?Q('.sqShoe'):[S.querySelector('#hgLegL > rect')],cap=S.querySelector('.sqCap'),hooks=Q('#hgHooks, #hgHookFront, #hgHookBack');const out=[];
          for(let t=1000;t<6450;t+=1000/60){__at(t);const b=R(bar),nose=hooks.filter(h=>h.id==='hgHookFront'&&getComputedStyle(h).visibility==='visible'&&(bar.compareDocumentPosition(h)&4)).flatMap(h=>[...h.children]).map(R);
            out.push({t,bar:b,hand:R(hand),head:R(head),pants:R(pants),shoe:shoe.map(R),cap:cap?R(cap):null,nose,hooks:hooks.map(R)})}
          return{reps:(S.getAttribute('data-reps')||'2000-2750 2750-3500').split(' ').map(x=>x.split('-').map(Number)),f:out}}""")
        F=r['f'];rp=r['reps'];X=[f for f in F if rp[0][0]-20<=f['t']<=rp[1][1]+60];st=X[0];mv=max(abs(a-b_) for f in X for p_,q_ in zip(f['shoe'],st['shoe']) for a,b_ in zip(p_,q_));chk(mv<=.3,f'Intro: Füße bleiben während der Kniebeugen fest und flach am Boden (höchstens {mv:.2f} px)')
        by=[f['bar'][1] for f in X];H=st['shoe'][0][3]-st['head'][1];hop=by[0]-min(by);chk(hop<=.5,f'Intro: kein Hüpfen, die Stange steigt nie über den Stand ({hop:.1f} px)')
        deep=[]
        for a,b_ in rp:
            g=[f for f in X if a<=f['t']<=b_];d=max(g,key=lambda f:f['bar'][1]);deep.append((round((d['bar'][1]-by[0])/H,2),bool(d['cap'] and (d['pants'][3]>(d['cap'][1]+d['cap'][3])/2+3)),round((d['t']-a)/(b_-a),2)))
        chk(len(deep)==2 and all(d[0]>=.2 and d[1] for d in deep),f'Intro: zwei tiefe Kniebeugen, Gesäß unter Kniehöhe (Weg/Körpergröße, tief, Zeitpunkt) {deep}')
        chk(all(d[2]>=.5 for d in deep) and all(b_-a>=1500 for a,b_ in rp),f'Intro: kontrolliert runter, schneller hoch {rp}')
        sx=[(f['bar'][0]+f['bar'][2])/2 for f in X];fx=(min(p_[0] for p_ in st['shoe'])+max(p_[2] for p_ in st['shoe']))/2;chk(max(sx)-min(sx)<.4 and (len(st['shoe'])<2 or abs(sx[0]-fx)<1.5),'Intro: Stange bewegt sich senkrecht, mittig über den Füßen')
        g=[(f['hand'][1]-f['bar'][1])/(f['bar'][2]-f['bar'][0]) for f in F];chk(max(g)-min(g)<.003,'Intro: Hände bleiben fest an der Stange')
        hm=max(abs(a-b_) for f in F for p_,q_ in zip(f['hooks'],F[0]['hooks']) for a,b_ in zip(p_,q_));chk(hm<.05,f'Intro: Haken bewegen sich nie ({hm:.2f} px)')
        b0=F[0]['bar'];cut=[]
        for f in F:
            b_=f['bar'];ov=any(n[1]<b_[3]-.2 and n[3]>b_[1]+.2 and n[0]<b_[2] and n[2]>b_[0] for n in f['nose'])
            if ov and (b_[1]>b0[1]+.3 or abs(b_[0]-b0[0])>.3 or abs((b_[2]-b_[0])-(b0[2]-b0[0]))>.3):cut.append(round(f['t']))
        chk(not cut,f'Intro: Stange verlässt die Haken nur nach oben und geht nie hindurch {cut[:3]} ({len(cut)} Bilder)')
        sw=next((i for i,f in enumerate(F) if not f['nose']),None);chk(sw is not None and max(F[sw-1]['bar'][3],F[sw]['bar'][3])<=min(n[1] for n in F[sw-1]['nose'][-1:])+.6,'Intro: Stange kommt erst vor die Haken, wenn sie über den Nasen ist')
        r=await q.evaluate("""()=>{const S=document.querySelector('#splash');const y=(e,v)=>{const m=e.getScreenCTM();return m.d*v+m.f};__at(1500);const bar=S.querySelector('#hgBar > rect'),lip=S.querySelector('#hgHookFront path');const gap=y(lip,47.1)-y(bar,+bar.getAttribute('y')+ +bar.getAttribute('height'));let soft=0,on=0;
          for(let t=1500;t<6450;t+=10){__at(t);for(const e of S.querySelectorAll('.sqCap,.sqKnee,.sqKnee > g')){const c=getComputedStyle(e);if(c.visibility==='visible'){on++;if(+c.opacity<1)soft++}}}return{gap,soft,on}}""")
        chk(abs(r['gap'])<=.8,f"Intro: die Stange liegt am Anfang in der Hakenmulde ({r['gap']:.2f} px)");chk(r['soft']==0 and r['on']>500,f"Intro: Knie nie durchsichtig {r}")
        await q.evaluate("""()=>{const S=document.querySelector('#splash');const keep=new Set([...S.querySelectorAll('#hgFig,#hgFig *')]);for(let e=S.querySelector('#hgFig');e;e=e.parentElement)keep.add(e);for(const e of document.querySelectorAll('body *'))if(!keep.has(e)&&!e.closest('defs'))e.style.setProperty('visibility','hidden','important');
          for(let e=S.querySelector('#hgFig').parentElement;e;e=e.parentElement){e.style.setProperty('background','#00ff00','important');e.style.filter='none'}S.querySelectorAll('#hgFig [filter]').forEach(e=>e.style.display='none')}""");gaps=[]
        from collections import deque
        for i in range(100):
            t=1500+i*50;await q.evaluate("t=>__at(t)",t);im=Image.open(io.BytesIO(await q.screenshot(clip={'x':96,'y':370,'width':220,'height':390}))).convert('RGB').resize((220,390),Image.NEAREST);W,H=im.size;px=im.load()
            on=[[not(px[x,y_][1]>200 and px[x,y_][0]<90 and px[x,y_][2]<90) for x in range(W)] for y_ in range(H)];parts=0
            for y_ in range(H):
                for x in range(W):
                    if on[y_][x]:
                        n=0;Z=deque([(x,y_)]);on[y_][x]=False
                        while Z:
                            a,b_=Z.popleft();n+=1
                            for u,v in((a+1,b_),(a-1,b_),(a,b_+1),(a,b_-1),(a+1,b_+1),(a-1,b_-1),(a+1,b_-1),(a-1,b_+1)):
                                if 0<=u<W and 0<=v<H and on[v][u]:on[v][u]=False;Z.append((u,v))
                        parts+=n>12
            if parts!=1:gaps.append((t,parts))
        chk(not gaps,f'Intro: Körper bleibt in allen 100 Bildern ein zusammenhängendes Teil {gaps[:6]}');await q.context.close()
        # 3.31: ab dem Ausheben liegt nichts vor Figur und Hantel – Bild der Szene gegen Bild nur mit Figur und Hantel
        for w_,h_ in((360,640),(360,780),(412,915)):
            q=await page(w_,h_,B,init="const _st=setTimeout;window.setTimeout=(f,ms,...a)=>ms>7000&&ms<12000?0:_st(f,ms,...a)");await q.wait_for_selector('#splash.run');await q.wait_for_function("[...document.querySelectorAll('#splash image')].every(e=>e.getAttribute('href'))",timeout=20000);await q.wait_for_timeout(500)
            await q.evaluate("""()=>{const st=document.createElement('style');st.textContent='#splash.nur{background:#00ff00!important}#splash.nur .splRoom>g>*:not(svg),#splash.nur #hgFore>*:not(#hgFig):not(#hgBarG):not(#hgBar){visibility:hidden!important}#splash.nur .splSweep,#splash.nur .splStar{display:none}';document.head.appendChild(st);window.__an=document.getAnimations();__an.forEach(a=>a.pause());window.__at=t=>__an.forEach(a=>{a.currentTime=t})}""")
            bad=[];n=0;mx=0;R="(s=>{const q=s=>[...document.querySelectorAll('#splash '+s)].map(e=>e.getBoundingClientRect()),b=q(s==='bar'?'#hgPlates ellipse':s);return[Math.min(...b.map(x=>x.left)),Math.min(...b.map(x=>x.top)),Math.max(...b.map(x=>x.right)),Math.max(...b.map(x=>x.bottom))]})";m={}
            for t in[1850+i*230 for i in range(20)]+[3960,5740]:
                await q.evaluate("t=>__at(t)",t);A=Image.open(io.BytesIO(await q.screenshot())).convert('RGB');await q.evaluate("document.querySelector('#splash').classList.add('nur')");C=Image.open(io.BytesIO(await q.screenshot())).convert('RGB');await q.evaluate("document.querySelector('#splash').classList.remove('nur')");a_=A.load();c_=C.load();cov=0;tot=0
                L=lambda p_:.3*p_[0]+.59*p_[1]+.11*p_[2];solid=lambda x,y_:not(c_[x,y_][1]>150 and c_[x,y_][0]<90 and c_[x,y_][2]<90)
                for y_ in range(int(h_*.35),int(h_*.9)):
                    for x in range(2,w_-2):
                        if L(c_[x,y_])>85 and c_[x,y_][1]<c_[x,y_][0]+25 and all(solid(x+d_,y_+e_) for (d_,e_) in((-2,0),(2,0),(0,-2),(0,2))):tot+=1;cov+=L(a_[x,y_])<.6*L(c_[x,y_])
                n+=tot;mx=max(mx,cov);(bad.append((t,cov)) if cov>8 or tot<3000 else None)
            chk(not bad,f'{w_}×{h_} Intro: ab dem Ausheben verdeckt nichts Schwarzes Hantel oder Figur ({n} Punkte in 22 Bildern, höchstens {mx} dunkler) {bad[:5]}')
            for k_,t in(('a',1400),('v',2940),('u',3960)):await q.evaluate("t=>__at(t)",t);m[k_]={s_:await q.evaluate(R+f"('{s_}')") for s_ in('bar','#hgFig','#hgHooks')}
            await q.evaluate("__at(2940)");bw=await q.evaluate("(()=>{const f=t=>{__at(t);const b=document.querySelector('#splash #hgBar > rect').getBoundingClientRect();return[b.width,b.left,b.right,b.top,b.bottom]};return[f(1400),f(2940)]})()");gr=bw[1][0]/bw[0][0];dn=(m['v']['#hgFig'][3]-m['a']['#hgFig'][3])/h_
            chk(1.25<=gr<=1.45 and dn>=.06,f'{w_}×{h_} Intro: Figur tritt deutlich vor ({gr:.2f}-fach größer, Füße {dn*100:.0f} % der Bildhöhe tiefer)')
            chk(all(m[k_]['bar'][0]>=2 and w_-m[k_]['bar'][0]<=w_-2 for k_ in m),f'{w_}×{h_} Intro: Hantel ganz im Bild ({m["v"]["bar"][0]:.0f}–{w_-m["v"]["bar"][0]:.0f} von {w_} px)')
            hk=m['v']['#hgHooks'];chk((bw[1][3]+bw[1][4])/2>=hk[3]-1,f'{w_}×{h_} Intro: vorn liegt die Stange unter der Höhe der Haken ({(bw[1][3]+bw[1][4])/2:.0f} / {hk[3]:.0f} px)');await q.context.close()
        # ---------- 2 Schleife ----------
        q=await page();await put(q,await q.evaluate(DATA,{'today':OK}));await q.evaluate(HOOK)
        CNT="async(ms)=>{const n=__c.length,r=__raf;await new Promise(x=>setTimeout(x,ms));const s=new Set(__c.slice(n));return{n:__c.length-n,raf:__raf-r,at:[...s].map(c=>(c.closest('#sheet,#rest,#train,#yoga,#fight,#v-lib')||{}).id||'?')}}"
        for t in('lib','hist','set','home'):await q.evaluate(f"go('{t}')");await q.wait_for_timeout(500)
        x=await q.evaluate(CNT,800);chk(x['at'] in([],['?']) and await q.evaluate("[...RUN].every(c=>c.closest('.hero')||!c.isConnected||!c.offsetParent)"),f'Startseite: nur die eine Figur bewegt sich {x}')  # 3.38
        await q.evaluate("RUN.delete(document.querySelector('.hero canvas'))");await q.wait_for_timeout(200)  # so ruht sie nach 30 s von selbst (t68)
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
        FERTIG="coStore();coWeek(coDue()||dkShift(coWs(Date.now()),-7))"  # coStore zuerst: der Rückblick wird sonst mitten im Vergleich gespeichert. 3.31: Der Rückblick im Bericht kommt sonst einen Moment später; verglichen wird der fertige Inhalt
        async def same(l):
            await q.clock.set_fixed_time(await q.evaluate("Date.now()/1000"));await q.evaluate(FERTIG);a=await q.evaluate(SNAP);await q.evaluate("save()");await q.reload();await q.wait_for_timeout(500);await q.evaluate(FERTIG);c=await q.evaluate(SNAP);d=[k for k in a if a[k]!=c[k]];chk(not d,f'{l}: Anzeige wie nach einem Neustart ({a["n"]} Einheiten) {d}');return a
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
        # ---------- 8 Bank ----------
        q=await page(900,800);BANK="""(TH)=>{applyTheme(TH);const css=getComputedStyle(document.documentElement);const all=Object.keys(AN).filter(k=>AN[k].eq&&AN[k].eq.some(e=>e.t==='bench'||e.t==='benchF'));const ks=TH==='arc'?all:['bench','incline','chestrow'];const W=420,H=360,out=[];
          const mk=()=>{const c=document.createElement('canvas');c.style.cssText=`position:fixed;left:0;top:0;width:${W}px;height:${H}px`;document.body.appendChild(c);return c};const c1=mk(),c2=mk();const bg=document.createElement('canvas');bg.width=bg.height=1;const bx=bg.getContext('2d');bx.fillStyle=css.getPropertyValue('--bg').trim();bx.fillRect(0,0,1,1);bx.fillStyle=css.getPropertyValue('--stage').trim()||'transparent';bx.fillRect(0,0,1,1);const B0=bx.getImageData(0,0,1,1).data;
          const lin=v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4},lum=(r,g,b)=>.2126*lin(r)+.7152*lin(g)+.0722*lin(b),LB=lum(...B0);
          for(const k of ks)for(const g of['m','f']){const F=AN[k].eq.some(e=>e.t==='benchF');const T=cycT(AN[k]);AN.__ohne={...AN[k],eq:AN[k].eq.filter(e=>e.t!=='bench'&&e.t!=='benchF'),_bb:undefined};const ex=EX[k]?k:null;
            attachAnim(c1,k,{g,ex});RUN.delete(c1);c1._t0=0;attachAnim(c2,'__ohne',{g,ex});RUN.delete(c2);c2._t0=0;const b=boundsOf(AN[k],g,false),f=floorOf(AN[k]);c1._b={...b};c2._b={...b};c1._fl=c2._fl=f;const seat=[];
            for(const u of[0,.5,1]){let t=0,m=9;for(let i=0;i<160;i++){const p=phaseAt(AN[k],i/160*T),d=Math.abs(p.u-u);if(d<m-1e-6){m=d;t=i/160*T}}
              let cap=null;const od=drawFig;drawFig=function(x,d,o,tr){cap={o,tr};return od.apply(this,arguments)};renderCanvas(c1,t*1000);const{o,tr}=cap;renderCanvas(c2,t*1000);drawFig=od;const D=c1.width/W,G=c=>c.getContext('2d').getImageData(0,0,c.width,c.height).data,p=G(c1),r=G(c2);
              const un=Math.PI/180*(o._torso),U=[Math.cos(un),Math.sin(un)],N=[Math.cos(un+(F?-1:1)*Math.PI/2),Math.sin(un+(F?-1:1)*Math.PI/2)];const px=(k1,k2)=>{const w=[o.hip[0]+U[0]*k1+N[0]*k2,o.hip[1]+U[1]*k1+N[1]*k2];return(Math.round((tr.oy-w[1]*tr.s)*D)*c1.width+Math.round((tr.ox+w[0]*tr.s)*D))*4};
              const pad=i=>Math.abs(p[i]-r[i])+Math.abs(p[i+1]-r[i+1])+Math.abs(p[i+2]-r[i+2])+Math.abs(p[i+3]-r[i+3])>24;const C=[];let cn=0,luft=[];
              for(const[nm,K1]of F?[['Bauch',[14,20,26,30]],['Brust',[36,40,44,48,52]]]:[['Gesäß',[5,7,9]],['Schultern',[35,41,45,49,54]]]){/* mehrere Stellen: der nahe Arm hängt teils davor */let d=null,l=99,k1=0;for(const k_ of K1){let e=null,z=0;for(let v=0;v<27;v+=.25){const i=px(k_,v);if(pad(i)){e=v;break}if(r[i+3]<60)z+=.25}if(e!=null&&z<l){d=e;l=z;k1=k_}}luft.push([nm,d,l]);
                if(d!=null)for(let v=d;v<d+16;v+=.25){const i=px(k1,v);if(!pad(i))continue;const a=p[i+3]/255,L=lum(...[0,1,2].map(j=>p[i+j]*a+B0[j]*(1-a)));C.push((Math.max(L,LB)+.05)/(Math.min(L,LB)+.05))}}
              C.sort((x,y)=>x-y);const X={k,g,u,luft,kon:C.length?C[C.length>>1]:0,fuss:Math.abs(o.ankle[0]-o.ankle2[0]),boden:Math.abs(o.ankle[1]-o.ankle2[1]),arm:Math.abs(o.hand[0]-o.elbow[0])};
              out.push(X)}}
          delete AN.__ohne;c1.remove();c2.remove();return out}"""
        al=[]
        for th in('arc','ironman','toxic','cyber','sunset','ice','stealth','day'):
            r=await q.evaluate(BANK,th);al+=r;w=min(r,key=lambda x:x['kon']);bad=[(x['k'],x['g'],x['u'],l) for x in r for l in x['luft'] if l[1] is None or l[2]>1]
            chk(len(r)>=18 and not bad,f'Bank ({th}): {len(r)} Bilder, Körper liegt überall ohne Luft auf dem Polster {bad[:3]}');chk(w['kon']>=2,f'Bank ({th}): Polster hebt sich ab, Kontrast mindestens {w["kon"]:.1f} ({w["k"]} {w["g"]})')
        n=len({x['k'] for x in al});chk(n>=17,f'{n} Bank-Übungen geprüft');bad=[(x['k'],round(x['fuss'],1),round(x['boden'],2)) for x in al if x['fuss']<8 or x['boden']>.6];chk(not bad,f'zweites Bein versetzt (≥ 8), Fuß auf gleicher Höhe am Boden {bad[:3]}')
        dr=[(x['k'],round(x['arm'],1)) for x in al if x['u']==1 and x['k'] in('bench','benchpause','dbbench','dbbenchuni','squeezepress','incline','bbincline')];chk(len(dr)>=14 and all(a<4 for _,a in dr),f'Drücken unten: Unterarm senkrecht (Hand höchstens {max(a for _,a in dr)} neben dem Ellbogen)')
        x=await q.evaluate("Object.keys(AN).filter(k=>AN[k].eq&&AN[k].eq.some(e=>e.t==='bench')&&AN[k].eq.some(e=>e.t==='plate'&&e.at==='hand'&&!(e.ax>10)))");chk(x==[],f'Langhantel auf der Bank zeigt beide Scheiben und die Hülse {x}');await q.context.close()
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
