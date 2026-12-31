# Homegym 3.35 @ Joschy – t64: Tauschen behält die geplante Übung, lange Notiz, Wochentage in einer Reihe, Schrift im Gewichtsziel
# 1) jede Übung jeder Einheit: nach einem und nach mehreren Wechseln steht die geplante in der Liste („geplant“) und kommt mit Ziel, Sätzen, Gewicht genau so zurück
# 2) nach Minimieren und Neustart  3) Aufwärmsätze der ersten Übung  4) keine Übung doppelt in der Einheit  5) Gerät fehlt / wieder da  6) Verlauf, Backup, kaputte Daten
# 7) Notiz ganz lesbar  8) Mo–So in einer Reihe, Tippflächen  9) „Ziel …“ berührt keine Linie
# Gegen 3.34 (HOMEGYM_OUT = Ordner mit index.html aus releases/Homegym-3.34.apk) müssen 1, 2, 7, 8 und 9 rot sein.
# Aufruf: python3 -I tests/t64.py  (HOMEGYM_OUT = Ordner mit index.html, Standard out/)
import os as _os
_REPO=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_OUTDIR=_os.environ.get('HOMEGYM_OUT',_os.path.join(_REPO,'out'))
import asyncio,subprocess,time,sys,json
from playwright.async_api import async_playwright
srv=subprocess.Popen([sys.executable,'-m','http.server','9282','--bind','127.0.0.1','-d',_OUTDIR],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
U='http://127.0.0.1:9282/index.html?nosplash=1'
DATA=open(_os.path.join(_REPO,'tests','t52_data.js'),encoding='utf-8').read()
fails=[]
def chk(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg,flush=True);(None if c else fails.append(msg))
G={'sl':7.5,'en':4,'mk':2,'wa':4}
NOTE='Schulter zwickt links beim Drücken, deshalb die letzten zwei Sätze leichter gemacht. Neues Band ausprobiert, das grüne ist zu stark. Wenig geschlafen, trotzdem gutes Gefühl beim Rudern. Nächstes Mal früher anfangen und länger aufwärmen.'
# Wechsel über die echte Liste: n-mal auf eine andere Übung (nie die geplante), dann zurück
SW="""([i,n])=>{const ss=S.session;ss.phase='work';ss.ei=i;ss.si=0;for(const l of ss.log)for(const s of l.sets)s.done=false;renderTrain();if(!$('#swapBtn'))return null;const k0=ss.items[i].ex;
  const snap=()=>JSON.stringify([ss.items[i],ss.log[i]]);if(+ss.log[i].sets[0].w>0)ss.log[i].sets.forEach(s=>s.w=+s.w+2.5);const a=snap(),way=[k0];
  for(let j=0;j<n;j++){if(!$('#swapBtn'))return{bad:'kein Knopf',way};$('#swapBtn').click();const L=[...document.querySelectorAll('#sheet [data-swap]')];
    if(j&&(!L.some(b=>b.dataset.swap===k0&&/geplant/i.test(b.innerText))||L.filter(b=>/geplant/i.test(b.innerText)).length!==1))return{bad:'fehlt in der Liste',way};
    const c=L.filter(b=>!way.includes(b.dataset.swap));if(!c.length){closeSheet();break}const b=c[(i+j)%c.length];way.push(b.dataset.swap);b.click();if(ss.items[i].ex!==way[way.length-1])return{bad:'nicht getauscht',way}}
  if(way.length<2)return null;const u=ss.items.map(x=>x.ex);if(new Set(u).size!==u.length)return{bad:'doppelt',way};
  if(!$('#swapBtn'))return{bad:'kein Knopf',way};$('#swapBtn').click();const b=$('#sheet [data-swap="'+k0+'"]');if(!b)return{bad:'fehlt in der Liste',way};if(!/geplant/i.test(b.innerText))return{bad:'nicht markiert',way};
  b.click();return snap()===a?{ok:1,way}:{bad:'anders zurück',way,a,b:snap()}}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();errs=[]
        async def page(o=None,w=412,h=915,st=None):
            c=await b.new_context(viewport={'width':w,'height':h},locale='de-DE',timezone_id='Europe/Berlin')
            q=await c.new_page();q.set_default_timeout(6000);q.on('pageerror',lambda e:errs.append(str(e)));await q.clock.install(time='2026-12-23T18:05:00+01:00');await q.goto(U);await q.wait_for_timeout(200)
            st=st or await q.evaluate(DATA,{'days':50,'block':1,'done':['A'],'today':G,**(o or {})})
            async with q.expect_navigation():await q.evaluate("(st)=>{window.__hgLock=true;localStorage.setItem(KEY,JSON.stringify(st));location.reload()}",st)
            await q.wait_for_timeout(300);return q
        async def reload(q):
            async with q.expect_navigation():await q.evaluate("location.reload()")
            await q.wait_for_timeout(300)
        # 1) alle Übungen aller Einheiten
        q=await page();ok=0;bad=[]
        for wk in(1,2,3,4):
            for d in 'ABC':
                for n in(1,3):
                    await q.evaluate("([w,d])=>{S.session=null;S.prog.block=w;S.prog.done=[];startSession(d)}",[wk,d]);N=await q.evaluate("S.session.items.length")
                    for i in range(N):
                        r=await q.evaluate(SW,[i,n])
                        if r is None:continue
                        if r.get('ok'):ok+=1
                        else:bad.append((wk,d,i,n,r))
        chk(ok>100 and not bad,f'1: {ok} Wechsel hin und zurück genau gleich, {len(bad)} falsch {[(x[:4],x[4]["bad"],x[4]["way"]) for x in bad[:4]]}');await q.context.close()
        # 2) Klimmzüge → Latziehen mit Band, minimieren, Neustart, weiter tauschen, zurück
        q=await page({'done':[]});await q.evaluate("startSession('B');S.session.phase='work'")
        i=await q.evaluate("()=>{const ss=S.session;let i=ss.items.findIndex(x=>x.ex==='pullup');if(i<0){i=1;ss.items[1]={...ss.items[1],ex:'pullup',sets:3,lo:5,hi:8};ss.log[1]={ex:'pullup',sets:initSets(ss.items[1],null)}}ss.ei=i;ss.si=0;ss.log[i].sets.forEach(s=>{s.w=7.5;s.r=6});save();renderTrain();return i}")
        a=await q.evaluate("i=>JSON.stringify([S.session.items[i],S.session.log[i]])",i);await q.click('#swapBtn');k=await q.evaluate("[...document.querySelectorAll('#sheet [data-swap]')].map(b=>b.dataset.swap)")
        kb=next((x for x in k if x!='pullup' and 'band' in x),k[1]);await q.click(f'#sheet [data-swap="{kb}"]');await q.evaluate("miniGo()");await reload(q)
        chk(await q.evaluate("S.session.min===1&&!$('#miniBar').hidden"),f'2: minimiert über den Neustart (pullup → {kb})');await q.click('#miniBar');await q.click('#swapBtn')
        t=await q.evaluate("[...document.querySelectorAll('#sheet [data-swap]')].map(b=>[b.dataset.swap,b.innerText])");chk(len(t)>1 and t[1][0]=='pullup' and 'geplant' in t[1][1].lower() and '5–8' in t[1][1],f'2: Klimmzüge stehen an zweiter Stelle, geplant {t[:2]}')
        o=next(x[0] for x in t if x[0] not in('pullup',kb));await q.click(f'#sheet [data-swap="{o}"]');await reload(q);await q.evaluate("openTrain()");await q.click('#swapBtn')
        z=await q.query_selector('#sheet [data-swap="pullup"]');chk(z is not None,f'2: nach zweitem Tausch ({o}) und Neustart noch da')
        if z:await z.click()
        chk(await q.evaluate("i=>JSON.stringify([S.session.items[i],S.session.log[i]])",i)==a,'2: genau wie vorher zurück (Ziel, Sätze, 7,5 kg)');await reload(q);chk(await q.evaluate("i=>JSON.stringify([S.session.items[i],S.session.log[i]])",i)==a,'2: auch nach dem nächsten Neustart');await q.context.close()
        # 3) erste Übung mit abgehaktem Aufwärmsatz
        q=await page({'done':[]})
        r=await q.evaluate("""()=>{startSession('A');const ss=S.session;ss.phase='work';ss.log[0].sets.forEach(s=>s.w=60);ss.wu.sets[0]={w:25,r:8,p:.4,done:true};save();renderTrain();const k0=ss.items[0].ex,w=JSON.stringify(ss.wu);
          openSwap();[...document.querySelectorAll('#sheet [data-swap]')].find(b=>b.dataset.swap!==k0).click();const prev=ss.wuPrev&&ss.wuPrev.length;openSwap();const b=$('#sheet [data-swap="'+k0+'"]');if(!b)return'fehlt';b.click();
          return[prev,JSON.stringify(ss.wu)===w,'wuPrev' in ss,ss.items[0].ex===k0,ss.log[0].sets[0].w]}""");chk(r==[1,True,False,True,60],f'3: Aufwärmsätze wieder da, zählen nur einmal {r}')
        # 4) weggetauschte geplante Übung wird woanders nicht angeboten
        r=await q.evaluate("""()=>{const n=[];for(const d of DAYS){S.session=null;startSession(d);const ss=S.session;ss.phase='work';for(let i=0;i<ss.items.length;i++){const k0=ss.items[i].ex;ss.ei=i;ss.si=0;const L=swapPool(ss.items[i]);if(L.length<2)continue;openSwap();$('#sheet [data-swap="'+L[1]+'"]').click();
          for(let j=0;j<ss.items.length;j++)if(j!==i&&swapPool(ss.items[j]).includes(k0))n.push([d,k0,ss.items[j].ex])}}return n}""");chk(r==[],f'4: nirgends doppelt angeboten {r[:3]}')
        # 5) Geräte
        r=await q.evaluate("""()=>{S.session=null;S.profile.gear=[...JOSCHYGEAR];startSession('A');const ss=S.session;ss.phase='work';const a=JSON.stringify([ss.items[0],ss.log[0]]),k0=ss.items[0].ex;S.profile.gear=JOSCHYGEAR.filter(g=>g!=='barbell');adaptSession();const k1=ss.items[0].ex;renderTrain();
          openSwap();const e=$('#sheet [data-swap="'+k0+'"]');const t=e?e.innerText:'';closeSheet();S.profile.gear=[...JOSCHYGEAR];openSwap();const f=$('#sheet [data-swap="'+k0+'"]');if(!f)return'fehlt';f.click();return[k0!==k1,/geplant/i.test(t)&&/Gerät fehlt/.test(t),JSON.stringify([ss.items[0],ss.log[0]])===a]}""");chk(r==[True,True,True],f'5: Gerät weg und wieder da {r}')
        # 5b) Coach-Variante im laufenden Training angenommen: die geplante bleibt in der Liste
        r=await q.evaluate("""()=>{S.session=null;startSession('A');const ss=S.session;ss.phase='work';let i=-1,g=null,to=null;for(let j=1;j<ss.items.length&&i<0;j++){const x=ss.items[j];if(x.fin||!coG(x.ex))continue;const L=swapPool(x).slice(1);if(L.length){i=j;g=coG(x.ex);to=L[0]}}if(i<0)return'keine';
          const k0=ss.items[i].ex,a=JSON.stringify([ss.items[i],ss.log[i]]);co().act[g]={m:'variant',to,at:new Date().toISOString()};if(!coApplyNow(ss,i,{g,m:'variant'}))return'nicht angenommen';const k1=ss.items[i].ex;delete co().act[g];
          ss.ei=i;renderTrain();$('#swapBtn').click();const b=$('#sheet [data-swap="'+k0+'"]');if(!b)return'fehlt';const t=/geplant/i.test(b.innerText);b.click();return[k0!==k1,t,JSON.stringify([ss.items[i],ss.log[i]])===a]}""");chk(r==[True,True,True],f'5b: nach angenommener Coach-Variante {r}')
        # 6) Verlauf ohne pl, Backup lesbar, kaputte Daten
        r=await q.evaluate("""()=>{S.session=null;startSession('B');const ss=S.session;ss.phase='work';ss.ei=1;renderTrain();openSwap();document.querySelectorAll('#sheet [data-swap]')[1].click();const t=backupText();const g=parseBackup(t).st.session;const o=[!!(g&&typeof plOf==="function"&&plOf(g.items[1]))];
          for(const x of['x',5,[],{},{it:{},lg:{}},{it:{ex:'nope',sets:3,lo:1,hi:2},lg:{ex:'nope',sets:[{w:1,r:1}]}},{it:{ex:'pullup',sets:3,lo:5,hi:8},lg:{ex:'pullup',sets:[null]}},{it:{ex:'pullup',sets:3,lo:5,hi:8},lg:{ex:'pullup',sets:[]}}]){const bk=JSON.parse(t);bk.state.session.items[1].pl=x;const s=parseBackup(JSON.stringify(bk)).st.session;o.push(!!s&&!('pl' in s.items[1]));ss.items[1].pl=x;renderTrain();openSwap();closeSheet();adaptSession()}
          for(const s of ss.log[1].sets)s.done=true;ss.phase='done';renderTrain();$('#saveS').click();const h=S.history[S.history.length-1];o.push(!JSON.stringify(h).includes('"pl"')&&h.log.length===1);return o}""");chk(all(r) and len(r)==10,f'6: Backup, kaputte Daten, Verlauf {r}');await q.context.close()
        # 7) Notiz
        for w,h in((360,640),(412,915)):
            q=await page(w=w,h=h);await q.evaluate("startSession('B');S.session.phase='work';for(const s of S.session.log[0].sets)s.done=true;S.session.phase='done';renderTrain()")
            FIT="(s)=>{const e=$(s);return e.scrollHeight<=e.clientHeight+1&&e.scrollWidth<=e.clientWidth+1}"
            await q.fill('#sNote',NOTE);r=[await q.evaluate(FIT,'#sNote')];await q.evaluate("renderTrain()");r.append(await q.evaluate(FIT,'#sNote'));await q.press('#sNote','Enter');r.append(await q.input_value('#sNote')==NOTE)
            await q.click('#saveS');await q.evaluate("openHist(S.history.length-1)");r+=[await q.evaluate(FIT,'#hNote'),await q.input_value('#hNote')==NOTE];await q.fill('#hNote',NOTE[:20]);r.append(await q.evaluate("$('#hNote').clientHeight<60&&S.history[S.history.length-1].note.length===20"))
            chk(all(r),f'7: {w} px: lange Notiz ganz lesbar, Feld wächst und schrumpft {r}');await q.context.close()
        # 8) Wochentage
        for w,h in((360,640),(360,780),(412,915)):
            q=await page(w=w,h=h);await q.evaluate("go('set');setOpenAll()")
            r=await q.evaluate("[...document.querySelectorAll('.wd7')].map(g=>{const B=[...g.children].map(b=>b.getBoundingClientRect()),c=g.closest('.card').getBoundingClientRect(),p=g.getBoundingClientRect();return[B.length,new Set(B.map(x=>Math.round(x.top))).size,Math.min(...B.map(x=>x.width)),Math.min(...B.map(x=>x.height)),p.left>=c.left&&p.right<=c.right,[...g.children].every(b=>b.scrollWidth<=b.clientWidth&&parseFloat(getComputedStyle(b).fontSize)>=12)]})")
            chk(len(r)==2 and all(x[0]==7 and x[1]==1 and x[2]>=43.5 and x[3]>=43.5 and x[4] and x[5] for x in r),f'8: {w}×{h}: Mo–So in einer Reihe {r}')
            r=await q.evaluate("document.documentElement.scrollWidth<=innerWidth");chk(r,f'8: {w}×{h}: nichts ragt seitlich heraus')
            await q.context.close()
        # 9) Gewichtsziel: Linien und Text mitschreiben
        q=await page(w=360,h=780)
        r=await q.evaluate("""()=>{const P=CanvasRenderingContext2D.prototype,o={};const cv=document.createElement('canvas');cv.style.cssText='width:296px;height:130px;display:block';document.body.appendChild(cv);const out=[];
          for(const f of[[75.6,75.2,75.4,74.9],[70,71,72,73],[79,78,77,76],[74.5,74.5,74.6,74.4],[75,75,75,75],[60,90,60,90]]){S.body=f.map((kg,i)=>({d:dkShift(todayKey(),(i-3)*20),kg}));let box=null;const pts=[];
            for(const k of['fillText','moveTo','lineTo','arc'])o[k]=P[k];P.fillText=function(t,x,y){if(/^Ziel/.test(t)){const w=this.measureText(t).width;box=[x,y-11,x+w,y+3]}return o.fillText.call(this,t,x,y)};
            let L=null;P.moveTo=function(x,y){L=[x,y];return o.moveTo.call(this,x,y)};P.lineTo=function(x,y){for(let i=0;i<=40;i++)pts.push([L[0]+(x-L[0])*i/40,L[1]+(y-L[1])*i/40,1.5]);L=[x,y];return o.lineTo.call(this,x,y)};P.arc=function(x,y,r,...a){pts.push([x,y,r]);return o.arc.call(this,x,y,r,...a)};
            wChart(cv);for(const k in o)P[k]=o[k];out.push(box?pts.filter(([x,y,r])=>x>box[0]-r&&x<box[2]+r&&y>box[1]-r&&y<box[3]+r).length:-1)}cv.remove();return out}""")
        chk(r==[0]*6,f'9: „Ziel …“ frei von Kurve, Plan und Band (Treffer je Verlauf) {r}');await q.context.close()
        chk(not errs,f'keine JS-Fehler {errs[:2]}');await b.close()
try:asyncio.run(main())
finally:srv.terminate()
print('FAILS:',len(fails))
sys.exit(1 if fails else 0)
