/* ================= TRAINING MINIMIEREN (@ Joschy) =================
   Homegym @ Joschy, ab 3.31. Wird von tools/build_html.py an der Stelle des Markers MINI in app.html eingesetzt (nach COACH, vor BOOT).
   Knopf „Minimieren“ (Pfeil nach unten) in Satz, Aufwärmen, Pause, Halten, Yoga und Kampf-Einheit: Die Ansicht wird nur ausgeblendet (body.mini), nicht geschlossen.
   Ihre Elemente bleiben „offen“ (hidden = false), deshalb laufen Pause, Ansage, Benachrichtigung, Bild-in-Bild und Live-Puls unverändert weiter.
   Über den Reitern liegt so lange der Balken #miniBar; Antippen (oder Android-Zurück) führt an dieselbe Stelle zurück.
   Pause: läuft weiter, am Ende sagt der Balken „Pause vorbei – weiter“, nichts springt um. Zeit-Übungen (Aufwärm-Timer, Halten, Yoga, Runden) werden angehalten
   und gehen erst nach dem Zurückkehren auf Tippen weiter.
   Gesperrt, solange minimiert: zweite Einheit (Kraft, Yoga, Kampf, Hang), Backup einspielen, Alle Daten löschen, Entlastung und leichte Woche 4.
   Geräte lassen sich ändern, gelten aber erst ab dem nächsten Training.
   S.session.min = 1 merkt sich den Zustand für einen Neustart durch Android (nie im Verlauf). */
const MI={over:false,t:null,sc:{}};
const MI_L=["train","rest","yoga","fight"];
const miIco='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 9l7 7 7-7"/></svg>';
const miBtn=`<button class="iconbtn miniBtn" type="button" aria-label="Training minimieren">${miIco}</button>`;
const miVis=id=>{const e=$("#"+id);return!!e&&!e.hidden};
function miWhich(){return S.frun&&miVis("fight")?"fight":S.yrun&&miVis("yoga")?"yoga":S.session&&(miVis("train")||miVis("rest"))?"train":null}
/* ---- hin ---- */
function miniGo(){const k=miWhich();if(miniOn()||!k)return false;if(HOLD)holdPause();for(const id of MI_L){const e=$("#"+id);if(e)MI.sc[id]=e.scrollTop}
  if(k==="train"){const ss=S.session;if(ss.phase==="warm"&&ss.warmEnd){ss._pausedLeft=Math.max(1,(ss.warmEnd-Date.now())/1000);ss.warmEnd=null;clearInterval(warmT)}clearInterval(clockT);ss.min=1;save()}
  else if(k==="yoga"){if(S.yrun.ph!=="done"&&!S.yrun.paused)yPauseToggle();clearInterval(yT);yT=null}
  else{if(S.frun.ph!=="done"&&!S.frun.paused)kfPause();clearInterval(kfT);kfT=null}
  MI.over=false;document.body.classList.add("mini");$("#miniBar").hidden=false;miDraw();RENDER[TAB]();window.scrollTo(0,0);nativeState(true);ftRender();return true}
/* ---- zurück an dieselbe Stelle; neu gezeichnet, damit Figur, Kostüm, Design und Einstellungen sofort gelten ---- */
function miniBack(){if(!miniOn())return false;const k=miWhich();miniOff();if(!k){RENDER[TAB]();return false}
  if(HR.test)hrTestEnd();else hrResume();
  if(k==="train"){delete S.session.min;sesGap(S.session);/* 3.36 */save();if(miVis("rest")){const p=$("#restInner p.muted"),t=p&&p.textContent;renderRest();const q=$("#restInner p.muted");if(q&&t)q.textContent=t}else renderTrain()}
  else if(k==="yoga"){yRender();clearInterval(yT);yT=setInterval(yTick,250)}else{kfRender();clearInterval(kfT);kfT=setInterval(kfTick,250)}
  for(const id of MI_L){const e=$("#"+id);if(e&&!e.hidden)e.scrollTop=MI.sc[id]||0}if(k==="train"&&HOLD)holdView();nativeState(true);ftRender();animKick();return true}
function miniOff(){document.body.classList.remove("mini");const b=$("#miniBar");if(b)b.hidden=true;clearInterval(MI.t);MI.t=null;MI.over=false}
/* ---- Balken: [Titel, Zeile, Zeit, Zeit-Art] ---- */
function miInfo(){const k=miWhich();if(!k)return null;const F=()=>{const r=ftS().run;return r&&!r.fired?{t:mmss(ftLeft()),l:"Timer",go:!r.paused}:{}};
  if(k==="yoga"){const r=S.yrun;return r.ph==="done"?{a:"Yoga geschafft",b:"Zum Abschließen antippen"}:{a:"Yoga angehalten",b:`${YP[yCurStep().k].n} · Haltung ${r.i+1} von ${r.steps.length}`,...F()}}
  if(k==="fight"){const r=S.frun,st=kfCur();return r.ph==="done"?{a:"Kampf-Einheit geschafft",b:"Zum Abschließen antippen"}:{a:"Kampf-Einheit angehalten",b:`${st.round?`Runde ${st.round} von ${st.rounds} · `:""}${st.n}`,...F()}}
  const ss=S.session,it=ss.items[ss.ei],n=it&&EX[it.ex]?EX[it.ex].n:"";
  if(ss.phase==="done")return{a:"Training geschafft",b:"Zum Speichern antippen"};
  if(ss.phase==="warm"){const w=ss.warm[ss.wi]||{};return{a:ss._pausedLeft?"Aufwärmen angehalten":"Training läuft",b:`Aufwärmen · ${w.n||""}`,...F()}}
  const b=`${n} · Satz ${Math.min(ss.si+1,it.sets)} von ${it.sets}`;
  if(ss.restEnd&&miVis("rest"))return{a:"Training läuft",b,t:mmss(Math.max(0,(ss.restEnd-Date.now())/1000)),l:"Pause",go:true};
  if(MI.over)return{a:"Pause vorbei – weiter",b,over:true};if(HOLD)return{a:"Halten angehalten",b,t:mmss(Math.ceil(HOLD.left)),l:"noch"};
  if(ss.wuEnd&&ss.wuEnd>Date.now())return{a:"Training läuft",b:`${n} · Aufwärmsätze`,t:mmss((ss.wuEnd-Date.now())/1000),l:"Pause",go:true};return{a:"Training läuft",b,...F()}}
function miDraw(){if(!miniOn())return;const I=miInfo(),el=$("#miniBar");if(!I||!el)return;el.classList.toggle("over",!!I.over);
  const set=(id,v)=>{const e=$(id);if(e.textContent!==v)e.textContent=v};set("#miA",I.a);set("#miB",I.b);set("#miT",I.t||"");set("#miL",I.t?I.l:"");$("#miTime").hidden=!I.t;
  el.setAttribute("aria-label",`${I.a}. ${I.b}${I.t?`. ${I.l} ${I.t}`:""}. Zurück ins Training`);
  if(I.go&&!MI.t)MI.t=setInterval(miDraw,1000);else if(!I.go&&MI.t){clearInterval(MI.t);MI.t=null}}/* Takt nur, solange eine Zeit läuft: höchstens 1× je Sekunde */
/* ================= HAKEN ================= */
{const put=sel=>{const e=$(sel);if(e&&!e.parentNode.querySelector(".miniBtn")){e.insertAdjacentHTML("beforebegin",miBtn);e.previousElementSibling.onclick=miniGo}};
  const _t=renderTrain;renderTrain=function(){_t();put("#tInfo");miDraw()};
  const _r=renderRest;renderRest=function(){_r();const b=$("#restInner .tbar");if(b&&!b.querySelector(".miniBtn")){b.insertAdjacentHTML("beforeend",miBtn);b.lastElementChild.onclick=miniGo}miDraw()};
  const _y=yRender;yRender=function(){_y();if(S.yrun&&S.yrun.ph!=="done")put("#yInfo");miDraw()};
  const _k=kfRender;kfRender=function(){_k();if(S.frun&&S.frun.ph!=="done")put("#kfInfo");miDraw()}}
{const _e=endRest;endRest=function(){if(miniOn()){MI.over=true;const s=S.session&&S.session.log[S.session.ei];_e();if(s)vib([80,60,80]);return}_e()}}
{const _a=closeTrain,_b=yClose,_c=kfClose;closeTrain=function(){miniOff();_a()};yClose=function(){miniOff();_b()};kfClose=function(){miniOff();_c()}}
{const _a=openTrain,_b=yOpen,_c=kfOpen;openTrain=function(){if(miniOn()&&miWhich()==="train"){miniBack();return}_a()};yOpen=function(){if(miniOn()&&miWhich()==="yoga"){miniBack();return}_b()};kfOpen=function(){if(miniOn()&&miWhich()==="fight"){miniBack();return}_c()}}
/* Sperren: nichts darf die laufende Einheit ersetzen oder verändern */
const miNo=t=>{toast(t);return false};const MI_ONE="Erst das laufende Training beenden",MI_LATER="Erst nach dem Training änderbar";
{const w=(f,t)=>function(...a){return miniOn()?miNo(t):f.apply(this,a)};
  yStart=w(yStart,MI_ONE);kfStart=w(kfStart,MI_ONE);hgRun=w(hgRun,MI_ONE);beginUnit=w(beginUnit,MI_ONE);startSession=w(startSession,MI_ONE);
  importBackup=w(importBackup,MI_ONE);importBackupText=w(importBackupText,MI_ONE);adaptSession=(f=>function(){return miniOn()?false:f()})(adaptSession)}
document.addEventListener("click",e=>{if(!miniOn()||!e.target.closest)return;const no=t=>{e.stopImmediatePropagation();e.preventDefault();toast(t)};
  if(e.target.closest("#reset"))no(MI_ONE);else if(e.target.closest("[data-deload],[data-adl],#dlOn,#d2Yes"))no(MI_LATER)},true);
{const _d=d2Card;d2Card=function(){return miniOn()?"":_d()}}
{const _h=renderHome;renderHome=function(){_h();if(miniOn()&&!S.session){const b=$("#startBtn");if(b){b.textContent="Weiter trainieren";b.onclick=miniBack}}};RENDER.home=renderHome}
/* Android-Zurück: in der Trainingsansicht minimieren (nie beenden), im Menü zurück ins Training. Offene Blätter schließen wie bisher zuerst; „Halten“ wird angehalten. */
{const _b=window.appBack;window.appBack=function(){if(!$("#onb").hidden)return;if(!$("#sheetBg").hidden){if(HOLD&&!miniOn()){miniGo();return}return _b()}if(miniOn()){miniBack();return}
    const k=miWhich();if(k&&!(k==="yoga"&&S.yrun.ph==="done")&&!(k==="fight"&&S.frun.ph==="done")){miniGo();return}return _b()}}
{const st=document.createElement("style");st.textContent=`body.mini #train,body.mini #rest,body.mini #yoga,body.mini #fight,body.pip #miniBar{display:none!important}
#miniBar{position:fixed;left:0;right:0;bottom:calc(var(--tabh,58px) - 1px);z-index:5;display:flex;align-items:center;gap:12px;min-height:58px;padding:8px max(14px,env(safe-area-inset-right,0px)) 8px max(14px,env(safe-area-inset-left,0px));text-align:left;background:var(--sheet1);border-top:2px solid var(--arc);color:var(--fg);box-shadow:0 -8px 24px rgba(0,0,0,.35)}
#miniBar .mt{flex:1;min-width:0;display:flex;flex-direction:column;gap:1px}#miA{font-family:var(--display);font-weight:700;font-size:15px;letter-spacing:.06em;text-transform:uppercase;color:var(--arc)}#miB{font-size:13.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#miTime{display:flex;flex-direction:column;align-items:flex-end;flex:none;line-height:1.1}#miT{font-size:22px}#miL{font-size:12px;color:var(--muted)}#miniBar>svg{width:22px;height:22px;flex:none;stroke:var(--arc);fill:none;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
#miniBar.over{background:var(--arc);border-top-color:var(--arc);color:var(--accent-ink)}#miniBar.over #miA{color:var(--accent-ink);font-size:17px}#miniBar.over>svg{stroke:var(--accent-ink)}
body.mini main{padding-bottom:172px}.miniBtn svg{width:22px;height:22px;stroke:currentColor;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}.tbar>.miniBtn+.iconbtn{margin-left:-2px}
@media(max-width:399px){.tbar{gap:7px}.tbar .label{letter-spacing:.03em;font-size:12px}}`;document.head.appendChild(st);
  const b=document.createElement("button");b.id="miniBar";b.type="button";b.hidden=true;b.innerHTML=`<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 15l7-7 7 7"/></svg><span class="mt"><span id="miA" role="status"></span><span id="miB"></span></span><span id="miTime"><span class="num" id="miT"></span><span id="miL"></span></span>`;
  b.onclick=()=>{audio();miniBack()};document.body.insertBefore(b,$("#train"));
  const f=()=>{const h=$(".tabs").offsetHeight;if(h)document.body.style.setProperty("--tabh",h+"px")};f();window.addEventListener("resize",f);if(document.fonts&&document.fonts.ready)document.fonts.ready.then(f)}
/* App-Neustart durch Android, während minimiert war: Balken und Training sind wieder da */
function miniBoot(){const ss=S.session;if(!ss||!ss.min)return;delete ss.min;const late=ss.restEnd&&ss.restEnd<=Date.now();if(!miVis("train"))openTrain();miniGo();if(late){ss.restEnd=null;delete ss.restStart;save();MI.over=true;miDraw()}}
/* 3.37 (@ Joschy): Bildschirm nur im Training anlassen (Akku). Training = Kraft (auch Pause und Aufwärmen), Yoga, Kampf, Hängen, freier Timer, auch minimiert.
   Fertig-Ansichten zählen nicht mehr. Gemeldet wird nur ein Wechsel; ohne Takt, der Beobachter und nativeState geben Bescheid. */
let WAKE=null;
const HG_READY=18e4;
function wakeWant(){const r=S.timer&&S.timer.run;if(r&&!r.paused&&!r.fired)return true;
  if(S.session&&S.session.phase!=="done"&&(miVis("train")||miVis("rest")))return true;
  if(S.yrun&&S.yrun.ph!=="done"&&miVis("yoga")||S.frun&&S.frun.ph!=="done"&&miVis("fight"))return true;
  return miVis("sheetBg")&&!!$("#hgBtns")&&!(HGR&&(HGR.ph==="result"||HGR.ph==="done"||HGR.ph==="ready"&&Date.now()-HGR.at>=HG_READY))/* 3.39: „Bereit“ hält das Licht höchstens 3 min an */}
function wakeSync(){const on=wakeWant();if(on===WAKE)return;WAKE=on;try{if(window.Android&&Android.keepOn)Android.keepOn(on)}catch(e){hgErr("Bildschirm anlassen",e)}}
{const _n=nativeState;nativeState=function(f){_n(f);wakeSync()};const mo=new MutationObserver(wakeSync);mo.observe(document.body,{subtree:true,attributes:true,attributeFilter:["hidden"]});mo.observe($("#sheet"),{childList:true});setTimeout(wakeSync,0)}
