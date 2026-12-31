/* ================= COACH · SONNTAGS-RÜCKBLICK · PLATEAU-HILFE · HÄNGE-ZIEL (@ Joschy) =================
   Homegym @ Joschy. Wird von tools/build_html.py an der Stelle des Markers COACH in app.html eingesetzt (nach PLUS, vor BOOT).
   Haken außerhalb dieser Datei: Marker COACH + coachBoot() in app.html, eine Zeile in tools/build_html.py. Alles andere hängt sich hier an
   vorhandene Funktionen an (Abschnitt HAKEN am Ende). 

   Daten: S.coach = {v:1, off, w:{"JJJJ-MM-TT" (Montag): {t,L:[[Art,Text]],tip,top,m,r,o}}, act:{Gruppe:{m,at,ref,…}}, log:[…], no:{Gruppe:{m,d}}, hang:{on,goal,b0,i0,ev}}
     off   Coach aus = Plateau-Karte und Startseite genau wie 3.29
     w     gespeicherte Rückblicke (höchstens 80): L Zeilen, tip/top Tipp und Thema, m Messwert zum Tipp, r gelesen, o "krank"|"urlaub" (von Hand)
     act   angenommene Maßnahme je Übungsgruppe, wirkt höchstens 3 normale Einheiten; log = ausgewertete Maßnahmen; no = abgelehnt am
     hang  Hänge-Ziel: ab wann, Ziel 60/120 s, Bestwert und Stufe beim Start, ev = Pausen wegen Beschwerden
   coNorm ist tolerant und idempotent; fehlt das Feld, ist nichts angenommen und Plan und Steigerung bleiben exakt wie bisher.
   Alles stumm (keine JAI-Clips), kein Netzwerk, keine neue Berechtigung. */
const CO={win:3,gap:14,span:8,eps:.004,rise:.005,quiet:28,again:84,home:7,help:.01,hold:3,keep:80,sleepLow:6,rows:6};
const CO_G={bench:{n:"Bankdrücken",b:"beim Bankdrücken",ex:{bench:1,benchpause:.875}},squat:{n:"Kniebeuge",b:"bei der Kniebeuge",ex:{squat:1,pausesquat:.875,frontsquat:.775}},deadlift:{n:"Kreuzheben",b:"beim Kreuzheben",ex:{deadlift:1}}};
const CO_M={sleep:"Erst Schlaf",back:"10 % zurück und neu aufbauen",step:"Kleinerer Gewichtsschritt",range:"Anderer Wiederholungsbereich",variant:"Variante",setp:"Ein Satz mehr",setm:"Ein Satz weniger"};
const CO_ND=new Map();const coNd=h=>{let k=CO_ND.get(h.date);if(k===undefined){k=nightDay(h.date);CO_ND.set(h.date,k)}return k};/* Tag je Einheit (4-Uhr-Regel) nur einmal rechnen; geleert mit CO_RM */
const coIso=v=>typeof v==="string"&&isFinite(new Date(v).getTime());
function coNorm(c){const obj=v=>!!v&&typeof v==="object"&&!Array.isArray(v);const num=v=>typeof v==="number"&&isFinite(v);const o={v:1,w:{},act:{},log:[],no:{}};if(!obj(c))return o;
  if(c.off===true)o.off=true;
  if(obj(c.w))for(const k of Object.keys(c.w).filter(k=>validDk(k)&&wdOf(k)===1).sort().slice(-CO.keep)){const x=c.w[k];if(!obj(x))continue;const e={};
    if(num(x.t))e.t=x.t;if(Array.isArray(x.L)){const L=x.L.filter(l=>Array.isArray(l)&&CO_KIND[l[0]]&&typeof l[1]==="string"&&l[1]).slice(0,CO.rows).map(l=>[l[0],l[1].slice(0,600)]);if(L.length)e.L=L}
    for(const f of["tip","top","lk","sk","gd"])if(typeof x[f]==="string"&&x[f])e[f]=x[f].slice(0,40);if(obj(x.m)&&CO_MET[x.m.k]&&num(x.m.v))e.m={k:x.m.k,v:x.m.v};if(x.r===true)e.r=true;for(const f of["o","oa"])if(x[f]==="krank"||x[f]==="urlaub")e[f]=x[f];if(Object.keys(e).length)o.w[k]=e}
  const okG=g=>!!(CO_G[g]||EX[g]);
  const mea=x=>{if(!obj(x)||!CO_M[x.m]||!coIso(x.at))return null;const e={m:x.m,at:x.at};for(const f of["ref","sl"])if(num(x[f])&&x[f]>0)e[f]=x[f];if(Array.isArray(x.rr)&&x.rr.length===2&&x.rr.every(v=>Number.isInteger(v)&&v>0&&v<=60)&&x.rr[0]<=x.rr[1])e.rr=x.rr.slice();if(x.m==="range"&&!e.rr)return null;
    if(typeof x.to==="string"&&EX[x.to])e.to=x.to;if(x.m==="variant"&&!e.to)return null;return e};
  if(obj(c.act))for(const g of Object.keys(c.act))if(okG(g)){const e=mea(c.act[g]);if(e)o.act[g]=e}
  if(Array.isArray(c.log))for(const x of c.log.slice(-40)){const e=mea(x);if(!e||!okG(x.g)||!coIso(x.end))continue;e.g=x.g;e.end=x.end;e.res=["ja","nein","ab"].includes(x.res)?x.res:"ab";if(num(x.dv))e.dv=x.dv;if(x.ack===true)e.ack=true;if(x.undo===true)e.undo=true;o.log.push(e)}
  if(obj(c.no))for(const g of Object.keys(c.no)){const x=c.no[g];if(okG(g)&&obj(x)&&CO_M[x.m]&&validDk(x.d))o.no[g]={m:x.m,d:x.d}}
  const h=c.hang;if(obj(h)&&coIso(h.on)&&Number.isInteger(h.i0)&&h.i0>=0&&h.i0<HGO.length){o.hang={on:h.on,goal:h.goal===120?120:60,b0:num(h.b0)&&h.b0>=0&&h.b0<=1800?Math.round(h.b0):0,i0:h.i0,ev:(Array.isArray(h.ev)?h.ev:[]).filter(x=>obj(x)&&coIso(x.d)&&(x.k==="pause"||x.k==="go")).slice(-40).map(x=>({d:x.d,k:x.k}))}}
  return o}
function co(){if(!S.coach||S.coach.v!==1||!S.coach.w||!S.coach.act||!S.coach.no||!Array.isArray(S.coach.log))S.coach=coNorm(S.coach);return S.coach}
function coOn(){return co().off!==true}
const coT=h=>tOf(h.date);
/* 3.31: eine Schlafzahl je Nacht. Hat Joschy den Bandwert übernommen (link.js: slb.p), zählt der genaue Schlaf vom Band (slb.m, Minuten ohne Wachphasen
   und ohne Nickerchen). Hat er ihn von Hand geändert, gewinnt wie bei Ampel und Anzeige immer seine Eingabe. Nie beides, nie die Summe. Ohne Morgen-Check (sl fehlt) zählt die Nacht wie bisher nicht. */
const coSl=e=>!e||e.sl==null?null:e.slb&&e.slb.p&&e.slb.m>0?e.slb.m/60:e.sl;
const coR1=v=>Math.round(v*10)/10;
const coKg=v=>f1(v)+" kg";

/* ================= 1 · VERGLEICHBARE EINHEITEN JE ÜBUNG ================= */
/* Gruppe: Bankdrücken, Kniebeuge und Kreuzheben mit ihren Varianten, sonst die Übung selbst (nur Langhantel, Kurzhantel, Körpergewicht). */
function coG(ex){for(const g in CO_G)if(CO_G[g].ex[ex])return g;const e=EX[ex];return e&&(e.type==="bar"||e.type==="db"||e.type==="bw")&&!HG_ALL.includes(ex)&&CAT[ex]!=="cardio"&&!isHoldEx(ex)?ex:null}
const coName=g=>CO_G[g]?CO_G[g].n:EX[g].n;
const coBei=g=>CO_G[g]?CO_G[g].b:`bei „${EX[g].n}“`;
/* Vergleichswert einer Einheit: geschätztes 1RM (Epley) im Schnitt der ersten 3 Sätze (Nebenübungen 2) mit dem Arbeitsgewicht. Der Schnitt ist feiner als der beste Satz. */
function coVal(l,dk){const e=EX[l.ex];const main=!!CO_G[coG(l.ex)];const d=l.sets.filter(s=>sDone(s)&&+s.r>0);if(!d.length)return null;const W=Math.max(...d.map(s=>+s.w||0));if(!(W>0)&&e.type!=="bw")return null;
  const k=main?3:2;const a=d.filter(s=>(+s.w||0)>=W*.97-1e-9).slice(0,k);if(a.length<k)return null;const r=avg(a.map(s=>+s.r));const base=e.type==="bw"?W+(BWF[l.ex]||1)*bwAt(dk):W;return{v:base*(1+r/30),w:W,r}}
/* zählt für den Vergleich nicht: leichte Woche/Entlastung, Ampel-leichter, Wiedereinstieg, Kurz-Training */
function coNormal(h){return hOk(h)&&!h.deload&&!h.lite&&!h.reentry&&!h.quick}
const CO_MEMO={k:"",s:{}};
function coKey(){const H=S.history,l=H[H.length-1],f=H[0];return[H.length,f&&f.date,l&&l.date,l&&l.log&&l.log.length,S.body.length].join("|")}
/* Reihe einer Gruppe, älteste zuerst. seg = Abschnitt seit der letzten Trainingspause ab 14 Tagen (die erste Einheit danach zählt nicht). */
function coSeries(g,now){const key=coKey();if(CO_MEMO.k!==key){CO_MEMO.k=key;CO_MEMO.s={}}let R=CO_MEMO.s[g];
  if(!R){R=[];const H=S.history.filter(hOk).map(h=>({h,t:coT(h)})).sort((a,b)=>a.t-b.t);let seg=0,last=null;
    for(const{h,t}of H){let first=false;if(last!=null&&t-last>=CO.gap*DAYMS){seg++;first=true}last=t;if(first||!coNormal(h))continue;const dk=dkey(t);
      const l=h.log.find(l=>l&&EX[l.ex]&&Array.isArray(l.sets)&&coG(l.ex)===g);if(!l)continue;const x=coVal(l,dk);if(x)R.push({...x,t,dk,seg,ex:l.ex,l,h,z:Array.isArray(l.z)?l.z:null,eff:effOf(l)})}
    if(CO_G[g]){const F=CO_G[g].ex;/* Varianten: eigener Faktor aus dem Verlauf (Median, ab 2 Paaren innerhalb von 45 Tagen), sonst der Standard */
      const fac={};for(const ex in F){fac[ex]=F[ex];if(F[ex]===1)continue;const q=[];for(const x of R)if(x.ex===ex){const B=R.filter(y=>F[y.ex]===1&&Math.abs(y.t-x.t)<45*DAYMS);if(B.length){const b=B.filter(y=>y.t<x.t).pop(),a=B.find(y=>y.t>x.t);q.push(x.v/(a&&b?(a.v+b.v)/2:(a||b).v))}}
        if(q.length>=2){q.sort((a,b)=>a-b);const m=q.length%2?q[(q.length-1)/2]:(q[q.length/2-1]+q[q.length/2])/2;fac[ex]=Math.min(F[ex]*1.12,Math.max(F[ex]*.88,m))}}
      for(const x of R)x.v/=fac[x.ex]}
    CO_MEMO.s[g]=R}
  if(now==null)return R;return R.filter(x=>x.t<=now)}

/* ================= 2 · PLATEAU-HILFE ================= */
/* Plateau: der Trend über die letzten bis zu 8 vergleichbaren Einheiten steigt insgesamt höchstens 0,5 %, und keine der letzten 3 liegt mehr als 0,4 % über dem Besten davor.
   Alles im selben Abschnitt; mindestens 5 Einheiten bei Hauptübungen, sonst 4. Ein neuer Bestwert (geschätztes 1RM wie im Reiter Kraft) in den letzten 3 schließt ein Plateau aus. */
function coFlat(g,now){const A=coSeries(g,now);if(!A.length)return null;const s=A[A.length-1].seg;const R=A.filter(x=>x.seg===s).slice(-CO.span);if(R.length<(CO_G[g]?5:4))return null;
  if((now||Date.now())-R[R.length-1].t>35*DAYMS)return null;const n=R.length;const L=R.slice(-CO.win),Q=R.slice(0,-CO.win),P=Q.slice(-CO.win);const mx=a=>Math.max(...a.map(x=>x.v)),mn=a=>avg(a.map(x=>x.v));
  if(mx(L)>mx(Q)*(1+CO.eps))return null;const mt=avg(R.map(x=>x.t)),mv=mn(R);let u=0,o=0;for(const x of R){u+=(x.t-mt)*(x.v-mv);o+=(x.t-mt)**2}const rise=o?u/o*(R[n-1].t-R[0].t)/mv:0;if(rise>CO.rise)return null;
  const rm=x=>Math.max(0,...x.l.sets.map(s=>rmOf(x.ex,s)||0));for(const x of L){const b=A.filter(y=>y.ex===x.ex&&y.t<x.t).map(rm);if(b.length&&rm(x)>Math.max(...b)*1.005)return null}
  return{g,L,P,ref:mn(P),cur:mn(L),rise}}
function coLast(g){let t=0;for(const x of co().log)if(x.g===g)t=Math.max(t,new Date(x.end).getTime());return t}
function coSince(g,at,ex){const t=new Date(at).getTime();return ex?S.history.filter(h=>coNormal(h)&&coT(h)>t&&h.log.some(l=>l&&l.ex===ex&&Array.isArray(l.sets)&&l.sets.some(sDone))):coSeries(g).filter(x=>x.t>t)}
/* aktive Maßnahme (befristet: höchstens 3 normale Einheiten) */
function coAct(g){if(!g||!coOn())return null;const a=co().act[g];if(!a)return null;const n=coSince(g,a.at,a.m==="variant"?a.to:null).length;return n>=CO.hold?null:{...a,g,n}}
/* Ausgangslage der letzten 3 Wochen für die Ursache */
function coFacts(g,F,now){const D=dly().days;const dk=dkey(now);const E=[];for(let i=0;i<21;i++){const e=D[dkShift(dk,-i)];if(e)E.push(e)}const sl=E.filter(e=>e.sl!=null).map(coSl),mk=E.filter(e=>e.mk!=null).map(e=>e.mk);
  const miss=x=>!!x.z&&(x.l.sets.some(s=>sDone(s)&&+s.r<x.z[0])||(x.l.n>0&&x.l.sets.filter(sDone).length<x.l.n));/* 3.33: ein ausgelassener geplanter Satz ist auch hier „nicht geschafft“ */const hard=F.L.filter(x=>x.eff==="hard"&&(!x.z||miss(x))).length;
  let up=0;for(let i=1;i<F.L.length;i++)if(F.L[i].ex===F.L[i-1].ex&&F.L[i].w>F.L[i-1].w&&miss(F.L[i]))up++;const all=[...F.P,...F.L];const by={};for(const x of all){if(by[x.ex]&&x.w>by[x.ex]&&miss(x))up++;by[x.ex]=x.w}
  const mg=mgOf(F.L[2].ex);let sets=0;const wk=new Set();for(const h of S.history)if(hOk(h)&&!h.deload&&coT(h)>now-28*DAYMS&&coT(h)<=now&&wk.add(coWs(coT(h))))for(const l of h.log)if(l&&mgOf(l.ex)===mg&&Array.isArray(l.sets))sets+=l.sets.filter(sDone).length;for(const h of S.history)if(h.tc&&hOk(h)&&!h.deload&&coT(h)>now-28*DAYMS&&coT(h)<=now)sets+=ztMiss(h,k=>mgOf(k)===mg);/* 3.33: aus Zeitgründen weggelassen ist nicht „zu wenig“ */
  return{sl:sl.length>=7?avg(sl):null,mk:mk.length>=7?avg(mk):null,hard,up,mg,sets:sets/Math.max(1,wk.size),gap:(F.L[2].t-F.L[0].t)/2/DAYMS}}
function coStepW(ex,w){if(EX[ex].type!=="bar")return null;const n=barSteps().find(v=>v>w+1e-9);const u=wUp(ex,w,1);return n!=null&&u!=null&&n<u-1e-9?n:null}
function coAltRange(g,x){if(g==="deadlift")return[8,10];if(CO_G[g])return[10,12];const hi=x.z?x.z[1]:Math.round(x.r);return hi<=8?[10,12]:hi<=12?[12,15]:[8,12]}
function coDay(ex){for(const d of DAYS)for(const it of planItems0(d,false,progBlock()))if(!it.fin&&coG(it.ex)===coG(ex))return{d,it};for(const d of DAYS)for(let w=1;w<4;w++){const it=planItems0(d,false,w).find(it=>!it.fin&&coG(it.ex)===coG(ex));if(it)return{d,it,w}}return null}
function coVariant(ex){const P=coDay(ex);if(!P||P.it.slot===0)return null;const has=new Set();for(let w=1;w<4;w++)for(const x of planItems0(P.d,false,w))has.add(x.ex);
  const c=(DAYEX[P.d]||[]).filter(k=>k!==ex&&!has.has(k)&&SUB[k]===SUB[ex]&&EX[k].type===EX[ex].type&&canDo(k)&&!isHoldEx(k)&&mgOf(k)===mgOf(ex)&&!!EX[k].uni===!!EX[ex].uni&&EX[k].rest<=EX[ex].rest&&!((EX[k].jr==="sh")&&EX[ex].jr!=="sh"));
  return c.find(k=>!hasAny(k))||c[0]||null}
/* Ursache → genau eine Maßnahme. Was in den letzten 12 Wochen schon lief oder abgelehnt wurde, kommt nicht noch einmal. */
function coPropose(g,now){now=now||Date.now();if(!coOn()||dlOn(curWeek()))return null;const C=co();if(C.act[g])return null;const F=coFlat(g,now);if(!F)return null;const lt=coLast(g);if(lt&&F.L[0].t<=lt)return null;
  const no=C.no[g];if(no&&(dT(dkey(now))-dT(no.d))/DAYMS<CO.quiet)return null;const old=S.plat&&S.plat[g]&&S.plat[g].reset;if(old&&F.L[0].t<=new Date(old).getTime())return null;
  if(Object.keys(C.act).filter(k=>coAct(k)).length>=2)return null;
  const x=F.L[2];const main=!!CO_G[g];const sg=suggest0({ex:x.ex,sets:x.l.n||x.l.sets.length,lo:x.z?x.z[0]:Math.round(x.r),hi:x.z?x.z[1]:Math.round(x.r)});
  if(sg.mode==="down")return null;/* die App nimmt das Gewicht schon selbst zurück (zweimal hart und Ziel verfehlt) */
  const I=coFacts(g,F,now);const used=new Set(C.log.filter(l=>l.g===g&&now-new Date(l.end).getTime()<CO.again*DAYMS).map(l=>l.m));if(no&&(dT(dkey(now))-dT(no.d))/DAYMS<CO.again)used.add(no.m);
  const st=coStepW(x.ex,x.w),va=main?null:coVariant(x.ex);const bw=EX[x.ex].type==="bw"&&!(x.w>0);const pos=coDay(x.ex);
  const can={sleep:main&&!Object.values(C.act).some(a=>a.m==="sleep"),back:!bw&&wFloor(x.ex,x.w*.9)>=x.w*.84,step:st!=null,range:true,variant:!!va,setp:!!pos&&g!=="deadlift"&&coSetFits(pos.d,g)&&I.sets<14,setm:x.l.sets.length>=(main?4:3)};
  const L=[];const add=(m,why)=>L.push([m,why]);
  if(I.sl!=null&&I.sl<CO.sleepLow)add("sleep",`Auffällig: im Schnitt nur ${fH(Math.round(I.sl*10)/10)} Schlaf in den letzten 3 Wochen.`);
  if(I.up>=1){add("step","Auffällig: Nach dem Steigern fehlten dir Wiederholungen. Der Sprung war wohl zu groß.");add("back","Auffällig: Nach dem Steigern fehlten dir Wiederholungen, und kleinere Scheiben hast du nicht.")}
  if(I.hard>=2)add("back",`Auffällig: ${I.hard} der letzten 3 Einheiten waren hart und unter dem Ziel.`);
  if(I.mk!=null&&I.mk>=3.5)add("setm",`Auffällig: viel Muskelkater (Ø ${f1(I.mk)} von 5) in den letzten 3 Wochen.`);
  if(I.mg&&I.sets>18)add("setm",`Auffällig: rund ${Math.round(I.sets)} Sätze pro Woche für diese Muskelgruppe – das ist viel.`);
  if(I.mg&&I.sets<(main?6:4))add("setp",`Auffällig: nur rund ${Math.round(I.sets)} Sätze pro Woche für diese Muskelgruppe.`);
  const calm="Kein klarer Grund in deinen Daten. Dann hilft oft ein neuer Reiz.";add(main?"range":"variant",calm);add("range",calm);add("back",calm);add("setp",calm);add("variant",calm);
  const h=L.find(([m])=>can[m]&&!used.has(m));if(!h)return null;const[m,why]=h;const p={g,m,why,F,ex:x.ex,ref:Math.round(avg([...F.P,...F.L].map(x=>x.v))*100)/100};
  if(m==="range")p.rr=coAltRange(g,x);if(m==="variant")p.to=va;if(m==="step")p.st=st-x.w;if(m==="sleep")p.sl=Math.round(I.sl*10)/10;p.what=coWhat(p);return p}
function coWhat(p){const n=CO.hold;switch(p.m){
  case"sleep":return`Am Plan nichts ändern. Erst ${n} Einheiten lang in der Nacht davor mindestens 7 h schlafen, dann neu bewerten.`;
  case"back":return`Nächstes Mal 10 % leichter, dann mit den normalen Steigerungen zurück nach oben. Bis zum Versagen${techBreak(p.ex)?" (letzter Satz bis Technikbruch)":""} wie immer.`;
  case"step":return`${n} Einheiten lang in ${fmtKg(p.st)}-kg-Schritten steigern statt in ${fmtKg(EX[p.ex].inc)}-kg-Schritten.`;
  case"range":return`${n} Einheiten lang ${p.rr[0]}–${p.rr[1]} Wiederholungen pro Satz. Das Gewicht rechnet die App um.`;
  case"variant":return`${n} Einheiten lang ${EX[p.to].n} statt ${EX[p.ex].n}, danach zurück.`;
  case"setp":return`${n} Einheiten lang ein Satz mehr. Wird die Zeit knapp, fällt dafür der Bonus oder ein Satz einer Nebenübung weg.`;
  case"setm":return`${n} Einheiten lang ein Satz weniger, dafür die übrigen Sätze voll ausreizen.`}return""}
function coAccept(p){const C=co();const a={m:p.m,at:new Date().toISOString(),ref:p.ref};if(p.rr)a.rr=p.rr;if(p.to)a.to=p.to;if(p.sl)a.sl=p.sl;C.act[p.g]=a;delete C.no[p.g];save()}
function coDecline(p){co().no[p.g]={m:p.m,d:todayKey()};save()}
/* Zurücknehmen: sofort wieder normaler Plan. Einheiten seit dem Annehmen zählen dann für das Gewicht nicht (undo), solange keine neue normale Einheit folgt. */
function coUndo(g){const C=co();const a=C.act[g];if(!a)return;const n=coSince(g,a.at,a.m==="variant"?a.to:null).length;delete C.act[g];C.log.push({g,...a,end:new Date().toISOString(),res:"ab",ack:true,...(n&&(a.m==="back"||a.m==="range")?{undo:true}:{})});C.log=C.log.slice(-40);save()}
/* Auswertung nach 3 Einheiten: Schnitt dieser Einheiten gegen den Schnitt davor. Variante: erste Einheit zurück an der alten Übung. */
function coSync(){if(!coOn())return false;const C=co();let ch=false;for(const g of Object.keys(C.act)){const a=C.act[g];let X;
    if(a.m==="variant"){const V=coSince(g,a.at,a.to);if(V.length<CO.hold)continue;X=coSeries(g).filter(x=>x.t>coT(V[CO.hold-1])).slice(0,1);if(!X.length)continue}else{X=coSince(g,a.at).slice(0,CO.hold);if(X.length<CO.hold)continue}
    const dv=a.ref?avg(X.map(x=>x.v))/a.ref-1:0;C.log.push({g,...a,end:new Date(X[X.length-1].t).toISOString(),res:dv>=CO.help?"ja":"nein",dv:Math.round(dv*1000)/1000});delete C.act[g];ch=true}
  if(ch){C.log=C.log.slice(-40);save()}return ch}
function coResult(){return co().log.filter(l=>!l.ack&&l.res!=="ab").pop()||null}
function coResText(l){const p=f1(Math.abs(l.dv||0)*100)+" %";const v=`${coName(l.g)}: „${CO_M[l.m]}“ lief ${CO.hold} Einheiten. `;
  return v+(l.res==="ja"?`Dein geschätztes 1RM liegt ${p} höher als davor.`:Math.abs(l.dv||0)<.005?"Dein geschätztes 1RM ist gleich geblieben.":(l.dv||0)>0?`Dein geschätztes 1RM liegt nur ${p} höher als davor – das ist noch kein klarer Fortschritt.`:`Dein geschätztes 1RM liegt ${p} niedriger als davor.`)+(l.res==="ja"?" Ab jetzt gilt wieder der normale Plan.":" Das hat nicht gereicht. Ab jetzt wieder der normale Plan; bleibt es stehen, kommt ein anderer Vorschlag.")}
/* ---- Wirkung im Plan (nur mit angenommener Maßnahme; ohne kommt dieselbe Liste unverändert zurück) ---- */
function coLim(day,quick){const q=FH_QUICK;FH_QUICK=!!quick;try{return fhLimit(day)}finally{FH_QUICK=q}}
function coItem(it,a){if(a.m==="range")return{...it,lo:a.rr[0],hi:a.rr[1],co:1};if(a.m==="setm")return{...it,sets:Math.max(2,it.sets-1),co:1};if(a.m==="setp")return{...it,sets:it.sets+1,co:1};
  if(a.m==="variant"&&it.slot>0)return{...it,ex:a.to,...repsFor(it,a.to),orig:it.orig||it.ex,adapted:true,co:1};return it}
function coFitSet(items,day,slot){let out=items;const LIM=coLim(day,false);const over=()=>estSecs(out,false)>LIM;
  if(over())out=out.filter(x=>!x.fin||x.blk);for(let g=0;g<6&&over();g++){const x=[...out].reverse().find(x=>!x.fin&&x.slot!==slot&&!mainLift(x,day)&&x.sets>2);if(!x)return null;out=out.map(y=>y===x?{...y,sets:y.sets-1}:y)}return over()?null:out}
function coSetFits(day,g){let any=false;for(let w=1;w<4;w++){const L=planItems0(day,false,w);const i=L.findIndex(x=>!x.fin&&coG(x.ex)===g);if(i<0)continue;any=true;if(!coFitSet(L.map((x,j)=>j===i?{...x,sets:x.sets+1}:x),day,L[i].slot))return false}return any}
function coPlan(day,quick,week,items){if(!S.coach||!coOn()||!Object.keys(co().act).length||dlOn(week||progBlock()))return items;let out=items;
  for(const g of Object.keys(co().act)){const a=coAct(g);if(!a||a.m==="sleep"||a.m==="back"||a.m==="step")continue;const i=out.findIndex(x=>!x.fin&&coG(x.ex)===g);if(i<0)continue;
    if(quick&&(a.m==="setp"||a.m==="setm"))continue;if(a.m==="variant"&&(!canDo(a.to)||out.some(x=>x.ex===a.to)))continue;
    let n=out.map((x,j)=>j===i?coItem(x,a):x);if(a.m==="setp"){n=coFitSet(n,day,out[i].slot);if(!n)continue}else if(!quick&&estSecs(n,false)>Math.max(coLim(day,false),estSecs(out,false)))continue;out=n}
  return out===items?items:out.map((x,i)=>({...x,slot:i}))}
/* Gewicht: „10 % zurück“ einmalig vor der ersten Einheit, „kleinerer Schritt“ beim Steigern */
function coSuggest(item,r){if(!item||item.fin||!r||!S.coach||!coOn())return r;const g=coG(item.ex);const a=g&&co().act[g]?coAct(g):null;if(!a||dlOn(curWeek())||!(r.w>0))return r;const e=EX[item.ex];
  if(a.m==="back"&&a.n===0&&!r.derived&&gapDays()<CO.gap){const b=r.mode==="rr"||!r.last?r.w:Math.max(...r.last.map(s=>+s.w||0));const w=Math.min(r.w,Math.max(e.type==="bar"?(+S.settings.bar||20):0,wFloor(item.ex,b*.9)));
    return{...r,w,up:false,mode:"coach",why:`<b>10 % zurück:</b> ${fmtKg(w)} kg statt ${fmtKg(b)} kg (von dir angenommen). Hol dir mehr saubere Wiederholungen, ab dem nächsten Mal steigerst du normal weiter.`}}
  if(a.m==="step"&&(r.mode==="up"||r.mode==="up2")&&r.last){const w0=Math.max(...r.last.map(s=>+s.w||0));const w=coStepW(item.ex,w0);if(w!=null&&w<r.w-1e-9)return{...r,w,mode:"up",why:`<b>Kleinerer Schritt:</b> +${fmtKg(w-w0)} kg (${fmtKg(w)} kg), weil letztes Mal alle Sätze geschafft (von dir angenommen).`}}
  return r}
function coUndoSkip(ex){const g=coG(ex);if(!g||!S.coach)return null;const l=co().log.filter(x=>x.g===g).pop();if(!l||!l.undo)return null;const a=new Date(l.at).getTime(),b=new Date(l.end).getTime();return coSeries(g).some(x=>x.t>b)?null:[a,b]}
/* ---- Karten ---- */
function coPlatHtml(p,where){const L=p.F.L;return`<div class="label">Plateau · ${esc(coName(p.g))}</div>
   <div style="font-size:14.5px">Seit ${CO.win} vergleichbaren Einheiten kein Fortschritt${CO_G[p.g]&&L.some(x=>x.ex!==L[0].ex)?" (Varianten und Wiederholungen umgerechnet)":""}. ${esc(p.why)}</div>
   <div style="font-size:14.5px"><b>Vorschlag: ${esc(CO_M[p.m])}.</b> ${esc(p.what)}</div>
   <div class="row" style="gap:8px;flex-wrap:wrap"><button class="btn small" data-coyes="${p.g}" style="flex:1 1 150px">Annehmen</button><button class="btn small ghost" data-cono="${p.g}" style="flex:1 1 110px">Ablehnen</button></div>
   <div class="muted fine">Gilt höchstens ${CO.hold} Einheiten, jederzeit rücknehmbar${where==="train"?" (Verlauf → Bericht)":""}. Ablehnen = alles bleibt wie bisher.</div>`}
function coBindPlat(p,after){const y=$(`[data-coyes="${p.g}"]`),n=$(`[data-cono="${p.g}"]`);if(y)y.onclick=()=>{coAccept(p);after(true)};if(n)n.onclick=()=>{coDecline(p);after(false)}}
/* laufende Einheit: Vorschlag direkt vor dem ersten Satz der Übung, Annehmen wirkt sofort */
function coTrainProp(ss,i){if(!coOn()||!ss||ss.phase!=="work"||ss.deload||ss.lite||ss.reentry||ss.quick)return null;const it=ss.items[i],lg=ss.log[i];if(!it||it.fin||!EX[it.ex]||lg.sets.some(x=>x.done))return null;const g=coG(it.ex);return g?coPropose(g):null}
function coApplyNow(ss,i,p){const it=ss.items[i];const a=coAct(p.g);if(!a)return false;let ni=coItem(it,a);if(p.m==="setp"){const L=ss.items.map((x,j)=>j===i?ni:x);if(estSecs(L,false)>coLim(ss.plan,false))return false}
  if(p.m==="sleep")return false;if(ni.ex!==it.ex)ni={...ni,pl:plKeep(ss,i)};/* 3.35: auch nach einer angenommenen Variante bleibt die geplante Übung in der Tauschliste */ss.items[i]=ni;ss.log[i]={ex:ni.ex,sets:initSets(ni,suggest(ni))};if(i===0)wuSync(ss);ss.si=0;save();return true}

/* ================= 3 · HÄNGE-ZIEL ================= */
/* Weg zu 60 und 120 s frei hängen: [Übung, Sätze, Sekunden]. Erst Füße gestützt, dann mehrere kurze freie Hänge, dann länger.
   Zeit pro Block höchstens wie bisher (3 × 45 s mit Fußstütze); ab 35 s nur noch 2 Sätze. */
const HGO=[["hangsupp",3,15],["hangsupp",3,20],["hangsupp",3,25],["hangsupp",3,30],["scaphang",4,6],["scaphang",5,8],["scaphang",5,10],["deadhang",3,12],["deadhang",3,15],["deadhang",3,18],["deadhang",3,21],["deadhang",3,25],["deadhang",3,30],
  ["deadhang",2,35],["deadhang",2,40],["deadhang",2,45],["deadhang",2,50],["deadhang",2,55],["deadhang",2,60],["deadhang",2,65],["deadhang",2,70],["deadhang",2,75],["deadhang",2,80],["deadhang",2,85]];
const HGO_STAGE={hangsupp:1,scaphang:2,deadhang:3};const HGO_R={share:.6,days:6.5,jump:2,back:2,pace:10,need:.7};
/* Einstieg: längste Stufe mit höchstens 60 % des Bestwerts; unter 10 s mit den Füßen auf dem Stuhl */
function hgoEntry(b){if(!(b>=10))return 0;let i=4;HGO.forEach((s,j)=>{if(j>=4&&s[2]<=b*HGO_R.share)i=j});return i}
/* Stufe, ab der das Ziel realistisch ist: Arbeitssätze bei rund 70 % der Zielzeit */
function hgoGoalStep(goal){return HGO.findIndex(s=>s[0]==="deadhang"&&s[2]>=goal*HGO_R.need)}
function hgoBest(from){let b=null;for(const t of hgS().tests)if(from==null||dT(t.d)>=from)b=Math.max(b||0,t.s);for(const o of hgOcc(["deadhang"],from))for(const s of hgSecs(o.l))b=Math.max(b||0,s);return b}
function hgo(){return S.coach&&coOn()&&co().hang||null}
function hgoState(){const H=hgo();if(!H)return null;const t0=new Date(H.on).getTime();let i=H.i0,miss=0,ev=null,last=null,upAt=0,n=0,ups=0,paused=null;
  const E=[...hgOcc(HG_KEYS,t0).map(o=>({t:o.t,o})),...hgS().tests.filter(x=>dT(x.d)>t0-DAYMS/2).map(x=>({t:dT(x.d),x})),...H.ev.map(e=>({t:new Date(e.d).getTime(),e}))].sort((a,b)=>a.t-b.t);
  for(const q of E){if(q.e){if(q.e.k==="pause")paused=q.e.d;else if(paused){paused=null;i=Math.max(0,i-HGO_R.back);miss=0;ev="wieder"}continue}
    if(q.x){const j=hgoEntry(q.x.s);if(j>i){i=Math.min(j,i+HGO_R.jump);ev="test";upAt=q.t}continue}
    const{h,l}=q.o;const r=hgSecs(l);const st=HGO[i];if(h.deload||h.reentry||h.quick||!r.length)continue;n++;last={r,t:q.t,i};if(l.ex!==st[0]&&HGO_STAGE[l.ex]<HGO_STAGE[st[0]])continue;
    const hit=r.length>=st[1]&&r.every(s=>s>=st[2]);const eff=effOf(l);
    if(hit&&eff!=="hard"){miss=0;if(q.t-upAt<HGO_R.days*DAYMS)ev="ruhig";else if(i<HGO.length-1){i++;ups++;upAt=q.t;ev="plus"}else ev="top"}
    else if(hit){miss=0;ev="hart"}else{miss++;ev="miss";if(miss>=2){miss=0;if(i>0){i--;ev="minus"}}}}
  const s=HGO[i];const best=hgoBest();const done=(best||0)>=H.goal;const gi=hgoGoalStep(H.goal);const left=Math.max(0,gi-i);const span=(Date.now()-t0)/DAYMS;const pace=ups>=3?Math.min(28,Math.max(7,span/ups)):HGO_R.pace;
  return{i,ex:s[0],sets:s[1],sec:s[2],stage:HGO_STAGE[s[0]],ev,last,n,miss,paused,best,goal:H.goal,b0:H.b0,done,left,gi,pace,own:ups>=3,eta:done?null:Date.now()+left*pace*DAYMS}}
const hgoTxt=s=>`${s[1]} × ${s[2]} s ${s[0]==="hangsupp"?"mit Fußstütze":s[0]==="scaphang"?"frei, Schultern aktiv":"frei"}`;
function hgoWhy(){const st=hgoState();const t=`<b>${st.sets} × ${st.sec} s</b>`;const n=`Hänge-Ziel ${st.goal} s · Stufe ${st.i+1} von ${st.gi+1>st.i?st.gi+1:HGO.length}`;const r=st.last?hgList(st.last.r):"";
  const T={plus:`Letztes Mal alles geschafft (${r}). Heute ${t}.`,ruhig:`Geschafft (${r}). Noch einmal ${t}: höchstens eine Stufe pro Woche, das schont die Schultern.`,hart:`Geschafft, aber hart: noch einmal ${t}.`,miss:`Letztes Mal nicht ganz (${r}): gleiche Zeit, ${t}.`,minus:`Eine Stufe zurück, weil es zweimal nicht ganz gereicht hat: ${t}.`,
    test:`Nach dem Hang-Test angepasst: ${t}.`,wieder:`Wiedereinstieg zwei Stufen tiefer: ${t}. Nur so lange, wie es sich gut anfühlt.`,top:`Höchste Stufe: ${t} halten.`};
  return`${n}. ${T[st.ev]||`Heute ${t} ${st.stage===1?"mit den Füßen auf dem Stuhl":"frei hängend"}. Schaffst du alle Sätze, geht es eine Stufe weiter.`}`}
function hgoStart(goal){const b=hgoBest(Date.now()-120*DAYMS)||0;co().hang={on:new Date().toISOString(),goal:goal===120?120:60,b0:b,i0:hgoEntry(b),ev:[]};save()}
function hgoEv(k){const H=hgo();if(!H)return;H.ev.push({d:new Date().toISOString(),k});H.ev=H.ev.slice(-40);save()}
function hgoRow(){if(!canDo("deadhang")||!coOn())return"";const st=hgoState();const b=st?st.best:hgoBest();
  if(!st)return`<div class="goalrow" id="hgoRow"><div class="row between"><span>Frei hängen</span><span class="num">${b!=null?b+" s":"–"}</span></div><div class="muted fine">Noch kein Ziel. Der Weg zu 60 und 120 s startet unter Griffkraft & Hängen → Plan.</div></div>`;
  return`<div class="goalrow" id="hgoRow"><div class="row between"><span>Frei hängen</span><span class="num">${b!=null?b:"–"} → ${st.goal} s</span></div><div class="pbar"><span style="width:${Math.min(100,Math.round((b||0)/st.goal*100))}%"></span></div><div class="muted fine">${hgoProg(st)}</div></div>`}
function hgoProg(st){return st.done?`Ziel ${st.goal} s erreicht.${st.goal===60?" Weiter geht es mit 120 s.":""}`:st.paused?`Pausiert seit ${fDs(new Date(st.paused).getTime())}.`:`Stufe ${st.i+1} von ${Math.max(st.gi,st.i)+1}: ${hgoTxt(HGO[st.i])}. ${st.left?`Prognose: etwa ${fMonY(st.eta)}${st.own?" bei deinem Tempo":" bei einer Stufe alle 10 Tage"}`:"Das Ziel ist in Reichweite – der nächste Hang-Test zeigt es"} · Richtwert`}
/* Weg als Liste: erledigt, aktuell, nächste vier und die Ziele */
function hgoPathHtml(st){const g60=hgoGoalStep(60),g120=hgoGoalStep(120);const rows=[];for(let i=Math.max(0,st.i-1);i<=Math.min(HGO.length-1,st.i+4);i++)rows.push(i);
  return rows.map(i=>`<div class="hgst${i===st.i?" cur":""}"><div style="min-width:0"><b>Stufe ${i+1}${i<st.i?" ✓":""}</b><div class="muted fine">${hgoTxt(HGO[i])}</div></div>${i===st.i?`<span class="tag">jetzt</span>`:i===g60?`<span class="tag">Ziel 60 s</span>`:i===g120?`<span class="tag">Ziel 120 s</span>`:""}</div>`).join("")+`<div class="muted fine">Ziel 60 s etwa ab Stufe ${g60+1}, Ziel 120 s etwa ab Stufe ${g120+1}. Höchstens eine Stufe pro Woche, zweimal nicht geschafft: eine zurück. Alle 4 Wochen zeigt der Hang-Test den echten Stand.</div>`}
function hgoSheetHtml(){if(!canDo("deadhang")||!coOn())return"";const st=hgoState();const b=hgoBest(Date.now()-120*DAYMS);
  if(!st){const i=hgoEntry(b||0);return`<div class="card" id="hgoBox"><div class="label">Hänge-Ziel</div><div style="font-size:14.5px">Dein Weg zu 60 und 120 s frei hängen, in kleinen Stufen ab deinem Bestwert${b!=null?` (${b} s)`:""}. Start: <b>${hgoTxt(HGO[i])}</b>. Ersetzt am Zieh-Tag die Stufen unten, die Einheit wird nicht länger.</div>
    <div class="row" style="gap:8px;flex-wrap:wrap"><button class="btn primary small" data-hgo="60" style="flex:1 1 140px">Ziel 60 s starten</button><button class="btn small ghost" data-hgo="120" style="flex:1 1 140px">Ziel 120 s starten</button></div></div>`}
  return`<div class="card" id="hgoBox"><div class="row between"><div class="label">Hänge-Ziel ${st.goal} s</div><span class="num">${st.best!=null?st.best+" s":"–"}</span></div><div class="pbar"><span style="width:${Math.min(100,Math.round((st.best||0)/st.goal*100))}%"></span></div>
    <div class="muted fine">${hgoProg(st)}</div>${st.paused?`<div class="hint">Hängen ist pausiert und fällt am Zieh-Tag weg. Steig erst wieder ein, wenn die Schulter beim Hängen nicht mehr schmerzt. Bleiben die Schmerzen, lass sie ärztlich anschauen.</div><button class="btn primary small" data-hgo="go">Wieder einsteigen (2 Stufen tiefer)</button>`:hgoPathHtml(st)+`<button class="btn small ghost" data-hgo="pause">Schmerzen beim Hängen: pausieren</button>`}
    <div class="row" style="gap:8px;flex-wrap:wrap"><button class="btn small ghost" data-hgo="${st.goal===60?"g120":"g60"}" style="flex:1 1 140px">Ziel ${st.goal===60?120:60} s</button><button class="btn small ghost" data-hgo="off" style="flex:1 1 140px">Ziel beenden</button></div></div>`}
function hgoBind(after){for(const b of document.querySelectorAll("[data-hgo]"))b.onclick=()=>{const k=b.dataset.hgo;if(k==="60"||k==="120"){hgoStart(+k);toast(`Hänge-Ziel ${k} s gestartet`)}else if(k==="pause"||k==="go"){hgoEv(k);toast(k==="pause"?"Hängen pausiert":"Weiter, zwei Stufen tiefer")}
    else if(k==="g60"||k==="g120"){hgo().goal=k==="g120"?120:60;save();toast("Ziel geändert")}else if(k==="off"){delete co().hang;save();toast("Hänge-Ziel beendet, die bisherigen Stufen gelten wieder")}after()}}

/* ================= 4 · SONNTAGS-RÜCKBLICK ================= */
const CO_KIND={info:"Woche",good:"Lief gut",stuck:"Stockt",link:"Zusammenhang",check:"Tipp der letzten Woche",act:"Maßnahme",tip:"Dein Tipp für nächste Woche"};
const coWs=t=>dkey(weekStart(new Date(t)).getTime());
const coEnd=ws=>dT(dkShift(ws,7))-8*36e5;/* Montag 04:00: Nacht zählt zum Vortag */
const CO_ILL=/(?<!nicht (mehr )?)(?<!un)\b(krank(heit)?|erk[äa]ltet|erk[äa]ltung|grippe|fieber|infekt)\b/i,CO_HOL=/\b(urlaub|verreist|ferienhaus)\b/i,CO_SH=/schulter/i,CO_PAIN=/(zwick|schmerz|tut weh|zieht|sticht|gereizt)/i,CO_NOPAIN=/(kein\w* schmerz|schmerzfrei|zwickt nicht|wieder gut)/i;
/* Messwerte: Vergleich „Tipp geholfen?“ – [Wert(ctx) (null = nicht zu beurteilen), Richtung, Mindest-Unterschied, Name, Text(Wert)] */
const coH=v=>"Ø "+fH(Math.round(v*10)/10),coN=v=>v?`${v}×`:"kein Mal";
const CO_MET={sl:[c=>c.nSl>=4?c.sl:null,1,.4,"Schlaf",coH],slT:[c=>c.slT,1,.5,"Schlaf vor Trainingstagen",coH],sd:[c=>c.sd,-1,.3,"Schwankung im Schlaf",v=>f1(v)+" h"],bt:[c=>c.nBt>=3?c.bt:null,1,.25,"pünktliche Abende",v=>Math.round(v*100)+" %"],
  wa:[c=>c.nWa>=4?c.wa:null,1,1,"Wasser pro Tag",v=>`Ø ${f1(v)} Gläser`],waT:[c=>c.waT,1,1,"Wasser an Trainingstagen",v=>`Ø ${f1(v)} Gläser`],n:[c=>c.n,1,1,"Einheiten",v=>String(v)],ck:[c=>c.nCk,1,2,"Morgen-Checks",v=>String(v)],we:[c=>c.nWe,1,1,"Wiegen",v=>v?"erledigt":"offen"],kg:[c=>0,1,1,"Gewicht",v=>""],
  ea:[c=>c.easy,-1,.15,"Übungen mit „leicht“",v=>Math.round(v*100)+" %"],ef:[c=>c.nEx>=4?c.rated:null,1,.2,"bewertete Übungen",v=>Math.round(v*100)+" %"],lt:[c=>c.n?c.late:null,-1,1,"spätes Training",coN],ms:[c=>c.nArm,1,1,"Messung",v=>v?"erledigt":"offen"],ht:[c=>c.nHt,1,1,"Hang-Test",v=>v?"erledigt":"offen"],hp:[c=>c.nHp?1:0,1,1,"Hang-Pause",v=>v?"gemacht":"nicht gemacht"],
  mk:[c=>c.nMk>=4?c.mk:null,-1,.5,"Muskelkater",v=>"Ø "+f1(v)],pa:[c=>c.pa,1,15,"Pausen bei Hauptübungen",v=>`etwa ${Math.round(v/5)*5} s`],du:[c=>c.du,-1,4,"Dauer",v=>`Ø ${Math.round(v)} Min.`],bb:[c=>c.n>1?c.back2:null,-1,1,"Krafttage ohne Ruhetag dazwischen",coN],yo:[c=>c.nYo,1,1,"Yoga",coN],wu:[c=>c.norm.length?c.wuMiss:null,-1,1,"Einheiten ohne Aufwärmsätze",v=>String(v)],arm:[c=>c.n?c.arm:null,1,2,"Sätze für die Arme",v=>String(v)],hm:[c=>c.norm.length?c.nHard:null,-1,1,"Hauptübungen unter dem Ziel",v=>String(v)],vr:[c=>c.n?Math.min(1,c.newEx):null,1,1,"neue Übung",v=>v?"dabei":"keine"]};
const coMed=a=>{const b=a.slice().sort((x,y)=>x-y);return b.length?b[Math.floor(b.length/2)]:null};
/* Gewichtstrend für den Rückblick: Gerade über 8 Wochen, erst ab 5 Wiegungen über mindestens 4 Wochen. 4 Wochen allein schwanken zu stark (Wasser, Essen). */
function coTrend(B,at){const P=B.map(b=>({t:dT(b.d)/DAYMS,v:+b.kg})).filter(p=>p.t>=at/DAYMS-56.5);if(P.length<5||P[P.length-1].t-P[0].t<27.5)return null;const mt=avg(P.map(p=>p.t)),mv=avg(P.map(p=>p.v));let a=0,b=0;for(const p of P){a+=(p.t-mt)*(p.v-mv);b+=(p.t-mt)**2}return b?a/b*30.44:null}
/* alles, was die Regeln brauchen: Woche ws (Montag), Stand asOf */
function coCtx(ws,now){now=now||Date.now();const end=coEnd(ws);const at=Math.min(now,end-1);const days=[];for(let i=0;i<7;i++)days.push(dkShift(ws,i));const lastD=days[6];const D=dly().days;const pw=co().w[dkShift(ws,-7)];const C={ws,at,days,wasOff:!!(pw&&(pw.o||pw.oa)),live:now<end,cur:now-end<2.2*DAYMS};
  const H=S.history.filter(h=>hOk(h)&&coT(h)<=at).sort((a,b)=>coT(a)-coT(b));const W=H.filter(h=>{const k=coNd(h);return k>=ws&&k<=lastD});const cnt=k=>H.filter(h=>{const d=coNd(h);return d>=k&&d<dkShift(k,7)}).length;
  Object.assign(C,{H,W,n:W.length,goal:S.settings.goal||3,prev:[1,2,3,4,5].map(i=>cnt(dkShift(ws,-7*i)))});C.need=C.goal>=3?C.goal-1:C.goal;C.started=H.length>0&&coWs(coT(H[0]))<ws;
  C.light=W.length>0&&W.every(h=>h.deload||h.lite);C.anyLight=W.some(h=>h.deload);{const P=H.filter(h=>{const k=coNd(h);return k>=dkShift(ws,-7)&&k<ws});C.light2=P.length>0&&P.every(h=>h.deload)}C.norm=W.filter(coNormal);C.gap=H.length>W.length&&W.length?(coT(W[0])-coT(H[H.length-W.length-1]))/DAYMS:0;C.since=H.length?(at-coT(H[H.length-1]))/DAYMS:null;
  const E=days.map(k=>D[k]).filter(Boolean),P=days.map(k=>D[dkShift(k,-7)]).filter(Boolean);const col=(L,f)=>L.filter(e=>e[f]!=null).map(e=>f==="sl"?coSl(e):e[f]);
  const sl=col(E,"sl"),en=col(E,"en"),mk=col(E,"mk"),wa=col(E,"wa").filter(v=>v>0),bt=E.filter(e=>typeof e.bt==="boolean").map(e=>e.bt?1:0);
  Object.assign(C,{nCk:E.filter(dlyFull).length,nSl:sl.length,sl:avg(sl),nEn:en.length,en:avg(en),nMk:mk.length,mk:avg(mk),nWa:wa.length,wa:avg(wa),nBt:bt.length,bt:avg(bt),pSl:col(P,"sl").length>=4?avg(col(P,"sl")):null});
  C.sLow=sl.filter(v=>v<6.5).length;C.sMin=sl.length?coR1(Math.min(...sl)):null;C.sd=sl.length>=5?Math.sqrt(avg(sl.map(v=>(v-C.sl)**2))):null;C.waOk=days.filter(k=>D[k]&&D[k].wa>0&&D[k].wa>=(sesByDay()[k]||D[k].td?dlyCfg().glassT:dlyCfg().glass)).length;
  const T=new Set(W.map(h=>coNd(h)));const tS=days.filter(k=>T.has(k)&&D[k]&&D[k].sl!=null).map(k=>coSl(D[k]));C.slT=tS.length>=2?avg(tS):null;const tW=days.filter(k=>T.has(k)&&D[k]&&D[k].wa>0).map(k=>D[k].wa);C.waT=tW.length>=2?avg(tW):null;
  C.back2=[...T].filter(k=>T.has(dkShift(k,1))).length;C.late=W.filter(h=>{const d=new Date(h.date),m=d.getHours()*60+d.getMinutes();return m>=LATE.min||m<LATE.night}).length;
  const NT=[...days.map(k=>D[k]&&D[k].note),...W.map(h=>h.note)].filter(Boolean);const man=co().w[ws]&&co().w[ws].o;C.off=man||(W.length<C.need?NT.some(n=>CO_ILL.test(n))?"krank":NT.some(n=>CO_HOL.test(n))?"urlaub":null:null);const shN=n=>!!n&&CO_SH.test(n)&&CO_PAIN.test(n)&&!CO_NOPAIN.test(n);C.sh=NT.some(shN);/* Schulter-Notiz in den letzten 5 Wochen: keine Tipps zum Hängen */C.shR=C.sh||[...Array(28)].some((_,i)=>D[dkShift(ws,-1-i)]&&shN(D[dkShift(ws,-1-i)].note))||H.some(h=>coT(h)>at-35*DAYMS&&shN(h.note));
  const LG=C.norm.flatMap(h=>h.log.filter(l=>l&&EX[l.ex]&&Array.isArray(l.sets)));const rat=LG.filter(l=>CAT[l.ex]!=="cardio");const ef=rat.filter(l=>effOf(l));C.nEx=rat.length;C.nEff=ef.length;C.rated=rat.length?ef.length/rat.length:null;const ea=ef.filter(l=>!techBreak(l.ex));C.easy=ea.length>=4?ea.filter(l=>l.eff==="easy").length/ea.length:null;
  C.sets=W.reduce((a,h)=>a+h.log.reduce((b,l)=>b+(l&&Array.isArray(l.sets)?l.sets.filter(sDone).length:0),0),0);C.arm=0;for(const h of W)if(!h.deload)for(const l of h.log)if(l&&["bizeps","trizeps"].includes(mgOf(l.ex)))C.arm+=l.sets.filter(sDone).length;for(const h of W)if(h.tc&&!h.deload)C.arm+=ztMiss(h,k=>["bizeps","trizeps"].includes(mgOf(k)));/* 3.33 */
  C.hard=C.norm.map(h=>({h,l:h.log.find(l=>l&&EX[l.ex])})).filter(x=>d2Hard(x.h)&&coG(x.l.ex));C.nHard=C.hard.length;C.plans=[...new Set(W.filter(h=>DAYS.includes(h.plan)).map(h=>h.plan))].sort();
  const dur=W.filter(h=>!h.quick&&+h.dur>600&&+h.dur<4*3600).map(h=>(paceReal(h)||+h.dur)/60);C.du=dur.length?avg(dur):null;
  const pa=[];for(const h of C.norm){const l=h.log[0];if(!l||!CO_G[coG(l.ex)])continue;const s=l.sets.filter(s=>typeof s.at==="number");for(let i=1;i<s.length;i++){const d=(s[i].at-s[i-1].at)/1000-35;if(d>10&&d<900)pa.push(d)}}C.pa=pa.length>=3?coMed(pa):null;
  C.wuMiss=C.norm.filter(h=>h.log[0]&&EX[h.log[0].ex]&&EX[h.log[0].ex].type==="bar"&&Math.max(0,...h.log[0].sets.map(s=>+s.w||0))>(+S.settings.bar||20)+20&&!(h.warmup&&h.warmup.length)).length;
  const before=H.slice(0,H.length-W.length);const old=new Set(before.flatMap(h=>h.log.map(l=>l&&l.ex)));C.newEx=W.flatMap(h=>h.log.map(l=>l&&l.ex)).filter(k=>EX[k]&&!old.has(k)).length;
  const B=bodyList().filter(b=>b.d<=lastD);C.nWe=B.filter(b=>b.d>=ws).length?1:0;C.lastWe=B.length?(dT(lastD)-dT(B[B.length-1].d))/DAYMS:null;C.kg=B.length?+B[B.length-1].kg:null;C.tr=coTrend(B,at);
  const M=(S.meas||[]).filter(x=>x.d<=lastD&&x.arm!=null);C.nArm=M.some(x=>x.d>=ws)?1:0;C.lastArm=M.length?(dT(lastD)-dT(M[M.length-1].d))/DAYMS:null;C.armD=C.nArm&&M.length>1?M[M.length-1].arm-M[M.length-2].arm:null;C.armV=M.length?M[M.length-1].arm:null;
  const HT=hgS().tests.filter(x=>x.d<=lastD);const hw=HT.filter(x=>x.d>=ws);C.nHt=hw.length;C.ht=hw.length?hw[hw.length-1].s:null;const hb=HT.filter(x=>x.d<ws);C.htB=hb.length?Math.max(...hb.map(x=>x.s)):null;C.nHp=hgS().pauses.filter(x=>x.d>=ws&&x.d<=lastD).reduce((a,x)=>a+x.n,0);
  const AU=appUnitsByDay();C.nYo=days.reduce((a,k)=>a+(AU[k]||[]).filter(x=>x.art==="yoga").length+actList(k).filter(x=>x.k==="yoga").length,0);C.nKa=days.reduce((a,k)=>a+(AU[k]||[]).filter(x=>x.art!=="yoga").length+actList(k).filter(x=>x.k==="kampf").length,0);
  C.yo3=C.nYo+[1,2].reduce((a,i)=>a+days.reduce((b,k)=>b+(AU[dkShift(k,-7*i)]||[]).filter(x=>x.art==="yoga").length+actList(dkShift(k,-7*i)).filter(x=>x.k==="yoga").length,0),0);
  C.legKa=W.some(h=>h.plan==="C"&&actList(dkShift(coNd(h),-1)).some(x=>x.k==="kampf"&&x.h>=4));C.red=days.filter(k=>{const a=ampel(D[k],k);return a&&a.l==="r"&&T.has(k)&&W.some(h=>coNd(h)===k&&!h.lite&&!h.deload)}).length;
  /* Fortschritt: bestes geschätztes 1RM je Übung (wie im Reiter Kraft) und Vergleich mit der letzten gleichen Einheit */
  C.pr=[];C.more=[];C.down=[];for(const h of C.norm)for(const l of h.log){if(!l||!EX[l.ex]||!Array.isArray(l.sets))continue;const g=coG(l.ex);if(!g)continue;const isM=!!CO_G[g]||l.ex==="ohp";
    const pre=H.filter(x=>x!==h&&coT(x)<coT(h)&&coNormal(x));const rb=L=>Math.max(0,...L.sets.map(s=>rmOf(l.ex,s)||0));const now1=rb(l);let was=0,cnt=0;for(const x of pre)for(const y of x.log)if(y&&y.ex===l.ex&&Array.isArray(y.sets)){was=Math.max(was,rb(y));cnt++}
    if(now1&&was&&cnt>=2&&now1>=was*1.005)C.pr.push({g,ex:l.ex,v:now1,b:was,m:isM});
    const z=JSON.stringify(l.z||0);const q=pre.slice().reverse().map(x=>x.log.find(y=>y&&y.ex===l.ex&&Array.isArray(y.sets)&&JSON.stringify(y.z||0)===z)).find(Boolean);if(!q)continue;const a=perfOf({sets:l.sets.map(s=>({...s,done:sDone(s)}))}),b=perfOf({sets:q.sets.map(s=>({...s,done:sDone(s)}))});const na=l.sets.filter(sDone).length,nb=q.sets.filter(sDone).length;
    if(a.w>b.w+1e-9&&l.sets.filter(sDone).every(s=>!l.z||+s.r>=l.z[0]))C.more.push({g,ex:l.ex,m:isM,t:`${fmtKg(a.w)} statt ${fmtKg(b.w)} kg, alle Sätze im Ziel`,p:a.w/(b.w||1)});else if(Math.abs(a.w-b.w)<1e-9&&na===nb&&a.r>=b.r+2)C.more.push({g,ex:l.ex,m:isM,t:`${a.r} statt ${b.r} Wiederholungen${a.w>0?` mit ${fmtKg(a.w)} kg`:""}`,p:1+(a.r-b.r)/b.r/3})}
  for(const g in CO_G){const R=coSeries(g,at);const x=R[R.length-1];if(!x||nightDay(x.h.date)<ws)continue;const p=R.slice(-4,-1).filter(y=>y.seg===x.seg);if(p.length>=2&&x.v<avg(p.map(y=>y.v))*.955)C.down.push({g,d:1-x.v/avg(p.map(y=>y.v))})}
  C.pr.sort((a,b)=>b.m-a.m||b.v/b.b-a.v/a.b);C.more.sort((a,b)=>b.m-a.m||b.p-a.p);
  C.flat=C.light||C.off?[]:Object.keys(CO_G).map(g=>coFlat(g,at)).filter(F=>F&&nightDay(F.L[2].h.date)>=ws);
  if(C.cur)C.flat=C.flat.filter(F=>!coAct(F.g));/* läuft schon eine Maßnahme, steht sie in einer eigenen Zeile */
  C.flat.sort((a,b)=>C.cur?(coPropose(b.g)?1:0)-(coPropose(a.g)?1:0):0);
  C.hard=C.hard.filter(x=>!C.pr.some(p=>p.g===coG(x.l.ex)));C.nHard=C.hard.length;
  {const f=new Set(C.flat.map(F=>F.g));C.pr=C.pr.filter(p=>!f.has(p.g));C.more=C.more.filter(p=>!f.has(p.g))}/* nie „Fortschritt“ und „Plateau“ zur selben Übung */
  C.wk=(()=>{let k=C.n>=C.goal?1:0;if(k)for(const v of[...Array(20)].map((_,i)=>cnt(dkShift(ws,-7*(i+1))))){if(v>=C.goal)k++;else break}return k})();
  C.nx=C.cur?{d:nextUnit(),b:prog().block,name:dayDef(prog().block,nextUnit()).name.split(" · ").pop()}:null;
  const wd={};for(const h of H)if(coT(h)>at-56*DAYMS){const k=wdOf(coNd(h));wd[k]=(wd[k]||0)+1}C.wd=Object.keys(wd).map(Number).sort((a,b)=>wd[b]-wd[a]||a-b).slice(0,2).sort((a,b)=>a-b);
  return C}
/* Zusammenhänge nur, wenn sie tragen: je Gruppe mindestens 8 Werte und Unterschied über dem dreifachen Zufallsfehler (sechs Vergleiche: beim doppelten wäre oft einer davon Zufall) */
function coSolid(a,b,min){if(a.length<min||b.length<min)return null;const va=L=>{const m=avg(L);return L.reduce((s,x)=>s+(x-m)**2,0)/(L.length-1)};const d=avg(a)-avg(b);const se=Math.sqrt(va(a)/a.length+va(b)/b.length);return se>0&&Math.abs(d)>=3*se?d:null}
function coLinks(C){const D=dly().days,from=dkey(C.at-90*DAYMS),to=dkey(C.at);const ks=Object.keys(D).filter(k=>k>=from&&k<=to&&dlyFull(D[k]));const out=[];const cmp=(id,A,B,min,mind,txt)=>{const d=coSolid(A,B,min);if(d!=null&&Math.abs(d)>=mind)out.push([id,txt(avg(A),avg(B),d,`${A.length} zu ${B.length}`)])};const en=L=>L.map(k=>D[k].en);
  const sl=k=>coSl(D[k]);const sm0=coMed(ks.map(sl)),sm=sm0==null?null:Math.round(sm0*2)/2;const th=sm==null?7:Math.min(7,Math.max(6,sm));cmp("l_schlaf",en(ks.filter(k=>sl(k)>=th)),en(ks.filter(k=>sl(k)<th)),8,.3,(a,b,d,n)=>`Ab ${fH(th)} Schlaf liegt deine Energie bei Ø ${f1(a)}, darunter bei ${f1(b)} (${n} Tage).`);
  const w=ks.filter(k=>D[dkShift(k,-1)]&&D[dkShift(k,-1)].wa>0);const wm=coMed(w.map(k=>D[dkShift(k,-1)].wa));if(wm!=null)cmp("l_wasser",en(w.filter(k=>D[dkShift(k,-1)].wa>=wm)),en(w.filter(k=>D[dkShift(k,-1)].wa<wm)),8,.3,(a,b,d,n)=>`Nach Tagen mit mindestens ${wm} Gläsern Wasser war deine Energie am Morgen Ø ${f1(a)}, sonst ${f1(b)} (${n} Tage).`);
  const by=ks.filter(k=>D[k].bt===true),bn=ks.filter(k=>D[k].bt===false);cmp("l_bett",by.map(sl),bn.map(sl),8,.25,(a,b,d,n)=>`Nach pünktlichen Abenden schläfst du Ø ${fH(Math.round(Math.abs(d)*10)/10)} ${d>0?"länger":"kürzer"} (${n} Nächte).`);
  {const sb=C.H.filter(h=>coNormal(h)&&coT(h)>C.at-90*DAYMS);const m={};for(const h of sb)(m[h.plan+(h.week||1)]=m[h.plan+(h.week||1)]||[]).push(sesVol(h));const q=sb.filter(h=>D[nightDay(h.date)]&&D[nightDay(h.date)].sl!=null&&m[h.plan+(h.week||1)].length>1).map(h=>({s:sl(nightDay(h.date)),r:sesVol(h)/avg(m[h.plan+(h.week||1)])*100}));
    cmp("l_volumen",q.filter(x=>x.s>=th).map(x=>x.r),q.filter(x=>x.s<th).map(x=>x.r),8,3,(a,b,d,n)=>`Nach Nächten ab ${fH(th)} schaffst du ${Math.round(Math.abs(d))} % ${d>0?"mehr":"weniger"} Volumen als nach kürzeren (${n} Trainings).`)}
  {const a=ks.filter(k=>actList(dkShift(k,-1)).some(x=>x.k==="kampf")),b=ks.filter(k=>!actList(dkShift(k,-1)).length&&!sesByDay()[dkShift(k,-1)]);cmp("l_kampf",a.map(k=>D[k].mk),b.map(k=>D[k].mk),8,.4,(x,y,d,n)=>`Am Morgen nach dem Kampfsport liegt dein Muskelkater bei Ø ${f1(x)}, nach freien Tagen bei ${f1(y)} (${n} Tage).`)}
  {const L=lateInfo(C.at);const ns=x=>sl(dkShift(x.dk,1));const v=coSolid(L.late.map(ns),L.early.map(ns),8);if(v!=null&&Math.abs(v)>=.3)out.push(["l_spaet",`Nach Trainings mit Ende ab 20:30 schläfst du Ø ${fH(Math.round(Math.abs(v)*10)/10)} ${v<0?"weniger":"mehr"} als nach früheren (${L.late.length} zu ${L.early.length}).`])}
  return out}
const coUp=s=>s.charAt(0).toUpperCase()+s.slice(1);
/* Feststellungen: [id, Thema, Priorität, Text(ctx) oder ""] – je Rückblick höchstens eine gute und eine, die stockt */
const CO_GOOD=[
  ["g_leicht","kraft",96,c=>c.light&&c.anyLight?c.light2?`Weiter leicht mit ${c.plans.join(", ")||"einer Einheit"}, so wie der Plan es vorsieht.`:"Leichte Woche wie geplant gemacht. Gewichte vergleiche ich erst wieder danach.":""],
  ["g_zurueck","einheiten",94,c=>c.gap>=14&&!c.light?`Wieder drin: erste Einheit nach ${Math.floor(c.gap)} Tagen Pause.`:""],
  ["g_hangbest","haengen",92,c=>c.ht!=null&&c.htB!=null&&c.ht>c.htB?`Hang-Test: ${c.ht} s frei gehangen, bisher waren es ${c.htB} s.`:""],
  ["g_pr","kraft",90,c=>{const p=c.pr[0];return p?`${EX[p.ex].n}: geschätztes 1RM ${coKg(p.v)}, bisher ${coKg(p.b)}.${c.pr.length>1?` Dazu ${c.pr.length-1} weitere${c.pr.length===2?"r":""} Bestwert${c.pr.length===2?"":"e"}.`:""}`:""}],
  ["g_mehr","kraft",80,c=>{const p=c.more[0];return p?`${EX[p.ex].n}: ${p.t}.`:""}],
  ["g_arm","arme",85,c=>c.armD!=null&&c.armD>=.3?`Oberarm ${f1(c.armV)} cm, ${f1(c.armD)} cm mehr als bei der letzten Messung.`:""],
  ["g_serie","einheiten",74,c=>c.wk>=3&&c.wk%2===1?`${c.wk} Wochen in Folge dein Ziel von ${c.goal} Einheiten geschafft.`:""],
  ["g_schlafplus","schlaf",72,c=>c.pSl!=null&&c.nSl>=4&&c.sl-c.pSl>=.4?`Mehr Schlaf: Ø ${fH(Math.round(c.sl*10)/10)} statt ${fH(Math.round(c.pSl*10)/10)} in der Vorwoche.`:""],
  ["g_schlaf","schlaf",64,c=>c.nSl>=4&&c.sl>=7?`Ø ${fH(Math.round(c.sl*10)/10)} Schlaf – so darf es bleiben.`:""],
  ["g_ziel","einheiten",66,c=>c.n>=c.goal?`${c.n} Einheiten, dein Wochenziel ist geschafft.`:""],
  ["g_gewicht","gewicht",62,c=>c.tr!=null&&c.kg<dlyCfg().gLo&&c.tr>=dlyCfg().rate*.6&&c.tr<=dlyCfg().rate*1.5?`Gewicht steigt im geplanten Tempo: ${fSign(Math.round(c.tr*10)/10,"kg")} pro Monat (letzte 8 Wochen), jetzt ${coKg(c.kg)}.`:c.tr!=null&&c.kg>=dlyCfg().gLo&&c.kg<=dlyCfg().gHi?`Gewicht im Ziel: ${coKg(c.kg)}.`:""],
  ["g_wasser","wasser",58,c=>c.nWa>=5&&c.waOk>=5?`An ${c.waOk} Tagen das Wasserziel geschafft.`:""],
  ["g_arme","arme",50,c=>c.arm>=12&&!c.light?`${c.arm} Sätze für Bizeps und Trizeps – gut für die Arme.`:""],
  ["g_beides","einheiten",48,c=>c.n>=2&&c.nKa>=1?`${c.n} Krafteinheiten und ${c.nKa}× Kampfsport in einer Woche.`:""],
  ["g_checks","daten",40,c=>c.nCk>=6?`${c.nCk} von 7 Morgen-Checks gemacht, damit ist der Rückblick belastbar.`:""],
  ["g_n","einheiten",30,c=>c.n>=c.need?`${c.n} ${c.n===1?"Einheit":"Einheiten"} mit ${c.sets} Sätzen gemacht.`:""]];
const CO_STUCK=[
  ["s_flat","kraft",90,c=>{const F=c.flat[0];return F?`${coName(F.g)}: seit 3 vergleichbaren Einheiten kein Fortschritt.`:""}],
  ["s_null","einheiten",88,c=>c.n===0&&c.started?c.wasOff?"Noch kein Training seit der Pause.":(k=>k>1?`Kein Training seit ${k>5?"mehr als 5":k} Wochen.`:"Kein Training diese Woche.")(1+(c.prev.findIndex(v=>v>0)+6)%6):""],
  ["s_hart","kraft",80,c=>c.nHard?`${coName(coG(c.hard[0].l.ex))} war hart und unter dem Ziel.`:""],
  ["s_down","kraft",78,c=>c.down.length&&!c.flat.length?`${coName(c.down[0].g)} lag ${Math.round(c.down[0].d*100)} % unter den letzten Einheiten. Ein schwacher Tag ist normal.`:""],
  ["s_wenig","einheiten",76,c=>c.n>0&&c.n<c.need&&c.started?`Nur ${c.n} ${c.n===1?"Einheit":"Einheiten"}, dein Ziel sind ${c.goal}.`:""],
  ["s_schlaf","schlaf",74,c=>c.nSl>=4&&c.sl<6.5?c.sLow*2>=c.nSl?`Wenig Schlaf: ${c.sLow} von ${c.nSl} Nächten unter 6,5 h.`:`Schlaf knapp: im Schnitt unter 6,5 h, die kürzeste Nacht hatte ${fH(c.sMin)}.`:""],
  ["s_energie","schlaf",60,c=>c.nEn>=4&&c.en<=2.4?`Energie niedrig: Ø ${f1(c.en)} von 5.`:""],
  ["s_kater","erholung",62,c=>c.nMk>=4&&c.mk>=3.5?`Viel Muskelkater: Ø ${f1(c.mk)} von 5.`:""],
  ["s_wasser","wasser",56,c=>c.nWa>=4&&c.wa<dlyCfg().glass*.9&&c.waOk<=Math.min(2,c.nWa/2)?`Wasser: Ø ${f1(c.wa)} Gläser, das Ziel an ${c.waOk?`${c.waOk} von ${c.nWa} Tagen`:"keinem Tag"} geschafft.`:""],
  ["s_leicht","gewicht",58,c=>c.tr!=null&&c.kg<dlyCfg().gLo&&c.tr<dlyCfg().rate*.4?`Gewicht: ${fSign(Math.round(c.tr*10)/10,"kg")} pro Monat (letzte 8 Wochen), geplant sind +${f1(dlyCfg().rate)} kg.`:""],
  ["s_schnell","gewicht",54,c=>c.tr!=null&&c.tr>dlyCfg().rate*1.8&&c.kg>=dlyCfg().gLo-2?`Gewicht steigt schneller als geplant: ${fSign(Math.round(c.tr*10)/10,"kg")} pro Monat (letzte 8 Wochen).`:""],
  ["s_ruhe","erholung",52,c=>c.back2?`Zwei Krafttage direkt hintereinander${c.back2>1?`, das ${c.back2}×`:""}.`:""],
  ["s_daten","daten",45,c=>c.nCk<3&&(c.started||c.n)?`Zu Schlaf und Energie kann ich wenig sagen: ${c.nCk?`nur ${c.nCk} Morgen-Check${c.nCk===1?"":"s"}`:"kein Morgen-Check"} diese Woche.`:""],
  ["s_lang","zeit",42,c=>c.du!=null&&c.du>=80?`Die Einheiten dauerten im Schnitt ${Math.round(c.du)} Minuten.`:""]];
/* Tipps: {id, Thema, Priorität(ctx) (0 = passt nicht), Text(ctx), kurz (für die Nachkontrolle), Messwert} */
const coT2=()=>{const c=dlyCfg();return c.remT};const coBed=(m)=>{const x=(tMin(dlyCfg().bed)-m+1440)%1440;return String(Math.floor(x/60)).padStart(2,"0")+":"+String(x%60).padStart(2,"0")};
/* cd = Sperre in Wochen, mx = höchstens so oft in 26 Wochen */
const CO_TIPS=[
  {id:"t_schulter",th:"schulter",p:c=>c.sh?96:0,t:c=>hgo()&&hgoState()&&!hgoState().paused?"Deine Notiz nennt die Schulter. Pausiere das Hängen (Griffkraft → Plan) und nimm beim Drücken nur, was schmerzfrei geht.":"Deine Notiz nennt die Schulter. Nimm beim Drücken nur, was schmerzfrei geht, und tausche sonst die Übung über „Tauschen“.",k:"Schulter schonen"},
  {id:"t_gesund",th:"pause",p:c=>c.off==="krank"?94:0,t:c=>`Fang erst wieder an, wenn du dich fit fühlst. Dann ${c.nx?`mit ${c.nx.d} (${c.nx.name}), gern mit 30 oder 45 Minuten`:"mit einer kurzen Einheit"}.`,k:"in Ruhe wieder einsteigen",m:"n"},
  {id:"t_urlaub",th:"pause",p:c=>c.off==="urlaub"?94:0,t:c=>`Leg den ersten Trainingstag nach dem Urlaub jetzt schon fest${c.nx?`: Weiter geht es mit ${c.nx.d} (${c.nx.name})`:""}.`,k:"Trainingstag nach dem Urlaub",m:"n"},
  {id:"t_neustart",th:"einheiten",p:c=>c.n===0&&c.started&&!c.off?90:0,t:c=>`Nimm dir ${c.wd.length?WDN[c.wd[0]-1]:"einen festen Tag"} vor und starte${c.nx?` mit ${c.nx.d} (${c.nx.name})`:""}. Für den Anfang reichen 30 Minuten.`,k:"neu starten",m:"n"},
  {id:"t_plateau",th:"kraft",p:c=>c.cur&&c.flat.some(F=>coPropose(F.g))?89:0,t:c=>{const p=coPropose(c.flat.find(F=>coPropose(F.g)).g);return`Entscheide über den Vorschlag zum Plateau ${coBei(p.g)}: ${CO_M[p.m]}.`},k:"Plateau-Vorschlag ansehen"},
  {id:"t_termine",th:"einheiten",p:c=>c.n>0&&c.n<c.need&&c.started&&c.prev[0]<c.need?82:0,t:c=>c.wd.length>1?`Trag ${WDN[c.wd[0]-1]} und ${WDN[c.wd[1]-1]} als feste Trainingstage in den Kalender ein – an diesen Tagen klappt es bei dir am häufigsten.`:"Trag zwei feste Trainingstage in den Kalender ein.",k:"feste Trainingstage",m:"n"},
  {id:"t_kurz",th:"einheiten",p:c=>c.n>0&&c.n<c.need&&c.started?72:0,t:c=>"Wenn ein Tag eng wird, wähle beim Start 30 oder 45 Minuten, statt die Einheit ausfallen zu lassen.",k:"Kürzer trainieren statt ausfallen lassen",m:"n"},
  {id:"t_ziel",th:"einheiten",mx:2,p:c=>c.goal===3&&c.n===2&&c.prev.slice(0,4).every(v=>v===2)?52:0,t:c=>"Stell dein Wochenziel auf 2 Einheiten (Einstellungen). Das machst du seit Wochen zuverlässig, eine dritte ist dann ein Bonus.",k:"Wochenziel anpassen"},
  {id:"t_schlafvor",th:"schlaf",p:c=>c.nSl>=4&&c.sl<6.5?(c.sl<6?78:68):0,t:c=>`Geh vor deinen Trainingstagen um ${coBed(30)} Uhr ins Bett, eine halbe Stunde früher als sonst.`,k:"vor Trainingstagen früher ins Bett",m:"slT"},
  {id:"t_handy",th:"schlaf",p:c=>c.nSl>=4&&c.sl<6.7?66:0,t:c=>`Leg das Handy um ${coT2()} Uhr in einen anderen Raum. Nimm dir das für drei Abende vor.`,k:"Handy abends weg",m:"sl"},
  {id:"t_puenktlich",th:"schlaf",p:c=>c.nBt>=3&&c.bt<.5?70:0,t:c=>`Plane drei Abende mit Licht aus um ${dlyCfg().bed} Uhr. Diese Woche hat es an ${Math.round(c.bt*c.nBt)} von ${c.nBt} Abenden geklappt.`,k:"pünktlich ins Bett",m:"bt"},
  {id:"t_rhythmus",th:"schlaf",p:c=>c.sd!=null&&c.sd>=1.1?57:0,t:c=>"Halte die Aufstehzeit auch am Wochenende höchstens eine Stunde später. Dein Schlaf schwankt stark von Nacht zu Nacht.",k:"gleichmäßiger Schlaf",m:"sd"},
  {id:"t_spaet",th:"schlaf",p:c=>c.late>=1&&c.nSl>=4&&c.sl<6.8?60:0,t:c=>"Fang eine Einheit spätestens um 19 Uhr an, damit nach dem Training Zeit zum Runterkommen bleibt.",k:"früher trainieren",m:"lt"},
  {id:"t_hart",th:"kraft",p:c=>c.nHard&&!c.flat.length&&!(c.nx&&c.nx.b===4&&dlAuto(4))?64:0,t:c=>`Nimm ${coBei(coG(c.hard[0].l.ex))} höchstens das vorgeschlagene Gewicht. Erst wenn alle Sätze im Ziel sind, kommt mehr drauf.`,k:"vorgeschlagenes Gewicht nehmen",m:"hm"},
  {id:"t_versagen",th:"kraft",p:c=>c.easy!=null&&c.easy>=.5?63:0,t:c=>`Geh in den letzten Sätzen wirklich bis zum Muskelversagen. ${Math.round(c.easy*100)} % der bewerteten Übungen waren „leicht“.`,k:"näher ans Versagen",m:"ea"},
  {id:"t_pausen",th:"kraft",p:c=>c.pa!=null&&c.pa<100?59:0,t:c=>"Nimm dir bei der Hauptübung volle 2 Minuten Pause zwischen den Sätzen. Mit mehr Pause schaffst du mehr Wiederholungen.",k:"längere Pausen",m:"pa"},
  {id:"t_aufwaermen",th:"kraft",p:c=>c.wuMiss>=2?56:0,t:c=>"Mach vor der Hauptübung die Aufwärmsätze aus der App mit. Sie dauern rund 4 Minuten und machen den ersten Arbeitssatz besser.",k:"Aufwärmsätze mitmachen",m:"wu"},
  {id:"t_trinken",th:"wasser",p:c=>c.nWa>=4&&c.wa<dlyCfg().glass*.9&&c.waOk<=c.nWa/2?62:0,t:c=>"Stell morgens eine 0,5-l-Flasche an deinen Arbeitsplatz und trink sie bis zum Mittag leer.",k:"Flasche am Arbeitsplatz",m:"wa"},
  {id:"t_trinkenT",th:"wasser",p:c=>c.waT!=null&&c.waT<dlyCfg().glassT*.75?55:0,t:c=>"Trink an Trainingstagen eine Flasche (0,5 l) in den zwei Stunden vor dem Training und eine währenddessen.",k:"mehr trinken an Trainingstagen",m:"waT"},
  {id:"t_trinkenE",th:"wasser",p:c=>c.nWa>=4&&c.wa<dlyCfg().glass*.9&&c.waOk<=c.nWa/2?48:0,t:c=>"Trink zu jeder Mahlzeit ein großes Glas Wasser. Das sind drei Gläser, ohne dass du daran denken musst.",k:"Glas zu jeder Mahlzeit",m:"wa"},
  {id:"t_essen",th:"gewicht",p:c=>c.tr!=null&&c.kg<dlyCfg().gLo&&c.tr<dlyCfg().rate*.4?65:0,t:c=>"Iss abends eine Portion mehr von dem, was es ohnehin gibt: zum Beispiel ein großer Löffel Reis, Nudeln oder Kartoffeln extra.",k:"eine Portion mehr",m:"kg"},
  {id:"t_snack",th:"gewicht",p:c=>c.tr!=null&&c.kg<dlyCfg().gLo&&c.tr<dlyCfg().rate*.4?58:0,t:c=>"Nimm dir für den Nachmittag eine feste Zwischenmahlzeit mit, zum Beispiel Brot mit Ei oder Joghurt mit Nüssen.",k:"feste Zwischenmahlzeit",m:"kg"},
  {id:"t_weniger",th:"gewicht",p:c=>c.tr!=null&&c.tr>dlyCfg().rate*1.8&&c.kg>=dlyCfg().gLo-2?57:0,t:c=>"Lass an trainingsfreien Tagen den Nachschlag weg. So nimmst du etwas langsamer zu.",k:"etwas langsamer zunehmen",m:"kg"},
  {id:"t_wiegen",mx:3,th:"gewicht",p:c=>c.lastWe==null||c.lastWe>=13?54:0,t:c=>`Wieg dich am ${WDN[dlyCfg().wDay-1]} direkt nach dem Aufstehen. ${c.lastWe==null?"Bisher fehlt mir dein Gewicht":`Der letzte Wert ist ${Math.round(c.lastWe/7)} Wochen alt`}.`,k:"wiegen",m:"we"},
  {id:"t_check",mx:4,th:"daten",p:c=>c.nCk<4?(c.nCk<2?67:50):0,t:c=>"Mach den Morgen-Check an fünf Tagen. Er dauert 20 Sekunden, und ohne ihn kann ich Schlaf und Training nicht vergleichen.",k:"Morgen-Check",m:"ck"},
  {id:"t_bewerten",mx:3,th:"daten",p:c=>c.nEx>=5&&c.rated<.5?53:0,t:c=>"Tippe beim letzten Satz auf leicht, passend oder hart. Damit werden die Gewichtsvorschläge genauer.",k:"Sätze bewerten",m:"ef"},
  {id:"t_messen",mx:3,th:"arme",p:c=>c.started&&(c.lastArm==null||c.lastArm>=35)?51:0,t:c=>`Miss einmal deinen Oberarm (Verlauf → Körper)${c.lastArm==null?". Nur so siehst du, ob die Arme wachsen":`. Die letzte Messung ist ${Math.round(c.lastArm/7)} Wochen her`}.`,k:"Oberarm messen",m:"ms"},
  {id:"t_arme",th:"arme",p:c=>c.n>0&&!c.anyLight&&c.arm<6&&c.started&&(!c.plans.includes("A")||!c.plans.includes("B"))?56:0,t:c=>`Plane nächste Woche ${c.plans.includes("B")?"die A-Einheit fest ein. Dort stecken die Sätze für den Trizeps":"die B-Einheit fest ein. Dort stecken die Sätze für den Bizeps"}.`,k:"Armsätze mitnehmen",m:"arm"},
  {id:"t_langsam",th:"arme",p:c=>c.arm>=6&&!c.light?41:0,t:c=>"Lass die Hantel bei den Curls drei Sekunden lang ab, ohne Schwung. Das macht dieselben Sätze für die Arme anstrengender.",k:"Curls langsam ablassen"},
  {id:"t_hangziel",th:"haengen",mx:2,p:c=>c.cur&&canDo("deadhang")&&!hgo()?61:0,t:c=>`Starte das Hänge-Ziel (Startseite → Griffkraft & Hängen → Plan)${hgoBest()!=null?`. Dein Weg beginnt bei deinem Bestwert von ${hgoBest()} s`:""}.`,k:"Hänge-Ziel starten"},
  {id:"t_hangtest",mx:3,th:"haengen",p:c=>c.cur&&hgTestDue()&&!(hgo()&&hgoState().paused)?55:0,t:c=>"Mach vor der nächsten B-Einheit den Hang-Test: ein Versuch, so lange es sauber geht.",k:"Hang-Test",m:"ht"},
  {id:"t_hangpause",th:"haengen",p:c=>c.cur&&hgo()&&!hgoState().paused&&!c.nHp?44:0,t:c=>"Mach an einem trainingsfreien Tag eine Hang-Pause: 3 × 10 s, die Füße dürfen helfen.",k:"Hang-Pause",m:"hp"},
  {id:"t_ruhetag",th:"erholung",p:c=>c.back2?60:0,t:c=>"Lass zwischen zwei Krafteinheiten einen Tag frei. An diesem Tag sind Spaziergang oder Yoga völlig in Ordnung.",k:"Ruhetag dazwischen",m:"bb"},
  {id:"t_kampf",th:"erholung",p:c=>c.legKa?58:0,t:c=>"Leg die Beineinheit C nicht auf den Tag nach dem Kampfsport. Tausche im Block lieber mit A oder B.",k:"C nicht nach dem Kampfsport"},
  {id:"t_kater",th:"erholung",p:c=>c.nMk>=4&&c.mk>=3.3?59:0,t:c=>"Nimm bei Muskelkater 4 oder 5 den leichteren Vorschlag der Ampel an, statt normal zu trainieren.",k:"bei Muskelkater leichter",m:"mk"},
  {id:"t_ampel",th:"erholung",p:c=>c.red>=1?61:0,t:c=>"Du hast an einem roten Tag normal trainiert. Nimm beim nächsten roten Tag die leichtere Einheit – sie zählt trotzdem.",k:"rote Ampel ernst nehmen"},
  {id:"t_energie",th:"erholung",p:c=>c.nEn>=4&&c.en<=2.4?58:0,t:c=>"Leg die nächste Krafteinheit auf einen Tag mit Energie 3 oder mehr. Einen Tag schieben ist besser als halb trainieren.",k:"Training auf gute Tage legen"},
  {id:"t_yoga",mx:3,th:"erholung",p:c=>c.started&&c.yo3===0?46:0,t:c=>"Mach an einem freien Tag eine Yoga-Einheit aus der App. Das bringt Abwechslung und hält Hüfte und Schultern beweglich.",k:"Yoga am freien Tag",m:"yo"},
  {id:"t_leichtw",th:"plan",cd:11,p:c=>c.nx&&c.nx.b===4&&dlAuto(4)&&!c.anyLight?71:0,t:c=>"Als Nächstes kommt die leichte Woche. Bleib bei den 60 %, auch wenn es sich zu leicht anfühlt – danach geht es wieder schwer weiter.",k:"leichte Woche wirklich leicht"},
  {id:"t_nachleicht",th:"plan",cd:11,p:c=>c.light&&c.anyLight&&c.nx&&c.nx.b!==4?64:0,t:c=>`Steig bei ${c.nx.d} (${c.nx.name}) wieder mit dem normalen vorgeschlagenen Gewicht ein. Die leichte Woche ändert daran nichts.`,k:"normal weiter nach der leichten Woche"},
  {id:"t_dauer",th:"zeit",p:c=>c.du!=null&&c.du>=90?54:0,t:c=>"Deine Einheiten dauern recht lange. Lass die Pausen, wie sie sind, und leg dafür in der Pause schon Gewicht und Gerät für die nächste Übung bereit.",k:"in der Pause vorbereiten",m:"du"},
  {id:"t_nah",th:"kraft",p:c=>coNear(c)?57:0,t:c=>{const x=coNear(c);return`Dir fehlen nur noch ${coKg(x.goal-x.v)} bis zum Kraftziel ${coBei(x.g)}. Geh ausgeruht in diese Einheit und plane davor eine lange Nacht ein.`},k:"Kraftziel in Reichweite"},
  {id:"t_ziele",th:"kraft",mx:2,p:c=>c.cur&&c.H.length>=8&&!PLUS_LIFTS.some(k=>plus().goals[k])?43:0,t:c=>"Setz dir ein Kraftziel für eine Hauptübung (Verlauf → Kraft). Dann siehst du, ob du auf Kurs bist.",k:"Kraftziel setzen"},
  {id:"t_neu",th:"abwechslung",p:c=>c.n>=2&&c.H.length>=12&&!c.newEx&&!c.light?42:0,t:c=>"Tausche in der nächsten Einheit eine Nebenübung über „Tauschen“. Das bringt Abwechslung, die Hauptübung bleibt.",k:"eine Nebenübung tauschen",m:"vr"},
  {id:"t_notiz",th:"daten",p:c=>c.n>0?22:0,t:c=>"Schreib nach dem Training einen Satz in die Notiz: Was ging gut, was nicht? Das hilft dir beim nächsten Mal.",k:"Notiz nach dem Training"},
  {id:"t_technik",th:"kraft",cd:8,p:c=>c.n>0?24:0,t:c=>"Mach bei der Hauptübung jede Wiederholung gleich: volle Tiefe, kontrolliert ablassen, kein Abprallen. Nur dann sind die Zahlen vergleichbar.",k:"saubere Wiederholungen"},
  {id:"t_erste",th:"einheiten",p:c=>!c.started&&c.n===0?80:0,t:c=>`Starte mit der ersten Einheit${c.nx?` (${c.nx.d}, ${c.nx.name})`:""}. Nimm lieber zu leichte Gewichte als zu schwere.`,k:"erste Einheit",m:"n"},
  {id:"t_weiter",th:"plan",p:c=>c.n>=c.need?20:0,t:c=>"Ändere nichts. Der Plan läuft, mach die nächsten Einheiten genauso.",k:"weiter wie bisher"}];
function coNear(c){if(!c.cur)return null;for(const g of["bench","squat","deadlift"]){const goal=plus().goals[g];if(!goal)continue;const p=c.pr.find(x=>x.ex===g);if(p&&p.v<goal&&goal-p.v<=goal*.03)return{g,goal,v:p.v}}return null}
const CO_TIP=Object.fromEntries(CO_TIPS.map(t=>[t.id,t]));
/* Tipp wählen: höchste Priorität nach Abzügen. Letzte Woche: gesperrt. 2–6 Wochen her: −45 … −9. Gleiches Thema wie letzte Woche −12, je Nutzung in 12 Wochen −4. */
const CO_NEED=["t_schlafvor","t_hangziel","t_hangtest","t_hangpause","t_messen","t_trinkenT"];/* sinnlos in einer Woche ganz ohne Training */
function coPickTip(C,past){let best=null;for(const t of CO_TIPS){let p=0;try{p=t.p(C)}catch(e){hgErr("Coach: "+t.id,e);p=0}if(C.n===0&&CO_NEED.includes(t.id))p=0;if(C.shR&&t.th==="haengen")p=0;if(!p||(past[0]&&past[0].tip===t.id))continue;if(t.cd&&past.slice(0,t.cd).some(x=>x&&x.tip===t.id))continue;if(t.mx&&past.filter(x=>x&&x.tip===t.id).length>=t.mx)continue;if(C.off&&t.th!=="pause"&&t.th!=="schulter")continue;
    for(let i=1;i<6;i++)if(past[i]&&past[i].tip===t.id){p-=54-9*i;break}p-=4*past.slice(0,12).filter(x=>x&&x.tip===t.id).length;if(past[0]&&past[0].top===t.th&&t.th!=="pause")p-=12;if(!best||p>best.p)best={p,t}}return best&&best.t}
const CO_AGAIN=["s_null","s_flat","s_wenig"];/* dürfen zweimal in Folge stehen, weil sie sonst fehlen würden */
function coPick(L,C,past,pre,f){let b=null;for(const[id,th,p0,fn]of L){let s="";try{s=fn(C)}catch(e){hgErr("Coach: "+id,e)}if(!s)continue;if(past&&past[0]&&past[0].sk===id&&!CO_AGAIN.includes(id))continue;const p=p0+(pre&&pre===th?30:0)-(past&&past[0]&&past[0].sk===id?35:0)-(past&&past[0]&&past[0].gd===id&&!["g_pr","g_hangbest","g_leicht"].includes(id)?25:0)-(past&&past[1]&&past[1].sk===id?12:0);if(f&&!f(id,th))continue;if(!b||p>b.p)b={p,id,th,s}}return b}
const CO_TRM=["n","hm","ea","ef","pa","arm","vr","wu","bb"];/* Messwerte aus dem Training: in einer leichten Woche nicht vergleichbar */
function coCheckLine(C,pw){if(!pw||!pw.tip||!pw.m||C.off||(C.light&&CO_TRM.includes(pw.m.k))||(C.wasOff&&C.n===0))return"";const t=CO_TIP[pw.tip],M=CO_MET[pw.m.k];if(!t||!M)return"";const q=`„${coUp(t.k)}“`;if(pw.m.k==="kg")return`${q}: Ob das wirkt, zeigt dein Gewicht erst nach einigen Wochen.`;const v=M[0](C);if(v==null)return`${q}: Dafür fehlen diese Woche die Daten.`;
  const d=(v-pw.m.v)*M[1];const zu=M[4](v),vor=M[4](pw.m.v);if(["we","ms","ht","hp","vr"].includes(pw.m.k))return v?`${q}: Erledigt.`:`${q}: Noch offen.`;const vgl=zu===vor?`${M[3]} weiter ${zu}`:`${M[3]} jetzt ${zu}, vorher ${vor}`;
  if(d>=M[2]-1e-9)return`${q} – besser geworden: ${vgl}.`;if(d<=-M[2]+1e-9)return`${q} – noch nicht besser: ${vgl}.`;return`${q} – kaum Veränderung: ${vgl}.`}
function coBuild(ws,now,past,keep){const C=coCtx(ws,now);const L=[];const act=C.cur?Object.keys(co().act).map(coAct).filter(Boolean)[0]:null;
  if(!C.off&&C.n===0&&C.nCk===0&&past[0]&&past[0].oa&&!C.live)C.off=past[0].oa;/* Krankheit/Urlaub läuft weiter, solange gar nichts eingetragen ist */
  const kt=keep&&!C.off&&CO_TIP[keep.tip];const kp=!!kt&&kt.p(C)>0,ko=kt&&keep.r&&keep.L&&(keep.L.find(l=>l[0]==="tip")||[])[1];const tip=kt&&kt.th!=="pause"&&(kp||ko)?kt:coPickTip(C,past);/* der Tipp bleibt im Zeitfenster stehen, auch wenn noch ein Training dazukommt */
  const base=`${C.n?`${C.n} ${C.n===1?"Einheit":"Einheiten"}`:"Kein Training"}${C.plans.length?` (${C.plans.join(", ")})`:""}${C.n?` · ${C.sets} Sätze`:""}${C.nSl>=3?` · Ø ${fH(Math.round(C.sl*10)/10)} Schlaf`:""}`;
  if(C.off)L.push(["info",`${C.off==="krank"?"Krank":"Urlaub"}: Diese Woche wird nicht bewertet.${C.n?` ${C.n} ${C.n===1?"Einheit":"Einheiten"} hast du trotzdem gemacht.`:""}`]);
  else L.push(["info",base+(C.live?" · Stand jetzt":"")+"."]);
  let g=null,s=null,lk=null;
  if(!C.off){g=coPick(CO_GOOD,C,past);s=coPick(CO_STUCK,C,past,tip&&tip.th,(id,th)=>!(C.light&&["kraft","einheiten"].includes(th))&&!(g&&g.th===th&&th!=="kraft")&&!(id==="s_wenig"&&C.live&&C.n>=C.need-1&&C.need>1));
    if(g&&!(g.id==="g_n"&&s&&s.th==="einheiten"))L.push(["good",g.s]);if(s)L.push(["stuck",s.s]);
    const seen=new Set(past.slice(0,8).map(x=>x&&x.lk).filter(Boolean));lk=coLinks(C).find(([id])=>!seen.has(id))||null;if(lk)L.push(["link",lk[1]]);
    const ck=coCheckLine(C,past[0]);if(ck)L.push(["check",ck]);
    if(act&&!C.light&&L.length<CO.rows-1)L.push(["act",`${coName(act.g)}: ${CO_M[act.m]}, ${act.n} von ${CO.hold} Einheiten gemacht.`])}
  const e={L};if(tip){L.push(["tip",tip===kt&&!kp?ko:tip.t(C)]);e.tip=tip.id;e.top=tip.th;if(tip.m){const v=CO_MET[tip.m][0](C);if(v!=null)e.m={k:tip.m,v:Math.round(v*100)/100}}}if(lk)e.lk=lk[0];if(s)e.sk=s.id;if(g)e.gd=g.id;if(C.off)e.oa=C.off;return e}
/* erste Woche mit Daten */
function coFirst(){let t=null;for(const h of S.history)if(hOk(h)){const k=coWs(coT(h));if(!t||k<t)t=k}const D=Object.keys(dly().days).sort()[0];if(D){const k=coWs(dT(D));if(!t||k<t)t=k}return t}
/* Woche, deren Rückblick jetzt ansteht: So ab 17 Uhr die laufende, Mo/Di die letzte */
function coDue(now){const d=new Date(now||Date.now());const wd=(d.getDay()+6)%7;if(wd===6&&d.getHours()>=17)return coWs(d);if(wd<=1)return dkShift(coWs(d),-7);return null}
function coOpenWeek(ws,now){return coDue(now)===ws}
const CO_RM={k:"",m:{}};
/* 3.31: Zeichen außerhalb von Latin-1 („ “ –) werden im Speicher als &#…; abgelegt. Schon ein einziges davon macht den ganzen gespeicherten Text doppelt so groß
   und jedes save() – also auch „Satz erledigt“ – etwa doppelt so langsam. Angezeigt wird immer der entschlüsselte Text. */
const coEnc=L=>L.map(([k,t])=>[k,t.replace(/[^\x00-\xff]/g,c=>`&#${c.charCodeAt(0)};`)]),coDec=e=>e&&e.L?{...e,L:e.L.map(([k,t])=>[k,t.replace(/&#(\d+);/g,(m,n)=>String.fromCharCode(+n))])}:e;
/* Rückblick einer Woche: gespeichert, solange sie abgeschlossen ist; im Zeitfenster (So 17 Uhr bis Di) neu berechnet; ältere ohne Eintrag aus den Daten nachgerechnet (nicht gespeichert) */
function coWeek(ws,now,one){now=now||Date.now();const st=co().w[ws];const open=coOpenWeek(ws,now);if(st&&st.L&&!open)return one?false:coDec(st);const F=coFirst();if(!F||ws<F||ws>coWs(now))return one?false:null;
  const key=[coKey(),Object.keys(dly().days).length,dkey(now),JSON.stringify(co().w[ws]&&co().w[ws].o||"")].join("|");if(CO_RM.k!==key){CO_RM.k=key;CO_RM.m={};CO_ND.clear()}if(!open&&CO_RM.m[ws])return one?false:CO_RM.m[ws];
  const pastOf=x=>{const past=[];for(let i=1;i<=26;i++){const k=dkShift(x,-7*i);if(k<F)break;const w=co().w[k];past.push(w&&w.L?w:CO_RM.m[k]||null)}return past};
  /* fehlende Vorwochen der Reihe nach nachrechnen (höchstens 8, älteste zuerst), damit derselbe Stand immer denselben Tipp ergibt.
     one = nur die erste fehlende (häppchenweise, siehe coLater); Rückgabe true = es war noch eine zu rechnen; one = 2: nur nachsehen */
  for(let i=8;i>=1;i--){const k=dkShift(ws,-7*i);if(k<F||(co().w[k]&&co().w[k].L)||CO_RM.m[k])continue;if(one===2)return true;CO_RM.m[k]=coBuild(k,now,pastOf(k));if(one)return true}
  if(one)return false;
  const e=coBuild(ws,now,pastOf(ws),open?coDec(st):null);if(!open)CO_RM.m[ws]=e;return e}
function coStore(now){now=now||Date.now();if(!coOn()||S.session)return null;const ws=coDue(now);const F=coFirst();if(!ws||!F||ws<F)return null;const C=co();const o=C.w[ws]||{};const e=coWeek(ws,now);if(!e)return null;
  const n={...o,...e,L:coEnc(e.L),t:o.t||now};for(const f of["tip","top","m","lk","sk","gd","oa"])if(e[f]==null)delete n[f];if(JSON.stringify(n)!==JSON.stringify(o)){C.w[ws]=n;const ks=Object.keys(C.w).sort();while(ks.length>CO.keep)delete C.w[ks.shift()];save()}return ws}
/* 3.31 (@ Joschy): Der Rückblick wird nie beim Zeichnen der Startseite gerechnet, sondern danach in Häppchen (je Aufruf eine Woche, dazwischen kommen
   Tippen und Zeichnen dran) und nur, wenn seit dem letzten Mal etwas gespeichert wurde. Danach erscheint die Karte. */
let CO_SV=0;const CO_JOB={k:"",t:0};
function coJobKey(now){const ws=coOn()&&!S.session&&!miniOn()?coDue(now):null;return ws?[ws,dkey(now||Date.now()),CO_SV].join("|"):""}
function coLater(){if(CO_JOB.t)return;const k=coJobKey();if(!k||k===CO_JOB.k)return;
  const step=()=>{CO_JOB.t=0;try{if(document.hidden||$("#splash")){CO_JOB.t=setTimeout(step,500);return}const ws=coOn()&&!S.session?coDue():null;if(!ws)return;
      if(coWeek(ws,null,true)){CO_JOB.t=setTimeout(step,30);return}
      const b=JSON.stringify(co().w[ws]||0);coStore();CO_JOB.k=coJobKey();if(b==="0"||JSON.stringify(co().w[ws]||0)!==b)coPut()}catch(e){hgErr("Coach-Rückblick",e);CO_JOB.k=coJobKey()}};
  CO_JOB.t=setTimeout(step,250)}
/* Verlauf → Bericht: fehlen Vorwochen, erscheint der Bericht sofort und der Rückblick kurz danach */
function coRepLater(ws){if(CO_JOB.r)return;const step=()=>{CO_JOB.r=0;const da=()=>TAB==="hist"&&!!$("#coRep");try{if(!da())return;if(coWeek(ws,null,true)){CO_JOB.r=setTimeout(step,16);return}renderHsub()}catch(e){hgErr("Coach: Bericht",e)}};CO_JOB.r=setTimeout(step,30)}
function coRange(ws){const a=new Date(dT(ws)),b=new Date(dT(dkShift(ws,6)));const f=(d,y)=>d.toLocaleDateString("de-DE",{day:"numeric",month:"short",...(y?{year:"numeric"}:{})});return`${f(a)} – ${f(b,b.getFullYear()!==new Date().getFullYear())}`}
function coLines(e){return`<div class="colist">${e.L.map(([k,t])=>`<div class="coline co-${k}"><span class="label">${CO_KIND[k]}</span><span>${esc(t)}</span></div>`).join("")}</div>`}
let CO_VIEW=null;
function coSheet(ws){const last=coDue()||dkShift(coWs(Date.now()),-7);CO_VIEW=ws||last;const F=coFirst();const draw=()=>{const k=CO_VIEW;const e=F?coWeek(k):null;const st=co().w[k]||{};const few=!!e&&S.history.filter(h=>hOk(h)&&nightDay(h.date)>=k&&nightDay(h.date)<dkShift(k,7)).length<(S.settings.goal||3);const recent=k>=dkShift(last,-7);
    openSheet(`<div id="coSheet"><div class="row between"><h2 style="font-size:24px">Coach-Rückblick</h2><button class="iconbtn" data-close aria-label="Schließen">${xIco}</button></div>
     <div class="mnav"><button class="iconbtn" data-cow="-1" aria-label="Vorherige Woche"${!F||k<=F?" disabled":""}>${chevL}</button><b class="mname">${coRange(k)}</b><button class="iconbtn" data-cow="1" aria-label="Nächste Woche"${k>=last?" disabled":""}>${chevR}</button></div>
     ${e?coLines(e):`<div class="empty">Für diese Woche gibt es keine Daten.</div>`}
     ${few&&recent?`<div class="row" style="flex-wrap:wrap;gap:8px;align-items:center"><span class="muted fine">Nicht bewerten, weil:</span><button class="chip" data-coo="krank" aria-pressed="${st.o==="krank"}">Krank</button><button class="chip" data-coo="urlaub" aria-pressed="${st.o==="urlaub"}">Urlaub</button></div>`:""}
     <div class="muted fine">Feste Regeln aus deinen eigenen Daten, nichts geraten. Keine medizinische Aussage.</div></div>`);
    for(const b of document.querySelectorAll("[data-cow]"))b.onclick=()=>{CO_VIEW=dkShift(CO_VIEW,7*(+b.dataset.cow));draw()};
    for(const b of document.querySelectorAll("[data-coo]"))b.onclick=()=>{const C=co();const w=C.w[k]=C.w[k]||{};const v=b.dataset.coo;if(w.o===v)delete w.o;else w.o=v;const tmp=w.L;delete w.L;delete w.tip;const n=coWeek(k);if(n){w.L=coEnc(n.L);for(const f of["tip","top","m","lk","sk","gd","oa"])if(n[f]!=null)w[f]=n[f];else delete w[f];if(!w.t)w.t=Date.now()}else if(tmp)w.L=tmp;save();draw()}};
  draw();const w=co().w[CO_VIEW];if(w&&w.L&&!w.r){w.r=true;save()}}
/* ---- Startseite: höchstens eine Hinweis-Karte ---- */
/* Vorrang (3.31, gilt für alle Hinweise der Startseite, auch bei „Coach: Aus“ – dann ohne week/res/plat):
   d2 leichte Woche vorschlagen · dl Entlastung fällig → week Rückblick (So 17 Uhr–Di, bis gelesen) → res Ergebnis einer Maßnahme
   → ab automatisches Backup gestört → bk Backup fällig → plat Plateau-Vorschlag (nur Hauptübungen).
   wait = der Rückblick wird gerade gerechnet (kein Hinweis, damit keine Karte unter dem Finger wechselt).
   d2, dl, ab und bk zeichnen ihre eigenen Karten; coHome sagt nur, wer dran ist. */
function coHome(now){if(S.session||miniOn()||!(S.profile&&S.profile.name))return null;if(d2Info().show)return{k:"d2"};if(!S.settings.deload&&S.settings.autoDeload===false&&prog().units-(prog().dlAt||0)>=21)return{k:"dl"};
  const on=coOn();if(on){const ws=coDue(now);const w=ws&&co().w[ws];if(w&&w.L&&!w.r)return{k:"week",ws,w:coDec(w)};if(ws&&!(w&&w.L)&&coJobKey(now)!==CO_JOB.k)return{k:"wait"};const r=coResult();if(r)return{k:"res",r}}
  if(AB.st&&AB.st.set&&AB.st.err)return{k:"ab"};if(bkDue())return{k:"bk"};
  if(on&&gapDays()<14&&!doneUnits().length)for(const g in CO_G){const p=coPropose(g,now);if(p)return{k:"plat",p}}return null}
const coCard=X=>!!X&&(X.k==="week"||X.k==="res"||X.k==="plat");
/* Karte nach dem Rechnen einsetzen, ohne die Startseite (und einen offenen Morgen-Check) neu zu zeichnen */
function coPut(){if(TAB!=="home")return;const X=coHome(),nc=$("#nextCard"),o=$("#coCard");if(!coCard(X)||!nc){lkHome();return}if(o)o.remove();nc.insertAdjacentHTML("afterend",coHomeHtml(X));coHomeBind(X)}
function coHomeHtml(X){if(!coCard(X))return"";
  if(X.k==="week"){const t=X.w.L.find(l=>l[0]==="tip");const g=X.w.L.find(l=>l[0]==="good")||X.w.L[0];return`<div class="card" id="coCard" data-co="week"><div class="row between"><div class="label">Coach-Rückblick</div><span class="muted fine">${coRange(X.ws)}</span></div><div style="font-size:14.5px">${t?`<b>Tipp:</b> ${esc(t[1])}`:esc(g[1])}</div><div class="row" style="gap:8px;flex-wrap:wrap"><button class="btn small" id="coOpen" style="flex:1 1 170px">Ganzer Rückblick</button><button class="btn small ghost" id="coRead" style="flex:1 1 100px">Gelesen</button></div></div>`}
  if(X.k==="res")return`<div class="card" id="coCard" data-co="res"><div class="label">Maßnahme ausgewertet</div><div style="font-size:14.5px">${esc(coResText(X.r))}</div><div class="row" style="gap:8px;flex-wrap:wrap">${coCanMore(X.r)?`<button class="btn small" id="coMore" style="flex:1 1 170px">Noch 3 Einheiten</button>`:""}<button class="btn small ghost" id="coOk" style="flex:1 1 100px">OK</button></div></div>`;
  return`<div class="card" id="coCard" data-co="plat">${coPlatHtml(X.p)}</div>`}
function coCanMore(r){return r.res==="ja"&&["range","step","setp","setm"].includes(r.m)&&!co().act[r.g]&&coSince(r.g,r.end).length===0}
function coMore(r){r.ack=true;const a={m:r.m,at:new Date().toISOString(),ref:r.ref};if(r.rr)a.rr=r.rr;co().act[r.g]=a;save()}
function coHomeBind(X){if(!coCard(X))return;if(X.k==="week"){$("#coOpen").onclick=()=>{coSheet(X.ws);renderHome()};$("#coRead").onclick=()=>{co().w[X.ws].r=true;save();renderHome()}}
  else if(X.k==="res"){$("#coOk").onclick=()=>{X.r.ack=true;save();renderHome()};const m=$("#coMore");if(m)m.onclick=()=>{coMore(X.r);renderHome();toast("Läuft 3 weitere Einheiten")}}
  else coBindPlat(X.p,y=>{renderHome();toast(y?"Angenommen für 3 Einheiten":"Abgelehnt, Plan bleibt gleich")})}
/* ---- Verlauf → Bericht: Rückblick, laufende Maßnahmen, offene Vorschläge ---- */
function coReportHtml(){if(!coOn())return"";const ws=coDue()||dkShift(coWs(Date.now()),-7);const F=coFirst();const wt=!!F&&ws>=F&&coWeek(ws,null,2);if(wt)coRepLater(ws);const e=F&&ws>=F&&!wt?coWeek(ws):null;const A=Object.keys(co().act).map(g=>coAct(g)||(co().act[g].m==="variant"?{...co().act[g],g,n:CO.hold}:null)).filter(Boolean);const P=Object.keys(CO_G).map(g=>coPropose(g)).filter(Boolean).slice(0,1);
  return`<div class="card" id="coRep"><div class="row between"><div class="label">Coach-Rückblick</div><span class="muted fine">${F&&e?coRange(ws):""}</span></div>${e?coLines(e):wt?`<div class="muted fine" id="coWait">Wird gerade zusammengestellt …</div>`:`<div class="muted fine">Der erste Rückblick kommt am Sonntag ab 17 Uhr.</div>`}${F?`<button class="btn small ghost" id="coAll">Frühere Wochen</button>`:""}
   ${A.length?`<div class="rsec" id="coActs"><div class="label">Laufende Maßnahmen</div>${A.map(a=>`<div class="row between" style="gap:10px"><span style="font-size:14px;min-width:0">${esc(coName(a.g))}: ${esc(CO_M[a.m])}${a.m==="range"?` ${a.rr[0]}–${a.rr[1]}`:a.m==="variant"?` ${esc(EX[a.to].n)}`:""}<br><span class="muted fine">${a.n>=CO.hold?"fertig, Auswertung nach der nächsten Einheit":`${a.n} von ${CO.hold} Einheiten`}</span></span><button class="btn small ghost" data-coundo="${a.g}">Zurücknehmen</button></div>`).join("")}</div>`:""}
   ${P.map(p=>`<div class="rsec" id="coOpenP">${coPlatHtml(p)}</div>`).join("")}</div>`}
function coReportBind(){const a=$("#coAll");if(a)a.onclick=()=>coSheet();for(const b of document.querySelectorAll("[data-coundo]"))b.onclick=()=>{coUndo(b.dataset.coundo);renderHsub();toast("Zurückgenommen")};
  const x=$("#coOpenP [data-coyes]");if(x){const p=coPropose(x.dataset.coyes);if(p)coBindPlat(p,y=>{renderHsub();toast(y?"Angenommen für 3 Einheiten":"Abgelehnt, Plan bleibt gleich")})}}
function coSetHtml(){return`<div class="card" id="coSetCard"><div class="row between"><div class="label">Coach</div><span class="muted fine">Rückblick · Plateau-Hilfe · Hänge-Ziel</span></div><div class="seg" role="group" aria-label="Coach"><button data-cooff="0" aria-pressed="${coOn()}">An</button><button data-cooff="1" aria-pressed="${!coOn()}">Aus</button></div><span class="muted fine">Sonntags ab 17 Uhr ein kurzer Rückblick mit einem Tipp. Änderungen am Plan nur, wenn du sie annimmst. Aus: Maßnahmen und Hänge-Ziel ruhen.</span></div>`}

/* ================= HAKEN (alles, was vorhandene Funktionen ergänzt) ================= */
const planItems0=planItems,suggest0=suggest;/* Fassung ohne Coach */
{const _s3=sanitize3;sanitize3=function(st){_s3(st);if(st.coach!=null)st.coach=coNorm(st.coach);return st}}
planItems=function(day,quick,week){return coPlan(day,quick,week,planItems0(day,quick,week))};
suggest=function(item){return coSuggest(item,suggest0(item))};
{const _of=occForP;occForP=function(ex,n){const o=_of(ex,n);const w=S.coach?coUndoSkip(ex):null;if(!w)return o;const k=_of(ex,n+CO.hold+2).filter(x=>!(coT(x.h)>w[0]&&coT(x.h)<=w[1]));return k.length?k.slice(0,n):o}}
{const _pl=plateauOf;plateauOf=function(ex){return coOn()&&coG(ex)?null:_pl(ex)}}/* eine Quelle: mit Coach nur dessen Vorschlag, Halte-Übungen wie bisher */
{const _wv=workView;workView=function(){let h=_wv();try{const ss=S.session;const it=ss.items[ss.ei];const lg=ss.log[ss.ei];if(!it||it.fin||lg.sets.some(x=>x.done))return h;const m='<div class="row" style="flex-wrap:wrap;gap:8px">';if(!h.includes(m))return h;const p=coTrainProp(ss,ss.ei);
    if(p)return h.replace(m,()=>`<div class="card plat" id="platCard">${coPlatHtml(p,"train")}</div>`+m);const g=it.co&&it.adapted?Object.keys(co().act).find(k=>co().act[k].to===it.ex):coG(it.ex);const a=coAct(g);
    if(a&&!ss.deload&&["range","variant","setp","setm","sleep"].includes(a.m)&&(it.co||a.m==="sleep"))h=h.replace(m,()=>`<div class="hint" id="coHint"><b>Maßnahme, Einheit ${a.n+1} von ${CO.hold}:</b> ${esc(CO_M[a.m])}${a.m==="range"?` (${a.rr[0]}–${a.rr[1]})`:""}.</div>`+m)}catch(e){hgErr("Coach: Training",e)}return h}}
{const _bw=bindWork;bindWork=function(){_bw();const y=$("#platCard [data-coyes]");if(!y)return;const ss=S.session;const i=ss.ei;const p=coPropose(y.dataset.coyes);if(!p)return;coBindPlat(p,ok=>{const now=ok&&coApplyNow(ss,i,p);renderTrain();toast(!ok?"Abgelehnt, Plan bleibt gleich":now?"Angenommen, gilt ab jetzt":"Angenommen ab nächster Einheit")})}}
let CO_X;/* Entscheidung für diesen Zeichen-Durchgang (undefined = außerhalb) */
{const _bh=bkHomeHtml;bkHomeHtml=function(){const X=CO_X===undefined?coHome():CO_X;return X&&(X.k==="ab"||X.k==="bk")?_bh():""}}
{const _rh=renderHome;renderHome=function(){CO_X=null;try{coSync();CO_X=coHome()}catch(e){hgErr("Coach: Startseite",e)}const X=CO_X;try{_rh()}finally{CO_X=undefined}
  try{const nc=$("#nextCard");if(coCard(X)&&nc){nc.insertAdjacentHTML("afterend",coHomeHtml(X));coHomeBind(X)}}catch(e){hgErr("Coach: Karte",e)}coLater()};RENDER.home=renderHome}
{const _sv=save;save=function(){CO_SV++;_sv()}}
/* Widget-Text (Dauer) nach Annehmen/Zurücknehmen neu bilden */
{const _w=wgNext;let k="";wgNext=function(){const n=S.coach?JSON.stringify([co().act,co().off,S.history.length]):"";if(n!==k){k=n;WG.nk=null}return _w()}}
{const _rv=repView;repView=function(){let c="";try{c=coReportHtml()}catch(e){hgErr("Coach: Bericht",e)}return c+_rv()}}
{const _br=bindRep;bindRep=function(){_br();coReportBind()}}
{const _rs=renderSet;renderSet=function(){_rs();const a=$("#goalSetCard")||$("#dlySetCard");if(!a)return;a.insertAdjacentHTML("afterend",coSetHtml());for(const b of document.querySelectorAll("[data-cooff]"))b.onclick=()=>{if(b.dataset.cooff==="1")co().off=true;else delete co().off;save();renderSet()}};RENDER.set=renderSet}
/* Hänge-Ziel im vorhandenen Griffkraft-Block */
{const _hs=hangState;hangState=function(){const st=_hs();const g=hgoState();return g?{...st,stage:g.stage,sec:g.sec,ev:["plus","test"].includes(g.ev)?"plus":g.ev}:st}}
{const _hm=hangMix;hangMix=function(day,items){const out=_hm(day,items);if(day!=="B"||out===items)return out;const g=hgoState();if(!g)return out;if(g.paused)return items;return out.map(x=>x.blk==="hang"?{...x,ex:g.ex,sets:g.sets,lo:g.sec,hi:g.sec,stage:g.stage}:x)}}
{const _hw=hangWhy;hangWhy=function(it){return hgo()?hgoWhy():_hw(it)}}
{const _hl=hgHoldLabel;hgHoldLabel=function(k){const g=HG_KEYS.includes(k)?hgoState():null;return g&&g.ex===k?`${g.sets} × ${g.sec} s`:_hl(k)}}
{const _hc=hgHomeCard;hgHomeCard=function(){const h=_hc();const g=h&&hgoState();if(!g)return h;return h.replace(/<div><b class="ytitle">[\s\S]*?<\/div><\/div>/,()=>`<div id="hgoHome"><b class="ytitle">Hänge-Ziel ${g.goal} s${g.paused?" · pausiert":` · Stufe ${g.i+1}`}</b><div class="pbar" style="margin:6px 0"><span style="width:${Math.min(100,Math.round((g.best||0)/g.goal*100))}%"></span></div><div class="muted" style="font-size:13px">${g.best!=null?`Bestwert ${g.best} s. `:""}${g.paused?"Hängen fällt am Zieh-Tag weg.":`Am Zieh-Tag: ${hgoTxt(HGO[g.i])}`}</div></div>`)}}
{const _hp=hgPlanSheet;hgPlanSheet=function(){_hp();const box=hgoSheetHtml();if(!box)return;const w=$("#sheet .hgst");if(w)w.insertAdjacentHTML("beforebegin",box);if(hgo()){for(const e of [...document.querySelectorAll("#sheet [data-hgst]")])e.remove();const p=$("#sheet p.muted");if(p)p.textContent="Der Block kommt am Zieh-Tag nach den Hauptübungen. Die Zeit richtet sich nach deinem Hänge-Ziel."}hgoBind(()=>{if(TAB==="home")renderHome();hgPlanSheet()})}}
{const _gc=goalCard;goalCard=function(where){const h=_gc(where);const r=hgoRow();if(!r)return h;return where==="rep"?h.replace(/<button class="btn small ghost" id="repGoalBtn">/,m=>r+m):h.replace(/(<button class="btn small ghost" id="goalBtn">[^<]*<\/button><\/div>)/,m=>m+r)}}
function coachBoot(){const before=JSON.stringify(S.coach===undefined?null:S.coach);if(S.coach===undefined)return;const c=coNorm(S.coach);if(JSON.stringify(c)!==before){S.coach=c;save()}}
