/* 3.39 (@ Joschy): Bewegung der 3D-Figur. Skelett mit 18 Knochen je Körperhälfte (Gelenke K3_J und Gewichte aus tools/koerper_mesh.py), Übungen als Haltungen.
   Haltung = flache Zahlen: Winkel in Grad, Strecken in Metern. Beine laufen immer über feste Fußpunkte (bx, bz = Ballen), Arme über Winkel oder feste Handpunkte (ik = 1).
   Schlüssel ohne Ziffer gelten für beide Seiten, mit 1 / 2 nur für links / rechts. Neue Übung: Eintrag in BW_L, sonst nichts. Nur Anzeige, speichert nichts. */
const BW_T=["px","py","pz","yw","pt","rl","lf","ls","tf","ts","tt","nf","ht","hf"];
/* Arm: e Heben, a Richtung (0 vorn, 90 seitlich), tw Drehung, fl Ellbogen, su Handfläche nach vorn, wr Handgelenk, cl Schulter hoch, pr Schulter vor, gr Griff, ik fester Handpunkt hx hy hz, Ellbogenrichtung ox oy oz, hk Hände am Hinterkopf
   Bein: bx by bz Ballen, fy Fuß nach außen, fp Ferse hoch, tp Zehen, kx Knie nach außen */
const BW_S=["e","a","tw","fl","su","wr","cl","pr","gr","ik","hx","hy","hz","ox","oy","oz","hw","hk","bx","by","bz","fy","fp","tp","kx"];
const BW_0={px:0,py:0,pz:0,yw:0,pt:0,rl:0,lf:0,ls:0,tf:0,ts:0,tt:0,nf:0,ht:0,hf:0,e:11,a:80,tw:-6,fl:16,su:-14,wr:4,cl:0,pr:0,gr:.28,ik:0,hx:.25,hy:.05,hz:.6,ox:1,oy:.2,oz:-.6,hw:0,hk:0,bx:.128,by:.020,bz:.088,fy:7,fp:0,tp:0,kx:6};
const BW_K=[...BW_T,...BW_S.map(k=>k+"1"),...BW_S.map(k=>k+"2")],BW_I=Object.fromEntries(BW_K.map((k,i)=>[k,i]));
/* Haltung bauen: Abweichungen von einer Grundhaltung */
function bwP(o,base){const r=base?Float64Array.from(base):Float64Array.from(BW_K,k=>BW_0[k]??BW_0[k.slice(0,-1)]);for(const k in o)if(k in BW_I)r[BW_I[k]]=o[k];else{r[BW_I[k+"1"]]=o[k];r[BW_I[k+"2"]]=o[k]}return r}
const bwMix=(a,b,t,o=new Float64Array(a.length))=>{for(let i=0;i<a.length;i++)o[i]=a[i]+(b[i]-a[i])*t;return o};
/* ---- Drehungen (Quaternionen x y z w) ---- */
const D2=Math.PI/180;
const qm=(a,b)=>[a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1],a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0],a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3],a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2]];
const qa=(x,y,z,g)=>{const h=g*D2/2,s=Math.sin(h);return[x*s,y*s,z*s,Math.cos(h)]},qX=g=>qa(1,0,0,g),qY=g=>qa(0,1,0,g),qZ=g=>qa(0,0,1,g);
const qv=(q,v)=>{const[x,y,z,w]=q,a=2*(y*v[2]-z*v[1]),b=2*(z*v[0]-x*v[2]),c=2*(x*v[1]-y*v[0]);return[v[0]+w*a+y*c-z*b,v[1]+w*b+z*a-x*c,v[2]+w*c+x*b-y*a]};
const vs=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],va=(a,b)=>[a[0]+b[0],a[1]+b[1],a[2]+b[2]],vk=(a,k)=>[a[0]*k,a[1]*k,a[2]*k],vd=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],vx=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],vl=a=>Math.hypot(a[0],a[1],a[2]),vn=a=>vk(a,1/(vl(a)||1));
const qn=q=>{const l=Math.hypot(...q)||1;return q.map(x=>x/l)},qmix=(a,b,t)=>{const s=a[0]*b[0]+a[1]*b[1]+a[2]*b[2]+a[3]*b[3]<0?-t:t;return qn(a.map((x,i)=>x*(1-t)+b[i]*s))};
/* kürzeste Drehung von Richtung a nach b */
const qArc=(a,b)=>{const c=vx(a,b);return qn([...c,1+vd(a,b)])};
/* Glied zeigt nach d, Beugeseite nach f: y-Achse = −d, z-Achse = f (senkrecht gemacht) */
function qF(d,f){const y=vk(d,-1);let z=vn(vs(f,vk(y,vd(f,y))));const x=vx(y,z),t=x[0]+y[1]+z[2];let q;if(t>0){const s=Math.sqrt(t+1)*2;q=[(y[2]-z[1])/s,(z[0]-x[2])/s,(x[1]-y[0])/s,s/4]}else if(x[0]>y[1]&&x[0]>z[2]){const s=Math.sqrt(1+x[0]-y[1]-z[2])*2;q=[s/4,(y[0]+x[1])/s,(z[0]+x[2])/s,(y[2]-z[1])/s]}else if(y[1]>z[2]){const s=Math.sqrt(1+y[1]-x[0]-z[2])*2;q=[(y[0]+x[1])/s,s/4,(z[1]+y[2])/s,(z[0]-x[2])/s]}else{const s=Math.sqrt(1+z[2]-x[0]-y[1])*2;q=[(z[0]+x[2])/s,(z[1]+y[2])/s,s/4,(x[1]-y[0])/s]}return qn(q)}
/* Ruherichtungen auf „gerade nach unten“ */
const BW_C=(()=>{const J=K3_J,dn=[0,-1,0],c=(a,b)=>qArc(vn(vs(J[b],J[a])),dn);const f=(d,n)=>qF(vn(d),vn(n)),m=(a,b,h,k)=>{const q=f(a,b);return qm(f(h,k),[-q[0],-q[1],-q[2],q[3]])}/* Daumen in der Faust: Richtung und Nagelseite vorher, nachher */;return{d1:m([-.08,-.85,.52],[.62,.2,.75],[-.92,-.36,.14],[.15,.1,1]),d2:m([.05,-.98,.19],[.62,.2,.75],[-.10,-.50,-.86],[-1,-.15,.2]),f1:m([-.08,-.85,.52],[.62,.2,.75],[-.76,-.60,.26],[.15,.1,1]),f2:m([.05,-.98,.19],[.62,.2,.75],[.10,-.30,-.95],[-1,-.1,0]),ua:c(6,7),fa:c(7,8),ha:c(8,9),fi:c(9,10),ft:c(10,17),th:c(11,12),sh:c(12,13),L1:vl(vs(J[7],J[6])),L2:vl(vs(J[8],J[7])),L3:vl(vs(J[12],J[11])),L4:vl(vs(J[13],J[12]))}})();
/* Finger: Beugung in Grad an Grund-, Mittel- und Endgelenk, dazu Spreizen; Zeigefinger bis Kleinfinger. Flach, locker, um eine Stange, Faust */
const K3_Q=240,BW_F={flach:[[7,-12,-3,-7],[6,-13,-3,-1],[6,-12,-3,4],[7,-10,-3,10]],locker:[[12,14,8,-2],[19,20,11,0],[25,25,13,1],[30,28,15,3]],griff:[[75,92,44,0],[75,94,42,0],[76,94,42,0],[77,90,44,0]],faust:[[88,104,76,0],[90,106,78,0],[91,106,78,0],[92,102,76,0]],/* Finger schließen sich beim Beugen */zu:[12,9.5,4.8,-1.2]};
function bwFin(f8,P8,q8,g,fa,out,pos,set){const L=BW_F,[a,b,t]=g<.28?[L.flach,L.locker,Math.max(0,(g-.02)/.26)]:[L.locker,fa?L.faust:L.griff,Math.min(1,(g-.28)/.69)];for(let f=0;f<4;f++){const w=[0,1,2,3].map(i=>a[f][i]+(b[f][i]-a[f][i])*t),J=K3_FJ[f];let P=va(P8,qv(q8,vs(J[0],K3_J[8]))),c=0;const sp=qX(w[3]),zu=qX(L.zu[f]*Math.min(1,Math.max(0,(g-.1)/.6)));for(let k=0;k<3;k++){c+=w[k];const q=qm(qm(qm(qm(f8,sp),qZ(-c)),zu),BW_C.ha);set(18+f*3+k,q,P,0,J[k]);if(k<2)P=va(P,qv(q,vs(J[k+1],J[k])))}}}
/* Zwei Glieder (Länge a, b) von S nach T, Gelenk zeigt zur Richtung p: liefert Richtung 1, Richtung 2, Beugeseite */
function bwIK(S,T,a,b,p){let d=vs(T,S),l=vl(d);const m=(a+b)*.9985;d=vn(d);l=Math.min(l,m);const c=Math.min(1,Math.max(-1,(a*a+l*l-b*b)/(2*a*l))),n=vn(vs(p,vk(d,vd(p,d)))),E=va(S,va(vk(d,a*c),vk(n,a*Math.sqrt(1-c*c)))),d1=vn(vs(E,S)),d2=vn(vs(va(S,vk(d,l)),E));return[d1,d2,n]}
/* Knochen einer Seite (s = 1 links im Modell, −1 gespiegelt) → 34 Vektoren für den Shader (Dual-Quaternionen) und Lage der Gelenke */
function bwBones(p,s,out,pos,ov){const J=K3_J,C=BW_C,T=k=>p[BW_I[k]],A=k=>p[BW_I[k+(s>0?"1":"2")]];
  const set=(i,q,t,j=i,R)=>{const r=qv(q,R||J[j]),d=[t[0]-r[0],t[1]-r[1],t[2]-r[2],0],e=qm(d,q);for(let k=0;k<4;k++){out[i*8+k]=q[k];out[i*8+4+k]=e[k]/2}pos[i]=t};
  const nx=(q,P,i,j)=>va(P,qv(q,vs(J[j],J[i])));
  const q0=qm(qm(qY(T("yw")*s),qX(T("pt"))),qZ(T("rl")*s)),P0=va(J[0],[T("px")*s,T("py"),T("pz")]);set(0,q0,P0);
  const q1=qm(q0,qm(qm(qY(T("tt")*s*.4),qZ(T("ls")*s)),qX(T("lf")))),P1=nx(q0,P0,0,1);set(1,q1,P1);const q2=qm(q1,qm(qm(qY(T("tt")*s*.6),qZ(T("ts")*s)),qX(T("tf")))),P2=nx(q1,P1,1,2);set(2,q2,P2);
  const hs=ov&&ov.hs?ov.hs*s/2:0;const q3=qm(q2,qm(qm(qY(T("ht")*s*.4),qZ(hs)),qX(T("nf")))),P3=nx(q2,P2,2,3);set(3,q3,P3);const q4=qm(q3,qm(qm(qY(T("ht")*s*.6),qZ(hs)),qX(T("hf")))),P4=nx(q3,P3,3,4);set(4,q4,P4);
  /* Arm: Schulterblatt geht beim Heben mit */
  const e=A("e"),a=A("a")*D2,el=A("cl")+.30*Math.max(0,e-28)*(1-.35*Math.abs(Math.cos(a))),pr=A("pr");const q5=qm(q2,qm(qY(-pr),qZ(el))),P5=nx(q2,P2,2,5);set(5,q5,P5);const P6=nx(q5,P5,5,6);
  let f6=qm(qm(q2,qa(-Math.cos(a),0,Math.sin(a),e)),qY(A("tw"))),f7=qm(f6,qX(-A("fl"))),f8=qm(f7,qm(qY(A("su")),qX(-A("wr"))));const ik=A("ik"),hw=A("hw");if(ov)[f6,f7,f8]=ov.arm(P6,q2);else{/* ov: Übungs-Figur (uebung3d.js) gibt Arme und Beine selbst vor */
  if(ik>0){const[d1,d2,n]=bwIK(P6,[A("hx"),A("hy"),A("hz")],C.L1,C.L2,[A("ox"),A("oy"),A("oz")]);const f=vk(n,-1);f6=qmix(f6,qF(d1,f),ik);f7=qmix(f7,qF(d2,vs(f,vk(d2,0))),ik);f8=qmix(f8,hw>0?qm(qF([.10,-.02,1],[-1,0,0]),qX(0)):f7,ik)}
  /* Hände am Hinterkopf: sie hängen am Kopf und gehen mit ihm mit, Ellbogen nach außen */
  const hk=A("hk");if(hk>0){const[d1,d2,n]=bwIK(P6,va(P4,qv(q4,vs([.150,1.665,-.088],J[4]))),C.L1,C.L2,qv(q2,[1,.25,.1])),f=vk(n,-1);f6=qmix(f6,qF(d1,f),hk);f7=qmix(f7,qF(d2,vs(f,vk(d2,0))),hk);f8=qmix(f8,qm(q4,qF([-.92,.26,-.27],[-.26,-.96,0])),hk)}
  /* Hand taucht nie in den Boden: dann führt der Boden sie */
  {const E=va(P6,qv(f6,[0,-C.L1,0])),H=va(E,qv(f7,[0,-C.L2,0])),bo=.044+.17*Math.max(0,-qv(f8,[0,-1,0])[1]),u=bo-H[1];if(u>0){const w=Math.min(1,u/.02),g=Math.max(H[1],bo-.01+.01*Math.exp(-u*60)),[d1,d2,n]=bwIK(P6,[H[0],g,H[2]],C.L1,C.L2,va(vs(E,P6),vk(qv(f6,[0,0,-1]),.2))),f=vk(n,-1),h=qm([-f7[0],-f7[1],-f7[2],f7[3]],f8);f6=qmix(f6,qF(d1,f),w);f7=qmix(f7,qF(d2,f),w);f8=qm(f7,h)}}}
  set(6,qm(f6,C.ua),P6);const P7=va(P6,qv(f6,[0,-C.L1,0]));set(7,qm(f7,C.fa),P7);const P8=va(P7,qv(f7,[0,-C.L2,0]));const q8=qm(f8,C.ha);set(8,q8,P8);/* nur die Drehung um die eigene Achse verteilt sich über den Unterarm, nicht das Abknicken der Hand */const rel=qm([-f7[0],-f7[1],-f7[2],f7[3]],f8),tl=Math.hypot(rel[1],rel[3])||1;set(16,qm(qm(f7,[0,rel[1]/tl,0,rel[3]/tl]),C.fa),P8);
  const g=A("gr"),fa=ov&&ov.fa,q9=qm(qm(f8,qZ(-g*84)),C.ha),P9=nx(q8,P8,8,9);set(9,q9,P9);set(10,qm(qm(f8,qZ(-g*172)),C.ha),nx(q9,P9,9,10));bwFin(f8,P8,q8,g,fa,out,pos,set);/* Daumen: erst nach vorn um die Stange, das Endglied dann quer über die Finger */const qd=qm(f8,qmix([0,0,0,1],fa?C.f1:C.d1,g)),P15=nx(q8,P8,8,15);set(15,qm(qd,C.ha),P15);set(17,qm(qm(f8,qmix([0,0,0,1],fa?C.f2:C.d2,g)),C.ha),va(P15,qv(qm(qd,C.ha),vs(J[19],J[15]))),19);
  /* Bein: Fuß steht auf dem Ballen, Knöchel folgt daraus, Knie zeigt in Fußrichtung */
  const g_=ov&&ov.leg(nx(q0,P0,0,11),q0),qf=g_?g_.f:qm(qY(A("fy")),qX(A("fp"))),B=g_?g_.b:[A("bx"),A("by"),A("bz")],P13=va(B,qv(qf,vs(J[13],J[14]))),P11=nx(q0,P0,0,11),kf=g_?g_.k:vn(va(qv(qY(A("fy")+A("kx")),[0,0,1]),vk(qv(q0,[0,0,1]),.35)));
  const[d1,d2,n]=bwIK(P11,P13,C.L3,C.L4,kf);const ax=vx(n,d1);const fT=qF(d1,n),fS=qF(d2,vx(vk(d2,1),ax));set(11,qm(fT,C.th),P11);const P12=va(P11,vk(d1,C.L3));set(12,qm(fS,C.sh),P12);set(13,qf,va(P12,vk(d2,C.L4)));set(14,g_?g_.t:qm(qY(A("fy")),qX(A("tp"))),nx(qf,pos[13],13,14));/* Drehung des Oberarms um sich selbst: der Schultermuskel macht sie nicht mit (Shader) */{const r=qm([-q2[0],-q2[1],-q2[2],q2[3]],f6),v=qm((w=>[-w[0],-w[1],-w[2],w[3]])(qArc([0,-1,0],qv(r,[0,-1,0]))),r);let t=2*Math.atan2(v[1],v[3]);if(t>Math.PI)t-=2*Math.PI;if(t<-Math.PI)t+=2*Math.PI;pos.tw=Math.max(-1.6,Math.min(1.6,t))}/* wie weit der Oberarm gehoben ist (0 hängt, 1 waagerecht und höher) */pos.up=Math.min(1,Math.max(0,1+vd(qv(f6,[0,-1,0]),qv(q2,[0,1,0]))));pos.f8=f8;pos.q8=q8}
/* Punkt der Ruhelage mitbewegen (Mischung wie im Shader), für Tippen und Kamera */
function bwPoint(b,W,i,x,y,z){const w=[W[i*5+3]/255,W[i*5+4]/255];w[2]=1-w[0]-w[1];let r=[0,0,0,0],d=[0,0,0,0];const o=W[i*5]*8;for(let k=0;k<3;k++){const j=W[i*5+k]*8;let m=w[k];if(b[j]*b[o]+b[j+1]*b[o+1]+b[j+2]*b[o+2]+b[j+3]*b[o+3]<0)m=-m;for(let c=0;c<4;c++){r[c]+=m*b[j+c];d[c]+=m*b[j+4+c]}}
  const l=Math.hypot(...r);r=r.map(v=>v/l);d=d.map(v=>v/l);const v=qv(r,[x,y,z]),c=vx(r,d);return[v[0]+2*(r[3]*d[0]-d[3]*r[0]+c[0]),v[1]+2*(r[3]*d[1]-d[3]*r[1]+c[1]),v[2]+2*(r[3]*d[2]-d[3]*r[2]+c[2])]}
/* wie bwMix, aber ein Fuß, der seinen Platz wechselt, hebt sich dabei */
function bwGo(a,b,t,o){bwMix(a,b,t,o);for(const k of["1","2"]){const x=BW_I["bx"+k],y=BW_I["by"+k],z=BW_I["bz"+k],d=Math.hypot(b[x]-a[x],b[z]-a[z]);if(d>.04){o[y]+=Math.sin(Math.PI*t)*Math.min(.11,d*.22);if(d>.6&&a[1]<-.5&&b[1]<-.5)o[1]+=.13*Math.sin(Math.PI*t)/* Hüfte hoch, sonst streift das Knie den Boden */}}return o}
/* ---- Übungen ---- n Name, m Muskeln (der erste zählt), yaw Blick, cy Höhe der Kamera, h Hanteln, via Zwischenhaltungen vom Stand, A/B Anfang und Ende, t Sekunden je Wiederholung, r Wiederholungen, alt = Seiten im Wechsel, k Anspannung am Ende je Muskel */
const BW_ST=bwP({});
const BW_HK=bwP({py:-.60,pz:.0,pt:44,lf:18,tf:16,nf:-14,hf:-8,bx:.14,bz:.20,fy:10,kx:10,fp:22,ik:1,hx:.25,hy:.034,hz:.53,hw:1,ox:.8,oy:0,oz:-.6,gr:.04}),BW_SZ=bwP({py:-.875,pz:-.12,pt:-32,lf:16,tf:12,ik:1,hx:.27,hy:.034,hz:-.45,hw:1,ox:.5,oy:0,oz:-.8,gr:.03,bx:.13,bz:.38,nf:4}),BW_HK2=bwP({py:-.60,pz:-.16,pt:30,lf:14,tf:10,e:52,a:10,fl:16,nf:-12,bx:.14,bz:.16,fy:10,kx:10,fp:6});
const lieg=(o,b)=>bwP({py:-.60,pz:.155,pt:74,lf:1,tf:1,nf:-16,hf:-12,ik:1,hx:.25,hy:.034,hz:.53,hw:1,ox:.8,oy:.1,oz:-.7,gr:.03,bx:.09,by:.028,bz:-.79,fy:0,fp:72,tp:0,kx:0,pr:8,...o},b),BW_LS=lieg({py:-.60,pz:.14,pt:72,bx1:.13,by1:.02,bz1:.20,fp1:30,fy1:8,kx1:8});
const rueck=(o,b)=>bwP({py:-.92,pz:-.17,pt:-88,lf:0,tf:0,nf:4,hf:0,ik:1,hx:.27,hy:.034,hz:-.20,hw:1,ox:1,oy:.1,oz:0,gr:.03,bx:.13,bz:.42,fy:4,kx:3,...o},b);
const BW_L={
  liege:{n:"Liegestütze",m:["brust","trizeps"],yaw:-1.05,cy:.42,via:[BW_HK,BW_LS],A:lieg({}),B:lieg({py:-.83,pz:.205,pt:87,nf:-24,pr:-6}),t:2.9,r:4,k:{brust:1,trizeps:.8,schulter:.5,rumpf:.4}},
  seit:{n:"Seitheben",m:["schulter"],yaw:.35,h:1,A:bwP({e:12,a:78,fl:14,su:0,gr:1,lf:3}),B:bwP({e:88,a:74,fl:16,su:-6,gr:1,wr:0,lf:0,tf:-2}),t:3,r:4,k:{schulter:1,ruecken:.25}},
  druck:{n:"Schulterdrücken",m:["schulter","trizeps"],yaw:.3,h:1,zo:.18,A:bwP({e:64,a:70,tw:84,fl:112,su:80,gr:1,wr:0,tf:-4}),B:bwP({e:158,a:76,tw:84,fl:14,su:80,gr:1,wr:0,tf:-6,lf:2}),t:3,r:4,k:{schulter:1,trizeps:.9}},
  curl:{n:"Bizeps-Curls",m:["bizeps"],yaw:.5,h:1,alt:1,A:bwP({e:15,a:74,tw:-4,fl:12,su:58,gr:1,wr:2}),B:bwP({e:15,a:22,tw:0,fl:134,su:88,gr:1,wr:8}),t:3.2,r:4,k:{bizeps:1}},
  kick:{n:"Trizeps-Kickbacks",m:["trizeps"],yaw:1.25,h:1,A:bwP({pt:42,lf:8,tf:2,nf:-18,hf:-10,pz:-.14,py:-.07,e:34,a:140,fl:92,su:0,gr:1,wr:0}),B:bwP({pt:42,lf:8,tf:0,nf:-18,hf:-10,pz:-.14,py:-.07,e:36,a:148,fl:6,su:0,gr:1,wr:0}),t:2.8,r:4,k:{trizeps:1}},
  rudern:{n:"Rudern",m:["ruecken","bizeps"],yaw:2.25,h:1,A:bwP({pt:46,lf:8,tf:4,nf:-20,hf:-10,pz:-.15,py:-.08,e:44,a:14,fl:10,su:10,gr:1,wr:0,pr:8}),B:bwP({pt:45,lf:5,tf:-4,nf:-20,hf:-10,pz:-.15,py:-.08,e:26,a:128,fl:92,su:6,gr:1,wr:0,pr:-9}),t:3,r:4,k:{ruecken:1,bizeps:.7}},
  beuge:{n:"Kniebeugen",m:["vorn","hinten"],yaw:.7,A:bwP({bx:.17,fy:16,kx:10,e:34,a:14,fl:14,gr:.15}),B:bwP({py:-.44,pz:-.25,pt:36,lf:6,tf:-2,nf:-16,hf:-6,bx:.17,fy:16,kx:16,e:112,a:8,fl:8,gr:.12,su:-20}),t:3.2,r:4,k:{vorn:1,hinten:.8},last:1},
  schritt:{n:"Ausfallschritte",m:["vorn","hinten"],yaw:.95,h:1,A:bwP({gr:1,su:0,e:15}),B:bwP({py:-.36,pz:.18,pt:5,bx1:.11,bz1:.60,bx2:.11,bz2:-.36,fp2:46,fy:3,kx:2,gr:1,su:0,e:13,fl:10}),t:3.4,r:4,alt:2,k:{vorn:1,hinten:.8},last:1},
  rdl:{n:"Rumänisches Kreuzheben",m:["hinten","ruecken"],yaw:1.15,h:1,A:bwP({gr:1,e:17,a:24,tw:-60,fl:10,su:-20}),B:bwP({pt:66,lf:6,tf:-4,nf:-18,hf:-10,pz:-.25,py:-.075,gr:1,e:74,a:6,tw:-66,fl:8,su:-20}),t:3.4,r:4,k:{hinten:1,ruecken:.5},last:1},
  bruecke:{n:"Hüftheben",m:["hinten"],yaw:-1.1,cy:.34,via:[BW_HK2,BW_SZ],A:rueck({}),B:rueck({py:-.69,pz:-.24,pt:-120,lf:-2,tf:2,nf:32,hf:4}),t:2.8,r:4,k:{hinten:1,rumpf:.3}},
  wade:{n:"Wadenheben",zo:.05,m:["waden"],yaw:2.55,h:1,A:bwP({gr:1,su:0,e:9,a:84}),B:bwP({py:.088,pz:.045,fp:40,gr:1,su:0,e:9,a:84}),t:2.4,r:5,k:{waden:1,vorn:.2}},
  crunch:{n:"Crunches",m:["rumpf"],yaw:-.95,cy:.34,via:[BW_HK2,BW_SZ,rueck({py:-.91,pt:-66,ik:0,e:84,a:84,tw:30,fl:96,su:0,nf:12,gr:.12})],A:rueck({ik:0,hk:1,e:110,a:80,tw:40,fl:125,su:0,nf:14,gr:.15}),B:rueck({pt:-84,lf:26,tf:34,nf:22,hf:4,ik:0,hk:1,e:110,a:80,tw:40,fl:125,su:0,gr:.15}),t:2.6,r:5,k:{rumpf:1}},
  kletter:{n:"Bergsteiger",m:["rumpf","vorn"],yaw:-1.05,cy:.42,via:[BW_HK,BW_LS],A:lieg({}),B:lieg({py:-.575,pz:.145,pt:76,lf:8,bx1:.11,by1:.13,bz1:-.06,fp1:58,tp1:26}),t:1.5,r:8,alt:2,k:{rumpf:1,vorn:.6}},
  pose:{n:"Geschafft!",zo:.08,m:[],yaw:.2,A:bwP({e:80,a:84,tw:70,fl:60,su:20,gr:.9,wr:6}),B:bwP({e:93,a:86,tw:84,fl:118,su:30,gr:1,wr:24,tf:-6,lf:-2,px:.02,ht:24,hf:4,kx1:10,bx1:.16,bz1:.13,fy1:18}),t:5,r:1,hold:1,k:{bizeps:1,schulter:.7,brust:.5,rumpf:.5,trizeps:.3}}};
/* Seiten tauschen */
const bwSwap=p=>{const o=Float64Array.from(p),n=BW_T.length,m=BW_S.length;for(let i=0;i<m;i++){o[n+i]=p[n+m+i];o[n+m+i]=p[n+i]}for(const k of["px","yw","rl","ls","ts","tt","ht"])o[BW_I[k]]*=-1;return o};
const bwE=x=>{x=Math.min(1,Math.max(0,x));return x*x*x*(x*(x*6-15)+10)};
/* Tempo: zügig hoch, kurz halten, langsam zurück, kurz unten; last = Übung beginnt oben (runter langsam, hoch zügig) */
function bwU(x,last,hold){if(hold)return bwE(x/.18)*(1-bwE((x-.86)/.14));return last?bwE(x/.46)-bwE((x-.54)/.36):bwE(x/.36)-bwE((x-.48)/.46)}
/* Ablauf: Stand → Zwischenhaltungen → Wiederholungen → zurück. BW.x = laufende Übung */
const BW={x:null,t:0,nx:2.2,p:Float64Array.from(BW_ST),act:new Float32Array(11),h:0,last:"",L:[],q:null,b:[new Float32Array(K3_Q),new Float32Array(K3_Q)],J:[[],[]]};
/* Passende Übungen zu den Muskeln der Karte; zufällig, nie zweimal dieselbe hintereinander */
function bwPick(only){const ks=Object.keys(BW_L).filter(k=>k!=="pose"),g=BW.L,f=only?ks.filter(k=>BW_L[k].m[0]===only):ks.filter(k=>g.includes(BW_L[k].m[0]));let c=(f.length?f:only?ks.filter(k=>BW_L[k].m.includes(only)):ks);if(c.length>1)c=c.filter(k=>k!==BW.last);return c[Math.random()*c.length|0]}
function bwStart(k){const X=BW_L[k];BW.last=k;const A=X.A,via=X.via||[],go=[];let T=0,prev=null;for(const v of[...via,A]){const d=via.length?.85:.95;go.push([T,T+d,prev,v]);T+=d;prev=v}BW.x={k,X,t:0,go,T0:T,T1:T+X.t*X.r,T2:0,from:Float64Array.from(BW.p),h0:BW.h};BW.x.T2=BW.x.T1+(via.length+1)*(via.length?.8:.85)}
/* höflich beenden: laufende Wiederholung zu Ende, dann zurück in den Stand */
function bwStop(){const x=BW.x;if(!x)return;if(x.t<x.T0){x.T1=Math.min(x.T1,x.T0)}else if(x.t<x.T1)x.T1=Math.min(x.T1,x.T0+Math.ceil((x.t-x.T0)/x.X.t)*x.X.t);x.T2=x.T1+((x.X.via||[]).length+1)*((x.X.via||[]).length?.8:.85)}
/* ein Zeitschritt: liefert true, solange eine Übung läuft */
function bwStep(dt,t,rest){let x=BW.x;const act=BW.act;const A={};if(!x){BW.nx-=dt;if(BW.nx<=0&&!rest){bwStart(BW.q||bwPick());BW.q=null;x=BW.x}}
  const o=BW.p;if(x){x.t+=dt;const X=x.X;let hk=1;
    if(x.t<x.T0){for(const[a,b,p,v]of x.go)if(x.t<=b){const u=bwE((x.t-a)/(b-a));bwGo(p||x.from,v,u,o);break}hk=bwE(x.t/.7)}
    else if(x.t<x.T1){const i=Math.floor((x.t-x.T0)/X.t),f=(x.t-x.T0)/X.t-i;let u=bwU(f,X.last,X.hold),B=X.B;if(X.alt===2&&i%2)B=bwSwap(B);bwGo(X.A,B,u,o);
      if(X.alt===1){const s=i%2?"1":"2",w=BW_S.length,n=BW_T.length+(s==="1"?0:w);for(let j=0;j<w;j++)o[n+j]=X.A[n+j]}
      const up=X.last?Math.max(0,bwE(f/.5)-.6*bwE((f-.62)/.3)):u;for(const k in X.k)A[k]=X.k[k]*(.12+.88*up)*(X.alt===1?1:1);BW.side=X.alt===1?(i%2?[0.1,1]:[1,.1]):null}
    else{const W=[...(X.via||[])].reverse(),n=W.length+1,d=(x.T2-x.T1)/n,j=Math.min(n-1,Math.floor((x.t-x.T1)/d)),u=bwE((x.t-x.T1-j*d)/d);bwGo(j?W[j-1]:X.A,j<n-1?W[j]:BW_ST,u,o);hk=1-bwE((x.t-x.T1)/.6)}
    BW.h=X.h?hk:0;if(x.t>=x.T2){BW.x=null;BW.nx=1.5+Math.random()*1.3;BW.h=0;o.set(BW_ST)}}
  const f=Math.min(1,dt*7);MG.forEach(([k],i)=>{act[i]+=((A[k]||0)-act[i])*f});return!!BW.x}
/* Lebendig: Atem, Gewicht verlagern, Blick wandert. w = Stärke (0 in Übungen am Boden) */
function bwLife(p,t,w){const s=Math.sin,I=BW_I,add=(k,v)=>{p[I[k]]+=v};add("px",.012*s(t*.55)*w);add("rl",1.1*s(t*.55)*w);add("ts",-1.3*s(t*.55)*w);add("ht",(11*s(t*.37)+5*s(t*.83+1))*w);add("hf",1.6*s(t*.61)*w);const b=s(t*1.5);add("tf",-.7*b);add("cl1",.9*b);add("cl2",.9*b);add("e1",.9*s(t*.9)*w);add("e2",.9*s(t*.9+1)*w);return p}
/* alles für ein Bild: Knochen beider Seiten */
function bwPose(t){const x=BW.x,w=x?(x.X.via?0:.35):1;BW.lw=(BW.lw??1)+(w-(BW.lw??1))*.08;const p=bwLife(Float64Array.from(BW.p),t,BW.lw);bwBones(p,1,BW.b[0],BW.J[0]);bwBones(p,-1,BW.b[1],BW.J[1])}
