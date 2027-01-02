#!/usr/bin/env python3
# 3.40: 3D-Figur bei allen Übungen (@ Joschy)
# 1) jede Übung (Kraft, Aufwärmen, Yoga, Kampf): kein Fehler, keine ungültigen Zahlen, Gelenke nicht unter dem Boden, keine Sprünge, Hände und Füße ruhen dort, wo sie aufliegen
# 2) jede Geräteart wird gebaut  3) Training, Vorschaubild, Yoga und Kampf zeichnen wirklich in 3D, auch nach Designwechsel
# 4) Schalter „Standard / 3D“: speichert, Backup, altes Backup ohne Feld, „Frau“ bleibt Standard  5) zu langsam oder kein WebGL → Standardfigur ohne Fehler
#    Startseite: Übungsbild und Muskelfigur teilen sich eine Zeichenfläche und stören sich nicht
# 6) kleine Handys: kein Überlauf, Knöpfe groß genug
import asyncio,os
from playwright.async_api import async_playwright
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');OUT=os.path.abspath(os.environ.get('HOMEGYM_OUT') or os.path.join(R,'out'));F=0
DATA=open(os.path.join(R,'tests','t52_data.js'),encoding='utf-8').read()
def chk(c,t):
    global F
    print(('ok   ' if c else 'FAIL ')+t)
    if not c:F+=1
ALLE="""([t,n])=>{const out={err:[],nan:[],tief:[],haut:{},n:0};const K=Object.keys(AN).filter((k,i)=>i%n===t);for(const k of K){const c=document.createElement('canvas');c.style.cssText='position:fixed;left:0;top:0;width:300px;height:300px';document.body.appendChild(c);
  try{attachAnim(c,k,{g:'m',ex:EX[k]?k:undefined});RUN.delete(c);const D=u3Make(c);out.n++;let lo=9,pv=null,sp=0;const nv=K3.W3.length/5,eb=!D.air&&!D.eq.some(e=>/^(bench|benchF|machine|cross)$/.test(e.t));const m=D.L?240:80;
    for(let i=0;i<=m;i++){const Z=u3Soft(D,i/m*D.T),J=[];for(const s of[0,1])for(const j of[2,6,7,8,11,12,13])J.push(Z.J[s][j].slice());if(J.some(p=>p.some(v=>!isFinite(v)))||Z.b.some(b=>b.some(v=>!isFinite(v)))){out.nan.push(k);break}
      if(!D.air)for(const p of J)lo=Math.min(lo,p[1]);if(eb&&i%10===5)for(const s of[0,1])for(let v=0;v<nv;v+=41){const y=bwPoint(Z.b[s],K3.W3,v,K3.P3[v*3]/32767*2,K3.P3[v*3+1]/32767*2,K3.P3[v*3+2]/32767*2)[1];if(y<-.11){out.haut[k]=Math.min(out.haut[k]||0,y)}}if(pv){let d=0;J.forEach((p,x)=>d=Math.max(d,vl(vs(p,pv[x]))));sp=Math.max(sp,d/(D.T/m))}pv=J}
    if(lo<-.09)out.tief.push(k+' '+lo.toFixed(2));out.v=out.v||{};out.v[k]=sp}catch(e){out.err.push(k+' '+e)}c.remove()}
  return out}"""
# Hände und Füße, Bild für Bild (60 je Sekunde): Drehung je Bild, tiefster Punkt von Fingerspitzen und Schuh, Knick im Handgelenk (freie Hände)
GELENK="""([t,n])=>{const out={hand:{},fuss:{},tief:{},knick:{},zuck:{}};const K=Object.keys(AN).filter((k,i)=>i%n===t);const Q=(b,k)=>Array.from(b.subarray(k*8,k*8+4));for(const k of K){const c=document.createElement('canvas');document.body.appendChild(c);attachAnim(c,k,{g:'m',ex:EX[k]?k:undefined});RUN.delete(c);const D=u3Make(c),m=Math.min(1000,Math.round(D.T*60)),mx=[0,0];let pv=null,pv2=null,zk=0,lo=0,kn=0;
  for(let i=0;i<=m;i++){const Z=u3Soft(D,i/m*D.T),q=[];for(const s of[0,1]){const b=Z.b[s];q.push(Q(b,8),Q(b,13));if(!D.air){if(!D.hold[s])for(const v of[[0,-.185,0],[.04,-.15,.01],[-.04,-.15,.01]])lo=Math.min(lo,u3Ort(b,8,va(K3_J[8],v))[1]);lo=Math.min(lo,u3Ort(b,14,va(K3_J[14],[0,-.016,.085]))[1])}if(!D.hold[s])kn=Math.max(kn,Math.acos(Math.max(-1,Math.min(1,vd(qv(Q(b,7),[0,-1,0]),qv(Q(b,8),[0,-1,0])))))/D2)}
    if(pv)q.forEach((a,x)=>mx[x%2]=Math.max(mx[x%2],u3Win(a,pv[x])));if(pv2)q.forEach((a,x)=>{const v=Math.min(u3Win(pv2[x],pv[x]),u3Win(pv[x],a));if(v>10&&u3Win(pv2[x],a)<v*.5)zk=Math.max(zk,v)});pv2=pv;pv=q}
  if(mx[0]>15)out.hand[k]=Math.round(mx[0]);if(mx[1]>15)out.fuss[k]=Math.round(mx[1]);if(lo<-.075)out.tief[k]=+lo.toFixed(2);if(kn>115)out.knick[k]=Math.round(kn);if(zk)out.zuck[k]=Math.round(zk);c.remove()}return out}"""
NEU="""(k)=>{document.querySelector('#t70')?.remove();const c=document.createElement('canvas');c.id='t70';c.style.cssText='position:fixed;left:0;top:0;width:300px;height:300px;z-index:9';document.body.appendChild(c);attachAnim(c,k,{g:'m'});RUN.delete(c);let d2=0;const _d=drawFig;drawFig=function(...a){d2++;return _d(...a)};let e=null;try{figDraw(c,c._t0+900)}catch(x){e=String(x)}drawFig=_d;
  const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0,r=0,g=0,b=0;for(let i=0;i<d.length;i+=4)if(d[i+3]>200){n++;r+=d[i];g+=d[i+1];b+=d[i+2]}return{e,d2,n:n/(d.length/4),c:[r/n|0,g/n|0,b/n|0]}}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();err=[]
        async def page(w=412,h=915,init=None,st=True):
            c=await b.new_context(viewport={'width':w,'height':h},locale='de-DE',timezone_id='Europe/Berlin');q=await c.new_page();q.on('pageerror',lambda e:err.append(str(e)))
            if init:await q.add_init_script(init)
            await q.goto('file://'+OUT+'/index.html?nosplash=1');await q.wait_for_timeout(300)
            if st:
                s=await q.evaluate(DATA,{'today':{'sl':7.5,'en':4,'mk':2,'wa':4},'days':40,'block':1,'done':['A']})
                async with q.expect_navigation():await q.evaluate("(s)=>{window.__hgLock=true;localStorage.setItem(KEY,JSON.stringify(s));location.reload()}",s)
                await q.wait_for_timeout(500)
            return q
        # ---------- 1) ----------
        async def teil(t):
            q=await page(st=False);await q.evaluate("k3Init()");r=await q.evaluate(ALLE,[t,3]);r['gel']=await q.evaluate(GELENK,[t,3]);await q.context.close();return r
        rs=await asyncio.gather(*[teil(t) for t in range(3)]);n=sum(r['n'] for r in rs);f=lambda k:[x for r in rs for x in r[k]];v={k:x for r in rs for k,x in r['v'].items()}
        chk(n>600 and not f('err') and not f('nan'),f"1: {n} Bewegungen ohne Fehler und ohne ungültige Zahlen {f('err')[:5]} {f('nan')[:5]}")
        chk(not f('tief'),f"1: kein Gelenk unter dem Boden {f('tief')[:12]}")
        h={k:round(x,2) for r in rs for k,x in r['haut'].items()};chk(not h,f'1: auch die Haut (Kopf, Rücken, Knie) steckt nirgends tief im Boden {h}')
        print('schnellste Gelenke (m/s)',sorted(((round(x,1),k) for k,x in v.items()),reverse=True)[:14])
        s=[(k,round(x,1)) for k,x in v.items() if x>(4.5 if k.startswith('y_') else 14)];chk(not s,f'1: keine Sprünge {s[:12]}')
        g={a:{k:x for r in rs for k,x in r['gel'][a].items()} for a in('hand','fuss','tief','knick','zuck')}
        # bekannte Ausnahmen: w_rumpfdreh dreht am Umkehrpunkt den ganzen Arm kurz um 12°; in drei Yoga-Haltungen geht der Boden vor und das Handgelenk knickt kurz stärker; Fuß beim schnellen Umsetzen zwischen Knien, Liegen und Stehen
        schnell={'y_wandl':45,'f_techstand':42,'mbslam':20,'y_seitunterarm':20,'y_unterarmstand':35};neu={k:x for a in('hand','fuss') for k,x in g[a].items() if x>schnell.get(k,28)}
        chk(all(k in('w_rumpfdreh','y_kopfstand') and x<=13 for k,x in g['zuck'].items()),f"1: keine Hand und kein Fuß zuckt für ein Bild weg und zurück {g['zuck']}")
        chk(len(g['hand'])<=3 and len(g['fuss'])<=26 and not neu,f"1: Hände und Füße drehen sich ohne Ruck {neu}; über 15° je Bild: {len(g['hand'])} {g['hand']} {len(g['fuss'])} {g['fuss']}")
        chk(not g['tief'],f"1: Fingerspitzen und Schuhe stecken höchstens 7,5 cm im Boden {g['tief']}");chk(set(g['knick'])<={'y_marichi1','y_frosch','y_pfau','y_liegevishnu'} and max([*g['knick'].values(),0])<=132,f"1: Handgelenke knicken nur in bekannten Yoga-Haltungen kurz über 115° {g['knick']}")
        # ---------- 2) ----------
        q=await page()
        r=await q.evaluate("""()=>{const T={},bad=[];for(const k in AN)for(const e of AN[k].eq||[])(T[e.t]=T[e.t]||[]).push(k);const c=document.createElement('canvas');c.style.cssText='position:fixed;left:0;top:0;width:300px;height:300px';document.body.appendChild(c);k3Init();
          for(const t in T){const k=T[t][0];attachAnim(c,k,{g:'m'});RUN.delete(c);const D=u3Make(c),Z=u3Soft(D,D.T*.3);const G=new U3Net();u3Gear({...D,eq:D.eq.filter(e=>e.t===t),fix:D.fix.filter((f,i)=>D.eq[i].t===t)},Z,G);if(!G.a.length||G.a.some(v=>!isFinite(v)))bad.push(t+' ('+k+')')}c.remove();return[Object.keys(T).length,bad]}""")
        chk(r[0]>25 and set(x.split()[0] for x in r[1])<={"kpad","kfrim","kffist","grip"},f'2: {r[0]} Gerätearten in 3D gebaut, ohne eigenes Gerät: {r[1]}')
        # ---------- 3) ----------
        o=[]
        for k in('bench','pullup','y_krieger2','w_hufttor','f_jabcross'):
            if await q.evaluate("k=>!!AN[k]",k):o.append((k,await q.evaluate(NEU,k)))
        chk(len(o)>=4 and all(not x['e'] and x['d2']==0 and .03<x['n']<.8 for _,x in o),f'3: große Figur in 3D {o}')
        a=await q.evaluate(NEU,'squat');await q.evaluate("applyTheme('day')");c=await q.evaluate(NEU,'squat');await q.evaluate("applyTheme('arc')");chk(a['c']!=c['c'] and not c['e'] and c['d2']==0,f"3: Designwechsel wirkt sofort {a['c']} {c['c']}")
        await q.evaluate("()=>{document.querySelector('#t70').remove();window.__d=0;const _d=drawFig;drawFig=function(...a){__d++;return _d(...a)};go('lib')}");await q.wait_for_function("[...document.querySelectorAll('#v-lib canvas')].filter(c=>c._done).length>3",timeout=30000)
        r=await q.evaluate("[__d,[...document.querySelectorAll('#v-lib canvas')].filter(c=>c._done&&c._u3).length]");chk(r==[0,0],f'3: Vorschaubilder in 3D, Speicher danach frei {r}')
        r=await q.evaluate("""async()=>{u3Slow=()=>{};go('home');document.querySelector('#k3Home').scrollIntoView();await new Promise(r=>setTimeout(r,700));const W=K3.cv.width,H=K3.cv.height,o=[];for(let i=0;i<6;i++){await new Promise(r=>requestAnimationFrame(r));const c=document.querySelector('.hero canvas')||document.querySelector('#nextCard canvas');figDraw(c,performance.now());
          const t=document.createElement('canvas');t.width=W;t.height=H;const x=t.getContext('2d');x.drawImage(K3.cv,0,0);const d=x.getImageData(0,0,W,H).data;let y0=H,y1=0;for(let y=0;y<H;y+=4)for(let a=0;a<W;a+=4)if(d[(y*W+a)*4+3]>240){y0=Math.min(y0,y);y1=Math.max(y1,y)}o.push([K3.cv.width===W&&K3.cv.height===H,(y1-y0)/H>.5,!!c._u3])}return o}""")
        chk(all(x==[True,True,True] for x in r),f'3: Startseite: kleines Übungsbild stört die große Muskelfigur nicht {r}')
        r=await q.evaluate("""async()=>{let n=0,u=0;const d=k3Draw,f=u3Render;k3Draw=x=>{n++;return d(x)};u3Render=(c,x)=>{u++;return f(c,x)};startSession('A');renderTrain();await new Promise(r=>setTimeout(r,300));if(!document.querySelector('#train canvas')){S.session.phase='work';S.session.warmEnd=null;renderTrain()}await new Promise(r=>setTimeout(r,300));n=u=0;await new Promise(r=>setTimeout(r,1500));const o=[n,u];n=0;document.querySelector('#train .miniBtn').click();await new Promise(r=>setTimeout(r,100));document.querySelector('#k3Home').scrollIntoView();await new Promise(r=>setTimeout(r,500));o.push(n,!!U3.dy,miniOn());miniBack();await new Promise(r=>setTimeout(r,300));n=0;S.session=null;save();closeTrain();await new Promise(r=>setTimeout(r,500));o.push(n,!!U3.dy);k3Draw=d;u3Render=f;return o}""")
        chk(r[0]==0 and r[1]>2 and r[2]>0 and r[3:5]==[False,True] and r[5]>0 and r[2]>1 and not r[6],f'3: im Training läuft die verdeckte Figur der Startseite nicht mit, minimiert und danach ist sie wieder da {r}')
        r=await q.evaluate("""async()=>{const o={},w=t=>new Promise(r=>setTimeout(r,t)),d=k3Draw;let n=0;k3Draw=x=>{n++;return d(x)};for(const[id,f]of[['yoga',()=>yStart('block')],['fight',()=>kfStart({quick:true})]]){go('home');document.querySelector('#k3Home').scrollIntoView();await w(300);f();await w(300);const e=document.getElementById(id);n=0;await w(900);const a=n;e.querySelector('.miniBtn').click();await w(100);document.querySelector('#k3Home').scrollIntoView();n=0;await w(600);o[id]=[!e.hidden,a,n>1,!!U3.dy];miniBack();await w(100);e.hidden=true}k3Draw=d;return o}""")
        chk(all(x==[True,0,True,False] for x in r.values()),f'3: Yoga und Kampf: verdeckte Muskelfigur läuft nicht mit, minimiert ist sie da {r}')
        # nur Übungen in Seitenansicht: von vorn sagt der Winkel in der Zeichnung nichts über die Tiefe
        r=await q.evaluate("""()=>{const o={},g=(a,b)=>Math.acos(Math.max(-1,Math.min(1,vd(vn(a),vn(b)))))*57.3,w=x=>Math.max(...x)-Math.min(...x);for(const e in EX){const c=document.createElement('canvas');attachAnim(c,animOf(e),{g:'m',ex:e});RUN.delete(c);const D=u3Make(c);if(D.front)continue;for(const s of[0,1]){const L=[[],[],[],[]];for(let i=0;i<16;i++){const Z=u3Soft(D,(i+.5)/16*D.T),F=Z.F.S[s],J=Z.J[s];L[0].push(g(F.u,F.f));L[1].push(g(vs(J[7],J[6]),vs(J[8],J[7])));L[2].push(g(F.t,F.s));L[3].push(g(vs(J[12],J[11]),vs(J[13],J[12])))}
          for(const[a,n]of[[0,'Ellbogen'],[2,'Knie']])if(w(L[a])>30&&w(L[a+1])<w(L[a])*.4)o[e+' '+n]=[w(L[a])|0,w(L[a+1])|0]}}return o}""")
        chk(not r,f'1: Kraft: Ellbogen und Knie beugen sich auch in 3D, wenn die Übung es verlangt {r}')
        # ---------- 4) ----------
        r=await q.evaluate("()=>{go('set');renderSet();setOpenAll();const s=JSON.stringify({...S.settings,f3:0});document.querySelector('[data-f3=\"0\"]').click();const t=JSON.parse(localStorage.getItem(KEY)).settings;return[t.f3,JSON.stringify(t)===s||JSON.stringify({...t,f3:0})===JSON.stringify({...JSON.parse(s)}),document.querySelector('[data-f3=\"0\"]').getAttribute('aria-pressed')]}")
        x=await q.evaluate(NEU,'bench');chk(r==[0,True,'true'] and x['d2']>0 and not x['e'],f'4: „Standard“ gespeichert, gezeichnete Figur wie vorher {r} {x}')
        t=await q.evaluate("backupText()");r=await q.evaluate("t=>{const a=parseBackup(t).st.settings.f3;const o=JSON.parse(t);const st=o.st||o.state||o.data||o;const s=(st.settings||o.settings);delete s.f3;const z=parseBackup(JSON.stringify(o)).st.settings.f3;return[a,z,BK_VER]}",t);chk(r[0]==0 and r[1] in(None,1) and r[2]==5,f'4: im Backup enthalten, altes Backup ohne Feld lesbar, Format 5 {r}')
        await q.reload();await q.wait_for_timeout(500);chk(await q.evaluate("S.settings.f3===0&&!u3Set()"),'4: bleibt nach Neustart auf „Standard“')
        await q.evaluate("()=>{go('set');renderSet();setOpenAll();document.querySelector('[data-f3=\"1\"]').click()}");x=await q.evaluate(NEU,'bench');await q.evaluate("S.settings.fig='f'");y=await q.evaluate(NEU,'bench');await q.evaluate("S.settings.fig='mix'");chk(x['d2']==0 and y['d2']>0,f"4: zurück auf 3D, bei „Frau“ Standardfigur {x['d2']} {y['d2']}")
        # ---------- 5) ----------
        r=await q.evaluate("""()=>{U3.lo=U3.n=0;U3.off=U3.slow=false;const c={};let t=1e6,lo=-1,off=-1;for(let i=0;i<2000&&off<0;i++){t+=90;u3Slow(c,t);if(U3.lo&&lo<0)lo=i;if(U3.off)off=i}const a=[lo>=0,off>lo,U3.slow,S.settings.f3];U3.lo=U3.n=0;U3.off=U3.slow=false;t=1e6;for(let i=0;i<600;i++){t+=17;u3Slow(c,t)}const z=[!!U3.lo,U3.off];U3.n=0;for(let i=0;i<80;i++){t+=700;u3Slow(c,t)}z.push(U3.off);U3.lo=U3.n=0;U3.off=U3.slow=false;return[...a,...z]}""")
        chk(r==[True,True,True,1,False,False,True],f'5: langsames Handy: erst einfacher, dann Standardfigur, Einstellung bleibt; flüssiges Handy bleibt bei 3D {r}')
        await q.context.close()
        q=await page(init="{const g=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,...a){return /webgl/.test(t)?null:g.call(this,t,...a)}}")
        x=await q.evaluate(NEU,'bench');chk(not x['e'] and x['d2']>0 and x['n']>.02,f'5: Handy ohne WebGL: Standardfigur ohne Fehler {x}');await q.context.close()
        q=await page();r=await q.evaluate(NEU,'bench');await q.evaluate("()=>{const e=K3.gl.getExtension('WEBGL_lose_context');window.__x=e;e.loseContext()}");await q.wait_for_timeout(300);x=await q.evaluate(NEU,'bench');await q.evaluate("__x.restoreContext()");await q.wait_for_timeout(500);y=await q.evaluate(NEU,'bench')
        chk(r['d2']==0 and x['d2']>0 and not x['e'] and y['d2']==0 and not y['e'],f"5: Grafik kurz weg (App im Hintergrund): Standardfigur, danach wieder 3D {r['d2']} {x['d2']} {y['d2']}");await q.context.close()
        # ---------- 6) ----------
        for w,h in((360,640),(360,780),(412,915)):
            q=await page(w,h);r=await q.evaluate("()=>{go('set');renderSet();setOpenAll();const B=[...document.querySelectorAll('[data-f3]')].map(b=>{const r=b.getBoundingClientRect();return r.height>=44&&r.width>=44});return[B,document.documentElement.scrollWidth<=innerWidth,parseFloat(getComputedStyle(document.querySelector('[data-f3]').closest('.field').querySelector('.muted')).fontSize)>=12]}")
            chk(r==[[True,True],True,True],f'6: {w}×{h} Schalter passt {r}');await q.context.close()
        chk(not err,f'keine Konsolenfehler {err[:4]}');await b.close()
asyncio.run(main());print('FEHLER' if F else 'ALLES OK',F);raise SystemExit(1 if F else 0)
