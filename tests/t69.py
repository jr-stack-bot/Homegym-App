#!/usr/bin/env python3
# 3.39: Muskelkarte, Vorschaufiguren, Hang-Fenster (@ Joschy)
# 1) Karte im Verlauf: Zahlen der letzten 7 Tage, Stufen nach Plan, schreibt nichts  2) Fertig-Bildschirm: Sätze dieser Einheit  3) Vorschaufiguren nicht angeschnitten
# 6) 3D-Figur vor und nach dem Training: eine Zeichenfläche, drehbar, Tipp auf Muskel, Ruhe nach 40 s, Kontextverlust, ohne WebGL gezeichnete Karte
# 4) Hang-Fenster „Bereit“ hält das Licht höchstens 3 min an  5) kleine Handys, 8 Designs: kein Überlauf
import asyncio,os,sys
from playwright.async_api import async_playwright
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');OUT=os.path.abspath(os.environ.get('HOMEGYM_OUT') or os.path.join(R,'out'));F=0
DATA=open(os.path.join(R,'tests','t52_data.js'),encoding='utf-8').read()
def chk(c,t):
    global F
    print(('ok   ' if c else 'FAIL ')+t)
    if not c:F+=1
CUT="""()=>{go('lib');const out=[];let n=0;const N={};for(const M of['kraft','yoga','warm','fight']){LIBMODE=M;RENDER.lib();N[M]=0;for(const c of document.querySelectorAll('#v-lib canvas')){if(!c._def)continue;N[M]++;renderCanvas(c,0);const W=c.width,H=c.height,D=c.getContext('2d').getImageData(0,0,W,H).data;let e=0,v=0;for(let y=0;y<H;y++)for(let x=0;x<W;x++)if(D[(y*W+x)*4+3]>200){v++;if(x<1||y<1||x>=W-1)e++}if(e>1||!v)out.push(M+':'+c._key+' '+e);n++}}return{n,N,out}}"""
async def ff(q,n):
    for _ in range(n):await q.clock.fast_forward(100)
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
          const soll=mgSoll();S.history=[H(8,'squat',9),H(6,'bench',soll.brust),H(3,'chestrow',1),H(1,'bbcurl',2*soll.bizeps+1),H(.5,'ohp',3,false)];HSUB='muskeln';go('hist');renderHist();const a=JSON.stringify(S);const c=k=>document.querySelector(`#mkCard [data-mkg="${k}"]`).classList[1];
          return{w:mkWeek(),s:soll,c:['brust','ruecken','bizeps','vorn','schulter'].map(c),t:document.querySelector('#mkTxt').textContent,same:a===JSON.stringify(S),first:document.querySelector('#mkCard')===document.querySelector('#mkCard').parentElement.querySelector('.card[id]'),alle:MG.every(([k])=>document.querySelector(`#mkCard [data-mkg="${k}"]`))}}""")
        chk(r['w']=={'brust':r['s']['brust'],'ruecken':1,'bizeps':2*r['s']['bizeps']+1} and r['c']==['lv2','lv1','lv3','lv0','lv0'],f"1: letzte 7 Tage, nur erledigte Sätze, Stufen nach Plan {r['w']} {r['c']}")
        chk('Beine vorn' in r['t'] and 'Brust' not in r['t'] and r['same'] and r['first'] and r['alle'],f"1: Hinweis, alle 9 Muskelgruppen gezeichnet, nichts gespeichert – {r['t']}")
        r=await q.evaluate("""()=>{const day=864e5,now=Date.now(),o=[];for(const T of[[['A',7,-.05],['B',5,0],['C',3,0],['A',0,.1]],[['A',6,0],['B',4,0],['C',2,0],['A',0,.1]]]){S.history=T.map(([d,t,x])=>({date:new Date(now-(t+x)*day).toISOString(),plan:d,day:d,week:1,dur:3000,log:planItems(d,false,progBlock()).map(i=>({ex:i.ex,sets:Array.from({length:i.sets},()=>({w:20,r:8,done:true}))}))}));renderHist();o.push([...document.querySelectorAll('#mkCard .mk.lv3')].map(e=>e.dataset.mkg))}return o}""")
        chk(r==[[],[]],f'1: Plan genau befolgt (3 und 4 Einheiten in 7 Tagen) → nirgends „viel“ {r}')
        r=await q.evaluate("()=>{S.history=[];renderHist();return!!document.querySelector('#mkCard')}");chk(r is False,'1: ohne Trainings keine leere Karte')
        r=await q.evaluate("""()=>{startSession('A');const s=S.session;s.phase='done';const g={};for(const l of s.log){l.sets.forEach((x,i)=>x.done=i===0);const m=mgOf(l.ex);if(m)g[m]=(g[m]||0)+1}renderTrain();const o={};for(const d of document.querySelectorAll('#mkDone .chip b'))o[d.previousSibling.textContent]=+d.textContent;
          const soll={};for(const[k,l]of MG)if(g[k])soll[l]=g[k];for(const l of s.log)for(const x of l.sets)x.done=false;renderTrain();return[o,soll,!!document.querySelector('#mkDone')]}""")
        chk(r[0]==r[1] and len(r[0])>1 and r[2] is False,f'2: Fertig-Bildschirm zeigt die Sätze dieser Einheit {r[0]}, ohne Sätze keine Karte')
        await q.context.close();q=await page(412,915)
        r=await q.evaluate(CUT);chk(r['n']>450 and min(r['N'].values())>20 and not r['out'],f"3: {r['N']} Vorschaufiguren ganz im Bild {r['out'][:6]}")
        r=[await q.evaluate("()=>{window.__k=[];window.Android=Object.assign(window.Android||{},{keepOn:x=>__k.push(x)});hgRun('pause');return wakeWant()}")];await q.clock.run_for(170000);r.append(await q.evaluate("wakeWant()"));await q.clock.run_for(12000);r+=[await q.evaluate("[wakeWant(),__k[__k.length-1]]")]
        await q.click('#hgGo');r.append(await q.evaluate("[wakeWant(),__k[__k.length-1]]"));chk(r==[True,True,[False,False],[True,True]],f'4: Hang-Fenster „Bereit“ 3 min hell, dann aus, nach „Start“ wieder an {r}');await q.context.close()
        q=await page(412,915);await q.evaluate("()=>{go('home');document.querySelector('#k3Home').scrollIntoView()}");await q.wait_for_timeout(300);await ff(q,30)
        PX="()=>{k3Draw(performance.now());const g=K3.gl,w=K3.cv.width,h=K3.cv.height,d=new Uint8Array(w*h*4);g.readPixels(0,0,w,h,g.RGBA,g.UNSIGNED_BYTE,d);let n=0,c=0;for(let i=0;i<d.length;i+=4){if(d[i+3]>200){n++;if(d[i+2]>d[i]*2.2&&d[i+2]>120)c++}}return[n/(w*h),c/Math.max(1,n),g.getError()]}"
        r=await q.evaluate(PX);chk(.05<r[0]<.5 and r[1]>.03 and r[2]==0,f'6: Startseite zeichnet den Körper mit leuchtenden Muskeln {[round(x,3) for x in r]}')
        r=await q.evaluate("()=>{const g={};for(const i of HERO_IT.items){const m=mgOf(i.ex);if(m)g[m]=(g[m]||0)+i.sets}const o={};for(const b of document.querySelectorAll('#k3Home .chip b'))o[b.parentElement.dataset.k3m]=+b.textContent;window.__a=JSON.stringify(S);window.__c=K3.cv;for(let i=0;i<6;i++)renderHome();return[g,o]}")
        r+=await q.evaluate("[__a===JSON.stringify(S),__c===K3.cv&&K3.cv.isConnected,document.querySelectorAll('.k3cv').length]");chk(r[0]==r[1] and len(r[0])>1 and r[2:]==[True,True,1],f'6: Sätze wie im Plan, sechsmal neu gezeichnet: eine Fläche, nichts gespeichert {r[1:]}')
        await q.evaluate("document.querySelector('#k3Home').scrollIntoView()");bx=await q.locator('.k3cv').bounding_box();y0=await q.evaluate("K3.yaw");await q.mouse.move(bx['x']+120,bx['y']+150);await q.mouse.down();await q.mouse.move(bx['x']+220,bx['y']+150,steps=4);y1=await q.evaluate("K3.yaw");await q.mouse.up()
        await q.evaluate("document.querySelector('#k3Home [data-k3m=ruecken]').click()");await ff(q,20);y2=await q.evaluate("Math.cos(K3.yaw-K3_YAW.ruecken)");chk(y1-y0>.9 and y2>.99,f'6: Finger dreht, Tipp auf „Rücken“ zeigt ihn von hinten {y1-y0:.2f} {y2:.3f}')
        await ff(q,3);z=await q.evaluate("[K3.zt,K3.zm>.5,document.querySelector('.k3tag.on')?.textContent]");await ff(q,140);z2=await q.evaluate('[K3.zt,K3.zm]');chk(z[:2]==[1,True] and 'Rücken · ' in z[2] and z2[0]==0 and z2[1]<.05,f'6: zoomt heran, zeigt Name und Sätze, nach 11 s zurück {z} {z2}');p=await q.evaluate("()=>{BW.x=null;BW.p.set(BW_ST);K3.cx=K3.zo=0;K3.cy=.885;K3.yaw=.2;k3Draw(performance.now());const r=K3.cv.getBoundingClientRect(),o=[];for(const[x,y]of[[.5,.26],[.5,.38],[.02,.5]])o.push(k3Pick(r.left+r.width*(x===.5?.47:x),r.top+r.height*y));return o}");chk(p==['brust','rumpf',None],f'6: Tipp auf den Körper trifft Brust und Bauch, daneben nichts {p}');await q.clock.fast_forward(95000);await ff(q,260);a=await q.evaluate("BW.x?-1:K3.raf");await q.evaluate("document.querySelector('#k3Home [data-k3m=bizeps]').click()");chk(a==0 and await q.evaluate("K3.raf")!=0,'6: nach 90 s ohne Berührung beendet sie ihre Übung und steht, Tipp weckt sie')
        r=await q.evaluate('''()=>{const B=[],o=new Float32Array(136),J=[];for(const k in BW_L){const X=BW_L[k];bwStart(k);const x=BW.x;let n=0,lo=9,sp=0,la=null;while(BW.x&&n++<2000){bwStep(.02,0);for(const s of[1,-1]){bwBones(BW.p,s,o,J);if(!o.every(Number.isFinite))B.push(k+' NaN');for(const i of[0,2,4,6,7,8,12,13])lo=Math.min(lo,J[i][1]);if(s>0){if(la)for(const i of[4,8,12,13])sp=Math.max(sp,Math.hypot(J[i][0]-la[i][0],J[i][1]-la[i][1],J[i][2]-la[i][2])/.02);la=J.map(v=>[...v])}}}if(BW.x||n>1999||lo<.02||sp>6)B.push([k,n,lo.toFixed(3),sp.toFixed(1)].join(' '));if(!BW.p.every((v,i)=>Math.abs(v-BW_ST[i])<1e-9))B.push(k+' endet nicht im Stand')}
          const L=BW.L;BW.L=['bizeps'];const a=new Set;for(let i=0;i<30;i++)a.add(bwPick());BW.L=['brust','vorn'];let same=0,l='';const c=new Set;for(let i=0;i<60;i++){const k=bwPick();if(k===l)same++;l=BW.last=k;c.add(BW_L[k].m[0])}BW.L=L;const fehlt=MG.filter(([k])=>!Object.values(BW_L).some(x=>x.m[0]===k)).map(x=>x[0]);return[B,[...a],same,[...c].sort(),fehlt]}''')
        chk(r[0]==[] and r[1]==['curl'] and r[2]==0 and r[3]==['brust','vorn'] and r[4]==[],f'7: alle Übungen laufen sauber durch (nichts im Boden, keine Sprünge), passen zu den Muskeln, nie zweimal dieselbe {r}')
        r=await q.evaluate('''()=>{const X=BW_L.curl;BW.x=null;BW.act.fill(0);bwStart('curl');while(BW.x.t<BW.x.T0+X.t*.42)bwStep(.02,0);return[BW.act[3],BW.act[5]]}''');chk(r[0]>.7 and r[1]<.01,f'7: beim Curl spannt sich der Bizeps an, das Bein nicht {r}');await q.evaluate("()=>{BW.x=null;BW.p.set(BW_ST);BW.h=0}")
        await q.evaluate("()=>{scrollTo(0,0);renderHome()}");await q.wait_for_timeout(400);await ff(q,3);r=[await q.evaluate("[K3.see,K3.raf]"),await q.evaluate("()=>[...document.querySelector('#k3Home').getBoundingClientRect()&&[document.querySelector('.k3cv').getBoundingClientRect().top>innerHeight]][0]")]
        chk(r[0]==[False,0] or not r[1],f'6: unter dem Bildschirmrand zeichnet sie nicht {r}')
        await q.evaluate("document.querySelector('#k3Home').scrollIntoView()");await q.wait_for_timeout(400);await ff(q,3);a=await q.evaluate("K3.raf>0");await q.evaluate("openSheet('<p>x</p>')");await ff(q,3);z=await q.evaluate("K3.raf");await q.evaluate("closeSheet()");await ff(q,2)
        chk(a and z==0 and await q.evaluate("K3.raf>0"),f'6: unter einem offenen Blatt steht sie still, danach geht es weiter {a} {z}')
        await q.evaluate("()=>{startSession('A')}");await ff(q,3);chk(await q.evaluate("K3.raf")==0,'6: im Training läuft sie nicht im Hintergrund')
        await q.evaluate("()=>{S.session=null;save();document.querySelector('#train').hidden=true;go('home');document.querySelector('#k3Home').scrollIntoView();window.__x=K3.gl.getExtension('WEBGL_lose_context');__x.loseContext()}");await q.wait_for_timeout(200);await q.evaluate("__x.restoreContext()");await q.wait_for_timeout(300);await ff(q,30);r=await q.evaluate(PX);chk(r[0]>.05 and not await q.evaluate("K3.off"),f'6: nach Verlust der 3D-Umgebung wieder da {r[0]:.3f}');await q.evaluate("__x.loseContext()");await q.wait_for_timeout(200);await ff(q,45);r=await q.evaluate("[K3.off,document.querySelectorAll('#k3Home .mkmap svg').length]");await q.evaluate("__x.restoreContext()");await q.wait_for_timeout(300);await ff(q,30)
        z=await q.evaluate("[K3.off,K3.cv.isConnected,document.querySelectorAll('#k3Home .mkmap').length]");p2=await q.evaluate(PX);chk(r==[True,2] and z==[False,True,0] and p2[0]>.05,f'6: lange weg → gezeichnete Karte, kommt sie zurück, ist die Figur wieder da {r} {z}');await q.context.close()
        c=await b.new_context(viewport={'width':360,'height':640});await c.add_init_script("const _g=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,...a){return/webgl/.test(t)?null:_g.call(this,t,...a)}");q=await c.new_page();q.on('pageerror',lambda e:err.append(str(e)));await q.goto('file://'+OUT+'/index.html?nosplash=1');await q.wait_for_timeout(500);await q.evaluate("go('home')");await q.wait_for_timeout(100)
        chk(await q.evaluate("document.querySelectorAll('#k3Home .mkmap svg').length")==2,'6: ohne WebGL erscheint die gezeichnete Karte');await c.close()
        for w,h in((360,640),(412,915)):
            q=await page(w,h);bad=await q.evaluate("""async()=>{const bad=[];const ov=s=>{const r=document.querySelector(s).getBoundingClientRect();for(const e of document.querySelectorAll(s+' *')){const x=e.getBoundingClientRect();if(x.width&&!e.closest('svg')&&(x.right>r.right+1||x.left<r.left-1))return true}return document.documentElement.scrollWidth>innerWidth};
              HSUB='muskeln';for(const t of THEME_KEYS){applyTheme(t);go('hist');renderHist();if(ov('#mkCard'))bad.push(t+' Verlauf');const s=document.querySelector('#mgBand .wie>summary').getBoundingClientRect();if(s.height<44)bad.push(t+' Tippfläche')}
              startSession('C');for(const l of S.session.log)for(const x of l.sets)x.done=true;S.session.phase='done';renderTrain();for(const t of THEME_KEYS){applyTheme(t);if(ov('#mkDone'))bad.push(t+' Fertig')}return bad}""")
            chk(not bad,f'5: {w}×{h}, 8 Designs: Karten ohne Überlauf {bad[:4]}');await q.context.close()
        chk(not err,f'keine JS-Fehler {err[:3]}');await b.close()
    print('FAILS:',F);sys.exit(1 if F else 0)
asyncio.run(main())
