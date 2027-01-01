#!/usr/bin/env python3
# 3.38: Neues Aussehen (@ Joschy)
# 1) Startseite: Figur der nächsten bzw. laufenden Übung, ruht im Training und nach 30 s, schreibt nichts in den Speicher  2) 8 Designs × 3 Größen: kein Überlauf,
#    Schrift ≥ 12 px, Kontrast der Auswahl ≥ 4,5, Start-Knopf ohne Scrollen  3) Symbole vor allen einklappbaren Bereichen  4) Ziffern-Schrift ist geladen
import asyncio,os,sys
from playwright.async_api import async_playwright
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');OUT=os.path.abspath(os.environ.get('HOMEGYM_OUT') or os.path.join(R,'out'));F=0
DATA=open(os.path.join(R,'tests','t52_data.js'),encoding='utf-8').read()
def chk(c,t):
    global F
    print(('ok   ' if c else 'FAIL ')+t)
    if not c:F+=1
AUD=r"""()=>{const P=c=>{const m=c.match(/[\d.]+/g).map(Number);return m.length<4?[...m.slice(0,3),1]:m},ov=(a,b)=>[0,1,2].map(i=>a[i]*a[3]+b[i]*(1-a[3])),L=c=>{const f=c.map(v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4});return .2126*f[0]+.7152*f[1]+.0722*f[2]},CR=(a,b)=>{const x=L(a),y=L(b);return(Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
 const bg=e=>{const S=[];for(let x=e;x;x=x.parentElement)S.push(P(getComputedStyle(x).backgroundColor));let c=P(getComputedStyle(document.documentElement).backgroundColor).slice(0,3);for(const s of S.reverse())c=ov(s,c);return c};
 const bad=[];if(document.documentElement.scrollWidth>innerWidth)bad.push('breit '+document.documentElement.scrollWidth);
 for(const e of document.querySelectorAll('[aria-pressed],.hero .plan-letter,.tabs button,.chip,#estLine')){if(!e.getBoundingClientRect().width||e.disabled||e.classList.contains('geartile'))continue;const b=bg(e),r=CR(ov(P(getComputedStyle(e).color),b),b);if(r<4.5)bad.push((e.id||e.textContent.trim().slice(0,14))+' '+r.toFixed(1))}
 for(const e of document.querySelectorAll('main *')){if([...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())&&e.getBoundingClientRect().width&&parseFloat(getComputedStyle(e).fontSize)<12)bad.push('klein '+e.textContent.trim().slice(0,14))}
 return bad.slice(0,6)}"""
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
        H="()=>{const h=document.querySelector('#v-home .hero'),c=h&&h.querySelector('canvas');return h?{ex:h.dataset.hero,k:c._key===animOf(h.dataset.hero),run:RUN.has(c),still:!!c._still,l:h.querySelector('.plan-letter').textContent}:null}"
        r=await q.evaluate(H);soll=await q.evaluate("planItems('B',false,1)[0].ex");chk(r=={'ex':soll,'k':True,'run':True,'still':False,'l':'B'},f'1: Figur der nächsten Einheit bewegt sich {r}')
        t=await q.evaluate("()=>{const a=document.querySelector('.hero canvas')._t0;renderHome();return a===document.querySelector('.hero canvas')._t0}");chk(t,'1: Neuzeichnen lässt die Bewegung nicht springen')
        await q.clock.run_for(31000);r=await q.evaluate(H);n=await q.evaluate("()=>{window.__n=0;const r=renderCanvas;renderCanvas=function(...a){__n++;return r(...a)}}");await q.clock.run_for(3000);chk(not r['run'] and await q.evaluate('__n')==0,'1: nach 30 s ruht die Figur (Akku)')
        r=await q.evaluate("()=>{startSession('B');const s=S.session;s.phase='work';s.ei=1;miniGo();delete s.barCol;const a=JSON.stringify(s);go('home');const c=document.querySelector('.hero canvas');renderCanvas(c,0);return[a===JSON.stringify(S.session),s.items[1].ex]}");h=await q.evaluate(H)
        chk(r[0] and h['ex']==r[1] and h['still'],f'1: im Training steht die laufende Übung still da, Training unverändert {h}')
        chk(await q.evaluate("document.fonts.load('700 20px \"HG Zahl\"','0123456789').then(f=>f.length>0)") and await q.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--hud').includes('HG Zahl')"),'4: gut lesbare Ziffern geladen')
        r=await q.evaluate("()=>{const o=[];for(const st of[{set:false,pick:'io'},{set:true,name:'X',last:0,pick:'io'},{set:false}]){AB.st=st;const d=document.createElement('div');d.innerHTML=abRow();const e=d.querySelector('#abPickErr');o.push(e?e.textContent.includes('bisherigen'):null)}AB.st=null;return o}")
        chk(r==[False,True,None],f'5: gescheiterte Ordnerwahl steht in den Einstellungen, der bisherige Ordner bleibt {r}')
        r=await q.evaluate("()=>{const t=[],_t=toast,_c=lkCall;toast=x=>t.push(x);lkCall=()=>({set:false});AB.say=true;AB.st={set:true,name:'X',last:0};const d=document.createElement('div');d.id='abBox';d.innerHTML='<button id=abOff></button>';document.body.append(d);d.querySelector('button').onclick=null;const _f=confirmSheet;confirmSheet=(a,b,c,f)=>f();abBind();document.querySelector('#abOff').click();LK_ON.bk();LK_ON.bkPick();toast=_t;lkCall=_c;confirmSheet=_f;const e=document.querySelector('#abBox');if(e)e.remove();AB.st=null;return t}")
        chk(r==[],f'5: nach „Aus“ keine falsche Meldung „Backup gesichert“ {r}')
        await q.context.close()
        for w,h in((360,640),(360,780),(412,915)):
            q=await page(w,h);bad=[]
            for th in await q.evaluate("THEME_KEYS"):
                for tab in('home','lib','hist','tips','set'):
                    r=await q.evaluate("([th,t])=>{applyTheme(th);go(t);if(t==='set')setOpenAll();return 0}",[th,tab]);await q.clock.run_for(260);r=await q.evaluate(AUD)
                    if tab=='home' and h>700 and await q.evaluate("$('#startBtn').getBoundingClientRect().bottom>$('.tabs').getBoundingClientRect().top"):r.append('Start verdeckt')
                    if r:bad.append((th,tab,r))
            chk(not bad,f'2: {w}×{h}, 8 Designs, 5 Bereiche {bad[:4]}')
            r=await q.evaluate("()=>{go('home');const h=document.querySelector('.hero'),c=h.querySelector('canvas'),L=h.querySelector('.plan-letter').getBoundingClientRect(),R=c.getBoundingClientRect(),k=c.width/R.width;const bad=[];for(const ex of['bench','deadlift','squat','pushup','ohp','pullup','legraise']){attachAnim(c,animOf(ex),{ex});RUN.delete(c);const T=c._def.tempo.reduce((a,b)=>a+b,0);for(let i=0;i<6;i++){c._t0=0;renderCanvas(c,T*1000*i/6/animSpd());const D=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0,z=0;for(let y=0;y<c.height;y++)for(let x=0;x<c.width;x++)if(D[(y*c.width+x)*4+3]>150){n++;const X=x/k+R.left,Y=y/k+R.top;if(X<L.right&&X>L.left&&Y<L.bottom&&Y>L.top)z++}if(z/n>.05)bad.push(ex+' '+(z/n).toFixed(2))}}renderHome();return bad}")
            chk(not r,f'1: {w}×{h}: Kennbuchstabe verdeckt die Figur nicht {r}')
            r=await q.evaluate("()=>{go('home');const A=[...document.querySelectorAll('.foldhead')];go('set');const B=[...document.querySelectorAll('#v-set details.setsec>summary')];const no=[...A,...B].filter(e=>!getComputedStyle(e).getPropertyValue('--ico').includes('svg')).map(e=>e.textContent);return[A.length,B.length,no]}")
            chk(r[0]==3 and r[1]>=9 and not r[2],f'3: Symbole vor allen Bereichen {r}');await q.context.close()
        chk(not err,f'keine JS-Fehler {err[:3]}');await b.close()
    print('FAILS:',F);sys.exit(1 if F else 0)
asyncio.run(main())
