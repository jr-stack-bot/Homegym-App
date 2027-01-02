/* ================= 3.28 · WIDGET · LEICHTE WOCHE BEI BEDARF · KRAFTZIELE · MONATSBERICHT ALS BILD · FOTOS · ABEND-HINWEIS · KALENDER (@ Joschy) =================
   Homegym 3.28 @ Joschy. Wird von tools/build_html.py an der Stelle des Markers PLUS in app.html eingesetzt (nach DAILY, vor BOOT).

   Daten: S.plus = {v:1, goals:{bench,deadlift,squat,ohp: 1RM-Ziel in kg}, d2:{no,yes: "JJJJ-MM-TT"}, cal:{days:[1–7]|null, t:"HH:MM", wk:4|12}, wg:{e,s}}
     goals  D3 Kraftziele je Hauptübung (geschätztes 1RM nach Epley)
     d2     D2 letzte Entscheidung zum Vorschlag „leichte Woche bei Bedarf“ (abgelehnt / angenommen)
     cal    D7 Kalender-Export: Wochentage (1 = Mo), Uhrzeit, Zeitraum in Wochen; days null = aus „Trainings pro Woche“
     wg     D1 Widget: e = Kennung der Warteliste im Widget, s = letzte übernommene Tipp-Nummer. Gehört zum Gerät:
            nicht in der Backup-Datei, beim Einspielen eines Backups bleibt der Wert des Geräts (sonst doppelt/verloren gezählt).
   plusNorm ist tolerant und idempotent (Start und Backup); fehlt das Feld (3.26/3.27), gelten die Standardwerte. 3.27 lässt das Feld beim Lesen unberührt.
   Fotos (D5) liegen nicht in S: nativ im App-Speicher (noBackupFilesDir/fotos), im Browser in IndexedDB „homegym-fotos“ – nie im Backup oder Export. */
const PLUS_LIFTS=["bench","deadlift","squat","ohp"];
const UI_FOLD=["ex","y","hg","kf"];/* 3.29: dauerhaft aufgeklappte Bereiche der Startseite (S.plus.open) */
const PLUS_CAL_DEF={t:"17:30",wk:4};
function plusNorm(p){const obj=v=>!!v&&typeof v==="object"&&!Array.isArray(v);const o={v:1,goals:{},d2:{},cal:{days:null,t:PLUS_CAL_DEF.t,wk:PLUS_CAL_DEF.wk}};if(!obj(p))return o;
  if(obj(p.goals))for(const k of PLUS_LIFTS){const v=p.goals[k];if(typeof v==="number"&&isFinite(v)&&v>=20&&v<=500)o.goals[k]=Math.round(v*2)/2}
  if(obj(p.d2))for(const f of["no","yes"])if(validDk(p.d2[f]))o.d2[f]=p.d2[f];
  if(obj(p.cal)){const c=p.cal;if(Array.isArray(c.days)){const d=[...new Set(c.days.filter(x=>Number.isInteger(x)&&x>=1&&x<=7))].sort((a,b)=>a-b);if(d.length)o.cal.days=d}
    if(TIMERE.test(String(c.t)))o.cal.t=String(c.t);if(c.wk===12||c.wk===4)o.cal.wk=c.wk}
  if(obj(p.open)){const q={};for(const k of UI_FOLD)if(p.open[k]===true)q[k]=true;if(Object.keys(q).length)o.open=q}/* 3.29 */
  if(obj(p.wg)&&/^[0-9a-f]{1,32}$/.test(String(p.wg.e))&&Number.isInteger(p.wg.s)&&p.wg.s>=0)o.wg={e:String(p.wg.e),s:p.wg.s};
  return o}
function plus(){if(!S.plus||S.plus.v!==1||!S.plus.goals||!S.plus.d2||!S.plus.cal)S.plus=plusNorm(S.plus);return S.plus}
/* Backup: tolerant einlesen, wg gehört zum Gerät (siehe oben) */
{const _s3=sanitize3;sanitize3=function(st){_s3(st);st.plus=plusNorm(st.plus);delete st.plus.wg;return st}}
{const _bt=backupText;backupText=function(){const t=_bt();try{const d=JSON.parse(t);if(d&&d.state&&d.state.plus&&typeof d.state.plus==="object")delete d.state.plus.wg;return JSON.stringify(d)}catch(e){return t}}}
{const _ab=applyBackup;applyBackup=function(st){try{st.plus=plusNorm(st.plus);const w=S&&S.plus&&S.plus.wg;if(w)st.plus.wg={e:w.e,s:w.s};else delete st.plus.wg}catch(e){}return _ab(st)}}

/* ================= D1 · Startbildschirm-Widget (Datenaustausch mit Android, siehe WidgetProvider.java) ================= */
function wgNat(){try{const A=window.Android;return A&&typeof A.widgetPull==="function"&&typeof A.widgetPush==="function"?A:null}catch(e){return null}}
const WG={last:"",t:null,nk:"",nv:null};
/* offene Entwürfe des Morgen-Checks (Startseite und Blatt): Gläser aus dem Widget kommen auch dort an, damit „Speichern“ sie nicht überschreibt */
const DLY_DRAFTS=[];let DLY_FORM=null;
{const _dd=dlyDraft;dlyDraft=function(dk){const d=_dd(dk);DLY_DRAFTS.push(d);if(DLY_DRAFTS.length>6)DLY_DRAFTS.shift();return d}}
{const _fb=dlyFormBind;dlyFormBind=function(root,d,sheet,after){DLY_FORM={root,d,sheet,after};return _fb(root,d,sheet,after)}}
/* Übernimmt neue Widget-Tipps (s > S.plus.wg.s, gleiche Kennung) in S.daily. Rückgabe: Anzahl übernommener Gläser. Speichert nicht selbst. */
function wgApply(res){const P=plus();const e=String(res&&res.e||"");if(!/^[0-9a-f]{1,32}$/.test(e))return 0;
  const prev=P.wg&&P.wg.e===e?P.wg.s:0;let top=prev,n=0;const touched=new Set();
  const ev=(Array.isArray(res.ev)?res.ev:[]).filter(x=>x&&Number.isInteger(x.s)&&x.s>0&&validDk(x.d)&&Number.isInteger(x.n)&&x.n>0&&x.n<=10).sort((a,b)=>a.s-b.s);
  for(const x of ev){if(x.s<=top)continue;top=x.s;const cur=(dlyDay(x.d)||{}).wa||0;const nv=Math.min(30,cur+x.n);if(nv>cur){dlyPut(x.d,{wa:nv});n+=nv-cur;touched.add(x.d);
      for(const d of DLY_DRAFTS)if(d&&d.dk===x.d)d.wa=Math.min(30,(d.wa||0)+(nv-cur))}}
  P.wg={e,s:top};return n}
function wgSync(){const A=wgNat();if(!A)return 0;let res=null;try{res=JSON.parse(A.widgetPull())}catch(e){hgErr("Widget lesen",e);return 0}
  const before=JSON.stringify(plus().wg||null);const n=wgApply(res);
  if(JSON.stringify(plus().wg)!==before){save();
    if(n>0){const f=DLY_FORM;if(f&&f.root&&document.contains(f.root)&&f.d&&f.root.id==="dlySheet"){f.root.innerHTML=dlyFormHtml(f.d,f.sheet);for(const b of f.root.querySelectorAll("[data-close]"))b.onclick=closeSheet;dlyFormBind(f.root,f.d,f.sheet,f.after)}
      if(TAB==="home")renderHome();else if(TAB==="hist"&&HSUB==="alltag")renderHsub();toast(n===1?"+1 Glas aus dem Widget":`+${n} Gläser aus dem Widget`)}}
  wgPush(true);return n}
/* Kurzname der Hauptübung eines Tages: aus dem Plan-Namen („Drücken · Pause-Bankdrücken“ → „Pause-Bankdrücken“, „schwer“ entfällt);
   wurde die Hauptübung wegen der Geräte ersetzt, der Name der Ersatzübung */
function mainName(day,week,it){const dd=dayDef(week,day);const plan=(dd.items[0]||[])[0];if(it&&EX[it.ex]&&it.ex!==plan)return EX[it.ex].n;return dd.name.split(" · ").pop().replace(/ schwer$/,"")}
/* nächste Einheit wie auf der Startseite (Name der Hauptübung nach Geräten angepasst) */
function wgNext(){const p=prog();const ss=S.session;const cw=ss?(ss.week||1):p.block;const rem=DAYS.filter(k=>!p.done.includes(k));
  const k=ss?ss.plan:(S.pick&&rem.includes(S.pick.day)?S.pick.day:rem[0]||"A");const key=[k,cw,!!ss,myGear().join(","),p.cycle,S.settings.autoDeload!==false,!!S.settings.deload,paceKey()].join("|");
  if(WG.nk!==key){let main="";try{const it=ss&&ss.items&&ss.items[0]?ss.items[0]:planItems(k,false,cw)[0];main=mainName(k,cw,it)}catch(e){main=""}
    const light=dlOn(cw);WG.nv={next:`${ss?"Läuft":"Nächste"}: ${k} · ${main||dayDef(cw,k).name}`,sub:`Block ${cw} von 4${light?" · leicht (60 %)":""} · ca. ${estDisp(k,false,cw).m} Min.`};WG.nk=key}
  return WG.nv}
function wgState(){const dk=todayKey();const e=dlyDay(dk)||{};const a=ampel(e,dk);const w=plus().wg;const n=S.profile&&S.profile.name?wgNext():{next:"Homegym einrichten",sub:""};
  return{d:dk,wa:e.wa||0,goal:glassGoal(dk),goal0:dlyCfg().glass,amp:a?a.l:"n",next:n.next,sub:n.sub,e:w?w.e:"",ack:w?w.s:0}}
function wgPush(force){const A=wgNat();if(!A)return null;let st;try{st=JSON.stringify(wgState())}catch(e){hgErr("Widget-Stand",e);return null}if(!force&&st===WG.last)return null;WG.last=st;try{A.widgetPush(st)}catch(e){hgErr("Widget aktualisieren",e)}return st}
window.hgWidgetSync=function(){try{return wgSync()}catch(e){return 0}};
{const _sv=save;save=function(){_sv();if(wgNat()){clearTimeout(WG.t);WG.t=setTimeout(()=>{try{wgPush(false)}catch(e){}},400)}}}
{const _r=window.appResume;window.appResume=function(){if(_r)_r();try{wgSync()}catch(e){hgErr("Widget-Abgleich",e)}}}

/* ================= D2 · Leichte Woche bei Bedarf ================= */
/* Vorschlag, wenn in den letzten 7 Tagen (heute eingeschlossen) 3 rote Ampel-Tage oder 2 Einheiten „hart & Ziel verfehlt“ waren.
   „hart & Ziel verfehlt“ = Hauptübung der Einheit (erste Übung) beim letzten Satz als hart bewertet und mindestens ein Satz unter dem Ziel
   (Ziel aus log.z, ab 3.26; ältere Einträge: hart allein, denn hart heißt „unter dem Ziel oder Technik brach ein“). Kurz, leicht und Wiedereinstieg zählen nicht.
   Nicht direkt vor oder nach Block 4: nicht in Block 3 und 4 (wenn „Woche 4 leicht“ an ist) und nicht innerhalb von 7 Tagen nach einer leichten Einheit.
   Annehmen = Entlastung von Hand (3 Einheiten mit ca. 60 %, wie bisher). Ablehnen = 7 Tage Ruhe; nach dem Annehmen 14 Tage kein neuer Vorschlag. */
const D2R={days:7,red:3,hard:2,rest:7,restYes:14};
function d2Hard(h){if(!h||h.quick||h.deload||h.lite||h.reentry||!Array.isArray(h.log))return false;const l=h.log.find(l=>l&&EX[l.ex]&&Array.isArray(l.sets));if(!l||l.eff!=="hard")return false;
  const z=Array.isArray(l.z)&&l.z.length===2?l.z:null;const done=l.sets.filter(s=>s&&s.done!==false);return!z||!done.length||done.some(s=>+s.r<z[0])}
function d2Info(now){now=now||Date.now();const dk=dkey(now);const from=dkShift(dk,-(D2R.days-1));const D=dly().days;const P=plus();
  const red=[];for(let i=0;i<D2R.days;i++){const k=dkShift(dk,-i);const a=ampel(D[k],k);if(a&&a.l==="r")red.push(k)}
  const hard=[];let lastLight=null;for(const h of S.history){if(!hOk(h))continue;const k=dkey(h.date);if(h.deload||h.lite){if(!lastLight||k>lastLight)lastLight=k}if(k>=from&&k<=dk&&d2Hard(h))hard.push(k)}
  const trig=red.length>=D2R.red||hard.length>=D2R.hard;const p=prog();const auto=S.settings.autoDeload!==false;let block=null;
  if(S.session)block="Training läuft";else if(S.settings.deload)block="Entlastung läuft schon";else if(auto&&(p.block===3||p.block===4))block=p.block===4?"Block 4 ist schon leicht":"Block 4 (leicht) kommt als Nächstes";
  else if(lastLight&&lastLight>=dkShift(dk,-(D2R.rest-1)))block="gerade erst leicht trainiert";else if(P.d2.no&&P.d2.no>=dkShift(dk,-(D2R.rest-1)))block="abgelehnt";else if(P.d2.yes&&P.d2.yes>=dkShift(dk,-(D2R.restYes-1)))block="angenommen";
  const why=[red.length>=D2R.red?`${red.length} rote Ampel-Tage`:"",hard.length>=D2R.hard?`${hard.length} Einheiten hart & Ziel verfehlt`:""].filter(Boolean);
  return{trig,show:trig&&!block,block,red,hard,why}}
function d2Card(){const I=d2Info();if(!I.show)return"";
  return`<div class="card" id="d2Card"><div class="row between"><div class="label">Leichte Woche vorschlagen?</div><span class="tag">Du entscheidest</span></div>
   <p class="muted" style="margin:0;font-size:13.5px">In den letzten 7 Tagen: <b style="color:var(--fg)">${esc(I.why.join(" und "))}</b>. Vorschlag: die nächsten 3 Einheiten mit etwa 60 % Gewicht, gleiche Übungen, Sätze bis zum Muskelversagen wie immer.</p>
   <div class="row" style="gap:8px;flex-wrap:wrap"><button class="btn primary" id="d2Yes" style="flex:1 1 200px">Ja, leichte Woche</button><button class="btn ghost" id="d2No" style="flex:1 1 120px">Nein, normal</button></div></div>`}
function d2Bind(){const y=$("#d2Yes"),n=$("#d2No");const dk=todayKey();
  if(y)y.onclick=()=>{setDeload(true);plus().d2={yes:dk};save();renderHome();toast("Leichte Woche: die nächsten 3 Einheiten mit ca. 60 %")};
  if(n)n.onclick=()=>{plus().d2={no:dk};save();renderHome();toast("Normal weiter – der Vorschlag ruht 7 Tage")}}
{const _rh=renderHome;renderHome=function(){_rh();try{const nc=$("#nextCard");const h=d2Card();if(nc&&h){nc.insertAdjacentHTML("afterend",h)/* 3.31: unter der nächsten Einheit wie jeder Hinweis, Start-Knopf bleibt frei */;d2Bind()}}catch(e){hgErr("Karte „Leichte Woche“",e)}if(wgNat())try{wgPush(false)}catch(e){}};RENDER.home=renderHome}

/* ================= D3 · Kraftziele je Hauptübung (geschätztes 1RM nach Epley) ================= */
/* Verlauf: bester geschätzter 1RM-Wert je Woche (ohne leichte Woche/Entlastung/Ampel-leichter, die liegen bewusst bei 60–80 %).
   Prognose: lineare Regression über die Wochenwerte der letzten 12 Wochen (mind. 3 Wochen, über ≥ 21 Tage); nur bei Anstieg ≥ 0,1 kg/Woche.
   Aktueller Wert = bester Wochenwert der letzten 4 Wochen (sonst der letzte). Ein Richtwert, kein Maximaltest. */
let GOAL_SEL=null;
function goalPts(k){const W={};for(const h of S.history){if(!hOk(h)||h.deload||h.lite)continue;const ws=weekStart(new Date(h.date)).getTime();
    for(const l of h.log)if(l&&l.ex===k&&Array.isArray(l.sets))for(const s of l.sets){const v=rmOf(k,s);if(v!=null&&!(W[ws]>=v))W[ws]=v}}
  return Object.keys(W).map(Number).sort((a,b)=>a-b).map(ws=>({t:ws+3.5*DAYMS,v:Math.round(W[ws]*10)/10}))}
function goalInfo(k,now){now=now||Date.now();const pts=goalPts(k);const goal=plus().goals[k]||null;if(!pts.length)return{k,pts,goal,cur:null};
  const r4=pts.filter(p=>p.t>=now-28*DAYMS);const cur=r4.length?Math.max(...r4.map(p=>p.v)):pts[pts.length-1].v;
  const F=pts.filter(p=>p.t>=now-84*DAYMS);let slope=null,eta=null,why="";
  if(F.length>=3&&F[F.length-1].t-F[0].t>=21*DAYMS){const mx=avg(F.map(p=>p.t)),my=avg(F.map(p=>p.v));let a=0,b=0;for(const p of F){a+=(p.t-mx)*(p.v-my);b+=(p.t-mx)**2}slope=b?a/b*7*DAYMS:0}
  else why=`Prognose ab 3 Trainingswochen mit dieser Übung (bisher ${F.length} in den letzten 12 Wochen).`;
  if(goal!=null){if(cur>=goal)why="Ziel erreicht.";else if(slope!=null){if(slope<.1)why="Derzeit kein klarer Anstieg – keine Prognose.";else{const wk=(goal-cur)/slope;eta=wk<=104?now+wk*7*DAYMS:null;if(!eta)why="Bei diesem Tempo über 2 Jahre."}}}
  return{k,pts,goal,cur,slope,eta,why,pct:goal?Math.min(100,Math.round(cur/goal*100)):null}}
const fMonY=t=>new Date(t).toLocaleDateString("de-DE",{month:"long",year:"numeric"});
function goalRow(I){const e=EX[I.k];if(!I.goal)return`<div class="rrow" data-goal="${I.k}"><span>${esc(e.n)}</span><span class="muted fine">${I.cur!=null?f1(I.cur)+" kg · ":""}kein Ziel</span></div>`;
  return`<div class="goalrow" data-goal="${I.k}"><div class="row between"><span>${esc(e.n)}</span><span class="num">${I.cur!=null?f1(I.cur):"–"} → ${f1(I.goal)} kg</span></div>
   <div class="pbar"><span style="width:${I.pct||0}%"></span></div>
   <div class="muted fine">${I.cur==null?"Noch kein Wert – nach dem ersten Satz mit 1–12 Wiederholungen.":I.eta?`Prognose: etwa ${fMonY(I.eta)} (KW ${isoWeek(I.eta)}) bei +${f1(I.slope)} kg pro Woche`:esc(I.why)}${I.cur!=null&&I.goal>I.cur?` · noch ${f1(I.goal-I.cur)} kg`:""}</div></div>`}
function goalCard(where){const any=PLUS_LIFTS.some(k=>plus().goals[k]);const L=PLUS_LIFTS.map(k=>goalInfo(k));const shown=L.filter(I=>I.goal||I.cur!=null);
  if(where==="rep")return any?`<div class="rsec" id="repGoals"><div class="label">Kraftziele · 1RM geschätzt</div>${L.filter(I=>I.goal).map(goalRow).join("")}<button class="btn small ghost" id="repGoalBtn">Ziele ändern</button></div>`
    :`<div class="rsec" id="repGoals"><div class="label">Kraftziele</div><div class="muted fine">Noch keine Kraftziele. Zum Beispiel „Bankdrücken 1RM 90 kg“ – mit Verlauf und Prognose.</div><button class="btn small ghost" id="repGoalBtn">Ziele setzen</button></div>`;
  const sel=GOAL_SEL&&plus().goals[GOAL_SEL]?GOAL_SEL:PLUS_LIFTS.find(k=>plus().goals[k]&&goalPts(k).length);GOAL_SEL=sel||null;
  return`<div class="card" id="goalCard"><div class="row between"><div class="label">Kraftziele</div><button class="btn small ghost" id="goalBtn">${any?"Ziele ändern":"Ziele setzen"}</button></div>
   ${shown.length||any?L.filter(I=>I.goal||I.cur!=null).map(goalRow).join(""):`<div class="muted fine">Noch keine Werte. Sobald du Bankdrücken, Kreuzheben, Kniebeuge oder Schulterdrücken mit Gewicht trainiert hast, kannst du hier ein 1RM-Ziel setzen.</div>`}
   ${sel?`<div class="row" style="flex-wrap:wrap;gap:6px">${PLUS_LIFTS.filter(k=>plus().goals[k]&&goalPts(k).length).map(k=>`<button class="chip" data-gsel="${k}" aria-pressed="${k===sel}">${esc(EX[k].n)}</button>`).join("")}</div>
   <canvas id="goalChart" class="tchart" aria-label="Geschätzte Maximalkraft je Woche mit Ziel und Prognose"></canvas>`:""}
   <div class="muted fine">Geschätztes 1RM nach Epley (bester Satz der Woche, ohne leichte Einheiten). Prognose: Trend der letzten 12 Wochen, ein Richtwert – kein Versprechen und kein Maximaltest.</div></div>`}
function goalChart(c,k){const I=goalInfo(k);const dpr=Math.min(devicePixelRatio||1,2),W=c.clientWidth,Hh=c.clientHeight;if(!W||!Hh)return;c.width=Math.round(W*dpr);c.height=Math.round(Hh*dpr);
  const x=c.getContext("2d");x.setTransform(dpr,0,0,dpr,0,0);x.clearRect(0,0,W,Hh);const ff=getComputedStyle(document.body).fontFamily;const pts=I.pts;if(!pts.length)return;
  const tA=pts[0].t,tB=Math.max(pts[pts.length-1].t,I.eta||0,tA+7*DAYMS);let lo=Math.min(...pts.map(p=>p.v)),hi=Math.max(...pts.map(p=>p.v),I.goal||0);const pad=Math.max(2,(hi-lo)*.12);lo-=pad;hi+=pad;
  x.font="12px "+ff;const L0=Math.ceil(Math.max(...[0,1,2,3].map(g=>x.measureText(f1(lo+(hi-lo)*g/3)).width)))+10/* 3.32: breiteste der vier Beschriftungen */,R0=12,T0=12,B0=20;const X=t=>L0+(W-L0-R0)*(t-tA)/Math.max(1,tB-tA),Y=v=>T0+(Hh-T0-B0)*(1-(v-lo)/(hi-lo));
  x.strokeStyle=CSS["--line"];x.fillStyle=CSS["--faint"];x.textAlign="right";for(let g=0;g<=3;g++){const v=lo+(hi-lo)*g/3,y=Y(v);x.beginPath();x.moveTo(L0,y);x.lineTo(W-R0,y);x.stroke();x.fillText(f1(v),L0-6,y+4)}
  x.fillStyle=CSS["--muted"];x.textAlign="left";x.fillText(fDs(tA),L0,Hh-5);x.textAlign="right";x.fillText(fDs(tB),W-R0,Hh-5);
  if(I.goal){const y=Y(I.goal);x.setLineDash([6,5]);x.strokeStyle=CSS["--warn"];x.lineWidth=1.6;x.beginPath();x.moveTo(L0,y);x.lineTo(W-R0,y);x.stroke();x.setLineDash([]);x.fillStyle=CSS["--warn"];
    /* 3.34: Beschriftung dorthin, wo die Kurve nicht durch die Schrift läuft: links oder rechts, über oder unter der Linie */
    const T="Ziel "+f1(I.goal)+" kg",tw=x.measureText(T).width+8,PX=pts.map(p=>[X(p.t),Y(p.v)]);const cy=q=>{for(let i=1;i<PX.length;i++)if(q>=PX[i-1][0]&&q<=PX[i][0])return PX[i-1][1]+(PX[i][1]-PX[i-1][1])*(q-PX[i-1][0])/Math.max(.01,PX[i][0]-PX[i-1][0]);return null};
    const hit=(a,t,u)=>{for(let q=a;q<=a+tw;q+=3){const v=cy(q);if(v!=null&&v>t-3&&v<u+3)return true}return false};
    const S4=[[L0,y-17,y-3],[W-R0-tw,y-17,y-3],[L0,y+4,y+17],[W-R0-tw,y+4,y+17]].filter(s=>s[1]>=0&&s[2]<=Hh-B0);const s=S4.find(s=>!hit(...s))||S4[0]||[L0,y-17,y-3];x.textAlign="left";x.fillText(T,s[0]+4,s[2]-2)}
  x.beginPath();pts.forEach((p,i)=>i?x.lineTo(X(p.t),Y(p.v)):x.moveTo(X(p.t),Y(p.v)));x.strokeStyle=CSS["--accent"];x.lineWidth=2.2;x.stroke();for(const p of pts){x.beginPath();x.arc(X(p.t),Y(p.v),2.6,0,7);x.fillStyle=CSS["--accent"];x.fill()}
  if(I.eta&&I.goal){const lp=pts[pts.length-1];x.setLineDash([3,4]);x.strokeStyle=CSS["--muted"];x.lineWidth=1.6;x.beginPath();x.moveTo(X(lp.t),Y(I.cur));x.lineTo(X(I.eta),Y(I.goal));x.stroke();x.setLineDash([])}}
function openGoals(after){const G={...plus().goals};const draw=()=>{openSheet(`<div class="row between"><h2 style="font-size:24px">Kraftziele</h2><button class="iconbtn" data-close aria-label="Schließen">${xIco}</button></div>
   <p class="muted" style="margin:0;font-size:13.5px">Ziel = geschätztes 1RM (Epley). Schritte von 2,5 kg. „Aus“ entfernt das Ziel.</p>
   ${PLUS_LIFTS.map(k=>{const I=goalInfo(k);const v=G[k];return`<div class="field" data-gl="${k}"><div class="row between"><span class="label">${esc(EX[k].n)}</span><span class="muted fine">${I.cur!=null?"jetzt ca. "+f1(I.cur)+" kg":"noch kein Wert"}</span></div>
     ${v?`<div class="stepper"><div class="ctl"><button type="button" data-gs="${k}" data-d="-1" aria-label="weniger">−</button><span class="val" id="gv_${k}">${f1(v)}<small style="font-size:16px"> kg</small></span><button type="button" data-gs="${k}" data-d="1" aria-label="mehr">+</button></div></div><button type="button" class="linkbtn" data-goff="${k}">Aus</button>`
       :`<button type="button" class="btn small ghost" data-gon="${k}">Ziel setzen${I.cur!=null?` (Vorschlag ${f1(Math.ceil(I.cur*1.1/2.5)*2.5)} kg)`:""}</button>`}</div>`}).join("")}
   <button class="btn primary block" id="goalSave">Speichern</button>`);
    for(const b of document.querySelectorAll("[data-gs]"))b.onclick=()=>{const k=b.dataset.gs;G[k]=Math.max(20,Math.min(500,(G[k]||0)+2.5*(+b.dataset.d)));draw()};
    for(const b of document.querySelectorAll("[data-goff]"))b.onclick=()=>{delete G[b.dataset.goff];draw()};
    for(const b of document.querySelectorAll("[data-gon]"))b.onclick=()=>{const k=b.dataset.gon;const I=goalInfo(k);G[k]=I.cur!=null?Math.max(20,Math.ceil(I.cur*1.1/2.5)*2.5):(k==="bench"||k==="ohp"?(k==="ohp"?50:80):100);draw()};
    $("#goalSave").onclick=()=>{plus().goals=plusNorm({goals:G}).goals;save();closeSheet();toast("Kraftziele gespeichert");if(after)after()}};draw()}
{const _kv=kraftView;kraftView=function(){const h=_kv();const g=goalCard("kraft");
    /* nach der Maximalkraft-Karte einsetzen */const m=h.match(/<div class="card" id="rmCard">[\s\S]*?<\/canvas>[\s\S]*?<\/div><\/div>|<div class="card" id="rmCard">[\s\S]*?id="rmEmpty"[\s\S]*?<\/div><\/div>/);
    return m?h.replace(m[0],m[0]+g):g+h}}
{const _bk=bindKraft;bindKraft=function(){_bk();const b=$("#goalBtn");if(b)b.onclick=()=>openGoals(renderHsub);for(const c of document.querySelectorAll("[data-gsel]"))c.onclick=()=>{GOAL_SEL=c.dataset.gsel;renderHsub()}}}
{const _hr=histRedraw;histRedraw=function(){_hr();const c=$("#goalChart");if(c&&GOAL_SEL)goalChart(c,GOAL_SEL)}}

/* ================= D4 · Monatsbericht als Bild (PNG) zum Teilen ================= */
/* Gleiche Zahlen wie der Bericht (repData) plus Alltag (Schlaf, Energie, Wasser) und Kraftziele. Teilen über das Android-Teilen-Menü (wie der Export),
   sonst Download. Ohne Namen, mit „@ Joschy“. 1080 px breit, Höhe je nach Inhalt. */
function repDaily(mk){const D=dly().days;const ks=Object.keys(D).filter(k=>k.slice(0,7)===mk).sort();const full=ks.filter(k=>dlyFull(D[k]));
  const wa=ks.filter(k=>D[k].wa!=null);return{n:full.length,sl:avg(full.map(k=>D[k].sl)),en:avg(full.map(k=>D[k].en)),mk:avg(full.map(k=>D[k].mk)),wHit:wa.filter(k=>D[k].wa>=glassGoal(k)).length,wN:wa.length,
    days:(()=>{const[y,m]=mk.split("-").map(Number);const n=new Date(y,m,0).getDate();const o=[];for(let d=1;d<=n;d++){const k=mk+"-"+String(d).padStart(2,"0");o.push({k,e:D[k]||null})}return o})()}}
function repPng(mk){const R=repData(mk);const Y=repDaily(mk);const[yN,mN]=mk.split("-").map(Number);const mon=new Date(yN,mN-1,1).toLocaleDateString("de-DE",{month:"long",year:"numeric"});
  const W=1080;const c=document.createElement("canvas");const H0=2400;c.width=W;c.height=H0;const x=c.getContext("2d");
  const C={bg:"#03060b",card:"#0c1a28",line:"rgba(80,200,255,.22)",fg:"#e6f6ff",mu:"#7ea3b8",fa:"#466476",ac:"#3ee6ff",g:"#3ee6a0",y:"#f5b72e",r:"#d9776b",gold:"#f5b72e"};
  const F=(w,s,f)=>`${w} ${s}px ${f==="d"?"Orbitron, sans-serif":"'Instrument Sans', sans-serif"}`;
  x.fillStyle=C.bg;x.fillRect(0,0,W,H0);const P=56;let y=70;
  const card=(h)=>{x.fillStyle=C.card;x.strokeStyle=C.line;x.lineWidth=2;const r=22;x.beginPath();x.roundRect?x.roundRect(P-16,y,W-2*P+32,h,r):x.rect(P-16,y,W-2*P+32,h);x.fill();x.stroke()};
  const label=(t,ly)=>{x.font=F(600,24);x.fillStyle="#7fb3c6";x.letterSpacing="3px";x.fillText(t.toUpperCase(),P,ly);x.letterSpacing="0px"};
  x.font=F(700,30,"d");x.fillStyle="#7fb3c6";x.fillText("HOMEGYM",P,y);x.textAlign="right";x.font=F(600,26);x.fillStyle=C.gold;x.fillText("@ Joschy",W-P,y);x.textAlign="left";y+=64;
  x.font=F(800,58,"d");x.fillStyle=C.fg;x.fillText("Monatsbericht",P,y);y+=52;x.font=F(600,36);x.fillStyle=C.ac;x.fillText(mon,P,y);y+=40;
  /* Kennzahlen */
  const k4=[[String(R.ms.length),"Einheiten"+(R.q?` · ${R.q} kurz`:"")],[fDur(R.dur),"Trainingszeit"],[f1(R.vol/1000)+" t","Volumen"],[String(R.sets),"Sätze"]];
  card(250);const cw=(W-2*P)/2;k4.forEach((k,i)=>{const cx=P+(i%2)*cw,cy=y+80+Math.floor(i/2)*110;x.font=F(700,46,"d");x.fillStyle=C.fg;x.fillText(k[0],cx,cy);x.font=F(400,24);x.fillStyle=C.mu;x.fillText(k[1],cx,cy+36)});y+=280;
  /* Alltag */
  card(320);label("Schlaf & Energie",y+50);x.font=F(400,28);x.fillStyle=C.fg;
  x.fillText(Y.n?`Ø Schlaf ${f1(Y.sl)} h · Ø Energie ${f1(Y.en)}/5 · Ø Kater ${f1(Y.mk)}/5`:"Keine Morgen-Checks in diesem Monat",P,y+98);
  x.font=F(400,24);x.fillStyle=C.mu;x.fillText(`${Y.n} Morgen-Checks · Wasserziel an ${Y.wHit} von ${Y.wN} Tagen geschafft`,P,y+136);
  {const n=Y.days.length,bw=(W-2*P)/n,base=y+268,hmax=100;for(let i=0;i<n;i++){const e=Y.days[i].e;const sl=e&&e.sl!=null?e.sl:null;const h=sl!=null?Math.max(6,Math.min(1,sl/9)*hmax):4;
      x.fillStyle=sl==null?C.fa:sl>=7?C.g:sl>=6?C.y:C.r;x.globalAlpha=sl==null?.35:1;x.fillRect(P+i*bw+2,base-h,Math.max(2,bw-4),h);x.globalAlpha=1}
    x.font=F(400,20);x.fillStyle=C.mu;x.fillText("Schlaf je Nacht (grün ≥ 7 h, gelb ≥ 6 h, rot darunter)",P,base+30)}
  y+=350;
  /* Gewicht */
  card(130);label("Körpergewicht",y+50);x.font=F(400,28);x.fillStyle=C.fg;x.fillText(R.body?`${fmtKg(R.body.base)} → ${fmtKg(R.body.last)} kg`+(R.body.d!=null?`  (${fSign(R.body.d,"kg")})`:""):"Keine Wiegung in diesem Monat",P,y+98);y+=160;
  /* Rekorde */
  const prs=R.prs.slice(-6).reverse();card(90+Math.max(1,prs.length)*44);label(`Neue Rekorde · ${R.prs.length}`,y+50);x.font=F(400,27);
  if(!prs.length){x.fillStyle=C.mu;x.fillText("Kein neuer Rekord in diesem Monat",P,y+96)}
  prs.forEach((p,i)=>{const e=EX[p.ex];x.fillStyle=C.fg;x.textAlign="left";x.fillText(e.n,P,y+96+i*44);x.textAlign="right";x.fillStyle=C.ac;x.fillText(rmAble(p.ex)?"1RM ca. "+f1(p.v)+" kg":e.type==="time"?f1(p.v)+" s":f1(p.v)+" Wdh.",W-P,y+96+i*44);x.textAlign="left"});y+=120+Math.max(1,prs.length)*44;
  /* Sätze je Muskel */
  card(90+MG.length*44);label("Sätze je Muskelgruppe",y+50);const mx=Math.max(1,...MG.map(([k])=>R.g[k]||0));
  MG.forEach(([k,l],i)=>{const ry=y+92+i*44;x.font=F(400,25);x.fillStyle=C.fg;x.fillText(l,P,ry);const bx=P+330,bw=W-2*P-330-80;x.fillStyle="rgba(62,230,255,.12)";x.fillRect(bx,ry-20,bw,18);x.fillStyle=C.ac;x.fillRect(bx,ry-20,bw*(R.g[k]||0)/mx,18);x.textAlign="right";x.fillStyle=C.fg;x.fillText(String(R.g[k]||0),W-P,ry);x.textAlign="left"});
  y+=120+MG.length*44;
  /* Maximalkraft und Ziele */
  const G=PLUS_LIFTS.map(k=>goalInfo(k)).filter(I=>I.goal);const rows=R.rm.length+G.length;card(90+Math.max(1,rows)*44+(G.length?30:0));label("Maximalkraft · geschätzt",y+50);let yy=y+96;x.font=F(400,26);
  if(!R.rm.length&&!G.length){x.fillStyle=C.mu;x.fillText("Keine Hauptübung mit Gewicht",P,yy);yy+=44}
  for(const r of R.rm){x.fillStyle=C.fg;x.fillText(EX[r.k].n,P,yy);x.textAlign="right";x.fillStyle=C.ac;x.fillText(f1(r.v)+" kg"+(r.d!=null?`  (${fSign(r.d,"kg")})`:""),W-P,yy);x.textAlign="left";yy+=44}
  if(G.length){yy+=10;for(const I of G){x.fillStyle=C.mu;x.fillText(`Ziel ${EX[I.k].n}: ${f1(I.goal)} kg`+(I.cur!=null?` · ${I.pct} %`:"")+(I.eta?` · Prognose ${fMonY(I.eta)}`:""),P,yy);yy+=44}}
  y=yy+40;
  x.font=F(400,22);x.fillStyle=C.fa;x.fillText(`Erstellt am ${new Date().toLocaleDateString("de-DE")} · Homegym ${APP_VER} @ Joschy · Richtwerte, keine medizinische Aussage`,P,y);y+=40;
  const out=document.createElement("canvas");out.width=W;out.height=y;out.getContext("2d").drawImage(c,0,0);return{url:out.toDataURL("image/png"),w:W,h:y,name:`homegym-bericht-${mk}.png`}}
function repShare(mk){const r=repPng(mk);const A=window.Android;const b64=r.url.split(",")[1];
  openSheet(`<div class="row between"><h2 style="font-size:24px">Bericht als Bild</h2><button class="iconbtn" data-close aria-label="Schließen">${xIco}</button></div>
   <img id="repImg" src="${r.url}" alt="Monatsbericht als Bild" style="width:100%;border-radius:12px;border:1px solid var(--line)">
   <div class="muted fine">Datei: <b>${esc(r.name)}</b> · ohne Namen, mit „@ Joschy“. Fotos sind nie enthalten.</div>
   ${A&&typeof A.shareFileB64==="function"?`<button class="btn primary block" id="repDoShare">Teilen</button>`:""}<button class="btn${A&&typeof A.shareFileB64==="function"?"":" primary"} block" id="repDoSave"${A&&typeof A.shareFileB64==="function"?" hidden":""}>Herunterladen</button>`);/* 3.36: In der App speichert ein Download-Link nichts, dort nur „Teilen“ */
  const sh=$("#repDoShare");if(sh)sh.onclick=()=>{let ok=false;try{ok=!!A.shareFileB64(b64,r.name,"image/png")}catch(e){hgErr("Bericht teilen",e)}if(ok)closeSheet();else toast("Teilen nicht möglich")};
  $("#repDoSave").onclick=()=>{try{const a=document.createElement("a");a.href=r.url;a.download=r.name;document.body.appendChild(a);a.click();setTimeout(()=>a.remove(),1500);toast("Gespeichert: "+r.name)}catch(e){toast("Speichern fehlgeschlagen")}};return r}
{const _rv=repView;repView=function(){const h=_rv();if(!h.includes('id="repCard"')||h.includes('id="repEmpty"'))return h;const i=h.lastIndexOf("</div>");
    return h.slice(0,i)+goalCard("rep")+`<button class="btn small block" id="repShareBtn">Als Bild teilen</button>`+h.slice(i)}}
{const _br=bindRep;bindRep=function(){_br();const b=$("#repShareBtn");if(b)b.onclick=()=>repShare(mkey(repM));const g=$("#repGoalBtn");if(g)g.onclick=()=>openGoals(renderHsub)}}

/* ================= D5 · Fortschrittsfotos privat ================= */
/* Android: Kamera-App bzw. Galerie über Intents (keine CAMERA- und keine Speicher-Berechtigung), verkleinert und gespeichert nativ (Photos.java).
   Browser: Datei-Auswahl, verkleinert per Canvas (1600 px, JPEG 80 %), gespeichert in IndexedDB. Nie in S, nie im Backup oder Export. */
const PH={list:null,thumb:{},sel:[],busy:false};const PH_LONG=1600,PH_Q=.8;
function phNat(){try{const A=window.Android;return A&&typeof A.photoTake==="function"&&typeof A.photoList==="function"&&typeof A.photoGet==="function"&&typeof A.photoDelete==="function"?A:null}catch(e){return null}}
function phDb(){return new Promise((ok,no)=>{try{const r=indexedDB.open("homegym-fotos",1);r.onupgradeneeded=()=>r.result.createObjectStore("f",{keyPath:"id"});r.onsuccess=()=>ok(r.result);r.onerror=()=>no(r.error)}catch(e){no(e)}})}
function phTx(mode,fn){return phDb().then(db=>new Promise((ok,no)=>{const t=db.transaction("f",mode);const s=t.objectStore("f");let out;const r=fn(s);if(r)r.onsuccess=()=>{out=r.result};t.oncomplete=()=>{db.close();ok(out)};t.onerror=()=>{db.close();no(t.error)}}))}
function phDayOf(id){return dkey(+id)}
async function phList(){const A=phNat();if(A){try{return JSON.parse(A.photoList())||[]}catch(e){return[]}}
  try{const L=await phTx("readonly",s=>s.getAll());return(L||[]).map(p=>({id:p.id,d:p.d,w:p.w,h:p.h,size:p.size})).sort((a,b)=>a.id<b.id?-1:1)}catch(e){return[]}}
async function phGet(id,max){const A=phNat();if(A){try{return A.photoGet(String(id),max||0)||""}catch(e){return""}}try{const p=await phTx("readonly",s=>s.get(String(id)));return p?p.url:""}catch(e){return""}}
async function phDel(id){const A=phNat();if(A){try{return!!A.photoDelete(String(id))}catch(e){return false}}try{await phTx("readwrite",s=>s.delete(String(id)));return true}catch(e){return false}}
async function phWipe(){const L=await phList();for(const p of L)await phDel(p.id);PH.list=null;PH.thumb={};PH.sel=[]}
/* Browser: Bild verkleinern (lange Seite 1600 px, JPEG 80 %) – Metadaten fallen dabei weg */
function phShrink(file){return new Promise((ok,no)=>{const u=URL.createObjectURL(file);const im=new Image();im.onload=()=>{const l=Math.max(im.naturalWidth,im.naturalHeight)||1;const f=Math.min(1,PH_LONG/l);
    const c=document.createElement("canvas");c.width=Math.max(1,Math.round(im.naturalWidth*f));c.height=Math.max(1,Math.round(im.naturalHeight*f));c.getContext("2d").drawImage(im,0,0,c.width,c.height);URL.revokeObjectURL(u);ok({url:c.toDataURL("image/jpeg",PH_Q),w:c.width,h:c.height})};
    im.onerror=()=>{URL.revokeObjectURL(u);no(new Error("kein Bild"))};im.src=u})}
async function phAddFile(file){const r=await phShrink(file);let id=Date.now();const L=await phList();while(L.some(p=>p.id===String(id)))id++;
  const rec={id:String(id),d:phDayOf(id),w:r.w,h:r.h,size:Math.round(r.url.length*.75),url:r.url};await phTx("readwrite",s=>s.put(rec));return rec}
window.hgPhotoAdded=function(meta,err){PH.busy=false;if(err){toast(String(err));return}if(meta==null){toast("Kein Foto übernommen");return}PH.list=null;toast("Foto gespeichert (nur auf diesem Gerät)");if(TAB==="hist"&&HSUB==="koerper")renderHsub()};
function phTake(src){const A=phNat();if(A){PH.busy=true;try{A.photoTake(src)}catch(e){PH.busy=false;toast("Foto nicht möglich")}return}
  const inp=document.createElement("input");inp.type="file";inp.accept="image/*";if(src==="camera")inp.setAttribute("capture","environment");inp.style.display="none";document.body.appendChild(inp);
  inp.onchange=async()=>{const f=inp.files&&inp.files[0];inp.remove();if(!f)return;try{const r=await phAddFile(f);window.hgPhotoAdded({id:r.id,d:r.d},null)}catch(e){window.hgPhotoAdded(null,"Das Bild konnte nicht gelesen werden.")}};inp.click()}
function phCard(){const L=PH.list;const n=L?L.length:0;const two=PH.sel.length===2;
  return`<div class="card" id="photoCard"><div class="row between"><div class="label">Fortschrittsfotos</div><span class="tag">privat</span></div>
   <div class="hint" id="phNote"><b>Nur auf diesem Gerät.</b> Die Fotos liegen im App-Speicher – nicht im Backup, nicht im Export und nicht in der Android-Datensicherung. Beim Deinstallieren oder „Alle Daten löschen“ sind sie weg. Sie werden verkleinert (1600 px) und ohne Ort/Metadaten gespeichert.</div>
   <div class="row" style="gap:8px;flex-wrap:wrap"><button class="btn small" id="phCam">Foto aufnehmen</button><button class="btn small ghost" id="phGal">Aus Galerie</button></div>
   <div class="phgrid" id="phGrid">${L==null?`<div class="muted fine" style="grid-column:1/-1">Lade …</div>`:n?L.slice().reverse().map(p=>`<button type="button" class="phcell" data-ph="${esc(p.id)}" aria-pressed="${PH.sel.includes(p.id)}"><img alt="Foto vom ${esc(fDs(dT(p.d)))}" data-phimg="${esc(p.id)}"${PH.thumb[p.id]?` src="${PH.thumb[p.id]}"`:""}><span>${esc(fDs(dT(p.d)))}</span></button>`).join(""):`<div class="muted fine" id="phEmpty" style="grid-column:1/-1">Noch keine Fotos. Tipp: immer gleiches Licht, gleicher Abstand, z. B. alle 4 Wochen am Wiegetag.</div>`}</div>
   ${n?`<div class="row" style="gap:8px;flex-wrap:wrap"><button class="btn small" id="phCmp" ${two?"":"disabled"}>Vergleichen${PH.sel.length?` (${PH.sel.length}/2)`:""}</button><button class="btn small ghost" id="phDel" ${PH.sel.length?"":"disabled"}>Löschen</button></div>
   <div class="muted fine">Zwei Fotos antippen, dann „Vergleichen“. ${n} Foto${n===1?"":"s"}.</div>`:""}</div>`}
async function phLoad(){PH.list=await phList();PH.sel=PH.sel.filter(id=>PH.list.some(p=>p.id===id));if(TAB==="hist"&&HSUB==="koerper"){const c=$("#photoCard");if(c){c.outerHTML=phCard();phBind()}}}
function phBind(){const c=$("#phCam"),g=$("#phGal");if(c)c.onclick=()=>phTake("camera");if(g)g.onclick=()=>phTake("gallery");
  for(const b of document.querySelectorAll("[data-ph]"))b.onclick=()=>{const id=b.dataset.ph;const i=PH.sel.indexOf(id);if(i>=0)PH.sel.splice(i,1);else{PH.sel.push(id);if(PH.sel.length>2)PH.sel.shift()}const card=$("#photoCard");card.outerHTML=phCard();phBind()};
  const cm=$("#phCmp");if(cm)cm.onclick=()=>phCompare(PH.sel[0],PH.sel[1]);
  const dl=$("#phDel");if(dl)dl.onclick=()=>{const ids=PH.sel.slice();confirmSheet(ids.length>1?"2 Fotos löschen?":"Foto löschen?","Die Fotos werden endgültig von diesem Gerät entfernt.","Löschen",async()=>{for(const id of ids){await phDel(id);delete PH.thumb[id]}PH.sel=[];await phLoad();toast("Gelöscht")})};
  if(PH.list==null){phLoad();return}
  for(const im of document.querySelectorAll("[data-phimg]")){const id=im.dataset.phimg;if(PH.thumb[id])continue;phGet(id,320).then(u=>{if(u){PH.thumb[id]=u;im.src=u}})}}
async function phCompare(a,b){const L=PH.list||[];const A=L.find(p=>p.id===a),B=L.find(p=>p.id===b);if(!A||!B)return;const[x,y]=A.id<B.id?[A,B]:[B,A];
  const ua=await phGet(x.id,0),ub=await phGet(y.id,0);const days=Math.round((dT(y.d)-dT(x.d))/DAYMS);
  openSheet(`<div class="row between"><h2 style="font-size:24px">Vergleich</h2><button class="iconbtn" data-close aria-label="Schließen">${xIco}</button></div>
   <div class="phcmp" id="phCmpView"><figure><img src="${ua}" alt="Foto vom ${esc(fDs(dT(x.d)))}"><figcaption>${esc(fDl(dT(x.d)))}</figcaption></figure><figure><img src="${ub}" alt="Foto vom ${esc(fDs(dT(y.d)))}"><figcaption>${esc(fDl(dT(y.d)))}</figcaption></figure></div>
   <div class="muted fine" id="phCmpTxt">${days} Tag${days===1?"":"e"} dazwischen${(()=>{const b=bodyList();const at=d=>{let v=null;for(const e of b)if(e.d<=d)v=+e.kg;return v};const ka=at(x.d),kb=at(y.d);return ka!=null&&kb!=null?` · Gewicht ${fmtKg(ka)} → ${fmtKg(kb)} kg`:""})()}. Nur auf diesem Gerät.</div>`)}
{const _bv=bodyView;bodyView=function(){return _bv()+phCard()}}
{const _bb=bindBodyView;bindBodyView=function(){_bb();phBind()}}

/* ================= D6 · Abend-Hinweis: späte Trainings ↔ Schlaf ================= */
/* „Spät“ = Training endet um 20:30 oder später (Ende = Speichern am Schluss). Verglichen wird der Schlaf in der Nacht danach (Morgen-Check des
   Folgetags) mit dem nach früheren Trainings. Ab 2 späten und 3 früheren Trainings mit Schlaf-Eintrag; „noch unsicher“ unter 5 bzw. 8. Nur Statistik. */
const LATE={min:20*60+30,night:4*60,nL:2,nE:3,sL:5,sE:8};
/* 4-Uhr-Regel: bis 03:59 gehört die Zeit noch zum Vortag */
function nightDay(t){const d=new Date(typeof t==="string"?tOf(t):t);const k=dkey(d.getTime());return d.getHours()*60+d.getMinutes()<LATE.night?dkShift(k,-1):k}
function doneUnits(){const k=nightDay(Date.now());return S.history.filter(h=>hOk(h)&&nightDay(h.date)===k)}
function lateInfo(now,days){now=now||Date.now();days=days||90;const D=dly().days;const from=dkey(now-days*DAYMS),to=dkey(now);const by={};
  for(const h of S.history){if(!hOk(h))continue;const t=new Date(h.date),k=nightDay(h.date);let m=t.getHours()*60+t.getMinutes();if(m<LATE.night)m+=1440;/* 3.29: Ende nach Mitternacht zählt zum Vortag */if(k<from||k>to)continue;if(!by[k]||m>by[k].m)by[k]={k,m,end:hhmm(t.getTime())}}
  const late=[],early=[];for(const x of Object.values(by)){const n=D[dkShift(x.k,1)];if(!n||n.sl==null)continue;(x.m>=LATE.min?late:early).push({dk:x.k,end:x.end,sl:n.sl})}
  late.sort((a,b)=>a.dk<b.dk?1:-1);early.sort((a,b)=>a.dk<b.dk?1:-1);const nLateAll=Object.values(by).filter(x=>x.m>=LATE.min).length;
  const ok=late.length>=LATE.nL&&early.length>=LATE.nE;const aL=avg(late.map(x=>x.sl)),aE=avg(early.map(x=>x.sl));
  return{late,early,nLateAll,ok,shaky:ok&&(late.length<LATE.sL||early.length<LATE.sE),aL,aE,d:ok?aL-aE:null}}
function lateText(I){const r=v=>fH(Math.round(v*10)/10);
  if(!I.ok)return I.nLateAll===0?`Späte Trainings & Schlaf: bisher kein Training mit Ende ab 20:30 (n = 0) – kein Vergleich möglich.`
    :`Späte Trainings & Schlaf: noch zu wenig Daten (je mind. ${LATE.nL} späte und ${LATE.nE} frühere Trainings mit Schlaf-Eintrag in der Nacht danach, bisher ${I.late.length} und ${I.early.length}).`;
  return(Math.abs(I.d)<.25?`Nach späten Trainings (Ende ab 20:30) hast du bisher etwa gleich lang geschlafen wie nach früheren (${r(I.aL)} zu ${r(I.aE)}).`
    :`Nach späten Trainings (Ende ab 20:30) hast du im Schnitt ${r(Math.abs(I.d))} ${I.d<0?"weniger":"mehr"} geschlafen (${r(I.aL)} statt ${r(I.aE)}).`)+` (n = ${I.late.length} zu ${I.early.length} Nächte)`}
{const _di=dlyInsights;dlyInsights=function(now){const r=_di(now);if(r&&!r.few&&Array.isArray(r.items)){const I=lateInfo(now);r.items.push(I.ok?{k:"late",n:[I.late.length,I.early.length],shaky:I.shaky,t:lateText(I)}:{k:"late",few:true,t:lateText(I)})}return r}}
function lateCard(){const I=lateInfo();
  return`<div class="card" id="lateCard"><div class="row between"><div class="label">Abend-Hinweis · späte Trainings & Schlaf</div>${I.shaky?`<span class="tag shaky">noch unsicher</span>`:""}</div>
   <p class="muted" style="margin:0;font-size:13.5px" id="lateTxt">${esc(lateText(I))}</p>
   ${I.late.length?`<ul class="notes">${I.late.slice(0,5).map(x=>`<li><span class="muted fine">${esc(fDs(dT(x.dk)))} · Ende ${esc(x.end)}</span><br>Schlaf danach: <b class="num">${f1(x.sl)} h</b></li>`).join("")}</ul>`:""}
   <div class="muted fine">Letzte 90 Tage. Schlaf aus dem Morgen-Check am Tag danach; je Tag zählt das letzte Training. Nur Statistik, keine Regel – deine Schlafenszeit ist ${esc(dlyCfg().bed)} Uhr.</div></div>`}
{const _av=alltagView;alltagView=function(){const h=_av();const m='<div class="card" id="dInsCard">';return h.includes(m)?h.replace(m,lateCard()+m):h+lateCard()}}

/* ================= D7 · Kalender-Export (ICS) der geplanten Trainingstage ================= */
/* Joschy wählt Wochentage, Uhrzeit (Standard 17:30) und Zeitraum (4 oder 12 Wochen). Die Einheiten folgen der Rotation ab der nächsten Einheit
   (A → B → C, nach 3 Einheiten nächster Block, nach Block 4 neuer Zyklus). Dauer wie auf der Startseite. Zeitzone Europe/Berlin mit VTIMEZONE.
   UID = Datum (eine Einheit pro Tag): ein neuer Export aktualisiert vorhandene Termine statt sie doppelt anzulegen. */
function calCfg(){const c=plus().cal;return{days:c.days||((S.settings.goal||3)===2?[2,5]:[1,3,5]),t:c.t,wk:c.wk}}
function calUnits(n){const p=prog();const ss=S.session;const rem=DAYS.filter(k=>!p.done.includes(k));let first=ss?ss.plan:(S.pick&&rem.includes(S.pick.day)?S.pick.day:rem[0]||"A");
  let block=ss?(ss.week||p.block):p.block,cyc=p.cycle;const left=[first,...rem.filter(k=>k!==first)];const o=[];
  while(o.length<n){for(const d of left){if(o.length>=n)break;o.push({d,w:block,c:cyc})}block++;if(block>4){block=1;cyc++}left.splice(0,left.length,...DAYS)}return o}
function icsEsc(s){return String(s).replace(/\\/g,"\\\\").replace(/;/g,"\\;").replace(/,/g,"\\,").replace(/\r?\n/g,"\\n")}
function icsFold(line){const out=[];let cur="",lim=75,n=0;
  for(const ch of line){const c=ch.codePointAt(0),b=c<128?1:c<2048?2:c<65536?3:4;if(n+b>lim){out.push(cur);cur=ch;n=b;lim=74}else{cur+=ch;n+=b}}out.push(cur);return out.join("\r\n ")}/* UTF-8-Oktette je Zeichen gezählt */
function icsBuild(now,evOnly){now=now||Date.now();const c=calCfg();const[hh,mi]=c.t.split(":").map(Number);const t0=new Date(now);
  const start=new Date(t0.getFullYear(),t0.getMonth(),t0.getDate());const tk=todayKey();const pastToday=(t0.getHours()*60+t0.getMinutes()>=hh*60+mi)||trainedOn(tk);
  const dates=[];for(let i=0;i<c.wk*7;i++){const d=new Date(start.getFullYear(),start.getMonth(),start.getDate()+i);const wd=(d.getDay()+6)%7+1;if(!c.days.includes(wd))continue;if(i===0&&pastToday)continue;dates.push(d)}
  const U=calUnits(dates.length);const p2=n=>String(n).padStart(2,"0");const loc=(d,h,m)=>`${d.getFullYear()}${p2(d.getMonth()+1)}${p2(d.getDate())}T${p2(h)}${p2(m)}00`;
  const st=new Date(now);const stamp=`${st.getUTCFullYear()}${p2(st.getUTCMonth()+1)}${p2(st.getUTCDate())}T${p2(st.getUTCHours())}${p2(st.getUTCMinutes())}${p2(st.getUTCSeconds())}Z`;
  const man=!S.settings.deload?0:(prog().dlLeft>0?prog().dlLeft:Infinity);
  const ev=dates.map((d,i)=>{const u=U[i];const dd=dayDef(u.w,u.d);let main="";try{main=mainName(u.d,u.w,planItems(u.d,false,u.w)[0])}catch(e){hgErr("Kalender: Titel",e)}if(!main)main=dd.name.split(" · ").pop();
    const light=(S.settings.autoDeload!==false&&u.w===4)||i<man;/* 3.29: auch angenommene leichte Woche (D2) bzw. Entlastung von Hand */const dur=calDur(u);const e=new Date(d.getFullYear(),d.getMonth(),d.getDate(),hh,mi+dur);
    return{d,day:u.d,w:u.w,title:`Homegym – ${u.d}: ${main}${light?" (leicht)":""}`,start:loc(d,hh,mi),end:loc(e,e.getHours(),e.getMinutes()),dur,
      desc:`${dd.name} · Block ${u.w} von 4${light?" · Leichte Woche (ca. 60 %)":""} · ca. ${dur} Min.${paceInfo()?" (dein Tempo)":""} inkl. Aufwärmen · Homegym @ Joschy`,uid:`homegym-${loc(d,0,0).slice(0,8)}@joschy.homegym`}});
  if(evOnly)return{ev};/* 3.30: Karte in den Einstellungen braucht nur die Termine */
  const L=["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//Joschy//Homegym "+APP_VER+"//DE","CALSCALE:GREGORIAN","METHOD:PUBLISH","X-WR-CALNAME:Homegym","X-WR-TIMEZONE:Europe/Berlin",
    "BEGIN:VTIMEZONE","TZID:Europe/Berlin","X-LIC-LOCATION:Europe/Berlin","BEGIN:DAYLIGHT","TZOFFSETFROM:+0100","TZOFFSETTO:+0200","TZNAME:CEST","DTSTART:19700329T020000","RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=-1SU","END:DAYLIGHT",
    "BEGIN:STANDARD","TZOFFSETFROM:+0200","TZOFFSETTO:+0100","TZNAME:CET","DTSTART:19701025T030000","RRULE:FREQ=YEARLY;BYMONTH=10;BYDAY=-1SU","END:STANDARD","END:VTIMEZONE"];
  for(const e of ev)L.push("BEGIN:VEVENT","UID:"+e.uid,"DTSTAMP:"+stamp,"DTSTART;TZID=Europe/Berlin:"+e.start,"DTEND;TZID=Europe/Berlin:"+e.end,"SUMMARY:"+icsEsc(e.title),"DESCRIPTION:"+icsEsc(e.desc),"CATEGORIES:Training","TRANSP:OPAQUE","END:VEVENT");
  L.push("END:VCALENDAR");return{text:L.map(icsFold).join("\r\n")+"\r\n",ev,name:`homegym-training-${dkey(now)}.ics`}}
function calShare(){const r=icsBuild();if(!r.ev.length){toast("Keine Termine – bitte Wochentage wählen");return}const A=expNat();
  if(A){let ok=false;try{ok=!!A.shareFile(r.text,r.name,"text/calendar")}catch(e){hgErr("Kalender teilen",e)}if(ok)return;toast("Teilen nicht möglich – Datei wird gespeichert")}
  expDownload({text:r.text,name:r.name,mime:"text/calendar"})}
const WD2=["Mo","Di","Mi","Do","Fr","Sa","So"];
function calCardHtml(){const c=calCfg();const r=icsBuild(Date.now(),true);const f=r.ev[0],l=r.ev[r.ev.length-1];const fd=d=>WD2[(d.getDay()+6)%7]+" "+d.getDate()+"."+(d.getMonth()+1)+".";
  return`<div class="card" id="calCard"><div class="label">Kalender-Export (Familienkalender)</div>
   <div class="field"><span class="label" style="font-size:12px">Trainingstage</span><div class="seg wd7">${WD2.map((d,i)=>`<button data-cald="${i+1}" aria-pressed="${c.days.includes(i+1)}">${d}</button>`).join("")}</div></div>
   <div class="row" style="align-items:flex-end"><label class="field" for="calT" style="flex:1;min-width:0"><span class="muted fine">Uhrzeit</span><input type="time" id="calT" value="${c.t}" step="300"></label><span style="flex:1"></span></div>
   <div class="field"><span class="muted fine">Zeitraum</span><div class="seg">${[4,12].map(w=>`<button data-calw="${w}" aria-pressed="${c.wk===w}">${w} Wochen</button>`).join("")}</div></div>
   <span class="muted fine" id="calInfo">${r.ev.length?`${r.ev.length} Termine von ${fd(f.d)} bis ${fd(l.d)} · zuerst „${esc(f.title)}“. Dauer ca. ${f.dur} Min.${paceInfo()?" (dein Tempo)":""}, Zeitzone Europe/Berlin.`:"Keine Termine im Zeitraum."}</span>
   <button class="btn small" id="calShare">${expNat()?"Kalender teilen (.ics)":"Kalender herunterladen (.ics)"}</button>
   <span class="muted fine">Die Einheiten folgen der Rotation ab der nächsten Einheit. Ein neuer Export aktualisiert die Termine an denselben Tagen.</span></div>`}
function calBind(){const P=plus();const re=()=>{save();const el=$("#calCard");if(el){el.outerHTML=calCardHtml();calBind()}};
  for(const b of document.querySelectorAll("[data-cald]"))b.onclick=()=>{const d=+b.dataset.cald;const cur=calCfg().days.slice();const i=cur.indexOf(d);if(i>=0){if(cur.length>1)cur.splice(i,1)}else cur.push(d);P.cal.days=cur.sort((a,b)=>a-b);re()};
  for(const b of document.querySelectorAll("[data-calw]"))b.onclick=()=>{P.cal.wk=+b.dataset.calw===12?12:4;re()};
  const t=$("#calT");if(t)t.onchange=()=>{if(TIMERE.test(t.value)){P.cal.t=t.value;re()}else t.value=calCfg().t};
  const s=$("#calShare");if(s)s.onclick=calShare}
function goalSetHtml(){const G=plus().goals;const ks=PLUS_LIFTS.filter(k=>G[k]);
  return`<div class="card" id="goalSetCard"><div class="row between"><div class="label">Kraftziele</div><button class="btn small ghost" id="goalSetBtn">${ks.length?"Ändern":"Setzen"}</button></div>
   <span class="muted fine" id="goalSetTxt">${ks.length?ks.map(k=>`${esc(EX[k].n)} ${f1(G[k])} kg`).join(" · ")+".":"Noch keine Ziele. Beispiel: Bankdrücken 1RM 90 kg."} Verlauf und Prognose unter Verlauf → Kraft und im Bericht.</span></div>`}
{const _rs=renderSet;renderSet=function(){_rs();try{const a=$("#bkCard")||$("#dlySetCard");if(a){a.insertAdjacentHTML("afterend",goalSetHtml()+calCardHtml());calBind();const g=$("#goalSetBtn");if(g)g.onclick=()=>openGoals(renderSet)}}catch(e){hgErr("Einstellungen: Kraftziele/Kalender",e)}};RENDER.set=renderSet}

/* ================= Export: Ziele, Abend-Statistik und Bedarf an leichter Woche zusätzlich (Format bleibt 2, nur neue Felder) ================= */
{const _ed=expData;expData=function(range,now){const d=_ed(range,now);try{const G=plus().goals;d.ziele.kraft1RMkg=Object.fromEntries(PLUS_LIFTS.filter(k=>G[k]).map(k=>[k,G[k]]));
    const I=lateInfo(now);d.auswertung.spaeteTrainings={grenze:"Ende ab 20:30",spaet:I.late.length,frueher:I.early.length,schlafNachSpaetH:I.ok?Math.round(I.aL*100)/100:null,schlafNachFrueherH:I.ok?Math.round(I.aE*100)/100:null,unsicher:!I.ok||I.shaky};
    const D2=d2Info(now);d.auswertung.leichteWocheBeiBedarf={roteTage7:D2.red.length,hartZielVerfehlt7:D2.hard.length,vorschlag:D2.show,entscheidung:plus().d2};
    d.regeln.leichteWocheBeiBedarf="Vorschlag (Joschy entscheidet), wenn in 7 Tagen 3 rote Ampel-Tage oder 2 Einheiten mit hart bewerteter Hauptübung und verfehltem Ziel; nicht in Block 3/4 und nicht innerhalb von 7 Tagen nach einer leichten Einheit. Annehmen = 3 Einheiten mit ca. 60 %.";
    d.regeln.fotos="Fortschrittsfotos bleiben nur auf dem Gerät und sind nie im Export.";}catch(e){hgErr("Export: Zusatzwerte",e)}return d}}

/* ================= 3.29 · DEIN TEMPO · STARTSEITE AUFGERÄUMT · AUFWÄRMSATZ IM DOCK (@ Joschy) ================= */
/* Dein Tempo: Median aus echt/geschätzt der letzten 6 vollständigen normalen Einheiten (mind. 3). Geschätzt wird aus den wirklich gemachten Sätzen,
   vollständig = mind. 80 % der Plan-Zeit. Kurz, leicht, Wiedereinstieg und Ausreißer (unter 0,7 oder über 1,6 – z. B. unterbrochen) zählen nicht; Faktor begrenzt auf 0,85–1,35.
   Wurde erst lange nach dem letzten Satz gespeichert (> 10 min), zählt die Zeit bis zum letzten Satz. NUR Anzeige: Plan, Kürzung und Zeitgrenzen rechnen weiter mit estSecs. */
const PACE={n:6,min:3,lo:.7,hi:1.6,cLo:.85,cHi:1.35,full:.8,k:null,v:null};
function paceKey(){const H=S.history;const l=H[H.length-1];return[H.length,l&&l.date,l&&l.dur,S.settings.restF,S.settings.warmSets!==false,myGear().join(",")].join("|")}
function paceReal(h){const d=+h.dur;if(!(d>0))return 0;const end=new Date(h.date).getTime(),st=end-d*1000;let last=0;for(const l of h.log||[])for(const s of l&&Array.isArray(l.sets)?l.sets:[])if(s&&typeof s.at==="number"&&s.at>last&&s.at<=end)last=s.at;
  return last>st&&end-last>6e5?(last-st)/1000:d}
function paceInfo(){const key=paceKey();if(PACE.k===key)return PACE.v;const r=[];
  for(let i=S.history.length-1,g=0;i>=0&&r.length<PACE.n&&g<40;i--,g++){const h=S.history[i];if(!hOk(h)||h.quick||h.unit===false||h.deload||h.lite||h.reentry||!DAYS.includes(h.plan))continue;
    const its=h.log.filter(l=>l&&EX[l.ex]&&Array.isArray(l.sets)&&l.sets.length).map(l=>({ex:l.ex,sets:l.sets.length,hi:Array.isArray(l.z)&&+l.z[1]>0?+l.z[1]:Math.max(...l.sets.map(s=>+s.r||0))}));if(!its.length)continue;
    let est,plan;const E=h.rm===REST_MIN?estReal:estSecs;/* 3.36: ältere Einheiten hatten kürzere Pausen */try{est=E(its,false);plan=E(planItems(h.plan,false,+h.week||1),false)}catch(e){continue}
    const q=paceReal(h)/est;if(est<plan*PACE.full||!(q>=PACE.lo&&q<=PACE.hi))continue;r.push(q)}
  let v=null;if(r.length>=PACE.min){const a=r.slice().sort((x,y)=>x-y),m=a.length>>1;const md=a.length%2?a[m]:(a[m-1]+a[m])/2;v={f:Math.min(PACE.cHi,Math.max(PACE.cLo,md)),n:a.length}}
  PACE.k=key;PACE.v=v;return v}
/* angezeigte Dauer: mit eigenem Tempo die ganze Einheit inkl. Bonus, sonst wie bisher estMin */
function estDisp(plan,quick,week){const P=paceInfo();if(!P)return{m:estMin(plan,quick,week),own:false};return{m:Math.round(estReal(planItems(plan,quick,week),quick)*P.f/300)*5,own:true}}
function estLine(plan,quick,week){const E=estDisp(plan,quick,week);const b=quick?0:bonusMin(plan,week);
  return E.own?`ca. ${E.m} Min. (dein Tempo)${b>0?" inkl. Bonus":""}`:`ca. ${E.m} Min. inkl. Aufwärmen${b>0?` · Bonus +${b} Min.`:""}`}
function calDur(u){return paceInfo()?estDisp(u.d,false,u.w).m:Math.round(estReal(planItems(u.d,false,u.w),false)/300)*5}
/* ---- Startseite ---- */
const REC_TOP=8;
function uiOpen(k){const o=plus().open;return!!(o&&o[k])}
function uiSet(k,on){const P=plus();const o={...(P.open||{})};if(on)o[k]=true;else delete o[k];if(Object.keys(o).length)P.open=o;else delete P.open;save()}
/* laufendes Training: wo geht es weiter */
function nowLine(ss){if(ss.phase==="warm")return"Weiter beim <b>Aufwärmen</b>";if(ss.phase==="done")return"Alle Sätze erledigt – <b>nur noch speichern</b>";const it=ss.items[ss.ei];if(!it||!EX[it.ex])return"";
  return`Weiter bei <b>${esc(EX[it.ex].n)}</b> · Satz ${Math.min(ss.si+1,it.sets)} von ${it.sets} · Übung&nbsp;${ss.ei+1}&nbsp;von&nbsp;${ss.items.length}`}
/* nach dem Training: erst die Bestätigung, die nächste Einheit steht ruhiger darunter */
function doneTodayHtml(){if(S.session)return"";const T=doneUnits();if(!T.length)return"";const h=T[T.length-1];const n=h.log.reduce((a,l)=>a+l.sets.filter(s=>s&&s.done!==false).length,0);
  return`<div class="card donetoday" id="doneToday"><div class="label">Heute geschafft ✓</div><div class="muted"><b>${h.quick?"Kurz-Training":"Training"} ${esc(h.plan||"")}</b> · ${Math.max(1,Math.round((+h.dur||0)/60))} Min. · ${n} Sätze. ${h.quick?"Die komplette Einheit steht weiter an.":"Jetzt erholen – am besten ein Tag Pause bis zur nächsten Einheit."}</div></div>`}
/* Zusatz-Karten (Yoga, Griffkraft, Kämpfen) auf eine Zeile einklappen. Offen: wenn Joschy sie aufgeklappt lässt, eine Einheit läuft oder sie heute dran sind (Kampftag, Hang-Test fällig). */
const FOLD_SHUT={};
function foldCards(){const L=[
    ["y","#yCard","Yoga & Dehnen",()=>{const r=S.yrun;if(r&&r.ph!=="done")return["läuft gerade",true];const c=yCur();return[c.complete?"Plan geschafft ✓":c.wait?"Diese Woche erledigt ✓":`Woche ${c.week} von ${YN} · ca. ${yPlan(c.week).min} Min.`,false]}],
    ["hg","#hgCard","Griffkraft & Hängen",()=>{const st=hangState();const due=hgTestDue()&&!S.session;const T=hgLastTest();return[due?"Hang-Test ist fällig":hgFreeDay()?`Heute möglich: Hang-Pause ${HG_PAUSE.n} × ${HG_PAUSE.hold} s`:`Stufe ${st.stage} von 4${T?` · zuletzt ${T.s} s frei`:""}`,due]}],
    ["kf","#kfCard","Kämpfen",()=>{const r=S.frun;if(r&&r.ph!=="done")return["läuft gerade",true];if(kfWeekDone())return["Diese Woche erledigt ✓",false];const due=kfDueToday();return[`${due?"Heute dran · ":""}${kfFocName(kfFocusOf(kfUnits()))} · ca. ${kfNextPlan({quick:KF_UI.quick,partner:KF_UI.partner}).min} Min.`,due]}]];
  for(const[k,sel,name,info]of L){const c=$(sel);if(!c||c.querySelector(".foldhead"))continue;let sum="",auto=false;try{[sum,auto]=info()}catch(e){auto=true}
    const body=document.createElement("div");body.className="foldbody";while(c.firstChild)body.appendChild(c.firstChild);
    const lb=body.querySelector(".label");if(lb&&lb.parentElement!==body){const r=lb.parentElement;lb.remove();r.style.justifyContent="flex-start";body.appendChild(r)}/* Titel steht schon in der Zeile darüber, „Plan“ rückt ans Ende */
    const open=uiOpen(k)||(auto&&!FOLD_SHUT[k]);body.hidden=!open;body.id="fold_"+k;
    const b=document.createElement("button");b.type="button";b.className="foldhead";b.id="fh_"+k;b.setAttribute("aria-expanded",String(open));b.setAttribute("aria-controls",body.id);
    b.innerHTML=`<span><span class="label">Zusatz · ${esc(name)}</span><span class="foldsum">${esc(sum)}</span></span><span class="chev" aria-hidden="true"></span>`;
    b.onclick=()=>{const on=body.hidden;body.hidden=!on;b.setAttribute("aria-expanded",String(on));FOLD_SHUT[k]=!on;uiSet(k,on)};c.append(b,body)}}
{const _rh=renderHome;renderHome=function(){_rh();try{foldCards()}catch(e){}const x=$("#exFold");if(x)x.ontoggle=()=>{if(x.isConnected&&x.open!==uiOpen("ex"))uiSet("ex",x.open)}};RENDER.home=renderHome}
/* ---- Training: lange Gewichte schmaler, nächster Aufwärmsatz als großer Knopf ---- */
function valLong(t){return String(t).length>3?" long":""}
/* Sperre gegen Doppeltipp (Knopf und Lauter-Taste): 1 s zwischen Aufwärmsätzen, 1,8 s nach dem letzten – sonst wäre der zweite Druck schon Arbeitssatz 1 */
const WU_LOCK={ms:1000,last:1800,at:0,len:0};
function wuLock(ss){WU_LOCK.at=Date.now();WU_LOCK.len=wuNow(ss)?WU_LOCK.ms:WU_LOCK.last}
function wuLockW(){const a=WU_LOCK.at=Date.now();WU_LOCK.len=2500;requestAnimationFrame(()=>requestAnimationFrame(()=>{if(WU_LOCK.at===a){WU_LOCK.at=Date.now();WU_LOCK.len=600}}))}/* 3.36: Ende des Aufwärmens, nur gegen den Doppeltipp; 3.40: zählt ab dem ersten sichtbaren Bild, die 3D-Figur kann auf langsamen Handys kurz rechnen */
function wuLocked(){const d=Date.now()-WU_LOCK.at;return d>=0&&d<WU_LOCK.len}
function wuNow(ss){return wuActive(ss)&&wuRows(ss).some(r=>!r.done)}
function wuDockTxt(ss){const r=wuRows(ss).find(x=>!x.done);if(!r)return"";const left=ss.wuEnd?(ss.wuEnd-Date.now())/1000:0;const e=EX[ss.wu.ex];return left>0?`Kurze Pause ${mmss(left)}, dann abhaken`:e.type==="bar"?plateText(r.w)||"abhaken, wenn geschafft":"abhaken, wenn geschafft"}
function wuDock(ss){const R=wuRows(ss);const i=R.findIndex(x=>!x.done);const r=R[i];
  return`<button class="btn primary block wunext" id="wuNext"><span>Aufwärmen ${i+1}/${R.length}: ${fmtKg(r.w)} kg × ${r.r}</span><small id="wuNextS">${esc(wuDockTxt(ss))}</small></button><button class="btn small ghost block" id="doneSet">Arbeitssatz 1 erledigt</button>`}

/* ================= 3.41 · In der Übungsansicht weiterblättern (@ Joschy) =================
   Wird eine Übung aus der Liste geöffnet (Kraft, Yoga, Aufwärmen, Kämpfen), steht unten eine Leiste mit Zurück und Weiter.
   Reihenfolge und Auswahl sind genau die der Liste dahinter. Im Training geöffnete Anleitungen haben keine Leiste. */
let BLT=null;/* zuletzt gezeigter Eintrag der Liste */
function bltBar(){const L=[...document.querySelectorAll("#v-lib .libitem:not([hidden])")],i=L.indexOf(BLT),sh=$("#sheet");if(i<0||L.length<2||$("#sheetBg").hidden||!sh.querySelector(".stage"))return;
  const nm=j=>L[j]?L[j].querySelector("b").textContent:"",kn=(j,c,l,d)=>`<button type="button" class="btn ${c}" ${L[j]?`aria-label="${l}: ${esc(nm(j))}"`:`disabled aria-label="${l}"`}><svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg><span>${esc(nm(j))}</span></button>`;
  const n=document.createElement("nav");n.className="bltbar";n.setAttribute("aria-label","Übungen durchblättern");n.innerHTML=kn(i-1,"bltz","Vorherige Übung","M15 5l-7 7 7 7")+`<span class="num">${i+1}/${L.length}</span>`+kn(i+1,"bltw","Nächste Übung","M9 5l7 7-7 7");sh.appendChild(n);
  const go=(j,c)=>{L[j].click();sh.scrollTop=0;const b=sh.querySelector("."+c);if(b&&!b.disabled)b.focus({preventScroll:true})};
  n.querySelector(".bltz").onclick=()=>go(i-1,"bltz");n.querySelector(".bltw").onclick=()=>go(i+1,"bltw")}
$("#v-lib").addEventListener("click",e=>{const b=e.target.closest(".libitem");if(!b)return;BLT=b;bltBar()});
/* Beim Schließen steht die Liste bei der zuletzt gezeigten Übung */
{const _cs=closeSheet;closeSheet=function(){const b=$("#sheet .bltbar")?BLT:null;BLT=null;_cs();if(b&&b.isConnected){const r=b.getBoundingClientRect();if(r.top<60||r.bottom>innerHeight-150)b.scrollIntoView({block:"center"})}}}
{const st=document.createElement("style");st.textContent=`.bltbar{position:sticky;bottom:calc(-20px - env(safe-area-inset-bottom,0px));z-index:3;margin:0 -16px calc(-20px - env(safe-area-inset-bottom,0px));padding:10px 16px calc(10px + env(safe-area-inset-bottom,0px));display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);gap:10px;align-items:center;background:var(--sheet2);border-top:1px solid var(--line2)}
.bltbar .btn{display:flex;align-items:center;gap:6px;min-height:52px;padding:6px 10px;min-width:0;font-size:13px;line-height:1.2;letter-spacing:0;text-transform:none}.bltbar .btn:disabled{opacity:.35}.bltbar .bltw{flex-direction:row-reverse;text-align:right}.bltbar svg{width:24px;height:24px;flex:none;fill:none;stroke:currentColor;stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}
.bltbar .btn span{flex:1;min-width:0;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow:hidden;overflow-wrap:anywhere;hyphens:auto}.bltbar>.num{font-size:13px;color:var(--muted);white-space:nowrap}`;document.head.appendChild(st)}

/* ================= 3.41 · Suchfeld in den Übungslisten (@ Joschy) =================
   Filtert Name und Angaben der sichtbaren Liste beim Tippen. ä/ae, ö/oe, ü/ue und ß/ss sind gleich. Treffer in den anderen Listen stehen als Knöpfe darunter. Wird nicht gespeichert. */
let LSQ="";
const lsNorm=t=>String(t||"").toLowerCase().replace(/ä/g,"ae").replace(/ö/g,"oe").replace(/ü/g,"ue").replace(/ß/g,"ss").normalize("NFD").replace(/[\u0300-\u036f]/g,"").replace(/[^a-z0-9]+/g," ").trim();
const lsHit=(t,q)=>{const a=lsNorm(t),z=a.replace(/ /g,"");return lsNorm(q).split(" ").every(w=>a.includes(w)||z.includes(w))};
const lsAlle=()=>({kraft:["Kraft",Object.keys(EX).map(k=>EX[k].n+" "+EX[k].m)],yoga:["Yoga",YKEYS.map(k=>YP[k].n+" "+(YP[k].sa||"")+" "+yRegName(YP[k].r))],warm:["Aufwärmen",WX_KEYS.map(k=>WX[k].n+" "+wxRegName(WX[k].r)+" "+WX[k].z)],fight:["Kämpfen",KF_KEYS.map(k=>KF[k].n+" "+kfSpName(KF[k].sp)+" "+KF[k].z)]});
function lsFilter(){const V=$("#v-lib"),q=lsNorm(LSQ);let n=0;const L=[...V.querySelectorAll(".libitem")];for(const b of L){const sp=b.children[1],ok=!q||lsHit(sp.querySelector("b").textContent+" "+sp.querySelector("small").textContent,q);b.hidden=!ok;if(ok)n++}
  for(const l of V.querySelectorAll('[id^="cat-"]')){let e=l.nextElementSibling,da=false;while(e&&e.classList.contains("libitem")){if(!e.hidden)da=true;e=e.nextElementSibling}l.hidden=!da}
  const x=V.querySelector("#lsX"),o=V.querySelector("#lsOut");if(x)x.hidden=!LSQ;for(const c of V.querySelectorAll("#yCount,#wCount,#kCount"))c.hidden=!!q;if(!o)return;if(!q){o.innerHTML="";return}
  const A=lsAlle(),more=Object.keys(A).filter(m=>m!==LIBMODE).map(m=>[m,A[m][0],A[m][1].filter(t=>lsHit(t,q)).length]).filter(t=>t[2]);
  o.innerHTML=`<div class="label" role="status">${n?n+" Treffer":L.length?"Hier nichts gefunden":"Keine Übung für diese Auswahl"}</div>${more.length?`<div class="row" style="flex-wrap:wrap;gap:6px">${more.map(t=>`<button type="button" class="chip" data-lsm="${t[0]}">${t[1]}: ${t[2]}</button>`).join("")}</div>`:n?"":`<p class="muted" style="margin:0">Auch in den anderen Listen nicht. Prüfe die Schreibweise oder nimm ein kürzeres Wort.</p>`}`;
  for(const b of o.querySelectorAll("[data-lsm]"))b.onclick=()=>{LIBMODE=b.dataset.lsm;YLF.lv=0;YLF.r="";WLF.r="";WLF.s=0;KLF.sp="";KLF.pt=0;RENDER.lib();window.scrollTo(0,0)}}
function lsBar(){const V=$("#v-lib"),p=V.querySelector("h1+p");if(!p||V.querySelector("#lsQ"))return;p.insertAdjacentHTML("afterend",`<div class="lsbar"><input type="text" id="lsQ" inputmode="search" enterkeyhint="search" autocomplete="off" autocapitalize="off" spellcheck="false" maxlength="40" placeholder="Übung suchen" aria-label="Übung suchen" value="${esc(LSQ)}"><button type="button" class="iconbtn" id="lsX" aria-label="Suche löschen" hidden><svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div><div id="lsOut" class="lsout"></div>`);
  const i=$("#lsQ");i.oninput=()=>{LSQ=i.value;lsFilter()};i.onkeydown=e=>{if(e.key==="Enter")i.blur()};$("#lsX").onclick=()=>{LSQ=i.value="";lsFilter();i.focus()};lsFilter()}
{const _y=renderYogaLib,_w=renderWarmLib,_f=renderFightLib,_l=RENDER.lib;renderYogaLib=function(){_y();lsBar()};renderWarmLib=function(){_w();lsBar()};renderFightLib=function(){_f();lsBar()};renderLib=RENDER.lib=function(){_l();lsBar()};
const st=document.createElement("style");st.textContent=`.lsbar{position:relative}.lsbar input{min-height:48px;padding-right:56px}.lsbar .iconbtn{position:absolute;right:2px;top:2px;width:44px;height:44px;border:0;background:none}.lsbar .iconbtn[hidden],#v-lib .libitem[hidden],#v-lib .label[hidden]{display:none}.lsout{display:flex;flex-direction:column;gap:8px}.lsout:empty{display:none}`;document.head.appendChild(st)}

function plusBoot(){const before=JSON.stringify(S.plus===undefined?null:S.plus);const p=plusNorm(S.plus);if(JSON.stringify(p)!==before){S.plus=p;save()}try{wgSync()}catch(e){hgErr("Widget-Abgleich",e)}}
