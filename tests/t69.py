#!/usr/bin/env python3
# 3.39: Muskelkarte, Vorschaufiguren, Hang-Fenster (@ Joschy)
# 1) Karte im Verlauf: Zahlen der letzten 7 Tage, Stufen nach Plan, schreibt nichts  2) Fertig-Bildschirm: Sätze dieser Einheit  3) Vorschaufiguren nicht angeschnitten
# 4) Hang-Fenster „Bereit“ hält das Licht höchstens 3 min an  5) kleine Handys, 8 Designs: kein Überlauf
import asyncio,os,sys
from playwright.async_api import async_playwright
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');OUT=os.path.abspath(os.environ.get('HOMEGYM_OUT') or os.path.join(R,'out'));F=0
DATA=open(os.path.join(R,'tests','t52_data.js'),encoding='utf-8').read()
def chk(c,t):
    global F
    print(('ok   ' if c else 'FAIL ')+t)
    if not c:F+=1
CUT="""()=>{go('lib');const out=[];let n=0;for(const M of['kraft','yoga','warm','kampf']){LIBMODE=M;RENDER.lib();for(const c of document.querySelectorAll('#v-lib canvas[data-mini]')){renderCanvas(c,0);const W=c.width,H=c.height,D=c.getContext('2d').getImageData(0,0,W,H).data;let e=0,v=0;for(let y=0;y<H;y++)for(let x=0;x<W;x++)if(D[(y*W+x)*4+3]>200){v++;if(x<1||y<1||x>=W-1)e++}if(e>1||!v)out.push(c.dataset.mini);n++}}return{n,out}}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();err=[]
        async def page(w,h):
            c=await b.new_context(viewport={'width':w,'height':h},locale='de-DE',timezone_id='Europe/Berlin');q=await c.new_page();q.on('pageerror',lambda e:err.append(str(e)))
            await q.clock.install(time='2026-12-22T17:35:00+01:00');await q.goto('file://'+OUT+'/index.html?nosplash=1');await q.wait_for_timeout(300)
            st=await q.evaluate(DATA,{'today':{'sl':7.5,'en':4,'mk':2,'wa':4},'days':60,'block':1,'done':['A']})
            async with q.expect_navigation():await q.evaluate("(st)=>{window.__hgLock=true;localStorage.setItem(KEY,JSON.stringify(st));location.reload()}",st)
            await q.wait_for_timeout(500);return q
        q=await page(412,915)
        r=await q.evaluate("""()=>{const day=864e5,now=Date.now(),H=(d,ex,n,done=true)=>({date:new Date(now-d*day).toISOString(),plan:'A',day:'A',week:1,dur:3000,log:[{ex,sets:Array.from({length:n},()=>({w:20,r:8,done}))}]});
          const soll=mgSoll();S.history=[H(8,'squat',9),H(6.9,'bench',soll.brust),H(3,'chestrow',1),H(1,'bbcurl',soll.bizeps+5),H(.5,'ohp',3,false)];HSUB='muskeln';go('hist');renderHist();const a=JSON.stringify(S);const c=k=>document.querySelector(`#mkCard [data-mk="${k}"]`).classList[1];
          return{w:mkWeek(),s:soll,c:['brust','ruecken','bizeps','vorn','schulter'].map(c),t:document.querySelector('#mkTxt').textContent,same:a===JSON.stringify(S),first:document.querySelector('#mkCard')===document.querySelector('#mkCard').parentElement.querySelector('.card[id]'),alle:MG.every(([k])=>document.querySelector(`#mkCard [data-mk="${k}"]`))}}""")
        chk(r['w']=={'brust':r['s']['brust'],'ruecken':1,'bizeps':r['s']['bizeps']+5} and r['c']==['lv2','lv1','lv3','lv0','lv0'],f"1: letzte 7 Tage, nur erledigte Sätze, Stufen nach Plan {r['w']} {r['c']}")
        chk('Beine vorn' in r['t'] and 'Brust' not in r['t'] and r['same'] and r['first'] and r['alle'],f"1: Hinweis, alle 9 Muskelgruppen gezeichnet, nichts gespeichert – {r['t']}")
        r=await q.evaluate("()=>{S.history=[];renderHist();return!!document.querySelector('#mkCard')}");chk(r is False,'1: ohne Trainings keine leere Karte')
        r=await q.evaluate("""()=>{startSession('A');const s=S.session;s.phase='done';const g={};for(const l of s.log){l.sets.forEach((x,i)=>x.done=i===0);const m=mgOf(l.ex);if(m)g[m]=(g[m]||0)+1}renderTrain();const o={};for(const d of document.querySelectorAll('#mkDone .mklist>div'))o[d.querySelector('span').textContent]=+d.querySelector('b').textContent;
          const soll={};for(const[k,l]of MG)if(g[k])soll[l]=g[k];for(const l of s.log)for(const x of l.sets)x.done=false;renderTrain();return[o,soll,!!document.querySelector('#mkDone')]}""")
        chk(r[0]==r[1] and len(r[0])>1 and r[2] is False,f'2: Fertig-Bildschirm zeigt die Sätze dieser Einheit {r[0]}, ohne Sätze keine Karte')
        await q.context.close();q=await page(412,915)
        r=await q.evaluate(CUT);chk(r['n']>600 and not r['out'],f"3: {r['n']} Vorschaufiguren ganz im Bild {r['out'][:6]}")
        r=[await q.evaluate("()=>{window.__k=[];window.Android=Object.assign(window.Android||{},{keepOn:x=>__k.push(x)});hgRun('pause');return wakeWant()}")];await q.clock.run_for(170000);r.append(await q.evaluate("wakeWant()"));await q.clock.run_for(12000);r+=[await q.evaluate("[wakeWant(),__k[__k.length-1]]")]
        await q.click('#hgGo');r.append(await q.evaluate("[wakeWant(),__k[__k.length-1]]"));chk(r==[True,True,[False,False],[True,True]],f'4: Hang-Fenster „Bereit“ 3 min hell, dann aus, nach „Start“ wieder an {r}');await q.context.close()
        for w,h in((360,640),(412,915)):
            q=await page(w,h);bad=await q.evaluate("""async()=>{const bad=[];const ov=s=>{const r=document.querySelector(s).getBoundingClientRect();for(const e of document.querySelectorAll(s+' *')){const x=e.getBoundingClientRect();if(x.width&&!e.closest('svg')&&(x.right>r.right+1||x.left<r.left-1))return true}return document.documentElement.scrollWidth>innerWidth};
              HSUB='muskeln';for(const t of THEME_KEYS){applyTheme(t);go('hist');renderHist();if(ov('#mkCard'))bad.push(t+' Verlauf');const s=document.querySelector('#mgBand .wie>summary').getBoundingClientRect();if(s.height<44)bad.push(t+' Tippfläche')}
              startSession('C');for(const l of S.session.log)for(const x of l.sets)x.done=true;S.session.phase='done';renderTrain();for(const t of THEME_KEYS){applyTheme(t);if(ov('#mkDone'))bad.push(t+' Fertig')}return bad}""")
            chk(not bad,f'5: {w}×{h}, 8 Designs: Karten ohne Überlauf {bad[:4]}');await q.context.close()
        chk(not err,f'keine JS-Fehler {err[:3]}');await b.close()
    print('FAILS:',F);sys.exit(1 if F else 0)
asyncio.run(main())
