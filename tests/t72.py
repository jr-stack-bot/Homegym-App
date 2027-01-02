#!/usr/bin/env python3
# 3.41: Gelenke und Körper der 3D-Figur wie beim Menschen (@ Joschy)
# 1) Ellbogen, Knie, Schulter und Hüfte bleiben bei jeder Übung in menschlichen Grenzen (bekannte, kurze Ausnahmen stehen unten)
# 2) Arme und Beine gehen nicht durch Rumpf, Kopf oder das andere Bein: gemessen an der Haut, in cm
# 3) die Berechnung läuft in kleinen Stücken neben dem Zeichnen und ergibt genau dasselbe wie in einem Stück
# 4) Ruhe: 30 Bilder je Sekunde, kein Zittern, kein Umklappen des Oberarms, Arme und Beine bleiben am Körper, die Figur rutscht nicht
# 5) Stange auf dem Rücken: Ellbogen unter der Schulter. Vorschaubild: dieselbe Korrektur wie beim Abspielen
import asyncio,os,collections
from playwright.async_api import async_playwright
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');OUT=os.path.abspath(os.environ.get('HOMEGYM_OUT') or os.path.join(R,'out'));F=0
def chk(c,t):
    global F
    print(('ok   ' if c else 'FAIL ')+t,flush=True)
    if not c:F+=1
# Umriss des Körpers aus der Haut, danach Tiefe eines Hautpunkts darin
KOERPER=r"""()=>{if(!K3.r)k3Init();window.KLX=(()=>{const n=K3.W3.length/5,W=K3.W3,P=K3.P3,HB=.03,AB=16,pr={};const ax={T:[0,1,2,3],K:[4],O:[11],U:[12]};
 const C={T:y=>[0,-.015],K:y=>[0,K3_J[4][2]+.02],O:y=>{const t=(K3_J[11][1]-y)/(K3_J[11][1]-K3_J[12][1]);return[K3_J[11][0]+t*(K3_J[12][0]-K3_J[11][0]),K3_J[11][2]+t*(K3_J[12][2]-K3_J[11][2])]},U:y=>{const t=(K3_J[12][1]-y)/(K3_J[12][1]-K3_J[13][1]);return[K3_J[12][0]+t*(K3_J[13][0]-K3_J[12][0]),K3_J[12][2]+t*(K3_J[13][2]-K3_J[12][2])]}};
 const dom=new Uint8Array(n),pts=[];for(let v=0;v<n;v++)dom[v]=W[v*5+3]>=128?W[v*5]:W[v*5+1];
 for(const g in ax){const m={};for(let v=0;v<n;v++){if(!ax[g].includes(dom[v]))continue;const x=P[v*3]/32767*2,y=P[v*3+1]/32767*2,z=P[v*3+2]/32767*2,c=C[g](y);for(const sx of g==='T'||g==='K'?[1,-1]:[1]){const dx=x*sx-c[0],dz=z-c[1],k=Math.round(y/HB)+'_'+((Math.round(Math.atan2(dz,dx)/(2*Math.PI)*AB)+AB)%AB),e=m[k]||(m[k]=[0,0]);e[0]+=Math.hypot(dx,dz);e[1]++}}for(const k in m)m[k]=m[k][0]/m[k][1];pr[g]=m}
 const dep=(g,p)=>{const c=C[g](p[1]),dx=p[0]-c[0],dz=p[2]-c[1],r=pr[g][Math.round(p[1]/HB)+'_'+((Math.round(Math.atan2(dz,dx)/(2*Math.PI)*AB)+AB)%AB)];return r?r-Math.hypot(dx,dz):-1};
 const inv=(b,k,p)=>{const a=k*8,q=[b[a],b[a+1],b[a+2],b[a+3]],T=qm([b[a+4],b[a+5],b[a+6],b[a+7]],u3Cj(q));return qv(u3Cj(q),[p[0]-2*T[0],p[1]-2*T[1],p[2]-2*T[2]])};
 const lim={0:[.88,1.15],1:[1.15,1.2555],2:[1.2555,1.47],3:[1.47,1.58]};
 const A={h:[8,9,10,15,17,18,19,20,21,22,23,24,25,26,27,28,29],a:[7],o:[6],U:[12],f:[13,14]},VL={};for(const g in A){VL[g]=[];let c=0;for(let v=0;v<n;v++)if(A[g].includes(dom[v])&&(c++%(g==='h'?60:g==='U'?30:24))===0){if(g==='o'&&P[v*3+1]/32767*2>1.33)continue;VL[g].push(v)}}
 return{dep,inv,test(Z){const r={};const put=(k,d,i)=>{if(d>.004&&(!r[k]||d>r[k]))r[k]=d};
  for(const s of[0,1])for(const g in VL)for(const v of VL[g]){const q=bwPoint(Z.b[s],K3.W3,v,P[v*3]/32767*2,P[v*3+1]/32767*2,P[v*3+2]/32767*2),mir=[-q[0],q[1],q[2]];
   if(g!=='f'||1){let d=-1;for(const k of[0,1,2,3]){const l=inv(Z.b[s],k,q);if(l[1]>=lim[k][0]&&l[1]<lim[k][1])d=Math.max(d,dep('T',l))}put(g+'>Rumpf',d);const l=inv(Z.b[s],4,q);if(l[1]>1.6)put(g+'>Kopf',dep('K',l))}
   for(const e of[0,1]){if(e===s&&(g==='U'||g==='f'))continue;const w=e===s?q:mir,l=inv(Z.b[e],11,w);if(l[1]<.96&&l[1]>.57)put(g+'>Oberschenkel',dep('O',l));const u=inv(Z.b[e],12,w);if(u[1]<.55&&u[1]>.1)put(g+'>Unterschenkel',dep('U',u))}}
  return r}}})();}"""
MENSCH=r"""()=>{/* Abweichung der Beugerichtung von der menschlichen Mitte */
window.NARM=u=>{const A=[-.25,0,1],B=[-.4,.7,.6],C=[-.7,0,-.7],t=u[1]<0?1+u[1]:u[1],N=u[1]<0?va(vk(A,1-t),vk(B,t)):va(vk(B,1-t),vk(C,t));return vn(vs(N,vk(u,vd(N,u))))};
window.NBEIN=u=>{const N=[-.12,-Math.max(u[2],.15),u[1]];return vn(vs(N,vk(u,vd(N,u))))};
window.MEN=(Z)=>{const r={};const put=(k,v)=>{r[k]=Math.round(v)};const Q=(b,k)=>Array.from(b.subarray(k*8,k*8+4)),ang=(a,b)=>Math.acos(Math.max(-1,Math.min(1,vd(vn(a),vn(b)))))/D2;
 for(const s of[0,1]){const b=Z.b[s],o=k=>u3Ort(b,k,K3_J[k]),S=o(6),E=o(7),W=o(8),H=o(11),K=o(12),A=o(13),t=u3Cj(Q(b,2)),p=u3Cj(Q(b,0));
  const ua=vn(qv(t,vs(E,S))),fa=vn(qv(t,vs(W,E))),th=vn(qv(p,vs(K,H))),sh=vn(qv(p,vs(A,K)));
  put('ellb'+s,ang(ua,fa));put('knie'+s,ang(th,sh));put('schHinten'+s,Math.asin(-ua[2])/D2+(ua[1]>0?ua[1]*25:0));put('schQuer'+s,Math.asin(-ua[0])/D2);
  const be=(u,f,n)=>{const v=vs(f,vk(u,vd(f,u)));return vl(v)<.42?0:ang(v,n)};put('schDreh'+s,be(ua,fa,NARM(ua)));put('huDreh'+s,be(th,sh,NBEIN(th)));
  put('huBeug'+s,ang(th,[0,-1,0]));put('huHinten'+s,Math.asin(-th[2])/D2);put('huInnen'+s,Math.asin(-th[0])/D2)
 }return r};
window.mk=k=>{const c=document.createElement('canvas');document.body.appendChild(c);attachAnim(c,k,{g:'m',ex:EX[k]?k:undefined});RUN.delete(c);const D=u3Make(c);D.c=c;return D}}"""
ALLE="""([t,n])=>{const g={},k={};for(const a of Object.keys(AN).filter((x,i)=>i%n===t)){const D=mk(a),N=D.L?28:12;for(let i=0;i<N;i++){const Z=u3Soft(D,(i+.5)/N*D.T),m=MEN(Z),r=KLX.test(Z);for(const x in m){const h=x.slice(0,-1);g[h]=g[h]||{};g[h][a]=Math.max(g[h][a]??-999,m[x])}for(const x in r)if(r[x]>.04){k[x]=k[x]||{};const e=k[x][a]||(k[x][a]=[0,0]);e[0]=Math.max(e[0],Math.round(r[x]*100));e[1]+=1/N}}D.c.remove()}return[g,k]}"""
RUHE="""([t,n])=>{const o={};for(const a of Object.keys(AN).filter((x,i)=>i%n===t)){const D=mk(a),N=Math.round(D.T*30),P=[],m=[0,0,0,0,0,0];let pv=null;for(let i=0;i<=N;i++){const Z=u3Soft(D,i*D.T/N),g=(s,j)=>u3Ort(Z.b[s],j,K3_J[j]);P.push([[...Array(2).keys()].map(s=>g(s,7)),[0,1].map(s=>g(s,8)),[0,1].map(s=>g(s,12)),[0,1].map(s=>g(s,13)),[u3Ort(Z.b[0],2,K3_J[2])]].flat());const q=[0,1,2,3].map(x=>u3Qb(Z.b[x%2],x<2?6:11));if(pv)for(const s of[0,1,2,3])m[4]=Math.max(m[4],u3Win(q[s],pv[s]));pv=q;for(const s of[0,1])for(const[k,j]of[[0,11],[5,6]])m[5]=Math.max(m[5],100*vl(vs(u3Ort(Z.b[s],k,K3_J[j]),g(s,j))))}
 for(let x=0;x<9;x++)for(let i=1;i<N;i++){const p=vs(P[i][x],P[i-1][x]),q=vs(P[i+1][x],P[i][x]);if(vd(p,q)<0){const k=x>7?3:x<2?0:x<4?1:2;m[k]=Math.max(m[k],100*Math.min(vl(p),vl(q)))}}o[a]=m.map(v=>+v.toFixed(1));D.c.remove()}return o}"""
STANGE="""()=>{const o={};for(const k of Object.keys(AN)){const D=mk(k);if(D.back){let m=-99;for(let i=0;i<12;i++){const Z=u3Soft(D,(i+.5)/12*D.T);for(const s of[0,1])m=Math.max(m,100*(u3Ort(Z.b[s],7,K3_J[7])[1]-u3Ort(Z.b[s],6,K3_J[6])[1]))}o[k]=Math.round(m)}D.c.remove()}return o}"""
STILL="""()=>{const o={};for(const k of['y_liegheld','y_adlerarm','y_marichi1','w_weltbeste','y_reiter']){const c=document.createElement('canvas');c.style.cssText='width:96px;height:72px';document.body.appendChild(c);attachAnim(c,k,{g:'m',still:true});RUN.delete(c);const t=AN[k].tempo[0]*.55,D=u3Make(c);D.st=true;D.gl={N:1,dt:D.T,o:[null,null,null,null]};const Z=u3Soft(D,t),B=Z.b.map(b=>b.slice());D.frei=false;const Y=u3Soft(D,t);let d=0;for(const s of[0,1])for(const j of[7,8,12,13])d=Math.max(d,100*vl(vs(u3Ort(B[s],j,K3_J[j]),u3Ort(Y.b[s],j,K3_J[j]))));figDraw(c,performance.now());o[k]=[+d.toFixed(1),!!c._done];c.remove()}return o}"""
STUECK="""()=>{const o=[];for(const k of['y_liegheld','y_lotus','bench','y_kopfstand','w_armquer']){const A=mk(k),B=mk(k);u3Soft(A,0);let n=0;const c={_key:k+'#t72',_g:'m'};while(!B.ko&&n<2000){u3KoTeil(B,c,n*16);n++;const Z=u3Soft(B,n*.016);if(Z.b.some(b=>b.some(v=>!isFinite(v))))return'ungültig '+k}const g0=B.ko.g;for(let i=0;i<30;i++)u3KoTeil(B,c,(n+i)*16);let d=0;for(let t=0;t<A.T;t+=.37){A.rg=B.rg=null;const x=u3Soft(A,t).b.map(b=>b.slice()),y=u3Soft(B,t).b;for(const s of[0,1])for(let i=0;i<x[s].length;i++)d=Math.max(d,Math.abs(x[s][i]-y[s][i]))}const C=mk(k);u3KoTeil(C,c,0);o.push([k,n,g0,B.ko.g,d,C.ko===B.ko])}return o}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();err=[]
        async def seite():
            q=await b.new_page();q.on('pageerror',lambda e:err.append(str(e)));await q.goto('file://'+OUT+'/index.html?nosplash=1');await q.wait_for_timeout(300);await q.evaluate(KOERPER);await q.evaluate(MENSCH);return q
        async def teil(t):
            q=await seite();return await q.evaluate(ALLE,[t,3])
        rs=await asyncio.gather(*[teil(t) for t in range(3)]);g=collections.defaultdict(dict);k=collections.defaultdict(dict)
        for a,c in rs:
            for h,m in a.items():g[h].update(m)
            for h,m in c.items():k[h].update(m)
        ueber=lambda h,x:{a:v for a,v in g[h].items() if v>x}
        # Grad, höchste erlaubte Zahl von Übungen darüber
        for h,x,zahl,name in(('ellb',160,0,'Ellbogen beugt höchstens 160°'),('knie',165,0,'Knie beugt höchstens 165°'),('schHinten',90,0,'Oberarm geht höchstens 90° nach hinten'),('schQuer',75,0,'Oberarm geht höchstens 75° vor der Brust hinüber'),('huHinten',68,0,'Bein geht höchstens 68° nach hinten'),('huInnen',58,0,'Bein geht höchstens 58° nach innen'),('huBeug',171,0,'Hüfte und Rücken beugen zusammen höchstens 171°'),('huDreh',125,6,'Unterschenkel dreht nicht unmöglich zur Seite')):
            u=ueber(h,x);chk(len(g[h])>600 and len(u)<=zahl,f'1: {name}: {len(g[h])} Übungen, darüber {u}')
        # erlaubt: so viele Übungen mit mehr als 4 cm und so tief höchstens (Hand auf dem Oberschenkel liegt an, verschränkte Arme drücken sich an die Brust)
        for h,zahl,tief in(('o>Rumpf',32,16),('a>Rumpf',12,11),('h>Rumpf',12,14),('h>Oberschenkel',34,14),('a>Oberschenkel',9,11),('o>Oberschenkel',14,10),('U>Rumpf',12,10),('f>Rumpf',9,15),('U>Oberschenkel',13,10),('f>Oberschenkel',27,14),('o>Kopf',3,9),('a>Kopf',4,10),('h>Kopf',5,11),('U>Unterschenkel',7,8)):
            m=k.get(h,{});w=sorted(((v[0],a) for a,v in m.items()),reverse=True);chk(len(m)<=zahl and (not w or w[0][0]<=tief),f'2: {h}: {len(m)} Übungen über 4 cm, tiefste {w[:4]}')
        lang={a:h for h,m in k.items() if h[0] in'Uf' and h[2:] in('Rumpf','Kopf') for a,v in m.items() if v[0]>7 and v[1]>.5};chk(not lang,f'2: kein Bein steckt länger tief im Rumpf {lang}')
        q=await seite();r=await q.evaluate(STUECK);chk(isinstance(r,list) and all(x[1]>=2 and x[2]==0 and x[3]==1 and x[4]<1e-5 and x[5] for x in r),f'3: in Stücken gerechnet, gleiches Ergebnis, weich eingeblendet, beim zweiten Öffnen sofort da {r}')
        o=await q.evaluate(STANGE);chk(len(o)>=5 and max(o.values())<-5,f'5: Stange auf dem Rücken, Ellbogen zur Schulter in cm {o}')
        o=await q.evaluate(STILL);chk(all(x[1] for x in o.values()) and sum(x[0]>1 for x in o.values())>=2,f'5: Vorschaubild korrigiert (cm) und gezeichnet {o}')
        async def ruhe(t):
            q=await seite();return await q.evaluate(RUHE,[t,4])
        m={}
        for x in await asyncio.gather(*[ruhe(t) for t in range(4)]):m.update(x)
        # Stand 3.40 zum Vergleich: Ellbogen 55, Hand 33, Bein 82, Rumpf 39, Oberarm 123, gelöst 157 Übungen
        # Hin und Her von einem Bild zum nächsten: cm, erlaubte Zahl von Übungen darüber, höchstens
        for i,x,zahl,hoch,name in((0,2,28,8,'Ellbogen'),(1,3,8,12,'Hand'),(2,2,24,5,'Bein'),(3,1.5,18,3.2,'Rumpf'),(4,45,3,70,'Oberarm oder Oberschenkel dreht in einem Bild, Grad'),(5,1.2,0,1.2,'Arm oder Bein löst sich vom Körper')):
            w=sorted(((v[i],a) for a,v in m.items()),reverse=True);u=[z for z in w if z[0]>x];chk(len(m)>600 and len(u)<=zahl and w[0][0]<=hoch,f'4: {name}: {len(u)} Übungen über {x}, größte {w[:6]}')
        chk(not err,f'keine Konsolenfehler {err[:3]}');await b.close()
asyncio.run(main());print('ALLES OK' if not F else 'FEHLER',F);raise SystemExit(1 if F else 0)
