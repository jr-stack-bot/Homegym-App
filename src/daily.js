/* ================= 3.24 · MORGEN-CHECK · AMPEL · LEICHTE WOCHE · HANDY WEG · GEWICHTSZIEL · ALLTAG (@ Joschy) =================
   Homegym 3.24 @ Joschy. Wird von tools/build_html.py an der Stelle des Markers DAILY in app.html eingesetzt.

   Daten: S.daily = {v:1, cfg:{…}, days:{"JJJJ-MM-TT":{sl,en,mk,wa,td,skip,t,amp}}, rem:"JJJJ-MM-TT"}
     sl  Schlaf in Stunden (0–14, 0,5er-Schritte)      en  Energie 1–5        mk  Muskelkater 1–5
     wa  Wasser-Gläser (250 ml, über den Tag abhakbar)  td  von Hand "Trainingstag" (sonst: Training heute gespeichert/läuft)
     skip Check heute übersprungen (nachholbar)          t   Zeitpunkt des Speicherns
     bt  (3.25) gestern pünktlich im Bett ja/nein (optional)
     amp {l:"g"|"y"|"r", c:"lite"|"normal"}  Ampel des Tages und Joschys Wahl (nur bei Gelb/Rot)
     act (3.26 B1) [{k:"kampf"|"yoga"|"lauf"|"sonst", min:5–600, h:1–5}] Aktivitäten außerhalb der App (Verein, Kurs …), höchstens 8 pro Tag
     note (3.26 B4) Notiz zum Tag (Text, höchstens 300 Zeichen)
   cfg.mrem/mremT (3.26 B8): Morgen-Erinnerung „Morgen-Check (20 s)“ an/aus und Uhrzeit (Standard an, 06:00).
   Das Körpergewicht bleibt in S.body (eine Quelle für Verlauf, Eiweiß-Ziel und Gewichtsziel).
   dlyNorm ist tolerant und idempotent (Start-Migration und Backup); alte Stände/Backups ohne Feld = leere Liste + Standardwerte.

   Regeln (dokumentiert in /home/claude/v324/STAND.md):
   - Ampel aus Schlaf (h), Energie (1–5), Muskelkater (1–5), nur wenn alle drei eingetragen sind:
       Rot   = (Schlaf < 6 und Energie < 3) oder Muskelkater 5
       Gelb  = sonst, wenn eine Bedingung grenzwertig ist: Schlaf < 6,5 oder Energie ≤ 2 oder Muskelkater 4
       Grün  = sonst
     Vorschlag Gelb: 1 Satz weniger pro Übung (mind. 1, Bonus unverändert), Gewichte normal.
     Vorschlag Rot:  1 Satz weniger pro Übung und ca. 80 % Gewicht (auf vorhandene Scheiben/Paare gerundet).
     In der leichten Woche (Gewicht schon 60 %) bleibt es bei 1 Satz weniger. Bis zum Muskelversagen wie bisher.
     Annehmen/Ablehnen ist ein Tipp, die Wahl steht in S.daily.days[heute].amp. Ohne Check: neutraler Hinweis, keine Ampel.
   - Leichte Woche: Block 4 des 4-Wochen-Zyklus = automatisch ca. 60 % vom letzten normalen Arbeitsgewicht (Einstellung, Standard an).
     Übungen, Sätze und Wiederholungsziele bleiben. Leichte Einheiten (Woche 4, Entlastung, Ampel) zählen für die Steigerung nicht.
   - Gewichtstrend: lineare Regression der Wiegungen der letzten 28 Tage (mind. 2 Werte über ≥ 10 Tage) in kg/Monat;
     Hinweis, wenn der Trend über 1,5 × Ziel-Tempo liegt (Standard 0,5 → 0,75 kg/Monat).
   - Zusammenhänge: einfache Durchschnitte, erst ab 7 Checks und je Gruppe mindestens 4 Tage bzw. 3 Trainings. */
const GLASS_ML=250;
const DLY_DEF={glass:10,glassT:12,wDay:1,bed:"22:15",wake:"05:45",rem:true,remT:"21:45",gLo:74,gHi:75,rate:.5,ampRef:"own",mrem:true,mremT:"06:00"};
/* 3.26 B1 (@ Joschy): Aktivitäten außerhalb der App – [Schlüssel, Name, Standard-Minuten, Standard-Härte]. Dauer und Härte kommen beim nächsten Mal vom letzten Eintrag derselben Art. */
const ACT_K=[["kampf","Kampfsport",90,4],["yoga","Yoga-Kurs",60,2],["lauf","Laufen",30,3],["sonst","Sonstiges",45,3]];
const ACT_OF=Object.fromEntries(ACT_K.map(a=>[a[0],a]));const ACT_H=["locker","leicht","mittel","hart","sehr hart"];const NOTE_MAX=300;
function noteNorm(v){return typeof v==="string"?v.replace(/[\u0000-\u001f\u2028\u2029]+/g," ").trim().slice(0,NOTE_MAX):""}
/* 3.25 B7: Gelb-Schwelle für Schlaf persönlich: Ø der 14 Nächte davor − 0,5 h, begrenzt auf 5,5–6,5 h (mind. 5 Einträge, sonst 6,5 h). Rot bleibt fest. */
const AMP_RULE={slR:6,enR:3,mkR:5,slY:6.5,enY:2,mkY:4,slYmin:5.5,slRef:.5,slN:5,slDays:14};
const AMP_TXT={g:"Grün",y:"Gelb",r:"Rot"};
const EN_L=["leer","müde","okay","gut","top"],MK_L=["keiner","leicht","mittel","deutlich","stark"];
const WDN=["Montag","Dienstag","Mittwoch","Donnerstag","Freitag","Samstag","Sonntag"];
const TIMERE=/^([01]\d|2[0-3]):[0-5]\d$/;
function dlyNorm(d){const obj=v=>!!v&&typeof v==="object"&&!Array.isArray(v);const o={v:1,cfg:{...DLY_DEF},days:{}};if(!obj(d))return o;
  const c=obj(d.cfg)?d.cfg:{};const int=(v,lo,hi,df)=>Number.isInteger(+v)&&v!==""&&v!==null&&+v>=lo&&+v<=hi?+v:df;const num=(v,lo,hi,df)=>typeof v==="number"&&isFinite(v)&&v>=lo&&v<=hi?v:df;
  o.cfg.glass=int(c.glass,4,20,DLY_DEF.glass);o.cfg.glassT=Math.max(o.cfg.glass,int(c.glassT,4,24,Math.max(o.cfg.glass,DLY_DEF.glassT)));o.cfg.wDay=int(c.wDay,1,7,DLY_DEF.wDay);
  for(const k of["bed","wake","remT","mremT"])o.cfg[k]=TIMERE.test(String(c[k]))?String(c[k]):DLY_DEF[k];o.cfg.rem=typeof c.rem==="boolean"?c.rem:DLY_DEF.rem;o.cfg.mrem=typeof c.mrem==="boolean"?c.mrem:DLY_DEF.mrem;
  o.cfg.gLo=Math.round(num(c.gLo,30,250,DLY_DEF.gLo)*10)/10;o.cfg.gHi=Math.round(num(c.gHi,30,250,DLY_DEF.gHi)*10)/10;if(o.cfg.gHi<o.cfg.gLo)o.cfg.gHi=o.cfg.gLo;
  o.cfg.rate=Math.round(num(c.rate,.1,2,DLY_DEF.rate)*100)/100;o.cfg.ampRef=c.ampRef==="fix"?"fix":"own";
  const D=obj(d.days)?d.days:{};const keys=Object.keys(D).filter(k=>validDk(k)&&obj(D[k])).sort().slice(-4000);/* 3.34: rund 11 Jahre, vorher verschwanden Checks nach 800 Tagen */
  for(const k of keys){const x=D[k],e={};
    if(typeof x.sl==="number"&&isFinite(x.sl)&&x.sl>=0&&x.sl<=14)e.sl=Math.round(x.sl*2)/2;
    for(const f of["en","mk"])if(Number.isInteger(x[f])&&x[f]>=1&&x[f]<=5)e[f]=x[f];
    if(Number.isInteger(x.wa)&&x.wa>=0&&x.wa<=30)e.wa=x.wa;
    if(x.td===true)e.td=true;if(x.skip===true)e.skip=true;if(typeof x.bt==="boolean")e.bt=x.bt;/* 3.25 A11: gestern pünktlich im Bett */if(typeof x.t==="number"&&isFinite(x.t)&&x.t>0)e.t=x.t;
    if(Array.isArray(x.act)){const a=x.act.filter(z=>obj(z)&&ACT_OF[z.k]&&Number.isInteger(z.min)&&z.min>=5&&z.min<=600&&Number.isInteger(z.h)&&z.h>=1&&z.h<=5).slice(0,8).map(z=>({k:z.k,min:z.min,h:z.h}));if(a.length)e.act=a}/* 3.26 B1 */
    {const n=noteNorm(x.note);if(n)e.note=n}/* 3.26 B4 */
    if(obj(x.amp)&&AMP_TXT[x.amp.l]&&(x.amp.c==null||x.amp.c==="lite"||x.amp.c==="normal"))e.amp=x.amp.c?{l:x.amp.l,c:x.amp.c}:{l:x.amp.l};
    if(Object.keys(e).length)o.days[k]=e}
  if(validDk(d.rem))o.rem=d.rem;return o}
function dly(){if(!S.daily||S.daily.v!==1||!S.daily.cfg||!S.daily.days)S.daily=dlyNorm(S.daily);return S.daily}
function dlyCfg(){return dly().cfg}
function dlyDay(dk){return dly().days[dk]||null}
function dlyFull(e){return!!e&&e.sl!=null&&e.en!=null&&e.mk!=null}
function dlyPut(dk,patch){const D=dly().days;const e={...(D[dk]||{}),...patch};for(const k of Object.keys(e))if(e[k]==null)delete e[k];if(Object.keys(e).length)D[dk]=e;else delete D[dk];return e}
const tMin=s=>{const[h,m]=String(s).split(":").map(Number);return h*60+m};
/* Schlaf-Vorschlag aus Schlafenszeit und Wecker (22:15 → 05:45 = 7,5 h), auf 0,5 h gerundet */
function sleepSuggest(){const c=dlyCfg();let d=tMin(c.wake)-tMin(c.bed);if(d<=0)d+=1440;return Math.round(d/30)/2}
function trainedOn(dk){return!!sesByDay()[dk]||(dk===todayKey()&&!!S.session)}/* 3.25 C10: über die zwischengespeicherte Tagesliste */
function isTrainDay(dk){const e=dlyDay(dk);return!!(e&&e.td)||trainedOn(dk)}
function glassGoal(dk){const c=dlyCfg();return isTrainDay(dk)?c.glassT:c.glass}
function wdOf(dk){return(new Date(dT(dk)).getDay()+6)%7+1}
function weighDay(dk){return wdOf(dk)===dlyCfg().wDay}
const fH=v=>f1(v)+" h",fL=n=>f1(n*GLASS_ML/1000)+" l";
/* ---- Ampel ---- */
function slBase(dk){const D=dly().days;const a=[];for(let i=1;i<=AMP_RULE.slDays;i++){const e=D[dkShift(dk,-i)];if(e&&e.sl!=null)a.push(e.sl)}return a.length>=AMP_RULE.slN?avg(a):null}
function slThrY(dk){const R=AMP_RULE;if(dlyCfg().ampRef==="fix")return{t:R.slY,b:null};const b=slBase(dk||todayKey());if(b==null)return{t:R.slY,b:null};
  return{t:Math.min(R.slY,Math.max(R.slYmin,Math.round((b-R.slRef)*4)/4)),b}}
function ampel(e,dk){if(!dlyFull(e))return null;const R=AMP_RULE;const why=[];dk=dk||todayKey();
  if((e.sl<R.slR&&e.en<R.enR)||e.mk>=R.mkR){if(e.sl<R.slR&&e.en<R.enR)why.push(`Schlaf ${fH(e.sl)}`,`Energie ${e.en}`);if(e.mk>=R.mkR)why.push(`Muskelkater ${e.mk}`);return{l:"r",why}}
  const th=slThrY(dk);const ref=th.b!=null?` (dein Schnitt ${fH(Math.round(th.b*10)/10)})`:"";
  if(e.sl<th.t)why.push(`Schlaf ${fH(e.sl)}${ref}`);
  else{const D=dly().days;const p1=D[dkShift(dk,-1)],p2=D[dkShift(dk,-2)];if(p1&&p2&&p1.sl!=null&&p2.sl!=null){const a3=(e.sl+p1.sl+p2.sl)/3;if(a3<th.t)why.push(`3 kurze Nächte (Ø ${fH(Math.round(a3*10)/10)})`)}}
  if(e.en<=R.enY)why.push(`Energie ${e.en}`);if(e.mk>=R.mkY)why.push(`Muskelkater ${e.mk}`);
  return why.length?{l:"y",why}:{l:"g",why:[]}}
function ampRuleTxt(){const th=slThrY(todayKey());return`Rot: Schlaf unter 6 h und Energie unter 3 oder Muskelkater 5. Gelb: Schlaf unter ${fH(th.t)}${th.b!=null?` (dein Schnitt ${fH(Math.round(th.b*10)/10)} − 0,5 h, höchstens 6,5 h)`:""} oder 3 Nächte im Schnitt darunter, Energie 1–2 oder Muskelkater 4.`}
function ampToday(){return ampel(dlyDay(todayKey()),todayKey())}
function ampChoice(){const a=ampToday();const e=dlyDay(todayKey());return a&&a.l!=="g"&&e&&e.amp&&e.amp.l===a.l&&e.amp.c?e.amp.c:null}
function setAmpChoice(c){const a=ampToday();if(!a)return;dlyPut(todayKey(),{amp:{l:a.l,c}});save()}
/* leichte Woche: Block 4 automatisch (Einstellung), dazu die bisherige Entlastung von Hand */
function dlAuto(week){return S.settings.autoDeload!==false&&+week===4}
function dlOn(week){return!!S.settings.deload||dlAuto(week)}
function curWeek(){return S.session&&S.session.week?S.session.week:prog().block}
function liteText(l,week){return l==="r"&&!dlOn(week)?"1 Satz weniger pro Übung und ca. 80 % Gewicht":"1 Satz weniger pro Übung, Gewichte wie geplant"}
/* leichtere Einheit nach Ampel: Bonus/Griffkraft bleiben, jede andere Übung 1 Satz weniger (mind. 1) */
function liteItems(items,l){return l?items.map(x=>x.fin?x:{...x,sets:Math.max(1,x.sets-1)}):items}
function liteW(ex,w,l,week){if(l!=="r"||dlOn(week)||!(+w>0))return w;return Math.max(EX[ex].type==="bar"?(+S.settings.bar||20):0,wNear(ex,w*.8))}
/* 3.29: kompakt (Vorschlag und Wahl stehen vor dem Start-Knopf, der bei 360×780 ohne Scrollen sichtbar bleibt). Bei Gelb/Rot auch vor einer weiteren Einheit am selben Tag;
   Grün und „kein Check“ nach dem Training nicht mehr. Der ausführliche Aktivitäts-Hinweis steht zusätzlich im Vorschlags-Blatt beim Start. */
function ampBox(ss){if(ss)return"";const dk=todayKey();const e=dlyDay(dk);const a=ampel(e,dk);const ah=actHint(dk);const dl=dlOn(curWeek());
  if((!a||a.l==="g")&&doneUnits().length)return"";const ahH=ah?`<span id="ampAct">${esc(ah)}</span>`:"";const go=dl?"leicht trainieren wie geplant":"normal trainieren";
  if(!a)return`<div class="amp amp-n" id="ampBox"><i class="dot"></i><div class="fine">${e&&e.skip?"Check übersprungen":"Noch kein Morgen-Check"}: keine Ampel, ${go}.${ahH?"<br>"+ahH:""}</div></div>`;
  if(a.l==="g")return`<div class="amp amp-g${ahH?" ampc":""}" id="ampBox">${ahH?"":`<i class="dot"></i>`}<div class="fine">${ahH?`<i class="dot"></i>`:""}<b>Ampel: Grün</b> · ${go}.${ahH?"<br>"+ahH:""}</div></div>`;
  const c=ampChoice();const w=curWeek();
  return`<div class="amp amp-${a.l} ampc" id="ampBox"><div class="fine"><i class="dot"></i><b>Ampel: ${AMP_TXT[a.l]}</b> · ${esc(a.why.join(", "))}<br><b>Vorschlag:</b> leichtere Einheit – ${liteShort(a.l,w)}. Du entscheidest.${ahH?"<br>"+ahH:""}</div>
   <div class="seg" role="group" aria-label="Vorschlag"><button data-amp="lite" aria-pressed="${c==="lite"}">Leichter</button><button data-amp="normal" aria-pressed="${c==="normal"}">${dl?"Wie geplant":"Normal"}</button></div></div>`}
function liteShort(l,week){return l==="r"&&!dlOn(week)?"1 Satz weniger, ca. 80 % Gewicht":"1 Satz weniger, Gewichte wie geplant"}
function bindAmp(){for(const b of document.querySelectorAll("[data-amp]"))b.onclick=()=>{setAmpChoice(b.dataset.amp);renderHome();toast(b.dataset.amp==="lite"?"Leichtere Einheit gewählt":dlOn(curWeek())?"Training wie geplant":"Normal trainieren")}}
/* vor dem Start: Gelb/Rot ohne Wahl → kurzer Vorschlag, sonst direkt los */
function ampStart(plan,go){const a=ampToday();if(!a||a.l==="g"){go(null);return}const c=ampChoice();if(c){go(c==="lite"?a.l:null);return}
  const ah=actHint(todayKey());
  openSheet(`<h2 style="font-size:26px">Ampel: ${AMP_TXT[a.l]}</h2><p class="muted" style="margin:0">${esc(a.why.join(", "))}. Vorschlag für heute: <b>leichtere Einheit</b> – ${liteText(a.l,curWeek())}. Bis zum Muskelversagen wie immer, nur weniger Gesamtlast.${ah?`<br>${esc(ah)}`:""}</p>
    <button class="btn primary block" id="ampYes">Leichter trainieren</button><button class="btn block" id="ampNo">${dlOn(curWeek())?"Wie geplant trainieren":"Normal trainieren"}</button>`);
  $("#ampYes").onclick=()=>{setAmpChoice("lite");closeSheet();go(a.l)};$("#ampNo").onclick=()=>{setAmpChoice("normal");closeSheet();go(null)}}
/* ---- 3.26 B1 (@ Joschy): Aktivität schnell eintragen – Kampfsport (Verein), Yoga-Kurs, Laufen, Sonstiges mit Dauer und Härte 1–5.
   3 Taps von der Startseite: „+ Aktivität“ → Art (Dauer/Härte vom letzten Mal) → Speichern. Gespeichert in S.daily.days[Tag].act.
   Nur Hinweis in der Ampel (die Farbe bleibt aus Schlaf/Energie/Kater), eigene Zeile im Alltag-Raster, eigener Zusammenhang, im Export. ---- */
function actList(dk){const e=dlyDay(dk);return e&&Array.isArray(e.act)?e.act:[]}
function actLast(k){const D=dly().days;const ks=Object.keys(D).sort();for(let i=ks.length-1;i>=0;i--){const a=(D[ks[i]].act||[]).filter(x=>x.k===k);if(a.length)return a[a.length-1]}return null}
function actTxt(x,short){const a=ACT_OF[x.k];return`${a?a[1]:x.k} ${x.min} min${short?` · H${x.h}`:` (Härte ${x.h})`}`}
/* Hinweis für die Ampel: gestern oder heute schon eine Aktivität ab Härte 3, dazu der Muskelkater von heute */
function actHint(dk){const t=actList(dk).filter(x=>x.h>=3),y=actList(dkShift(dk,-1)).filter(x=>x.h>=3);if(!t.length&&!y.length)return"";const e=dlyDay(dk);
  const parts=[...(y.length?["Gestern "+y.map(x=>actTxt(x)).join(", ")]:[]),...(t.length?["Heute schon "+t.map(x=>actTxt(x)).join(", ")]:[])];
  const mk=e&&e.mk?e.mk:null;const hard=[...t,...y].some(x=>x.h>=4);
  return`${parts.join(" · ")}${mk?`, Muskelkater ${mk}`:""}.${hard&&mk>=4?" Das zählt mit: nimm heute ruhig die leichtere Einheit.":hard?" Achte heute auf die beanspruchten Muskeln.":""}`}
function actHomeHtml(){if(!(S.profile&&S.profile.name))return"";const dk=todayKey();const L=actList(dk);
  return`<section id="actHome"><div class="card actcard" id="actCard"><div class="row between"><div class="label">Aktivität heute</div><button class="btn small" id="actAdd">+ Aktivität</button></div>
   ${L.length?`<div class="row" style="flex-wrap:wrap;gap:6px" id="actToday">${L.map((x,i)=>`<span class="chip actchip">${esc(actTxt(x,true))}<button type="button" class="actdel" data-actdel="${i}" aria-label="${esc(actTxt(x))} löschen">×</button></span>`).join("")}</div>`
     :""}</div></section>`}
function actHomeBind(){const a=$("#actAdd");if(a)a.onclick=()=>openAct();
  for(const b of document.querySelectorAll("[data-actdel]"))b.onclick=()=>{const i=+b.dataset.actdel;const dk=todayKey();const L=actList(dk).slice();const x=L[i];if(!x)return;
    confirmSheet("Aktivität löschen?",actTxt(x)+" von heute.","Löschen",()=>{L.splice(i,1);dlyPut(dk,{act:L.length?L:undefined});save();renderHome()})}}
function openAct(dk0){const A={dk:dk0||todayKey(),k:null,min:0,h:3};
  const draw=()=>{const y=dkShift(todayKey(),-1);
    $("#sheet").innerHTML=`<div class="row between"><h2 style="font-size:24px">Aktivität eintragen</h2><button class="iconbtn" data-close aria-label="Schließen">${xIco}</button></div>
     <div class="seg" role="radiogroup" aria-label="Tag"><button type="button" data-actday="${todayKey()}" aria-pressed="${A.dk===todayKey()}">Heute</button><button type="button" data-actday="${y}" aria-pressed="${A.dk===y}">Gestern</button></div>
     <div class="actgrid" role="radiogroup" aria-label="Art">${ACT_K.map(([k,n])=>`<button type="button" class="btn${A.k===k?" primary":""}" data-actk="${k}" aria-pressed="${A.k===k}">${n}</button>`).join("")}</div>
     ${A.k?`<div class="field"><span class="label">Dauer</span><div class="stepper"><div class="ctl"><button type="button" data-actmin="-1" aria-label="kürzer">−</button><span class="val" id="actMin">${A.min}<small style="font-size:16px"> min</small></span><button type="button" data-actmin="1" aria-label="länger">+</button></div></div></div>
      <div class="field"><span class="label">Härte</span>${pick5("acth",A.h,ACT_H)}</div>
      <button class="btn primary block" id="actSave">Speichern</button>`:`<p class="muted fine" style="margin:0">Art antippen – Dauer und Härte kommen vom letzten Mal und lassen sich ändern. Zählt für den Ampel-Hinweis, die Alltag-Übersicht und den Export.</p>`}`;
    for(const b of document.querySelectorAll("#sheet [data-close]"))b.onclick=closeSheet;
    for(const b of document.querySelectorAll("[data-actday]"))b.onclick=()=>{A.dk=b.dataset.actday;draw()};
    for(const b of document.querySelectorAll("[data-actk]"))b.onclick=()=>{const k=b.dataset.actk;const l=actLast(k);A.k=k;A.min=l?l.min:ACT_OF[k][2];A.h=l?l.h:ACT_OF[k][3];draw()};
    for(const b of document.querySelectorAll("[data-actmin]"))b.onclick=()=>{const d=+b.dataset.actmin;const st=A.min<30||(A.min===30&&d<0)?5:15;A.min=Math.max(5,Math.min(600,A.min+st*d));draw()};
    for(const b of document.querySelectorAll("[data-acth]"))b.onclick=()=>{A.h=+b.dataset.acth;draw()};
    const sv=$("#actSave");if(sv)sv.onclick=()=>{const L=actList(A.dk).slice();if(L.length>=8){toast("Höchstens 8 Aktivitäten pro Tag");return}
      L.push({k:A.k,min:A.min,h:A.h});dlyPut(A.dk,{act:L});save();closeSheet();vib(20);toast(actTxt({k:A.k,min:A.min,h:A.h})+" gespeichert");if(TAB==="home")renderHome();else if(TAB==="hist")renderHsub()}};
  openSheet("");draw()}
/* ---- Morgen-Check: Formular (auf der Startseite oder als Blatt zum Bearbeiten) ---- */
let DLY_OPEN=false,DLY_DRAFT=null;
/* Gewicht: der letzte Wert ist nur Hinweis. Gespeichert wird erst nach einem Tipp (Stepper ab dem letzten Wert oder „gleich geblieben“), sonst nichts (Abnahme 3.24: kein alter Wert als heutiges Gewicht). */
function dlyDraft(dk){const e=dlyDay(dk)||{};const b=bodyList().find(x=>x.d===dk);const last=bodyList().filter(x=>x.d<dk).pop();
  return{dk,sl:e.sl!=null?e.sl:sleepSuggest(),en:e.en||null,mk:e.mk||null,wa:e.wa||0,td:!!e.td,bt:typeof e.bt==="boolean"?e.bt:null,note:e.note||"",noteOn:!!e.note,more:dk!==todayKey()||!!e.note||typeof e.bt==="boolean",kg:b?+b.kg:last?+last.kg:bodyKg(),kgOn:!!b||(weighDay(dk)&&!b),kgHad:!!b,kgSet:!!b,last:last?{d:last.d,kg:+last.kg}:null}}
const GLASS_SVG=`<svg viewBox="0 0 24 30" aria-hidden="true"><path class="gw" d="M5.6 9h12.8l-1.3 17.2a2 2 0 0 1-2 1.8H8.9a2 2 0 0 1-2-1.8z"/><path class="go" d="M3.5 3h17l-2 24.4a2 2 0 0 1-2 1.6H7.5a2 2 0 0 1-2-1.6z"/></svg>`;
function glassRow(n,goal,attr){const cnt=Math.max(goal,Math.min(30,n>=goal?n+1:goal));let h="";for(let i=1;i<=cnt;i++)h+=`<button type="button" class="gl${i<=n?" on":""}${i>goal?" ex":""}" ${attr}="${i}" aria-label="Glas ${i}${i<=n?" (getrunken)":""}" aria-pressed="${i<=n}">${GLASS_SVG}</button>`;return`<div class="glasses">${h}</div>`}
function glassTap(n,i){return i<=n?i-1:i}
/* 3.25 A4: eine Flasche 0,5 l = 2 Gläser mit einem Tipp */
const BOTTLE=Math.max(1,Math.round(500/GLASS_ML));
function bottleBtn(attr){return`<button type="button" class="chip bottle" ${attr}>+ Flasche 0,5 l</button>`}
function pick5(name,val,labels){return`<div class="seg dpick" role="radiogroup">${[1,2,3,4,5].map(v=>`<button type="button" role="radio" data-${name}="${v}" aria-pressed="${val===v}" aria-checked="${val===v}"><b>${v}</b><small>${labels[v-1]}</small></button>`).join("")}</div>`}
function dlyFormHtml(d,sheet){const c=dlyCfg();const g=glassGoal(d.dk);const wd=weighDay(d.dk);const today=d.dk===todayKey();const sug=sleepSuggest();
  const dKgBox=`<div class="field" id="dKgBox">${d.kgOn?`<div class="row between"><span class="label">Gewicht${wd?` · Wiegetag`:""}</span><button type="button" class="linkbtn" id="dKgOff">${wd&&!d.kgHad?"heute nicht":"nicht speichern"}</button></div>
     <div class="stepper"><div class="ctl"><button type="button" data-dkg="-1" aria-label="weniger">−</button><span class="val" id="dKg">${d.kgSet?fmtKg(d.kg):"–"}<small style="font-size:16px"> kg</small></span><button type="button" data-dkg="1" aria-label="mehr">+</button></div></div>
     ${!d.kgSet&&d.last?`<div class="row between" style="flex-wrap:wrap;gap:6px"><span class="muted fine" id="dKgLast">Letztes Mal ${fmtKg(d.last.kg)} kg (${fDs(dT(d.last.d))}). Mit − / + ab diesem Wert.</span><button type="button" class="chip" id="dKgSame">Gleich geblieben</button></div>`:""}
     <span class="muted fine">${wd?`Einmal pro Woche (${WDN[c.wDay-1]}) morgens wiegen, nach dem Aufstehen.`:"Optional nachgetragen. Fester Wiegetag: "+WDN[c.wDay-1]+"."}</span>`
    :`<button type="button" class="btn small ghost block" id="dKgOn">Gewicht ${wd?"eintragen (Wiegetag)":"nachtragen (optional)"}</button>`}</div>`;/* 3.29: Pflichtfelder zuerst (Schlaf, Energie, Kater; am Wiegetag Gewicht), der Rest eingeklappt */
  return`<div class="row between"><div><div class="label">Morgen-Check${today?"":" · "+esc(new Date(dT(d.dk)).toLocaleDateString("de-DE",{weekday:"short",day:"numeric",month:"short"}))}</div><h2 style="font-size:24px;margin-top:4px">Wie geht's dir${today?" heute":""}?</h2></div>${sheet?`<button class="iconbtn" data-close aria-label="Schließen">${xIco}</button>`:`<span class="tag">≈ 20 s</span>`}</div>
   <div class="field"><span class="label">Schlaf</span><div class="stepper"><div class="ctl"><button type="button" data-dsl="-1" aria-label="weniger Schlaf">−</button><span class="val" id="dSl">${f1(d.sl)}<small style="font-size:16px"> h</small></span><button type="button" data-dsl="1" aria-label="mehr Schlaf">+</button></div></div>
    <span class="muted fine" id="dSlHint">${d.sl===sug?`Vorschlag aus ${c.bed}–${c.wake} Uhr: ${fH(sug)}`:`<button type="button" class="linkbtn" id="dSlSug">Vorschlag aus ${c.bed}–${c.wake} Uhr: ${fH(sug)}</button>`}</span></div>
   <div class="field"><span class="label">Energie</span>${pick5("den",d.en,EN_L)}</div>
   <div class="field"><span class="label">Muskelkater</span>${pick5("dmk",d.mk,MK_L)}</div>
   ${hkRow(d.dk,true)}
   ${wd?dKgBox:""}
   <details class="hfold" id="dMore"${d.more?" open":""}><summary><span>Mehr: Wasser, Schlafenszeit, ${wd?"":"Gewicht, "}Notiz <small class="muted">optional</small></span><span class="chev" aria-hidden="true"></span></summary>
   <div class="field"><div class="row between"><span class="label">Wasser</span><span class="muted fine num" id="dWaTxt">${d.wa} / ${g} Gläser · ${fL(d.wa)} von ${fL(g)}</span></div>${glassRow(d.wa,g,"data-dwa")}
    <div class="row between" style="flex-wrap:wrap;gap:6px">${bottleBtn('id="dBottle"')}<span class="muted fine">Je Glas ${GLASS_ML} ml, über den Tag weiter abhaken.</span>${trainedOn(d.dk)?`<span class="tag">Trainingstag · ${c.glassT}</span>`:`<button type="button" class="chip" id="dTd" aria-pressed="${d.td}">Trainingstag · ${c.glassT}</button>`}</div></div>
   <div class="field"><span class="label">Gestern pünktlich im Bett (${c.bed})? <small class="opt">optional</small></span><div class="seg" role="radiogroup"><button type="button" data-dbt="1" aria-pressed="${d.bt===true}">Ja</button><button type="button" data-dbt="0" aria-pressed="${d.bt===false}">Nein</button></div></div>
   ${wd?"":dKgBox}
   <div class="field" id="dNoteBox">${d.noteOn?`<label class="label" for="dNote">Notiz zum Tag <small class="opt">optional</small></label><input type="text" id="dNote" maxlength="${NOTE_MAX}" value="${esc(d.note)}" placeholder="z. B. Schulter zwickt, wenig gegessen, Arzttermin">`
     :`<button type="button" class="linkbtn" id="dNoteOn" style="align-self:flex-start">+ Notiz zum Tag (optional)</button>`}</div>
   </details>
   <div class="row">${sheet?`<button type="button" class="btn ghost" data-close>Abbrechen</button>`:`<button type="button" class="btn ghost" id="dSkip">Überspringen</button>`}<button type="button" class="btn primary" id="dSave" style="flex:1">Speichern</button></div>`}
function dlyFormBind(root,d,sheet,after){const q=s=>root.querySelector(s);const redraw=()=>{root.innerHTML=dlyFormHtml(d,sheet);if(sheet)for(const b of root.querySelectorAll("[data-close]"))b.onclick=closeSheet;dlyFormBind(root,d,sheet,after)};
  for(const b of root.querySelectorAll("[data-dsl]"))b.onclick=()=>{d.sl=Math.max(0,Math.min(14,d.sl+.5*(+b.dataset.dsl)));redraw()};
  const sg=q("#dSlSug");if(sg)sg.onclick=()=>{d.sl=sleepSuggest();redraw()};
  for(const b of root.querySelectorAll("[data-den]"))b.onclick=()=>{d.en=+b.dataset.den;redraw()};
  for(const b of root.querySelectorAll("[data-dmk]"))b.onclick=()=>{d.mk=+b.dataset.dmk;redraw()};
  for(const b of root.querySelectorAll("[data-dwa]"))b.onclick=()=>{d.wa=glassTap(d.wa,+b.dataset.dwa);redraw()};
  hkBind(root);const mo=q("#dMore");if(mo)mo.ontoggle=()=>{d.more=mo.open};
  const td=q("#dTd");if(td)td.onclick=()=>{d.td=!d.td;redraw()};
  const bo=q("#dBottle");if(bo)bo.onclick=()=>{d.wa=Math.min(30,d.wa+BOTTLE);redraw()};
  for(const b of root.querySelectorAll("[data-dbt]"))b.onclick=()=>{const v=b.dataset.dbt==="1";d.bt=d.bt===v?null:v;redraw()};/* nochmal tippen = leer */
  const kon=q("#dKgOn");if(kon)kon.onclick=()=>{d.kgOn=true;redraw()};const koff=q("#dKgOff");if(koff)koff.onclick=()=>{d.kgOn=false;redraw()};
  for(const b of root.querySelectorAll("[data-dkg]"))b.onclick=()=>{d.kg=Math.max(30,Math.min(250,Math.round((d.kg+.1*(+b.dataset.dkg))*10)/10));d.kgSet=true;redraw()};
  const same=q("#dKgSame");if(same)same.onclick=()=>{d.kg=d.last.kg;d.kgSet=true;redraw()};
  const non=q("#dNoteOn");if(non)non.onclick=()=>{d.noteOn=true;redraw();const i=q("#dNote");if(i)i.focus()};const ni=q("#dNote");if(ni)ni.oninput=()=>{d.note=ni.value};/* 3.26 B4 */
  const sk=q("#dSkip");if(sk)sk.onclick=()=>{dlyPut(d.dk,{skip:true,wa:d.wa||undefined,td:d.td||undefined,note:noteNorm(d.note)||undefined});DLY_OPEN=false;DLY_DRAFT=null;save();after&&after("skip")};
  q("#dSave").onclick=()=>{dlySave(d);DLY_OPEN=false;DLY_DRAFT=null;after&&after("save");if(!sheet&&TAB==="home")window.scrollTo(0,0)/* 3.34: Ampel und Start-Knopf sind gleich zu sehen */}}
function dlySave(d){const old=dlyDay(d.dk);const a0=ampel(old,d.dk);
  const e=dlyPut(d.dk,{sl:d.sl,en:d.en||undefined,mk:d.mk||undefined,wa:d.wa,td:d.td||undefined,bt:typeof d.bt==="boolean"?d.bt:undefined,note:noteNorm(d.note)||undefined,skip:undefined,t:Date.now()});
  const a1=ampel(e,d.dk);if(e.amp&&(!a1||!a0||a1.l!==e.amp.l))delete e.amp;/* andere Ampel nach dem Bearbeiten: neu entscheiden */
  if(d.kgOn&&d.kgSet){const i=S.body.findIndex(b=>b.d===d.dk);if(i>=0)S.body[i].kg=d.kg;else{S.body.push({d:d.dk,kg:d.kg});S.body.sort((x,y)=>x.d<y.d?-1:x.d>y.d?1:0)}}
  else if(d.kgHad){/* vorher eingetragen, jetzt "nicht speichern": Eintrag dieses Tages bleibt unangetastet */}
  save();remSync();/* 3.26 B8: Morgen-Erinnerung heute nicht mehr nötig */toast(dlyFull(e)?"Morgen-Check gespeichert":"Gespeichert");return e}
function openCheck(dk){const d=dlyDraft(dk||todayKey());openSheet(`<div id="dlySheet" class="dlyform">${dlyFormHtml(d,true)}</div>`);const root=$("#dlySheet");dlyFormBind(root,d,true,()=>{closeSheet();if(TAB==="home")renderHome();else if(TAB==="hist")renderHsub()})}
/* ---- Startseite: Check (erster Start am Tag) oder kompakte Tageskarte mit Wasser ---- */
/* 3.29: Gläser-Raster einklappbar. Bei Gelb/Rot vor dem Training zunächst zu, damit Vorschlag und Start-Knopf ohne Scrollen sichtbar sind; „+ Flasche“ bleibt immer da. */
const GLF={k:"",v:null};
function glassOpen(a){const auto=!(a&&a.l!=="g"&&!S.session&&!doneUnits().length);const k=todayKey();return GLF.k===k&&GLF.v!=null?GLF.v:auto}
function dlyHomeHtml(){if(!(S.profile&&S.profile.name))return"";const dk=todayKey();const e=dlyDay(dk);const full=dlyFull(e);
  if(DLY_OPEN||(!full&&!(e&&e.skip))){if(!DLY_DRAFT||DLY_DRAFT.dk!==dk)DLY_DRAFT=dlyDraft(dk);return`<section id="dlyHome"><div class="card dlyform" id="dlyCard">${dlyFormHtml(DLY_DRAFT,false)}</div></section>`}
  const g=glassGoal(dk),wa=(e&&e.wa)||0;const b=bodyList().find(x=>x.d===dk);const a=ampel(e,dk);
  return`<section id="dlyHome"><div class="card" id="dlyCard"><div class="row between"><div class="label">Heute</div><button class="btn small ghost" id="dEdit">${full?"Check bearbeiten":"Check nachholen"}</button></div>
   ${full?`<div class="dsum${b?" w4":""}"><span><b class="num">${f1(e.sl)}</b> h Schlaf</span><span><b class="num">${e.en}</b>/5 Energie</span><span><b class="num">${e.mk}</b>/5 Kater</span>${b?`<span><b class="num">${fmtKg(b.kg)}</b> kg</span>`:""}${a&&(S.session||(a.l==="g"&&doneUnits().length))?`<span class="ampdot amp-${a.l}" title="Ampel ${AMP_TXT[a.l]}"><i class="dot"></i>${AMP_TXT[a.l]}</span>`:""}</div>`:`<div class="muted fine">Morgen-Check übersprungen. Du kannst ihn jederzeit nachholen.</div>`}
   <div class="wrow"><button type="button" class="wfold" id="hWaFold" aria-expanded="${glassOpen(a)}" aria-label="Gläser ${glassOpen(a)?"einklappen":"zeigen"}"><span class="label${isTrainDay(dk)?" wtd":""}">Wasser${isTrainDay(dk)?" · Trainingstag":""} <i class="chev"></i></span><span class="muted fine num" id="hWaTxt">${wa} / ${g} Gläser · ${fL(wa)} von ${fL(g)}</span></button>${bottleBtn('id="hBottle"')}</div>${glassOpen(a)?glassRow(wa,g,"data-hwa"):""}</div></section>`}
/* 3.29: Wiegetag ohne Gewicht – Knopf unter der nächsten Einheit, damit der Start-Knopf oben bleibt */
function weighHomeHtml(){const dk=todayKey();if(!(S.profile&&S.profile.name)||!weighDay(dk)||bodyList().some(x=>x.d===dk))return"";const e=dlyDay(dk);if(DLY_OPEN||(!dlyFull(e)&&!(e&&e.skip)))return"";
  return`<button class="btn small ghost block" id="dKgNow">Wiegetag: Gewicht eintragen</button>`}
function dlyHomeBind(){const root=$("#dlyCard");if(!root)return;
  if(root.classList.contains("dlyform")){dlyFormBind(root,DLY_DRAFT,false,()=>renderHome());return}
  const ed=$("#dEdit");if(ed)ed.onclick=()=>{DLY_OPEN=true;DLY_DRAFT=dlyDraft(todayKey());renderHome()};
  const kn=$("#dKgNow");if(kn)kn.onclick=()=>{DLY_OPEN=true;DLY_DRAFT=dlyDraft(todayKey());DLY_DRAFT.kgOn=true;renderHome()};
  const gf=$("#hWaFold");if(gf)gf.onclick=()=>{GLF.v=gf.getAttribute("aria-expanded")!=="true";GLF.k=todayKey();renderHome()};
  const hb=$("#hBottle");if(hb)hb.onclick=()=>{const dk=todayKey();const e=dlyDay(dk)||{};dlyPut(dk,{wa:Math.min(30,(e.wa||0)+BOTTLE)});save();renderHome();toast("+ 0,5 l Wasser")};
  for(const b of document.querySelectorAll("[data-hwa]"))b.onclick=()=>{const dk=todayKey();const e=dlyDay(dk)||{};dlyPut(dk,{wa:glassTap(e.wa||0,+b.dataset.hwa)});save();renderHome()}}
/* ---- Gewichtsverlauf mit Zielkorridor ---- */
function wTrend(now){now=now||Date.now();const t0=now-28*DAYMS;const P=bodyList().map(b=>({t:dT(b.d),v:+b.kg})).filter(p=>p.t>=t0-DAYMS/2&&p.t<=now+DAYMS);
  if(P.length<2||P[P.length-1].t-P[0].t<10*DAYMS)return{ok:false,n:P.length};
  const mx=P.reduce((a,p)=>a+p.t,0)/P.length,my=P.reduce((a,p)=>a+p.v,0)/P.length;let sxy=0,sxx=0;for(const p of P){sxy+=(p.t-mx)*(p.v-my);sxx+=(p.t-mx)**2}
  return{ok:true,n:P.length,slope:sxx?sxy/sxx*DAYMS*30.44:0}}
function wHint(now){const c=dlyCfg();const L=bodyList();if(!L.length)return{k:"none",t:`Noch kein Gewicht eingetragen. Wiege dich einmal pro Woche (${WDN[c.wDay-1]}) morgens.`};
  const last=+L[L.length-1].kg;const tr=wTrend(now);const goal=`${f1(c.gLo)}–${f1(c.gHi)} kg`;const lim=c.rate*1.5;const tt=tr.ok?` Trend der letzten 4 Wochen: ${fSign(tr.slope,"kg")} pro Monat.`:"";
  if(tr.ok&&tr.slope>lim+1e-9)return{k:"fast",t:`Dein Gewicht steigt gerade etwas schneller als geplant: etwa ${fSign(tr.slope,"kg")} pro Monat, Ziel sind ca. +${fmtKg(c.rate)} kg. Ganz entspannt – beobachte es einfach die nächsten Wochen. Langsam aufbauen bringt mehr Muskeln und weniger Fett.`};
  if(last>c.gHi+.05)return{k:"above",t:`Du liegst etwas über deinem Zielbereich (${goal}).${tt}`};
  if(last>=c.gLo-.05)return{k:"in",t:`Du bist in deinem Zielbereich (${goal}). Jetzt geht's ums Halten.${tt}`};
  const rest=c.gLo-last;const mon=Math.ceil(rest/c.rate);
  return{k:tr.ok?"ok":"few",t:`Bis zum Ziel (${goal}) noch ${f1(rest)} kg – bei ca. +${fmtKg(c.rate)} kg pro Monat etwa ${mon} Monat${mon===1?"":"e"}.${tr.ok?tt:" Für einen Trend braucht es mindestens 2 Wiegungen über 2 Wochen."}`}}
function wChart(cv,now){now=now||Date.now();const c=dlyCfg();const dpr=Math.min(devicePixelRatio||1,2),W=cv.clientWidth,Hh=cv.clientHeight;if(!W||!Hh)return;cv.width=Math.round(W*dpr);cv.height=Math.round(Hh*dpr);
  const x=cv.getContext("2d");x.setTransform(dpr,0,0,dpr,0,0);x.clearRect(0,0,W,Hh);const cs=getComputedStyle(document.documentElement);const col=k=>cs.getPropertyValue(k).trim();const ff=getComputedStyle(document.body).fontFamily;
  const all=bodyList().map(b=>({t:dT(b.d),v:+b.kg}));const pts=all.filter(p=>p.t>=now-150*DAYMS);
  if(!pts.length){x.fillStyle=col("--muted");x.font="13px "+ff;x.textAlign="center";x.fillText("Noch kein Gewicht eingetragen",W/2,Hh/2);return}
  const tA=Math.min(pts[0].t,now-28*DAYMS),tB=Math.max(pts[pts.length-1].t,now);const p0=pts[0];
  /* Plan: ab dem ersten Wert +rate kg/Monat bis in den Zielbereich */
  const plan=t=>Math.min(c.gLo+(c.gHi-c.gLo)/2,p0.v<c.gLo?p0.v+c.rate*(t-p0.t)/(30.44*DAYMS):p0.v);
  let lo=Math.min(...pts.map(p=>p.v),c.gLo),hi=Math.max(...pts.map(p=>p.v),c.gHi);const pad=Math.max(.6,(hi-lo)*.12);lo-=pad;hi+=pad;
  x.font="12px "+ff;const labs=[0,1,2,3].map(g=>f1(lo+(hi-lo)*g/3));const L0=Math.ceil(Math.max(...labs.map(s=>x.measureText(s).width)))+10,R0=12,T0=26,B0=20;/* 3.35: oben eine eigene Zeile für „Ziel …“, dort läuft keine Linie */
  const X=t=>L0+(W-L0-R0)*(t-tA)/Math.max(1,tB-tA),Y=v=>T0+(Hh-T0-B0)*(1-(v-lo)/(hi-lo));
  x.strokeStyle=col("--line");x.lineWidth=1;x.fillStyle=col("--faint");x.textAlign="right";for(let g=0;g<=3;g++){const y=Y(lo+(hi-lo)*g/3);x.beginPath();x.moveTo(L0,y);x.lineTo(W-R0,y);x.stroke();x.fillText(labs[g],L0-6,y+4)}
  const good=col("--good")||"#3ee6a0";x.globalAlpha=.16;x.fillStyle=good;x.fillRect(L0,Y(c.gHi),W-L0-R0,Math.max(2,Y(c.gLo)-Y(c.gHi)));x.globalAlpha=1;
  x.setLineDash([4,4]);x.strokeStyle=good;x.lineWidth=1;for(const v of[c.gLo,c.gHi]){x.beginPath();x.moveTo(L0,Y(v));x.lineTo(W-R0,Y(v));x.stroke()}
  x.fillStyle=good;x.textAlign="left";x.fillText(`Ziel ${f1(c.gLo)}–${f1(c.gHi)}`,L0,14);
  x.strokeStyle=col("--muted");x.lineWidth=1.4;x.beginPath();x.moveTo(X(p0.t),Y(plan(p0.t)));for(let t=p0.t;t<=tB;t+=3*DAYMS)x.lineTo(X(t),Y(plan(t)));x.lineTo(X(tB),Y(plan(tB)));x.stroke();x.setLineDash([]);
  x.fillStyle=col("--muted");x.textAlign="left";x.fillText(fDs(tA),L0,Hh-5);x.textAlign="right";x.fillText(fDs(tB),W-R0,Hh-5);
  const acc=col("--accent");if(pts.length>1){x.beginPath();pts.forEach((p,i)=>i?x.lineTo(X(p.t),Y(p.v)):x.moveTo(X(p.t),Y(p.v)));x.strokeStyle=acc;x.lineWidth=2.2;x.lineJoin="round";x.stroke()}
  for(const p of pts){x.beginPath();x.arc(X(p.t),Y(p.v),p===pts[pts.length-1]?4.5:2.6,0,7);x.fillStyle=acc;x.fill()}}
function wGoalCard(){const h=wHint();const c=dlyCfg();
  return`<div class="card" id="wGoalCard"><div class="row between"><div class="label">Gewichtsziel</div><span class="tag">${f1(c.gLo)}–${f1(c.gHi)} kg</span></div>
   <canvas id="wChart" class="tchart sm" aria-label="Gewichtsverlauf mit Zielkorridor"></canvas>
   <div class="hint${h.k==="fast"?" soft":""}" id="wHint">${esc(h.t)}</div>
   <div class="muted fine">Grünes Band = Zielbereich, gestrichelt = Plan mit ca. +${fmtKg(c.rate)} kg pro Monat. Ziel und Tempo änderst du in den <button type="button" class="linkbtn setgo" data-setgo="#dlySetCard">Einstellungen</button>.</div></div>`}
/* ---- Übersicht „Alltag“: 4 Wochen, Wochenwerte, Zusammenhänge ---- */
/* 3.25 C8 (@ Joschy): Körpergewicht zählt im Volumen (Alltag, Zusammenhänge, Export) mit seinem Anteil je Übung plus Zusatzgewicht.
   Anteile grob nach Biomechanik (Klimmzug ≈ 100 %, Liegestütz ≈ 65 %); Übungen ohne Eintrag zählen wie bisher nur das Zusatzgewicht.
   Bericht, Kraft und „Tonnen bewegt“ bleiben bewusst bei Gewicht × Wiederholungen (vergleichbar mit früheren Monaten). */
const BWF={pullup:1,chinup:1,negpull:1,pullhold:1,dips:.95,feetpush:.75,pushup:.65,diamondpush:.65,widepush:.65,pushpause:.65,ringpush:.65,pseudoplanche:.7,
  pikepush:.6,pikeelev:.7,kneepike:.45,pushincl:.5,pushknee:.5,wallpush:.3,walltri:.3,sphinxpush:.5,invrow:.55,invrowhold:.55,ringrow:.55,chairdip:.5,chairdipx:.6,
  airsquatx:.7,lungebwx:.7,lungehold:.7,jumpsquat:.7,pistolbox:.8,shrimp:.8,cossack:.7,bsschair:.8,chairstep:.8,boxstep:.8,glutebridge:.5,bridgehold:.5,sglbridge:.6,
  calfbw:1,sglcalf:1,kneeraise:.2,legraise:.3,legraisefloor:.2};
function bwAt(dk){const L=bodyList();let kg=null;for(const b of L){if(b.d<=dk)kg=+b.kg;else break}if(kg==null&&L.length)kg=+L[0].kg;return kg!=null?kg:bodyKg()}
function bwShare(ex){const e=EX[ex];return e&&e.type==="bw"&&BWF[ex]?BWF[ex]:0}
function setVol(ex,s,bw){const f=bwShare(ex);return((+s.w||0)+(f?f*bw:0))*(+s.r||0)}
function sesVol(h){let v=0;const bw=h&&h.date&&!isNaN(new Date(h.date))?bwAt(dkey(h.date)):bodyKg();for(const l of h.log||[])if(l&&EX[l.ex]&&EX[l.ex].type!=="time")for(const s of l.sets||[])if(s&&s.done!==false)v+=setVol(l.ex,s,bw);return v}
/* 3.25 C10: Tagesliste der Trainings zwischenspeichern (neu, sobald sich die Liste ändert) */
const SBD={a:null,n:-1,f:null,l:null,m:null};
function sesByDay(){const H=S.history;const f=H[0],l=H[H.length-1];if(SBD.m&&SBD.a===H&&SBD.n===H.length&&SBD.f===f&&SBD.l===l&&SBD.ld===(l&&l.date))return SBD.m;
  const m={};for(const h of H){if(!h||!h.date||isNaN(new Date(h.date)))continue;const k=dkey(h.date);(m[k]=m[k]||[]).push(h)}Object.assign(SBD,{a:H,n:H.length,f,l,ld:l&&l.date,m});return m}
const avg=a=>a.length?a.reduce((x,y)=>x+y,0)/a.length:null;
function dkShift(dk,n){if(validDk(dk)&&Number.isInteger(n)){const p=v=>v<10?"0"+v:""+v,d=+dk.slice(8,10)+n;if(d>0&&d<29)return dk.slice(0,8)+p(d);const t=new Date(Date.UTC(+dk.slice(0,4),+dk.slice(5,7)-1,d));return t.getUTCFullYear()+"-"+p(t.getUTCMonth()+1)+"-"+p(t.getUTCDate())}/* 3.30: reine Kalenderrechnung, ohne Zeitzone */
  const t=new Date(dT(dk));t.setDate(t.getDate()+n);return dkey(t)}
function dlyInsights(now){now=now||Date.now();const D=dly().days;const from=dkey(now-90*DAYMS),to=dkey(now);
  const ks=Object.keys(D).filter(k=>k>=from&&k<=to).sort();const checks=ks.filter(k=>dlyFull(D[k]));const out=[];const MIN=7;
  if(checks.length<MIN)return{n:checks.length,few:true,items:[]};
  const fmt=v=>f1(v);/* 3.25 A5: Anzahl je Gruppe, „noch unsicher“ bei kleinen Gruppen */
  const nTxt=(a,b,u)=>` (n = ${a} zu ${b} ${u})`;const shaky=(a,b,min)=>Math.min(a,b)<min;
  /* 1) Schlaf → Energie */
  {const hi=checks.filter(k=>D[k].sl>=7).map(k=>D[k].en),lo=checks.filter(k=>D[k].sl<7).map(k=>D[k].en);
    if(hi.length>=4&&lo.length>=4){const a=avg(hi),b=avg(lo),df=a-b;out.push({k:"sleepEnergy",n:[hi.length,lo.length],shaky:shaky(hi.length,lo.length,8),t:(Math.abs(df)<.3?`Zwischen Nächten mit ≥ 7 h und kürzeren Nächten zeigt sich bei deiner Energie bisher kaum ein Unterschied (${fmt(a)} zu ${fmt(b)}).`:`An Tagen mit ≥ 7 h Schlaf war deine Energie im Schnitt ${fmt(Math.abs(df))} ${df>0?"höher":"niedriger"} (${fmt(a)} statt ${fmt(b)}).`)+nTxt(hi.length,lo.length,"Tage")})}
    else out.push({k:"sleepEnergy",few:true,t:`Schlaf & Energie: noch zu wenig Daten (je mind. 4 Tage mit ≥ 7 h und mit weniger Schlaf, bisher ${hi.length} und ${lo.length}).`})}
  /* 2) Schlaf → Trainingsvolumen, verglichen mit dem Schnitt derselben Einheit (A/B/C) */
  {const SB=sesByDay();const ses=[];for(const k of Object.keys(SB))if(k>=from&&k<=to)for(const h of SB[k])if(!h.quick&&!h.deload&&!h.lite&&!h.tc&&sesVol(h)>0)ses.push({k,h,v:sesVol(h)});
    const byP={};for(const s of ses)(byP[s.h.plan]=byP[s.h.plan]||[]).push(s.v);const mean=p=>avg(byP[p]);
    const withC=ses.filter(s=>D[s.k]&&D[s.k].sl!=null).map(s=>({...s,r:s.v/mean(s.h.plan),sl:D[s.k].sl}));
    const hi=withC.filter(s=>s.sl>=7).map(s=>s.r),lo=withC.filter(s=>s.sl<7).map(s=>s.r);
    if(hi.length>=3&&lo.length>=3){const pc=Math.round((avg(hi)/avg(lo)-1)*100);out.push({k:"sleepVol",n:[hi.length,lo.length],shaky:shaky(hi.length,lo.length,5),t:(Math.abs(pc)<3?`Trainings nach guter Nacht (≥ 7 h) und nach kürzeren Nächten hatten etwa gleich viel Volumen.`:`Trainings nach guter Nacht (≥ 7 h): im Schnitt ${Math.abs(pc)} % ${pc>0?"mehr":"weniger"} Volumen als nach kürzeren Nächten (jeweils verglichen mit derselben Einheit).`)+nTxt(hi.length,lo.length,"Trainings")})}
    else out.push({k:"sleepVol",few:true,t:`Schlaf & Training: noch zu wenig Trainings mit Morgen-Check (je mind. 3 nach guter und nach kürzerer Nacht, bisher ${hi.length} und ${lo.length}).`})}
  /* 3) Muskelkater am Tag nach dem Training */
  {const aft=checks.filter(k=>trainedOn(dkShift(k,-1))).map(k=>D[k].mk),oth=checks.filter(k=>!trainedOn(dkShift(k,-1))).map(k=>D[k].mk);
    if(aft.length>=4&&oth.length>=4)out.push({k:"soreness",n:[aft.length,oth.length],shaky:shaky(aft.length,oth.length,8),t:`Am Tag nach einem Training lag dein Muskelkater im Schnitt bei ${fmt(avg(aft))}, an den anderen Tagen bei ${fmt(avg(oth))}.`+nTxt(aft.length,oth.length,"Tage")});
    else out.push({k:"soreness",few:true,t:`Muskelkater nach dem Training: noch zu wenig Daten (je mind. 4 Tage, bisher ${aft.length} und ${oth.length}).`})}
  /* 4) Wasser am Vortag → Energie am Morgen */
  {const hit=[],miss=[];for(const k of checks){const p=dkShift(k,-1);const e=D[p];if(!e||e.wa==null)continue;(e.wa>=glassGoal(p)?hit:miss).push(D[k].en)}
    if(hit.length>=4&&miss.length>=4){const a=avg(hit),b=avg(miss),df=a-b;out.push({k:"water",n:[hit.length,miss.length],shaky:shaky(hit.length,miss.length,8),t:(Math.abs(df)<.3?`Ob du am Vortag dein Wasserziel geschafft hast, macht bei deiner Energie bisher kaum einen Unterschied (${fmt(a)} zu ${fmt(b)}).`:`Nach Tagen mit geschafftem Wasserziel war deine Energie am Morgen im Schnitt ${fmt(Math.abs(df))} ${df>0?"höher":"niedriger"} (${fmt(a)} statt ${fmt(b)}).`)+nTxt(hit.length,miss.length,"Tage")})}
    else out.push({k:"water",few:true,t:`Wasser & Energie: noch zu wenig Daten (je mind. 4 Tage mit und ohne geschafftes Wasserziel am Vortag, bisher ${hit.length} und ${miss.length}).`})}
  /* 5) 3.25 A11: pünktlich im Bett (Erinnerung „Handy weg“) → Schlaf in der Nacht */
  {const y=checks.filter(k=>D[k].bt===true).map(k=>D[k].sl),n=checks.filter(k=>D[k].bt===false).map(k=>D[k].sl);
    if(y.length>=4&&n.length>=4){const a=avg(y),b=avg(n),df=a-b;out.push({k:"bed",n:[y.length,n.length],shaky:shaky(y.length,n.length,8),t:(Math.abs(df)<.25?`Ob du pünktlich im Bett warst, macht bei deinem Schlaf bisher kaum einen Unterschied (${fH(Math.round(a*10)/10)} zu ${fH(Math.round(b*10)/10)}).`:`Nach pünktlichen Abenden hast du im Schnitt ${fH(Math.round(Math.abs(df)*10)/10)} ${df>0?"mehr":"weniger"} geschlafen (${fH(Math.round(a*10)/10)} statt ${fH(Math.round(b*10)/10)}).`)+nTxt(y.length,n.length,"Nächte")})}
    else if(y.length+n.length>0)out.push({k:"bed",few:true,t:`Pünktlich im Bett & Schlaf: noch zu wenig Daten (je mind. 4 Abende mit Ja und mit Nein, bisher ${y.length} und ${n.length}).`})}
  /* 6) 3.26 B1: Aktivität (Härte ≥ 3, ohne Krafttraining am selben Tag) → Muskelkater und Energie am nächsten Morgen, verglichen mit freien Tagen */
  {const act=[],free=[];for(const k of checks){const p=dkShift(k,-1);const L=actList(p).filter(x=>x.h>=3);if(trainedOn(p))continue;if(L.length)act.push(D[k]);else if(!actList(p).length)free.push(D[k])}
    if(act.length>=4&&free.length>=4){const mA=avg(act.map(e=>e.mk)),mF=avg(free.map(e=>e.mk)),eA=avg(act.map(e=>e.en)),eF=avg(free.map(e=>e.en));
      out.push({k:"act",n:[act.length,free.length],shaky:shaky(act.length,free.length,8),t:`Am Morgen nach einer Aktivität ab Härte 3 (Kampfsport, Kurs, Laufen …) lag dein Muskelkater im Schnitt bei ${fmt(mA)}, nach freien Tagen bei ${fmt(mF)}; Energie ${fmt(eA)} zu ${fmt(eF)}.`+nTxt(act.length,free.length,"Tage")})}
    else if(act.length+Object.values(D).filter(e=>e.act).length>0)out.push({k:"act",few:true,t:`Aktivität & Erholung: noch zu wenig Daten (je mind. 4 Morgen nach einer Aktivität ab Härte 3 und nach freien Tagen, bisher ${act.length} und ${free.length}).`})}
  return{n:checks.length,few:false,items:out}}
/* 3.26: Yoga- und Kampf-Einheiten aus der App je Tag (für Alltag und Export) */
function appUnitsByDay(){const m={};const add=(d,x)=>{if(!d||isNaN(new Date(d)))return;const k=dkey(d);(m[k]=m[k]||[]).push(x)};
  for(const y of yLog())if(y&&typeof y==="object")add(y.date,{art:"yoga",name:"Yoga (App)",min:Math.round((+y.dur||0)/60),y});
  const F=typeof kfS==="function"?kfS().log:[];for(const f of F)add(f.date,{art:"kampf",name:"Kampf-Einheit (App)",min:Math.round((+f.dur||0)/60),f});return m}
const CELL=(cls,t,dk)=>`<i class="dc ${cls}" title="${esc(t)}"${dk?` data-dk="${dk}"`:""}></i>`;
function sevSl(v){return v==null?"":v>=7?"g":v>=6?"y":"r"}function sevEn(v){return v==null?"":v>=4?"g":v>=3?"y":"r"}function sevMk(v){return v==null?"":v<=2?"g":v<=3?"y":"r"}
function alltagView(){const now=Date.now();const D=dly().days;const SB=sesByDay();const AU=appUnitsByDay();const days=[];for(let i=27;i>=0;i--)days.push(dkShift(todayKey(),-i));
  const rows=[["Schlaf",k=>{const e=D[k];return e&&e.sl!=null?CELL(sevSl(e.sl),fDs(dT(k))+": "+fH(e.sl),k):CELL("",fDs(dT(k))+": –",k)}],
    ["Energie",k=>{const e=D[k];return CELL(sevEn(e&&e.en),fDs(dT(k))+": "+(e&&e.en?e.en+"/5":"–"),k)}],
    ["Kater",k=>{const e=D[k];return CELL(sevMk(e&&e.mk),fDs(dT(k))+": "+(e&&e.mk?e.mk+"/5":"–"),k)}],
    ["Wasser",k=>{const e=D[k];const g=glassGoal(k);return CELL(e&&e.wa!=null?(e.wa>=g?"g":e.wa>=g*.7?"y":"r"):"",fDs(dT(k))+": "+(e&&e.wa!=null?e.wa+"/"+g+" Gläser":"–"),k)}],
    ["Aktiv",k=>{const L=actList(k),U=AU[k]||[];const t=[...L.map(x=>actTxt(x)),...U.map(u=>u.name+(u.min?" "+u.min+" min":""))];return CELL(L.some(x=>x.h>=4)?"a":L.length||U.length?"al":"",fDs(dT(k))+": "+(t.length?t.join(", "):"keine Aktivität"),k)}],/* 3.26 B1 */
    ["Training",k=>{const H=SB[k]||[];return CELL(H.length?(H.some(h=>h.lite||h.deload)?"tl":"t"):"",fDs(dT(k))+": "+(H.length?H.map(h=>(h.quick?"Kurz ":"")+(h.plan||"")+(h.lite?" leichter":h.deload?" leichte Woche":"")).join(", "):"kein Training"),k)}]];
  const grid=`<div class="dgrid" role="table" aria-label="Letzte 4 Wochen">${rows.map(([l,f])=>`<div class="dgr"><span class="dgl">${l}</span><div class="dgc">${days.map(f).join("")}</div></div>`).join("")}
    <div class="dgr"><span class="dgl"></span><div class="dgc dgx">${days.map((k,i)=>`<span>${wdOf(k)===1||i===0?new Date(dT(k)).getDate()+".":""}</span>`).join("")}</div></div></div>`;
  /* Wochenwerte, neueste zuerst (nur Wochen mit Daten) */
  const wk=[];for(let w=0;w<8;w++){const ws=wkShift(weekStart(new Date()).getTime(),-w);const ks=[];for(let i=0;i<7;i++){const k=dkey(ws+i*DAYMS+12*36e5);if(k<=todayKey())ks.push(k)}
    const E=ks.map(k=>D[k]).filter(Boolean);const H=ks.flatMap(k=>SB[k]||[]);
    const m=f=>{const a=E.map(e=>e[f]).filter(v=>v!=null);return a.length?f1(avg(a)):"–"};
    const effs=H.flatMap(h=>(h.log||[]).map(l=>l&&l.eff).filter(Boolean));const hard=effs.length?Math.round(100*effs.filter(e=>e==="hard").length/effs.length)+" %":"–";const na=ks.reduce((a,k)=>a+actList(k).length+(AU[k]||[]).length,0);
    if(!E.length&&!H.length&&!na)continue;
    wk.push(`<tr><td>${isoWeek(ws+3*DAYMS)}</td><td>${m("sl")}</td><td>${m("en")}</td><td>${m("mk")}</td><td>${m("wa")}</td><td>${H.length}${H.some(h=>h.lite||h.deload)?"*":""}</td><td>${f1(H.reduce((a,h)=>a+sesVol(h),0)/1000)}</td><td>${hard}</td></tr>`)}
  const I=dlyInsights(now);const nAll=Object.values(D).filter(dlyFull).length;
  const ins=I.few?`<div class="empty" id="insFew">Noch zu wenig Daten: Zusammenhänge zeige ich ab ${7} Morgen-Checks (bisher ${I.n}). Nach 3–4 Wochen wird es aussagekräftig.</div>`
    :`<ul class="ins" id="insList">${I.items.map(x=>`<li class="${x.few?"few":""}"${x.k?` data-ins="${x.k}"`:""}>${x.shaky?`<span class="tag shaky">noch unsicher</span> `:""}${esc(x.t)}</li>`).join("")}</ul>`;
  const A=Object.values(D).filter(e=>e.amp);const ac={g:0,y:0,r:0};for(const[k,e]of Object.entries(D)){const a=ampel(e,k);if(a)ac[a.l]++}const acc=A.filter(e=>e.amp.c==="lite").length,dec=A.filter(e=>e.amp.c==="normal").length;
  return`<div class="card" id="dGridCard"><div class="row between"><div class="label">Letzte 4 Wochen</div><button class="btn small ghost" id="dCheckBtn">${dlyFull(dlyDay(todayKey()))?"Check bearbeiten":"Check heute"}</button></div>${nAll||Object.keys(SB).length||Object.values(D).some(e=>e.act)?grid:emptyCard("Noch keine Morgen-Checks. Ein Check dauert etwa 20 Sekunden: Schlaf, Energie, Muskelkater und Wasser.","dEmpty")}
    <div class="dleg"><span><i class="dc g"></i>gut</span><span><i class="dc y"></i>mittel</span><span><i class="dc r"></i>schwach</span><span><i class="dc t"></i>Training</span><span><i class="dc tl"></i>leichter</span><span><i class="dc a"></i>Aktivität hart</span><span><i class="dc al"></i>Aktivität</span></div>
    <div class="muted fine">Tippe auf einen Tag, um seinen Check nachzutragen oder zu bearbeiten.</div></div>
   ${wk.length?`<div class="card" id="dWeekCard"><div class="label">Wochen</div><div class="dtab"><table><thead><tr><th>KW</th><th>Schlaf</th><th>Energie</th><th>Kater</th><th>Wasser</th><th>Train.</th><th>Vol. t</th><th>hart</th></tr></thead><tbody>${wk.join("")}</tbody></table></div>
     <div class="muted fine">KW = Kalenderwoche, Durchschnitt je Woche (Schlaf in h, Energie/Kater 1–5, Wasser in Gläsern). Vol. = Gewicht × Wiederholungen aller Sätze in Tonnen, Train. = Trainings, „hart“ = Anteil der Übungen, die du nach dem letzten Satz als hart bewertet hast. * = mit leichterer Einheit.</div></div>`:""}
   ${hkWeekCard()}
   ${notesCard(28)}
   <div class="card" id="dInsCard"><div class="label">Zusammenhänge</div>${ins}<div class="muted fine">Einfache Durchschnitte aus deinen eigenen Einträgen der letzten 90 Tage: Hinweise, keine Beweise und keine medizinische Aussage. n = Anzahl Tage bzw. Trainings je Gruppe; „noch unsicher“ = weniger als 8 Tage (5 Trainings) in einer Gruppe.</div></div>
   <div class="card" id="dAmpCard"><div class="label">Ampel</div><div class="dsum"><span class="ampdot amp-g"><i class="dot"></i><b class="num">${ac.g}</b>× grün</span><span class="ampdot amp-y"><i class="dot"></i><b class="num">${ac.y}</b>× gelb</span><span class="ampdot amp-r"><i class="dot"></i><b class="num">${ac.r}</b>× rot</span></div>
    <div class="muted fine">Leichtere Einheit ${acc}× angenommen, ${dec}× normal trainiert. ${esc(ampRuleTxt())}</div></div>
   ${wGoalCard()}`}
/* 3.26 B4: Notizen der letzten Wochen (Tag + Training), neueste zuerst */
function notesList(days){const from=dkShift(todayKey(),-(days-1));const o=[];for(const[k,e]of Object.entries(dly().days))if(k>=from&&e.note)o.push({dk:k,t:dT(k),kind:"tag",txt:e.note});
  S.history.forEach((h,i)=>{if(h&&typeof h.note==="string"&&h.note&&h.date&&!isNaN(new Date(h.date))&&dkey(h.date)>=from)o.push({dk:dkey(h.date),t:new Date(h.date).getTime(),kind:"training",i,txt:h.note,plan:h.plan})});
  return o.sort((a,b)=>b.t-a.t)}
function notesCard(days){const L=notesList(days);if(!L.length)return"";
  return`<div class="card" id="dNotesCard"><div class="label">Notizen</div><ul class="notes">${L.slice(0,14).map(n=>`<li${n.kind==="tag"?` data-ndk="${n.dk}"`:` data-nh="${n.i}"`}><span class="muted fine">${fDs(dT(n.dk))} · ${n.kind==="tag"?"Tag":"Training "+esc(n.plan||"")}</span><br>${esc(n.txt)}</li>`).join("")}</ul>
   <div class="muted fine">Tippe eine Notiz an, um sie zu bearbeiten. Notizen gehen mit in den Export.</div></div>`}
function bindAlltag(){hkWeekBind();const b=$("#dCheckBtn");if(b)b.onclick=()=>openCheck(todayKey());for(const c of document.querySelectorAll("#dGridCard [data-dk]"))c.onclick=()=>openCheck(c.dataset.dk);
  for(const c of document.querySelectorAll("[data-ndk]"))c.onclick=()=>openCheck(c.dataset.ndk);for(const c of document.querySelectorAll("[data-nh]"))c.onclick=()=>openHist(+c.dataset.nh)}
/* ---- Einstellungen ---- */
function remNat(){try{const A=window.Android;return A&&typeof A.setReminder==="function"?A:null}catch(e){return null}}
const REM={st:null,t:null,asked:false};
/* 3.26 B8: zweite tägliche Erinnerung „Morgen-Check (20 s)“ nach dem Wecker (nativ: eigener Alarm, eigener Kanal, eigene ID). checkDay = heute schon erledigt → keine Mitteilung heute. */
const MREM_TITLE="Morgen-Check (20 s)",MREM_TEXT="Schlaf, Energie, Muskelkater und Wasser kurz eintragen – dann weiß die Ampel Bescheid.";
function remPayload(){const c=dlyCfg();const[h,m]=c.remT.split(":").map(Number);const[mh,mm]=c.mremT.split(":").map(Number);const dk=todayKey();
  return{on:!!c.rem,h,m,title:"Handy weg",text:`Um ${c.bed} Uhr ist Schlafenszeit – leg das Handy jetzt weg. Wecker ${c.wake} Uhr.`,
    mrem:{on:!!c.mrem,h:mh,m:mm,title:MREM_TITLE,text:MREM_TEXT},hrem:hkRem(),checkDay:dlyFull(dlyDay(dk))||(dlyDay(dk)||{}).skip?dk:""}}
/* Android: echte tägliche Benachrichtigung (AlarmManager, neustartfest). Sonst (Browser): Hinweis in der offenen App. */
function remSync(ask){const p=remPayload();const A=remNat();const askM=!!ask;
  if(A){try{p.ask=askM;const s=A.setReminder(JSON.stringify(p));REM.st=s?JSON.parse(s):null}catch(e){hgErr("Erinnerung planen",e);REM.st=null}return REM.st}
  clearTimeout(REM.t);if(!p.on)return null;const now=new Date();const t=new Date(now);t.setHours(p.h,p.m,0,0);if(t<=now)t.setDate(t.getDate()+1);
  REM.t=setTimeout(()=>{const dk=todayKey();const D=dly();if(D.rem!==dk){D.rem=dk;save();openSheet(`<h2 style="font-size:28px">Handy weg</h2><p class="muted" style="margin:0">${esc(p.text)}</p><button class="btn primary block" data-close>Gute Nacht</button>`)}remSync()},Math.min(t-now,2147e6));return null}
function remStatusTxt(){const c=dlyCfg();if(!c.rem&&!c.mrem)return"Beide Erinnerungen aus.";const A=remNat();
  if(!A)return`Ohne Android-App erscheint „Handy weg“ nur, wenn die App gerade offen ist; die Morgen-Erinnerung gibt es nur in der Android-App.`;const s=REM.st;if(!s)return"";
  return[s.notif===false?"Benachrichtigungen sind für Homegym ausgeschaltet – bitte erlauben, sonst kommt nichts an.":"Kommt als Benachrichtigung, auch wenn die App geschlossen ist, und nach einem Neustart.",c.mrem?"Der Morgen-Check kommt nicht, wenn du ihn an dem Tag schon eingetragen hast.":"",s.exact===false?"Genaue Uhrzeit nicht erlaubt: Android kann die Erinnerung um einige Minuten verschieben.":"","Hinweis: „Beenden erzwingen“ in den Android-Einstellungen löscht die Erinnerung bis zum nächsten Öffnen der App."].filter(Boolean).join(" ")}
function dlySetHtml(){const c=dlyCfg();const st=S.settings;const A=remNat();const s=REM.st||{};
  const tIn=(id,v,l)=>`<label class="field" for="${id}" style="flex:1;min-width:0"><span class="muted fine">${l}</span><input type="time" id="${id}" value="${v}" step="300"></label>`;
  const stp=(id,v,l,u)=>`<div class="stepper" style="flex:1;min-width:0"><span class="label" style="font-size:12px">${l}</span><div class="ctl"><button type="button" data-st="${id}" data-d="-1" aria-label="${l} weniger">−</button><span class="val" style="font-size:22px" id="${id}">${v}${u?`<small style="font-size:13px"> ${u}</small>`:""}</span><button type="button" data-st="${id}" data-d="1" aria-label="${l} mehr">+</button></div></div>`;
  return`<div class="card" id="dlySetCard"><div class="label">Morgen-Check & Schlaf</div>
   <div class="row" style="align-items:flex-end">${tIn("sBed",c.bed,"Schlafenszeit")}${tIn("sWake",c.wake,"Wecker")}</div>
   <span class="muted fine">Daraus kommt der Schlaf-Vorschlag im Morgen-Check: ${fH(sleepSuggest())}.</span>
   <div class="field"><span class="label">Erinnerung „Handy weg“</span><div class="seg"><button data-rem="1" aria-pressed="${c.rem}">An</button><button data-rem="0" aria-pressed="${!c.rem}">Aus</button></div>
    <div class="row" style="align-items:flex-end">${tIn("sRem",c.remT,"Uhrzeit")}<span style="flex:1"></span></div></div>
   <div class="field" id="mremField"><span class="label">Erinnerung „Morgen-Check (20 s)“</span><div class="seg"><button data-mrem="1" aria-pressed="${c.mrem}">An</button><button data-mrem="0" aria-pressed="${!c.mrem}">Aus</button></div>
    <div class="row" style="align-items:flex-end">${tIn("sMrem",c.mremT,"Uhrzeit (nach dem Wecker)")}<span style="flex:1"></span></div>
    <span class="muted fine" id="remStat">${esc(remStatusTxt())}</span>
    ${A&&(c.rem||c.mrem)&&(s.notif===false||s.exact===false)?`<div class="row" style="gap:8px;flex-wrap:wrap">${s.notif===false?`<button class="btn small ghost" id="remNotif">Benachrichtigungen erlauben</button>`:""}${s.exact===false&&typeof A.openExactAlarmSettings==="function"?`<button class="btn small ghost" id="remExact">Genaue Uhrzeit erlauben</button>`:""}</div>`:""}</div>
   <div class="field"><span class="label">Wasser · Gläser à ${GLASS_ML} ml</span><div class="row">${stp("sGl",c.glass,"Ziel","")}${stp("sGlT",c.glassT,"Trainingstag","")}</div><span class="muted fine">${fL(c.glass)} am Tag, an Trainingstagen ${fL(c.glassT)}.</span></div>
   <div class="field"><span class="label">Wiegetag</span><div class="seg wd7">${["Mo","Di","Mi","Do","Fr","Sa","So"].map((d,i)=>`<button data-wday="${i+1}" aria-pressed="${c.wDay===i+1}">${d}</button>`).join("")}</div><span class="muted fine">An diesem Tag fragt der Morgen-Check nach dem Gewicht. Nachtragen geht immer.</span></div>
   <div class="field"><span class="label">Gewichtsziel</span><div class="row">${stp("sGLo",f1(c.gLo),"von · kg","")}${stp("sGHi",f1(c.gHi),"bis · kg","")}</div>${stp("sRate",fmtKg(c.rate),"Tempo pro Monat","kg")}<span class="muted fine">Hinweis, wenn dein Gewicht über 4 Wochen schneller als ${fmtKg(c.rate*1.5)} kg pro Monat steigt.</span></div>
   <div class="field"><span class="label">Ampel · Schlaf-Bezug</span><div class="seg"><button data-aref="own" aria-pressed="${c.ampRef!=="fix"}">Persönlich</button><button data-aref="fix" aria-pressed="${c.ampRef==="fix"}">Fest 6,5 h</button></div><span class="muted fine" id="ampRefTxt">${(()=>{const th=slThrY(todayKey());return c.ampRef==="fix"?"Gelb ab weniger als 6,5 h Schlaf.":th.b!=null?`Gelb ab weniger als ${fH(th.t)} Schlaf (dein Schnitt der letzten 14 Nächte ${fH(Math.round(th.b*10)/10)} − 0,5 h, höchstens 6,5 h) oder 3 Nächte im Schnitt darunter.`:"Gelb ab weniger als 6,5 h, bis 5 Nächte eingetragen sind; danach nach deinem Schnitt."})()} Rot bleibt fest: Schlaf unter 6 h und Energie unter 3, oder Muskelkater 5.</span></div>
   <div class="field"><span class="label">Block 4 leicht</span><div class="seg"><button data-adl="1" aria-pressed="${st.autoDeload!==false}">Auto · 60 %</button><button data-adl="0" aria-pressed="${st.autoDeload===false}">Aus</button></div><span class="muted fine">Block 4 im Zyklus ist eine leichte Woche: die Einheiten von Block 3 mit Gewichten von etwa 60 %. Zählt nicht als Rückschritt. Übungen ohne normale Einheit im Verlauf laufen dort normal mit Steigerung.</span></div></div>`}
function dlySetBind(){const c=dlyCfg();const re=()=>{save();renderSet()};
  for(const[id,k]of[["sBed","bed"],["sWake","wake"],["sRem","remT"],["sMrem","mremT"]]){const i=$("#"+id);if(i)i.onchange=()=>{if(TIMERE.test(i.value)){c[k]=i.value;remSync();re()}else i.value=c[k]}}
  for(const b of document.querySelectorAll("[data-rem]"))b.onclick=()=>{c.rem=b.dataset.rem==="1";remSync(c.rem);re()};
  for(const b of document.querySelectorAll("[data-mrem]"))b.onclick=()=>{c.mrem=b.dataset.mrem==="1";remSync(c.mrem);re()};
  for(const b of document.querySelectorAll("[data-wday]"))b.onclick=()=>{c.wDay=+b.dataset.wday;re()};
  for(const b of document.querySelectorAll("[data-adl]"))b.onclick=()=>{S.settings.autoDeload=b.dataset.adl==="1";re()};
  for(const b of document.querySelectorAll("[data-aref]"))b.onclick=()=>{c.ampRef=b.dataset.aref==="fix"?"fix":"own";re()};
  for(const b of document.querySelectorAll("[data-st]"))b.onclick=()=>{const d=+b.dataset.d;const r1=v=>Math.round(v*10)/10;
    switch(b.dataset.st){case"sGl":c.glass=Math.max(4,Math.min(20,c.glass+d));c.glassT=Math.max(c.glass,c.glassT);break;case"sGlT":c.glassT=Math.max(c.glass,Math.min(24,c.glassT+d));break;
      case"sGLo":c.gLo=r1(Math.max(30,Math.min(250,c.gLo+.5*d)));c.gHi=Math.max(c.gHi,c.gLo);break;case"sGHi":c.gHi=r1(Math.max(c.gLo,Math.min(250,c.gHi+.5*d)));break;
      case"sRate":c.rate=Math.max(.25,Math.min(2,Math.round((c.rate+.25*d)*4)/4));break}re()};
  const A=remNat();const n=$("#remNotif");if(n)n.onclick=()=>{try{typeof A.openNotificationSettings==="function"?A.openNotificationSettings():remSync(true)}catch(e){}};
  const x=$("#remExact");if(x)x.onclick=()=>{try{A.openExactAlarmSettings()}catch(e){}}}
/* Start / zurück in die App: einmalig normalisieren, Erinnerung planen (fragt einmal nach der Benachrichtigungs-Erlaubnis) */
function dlyBoot(){const before=JSON.stringify(S.daily===undefined?null:S.daily);const d=dlyNorm(S.daily);if(JSON.stringify(d)!==before){S.daily=d;save()}remSync(!!(S.profile&&S.profile.name))}
/* ================= 3.24 · VERLAUF-EXPORT (@ Joschy) =================
   Nur lesend: baut aus S eine JSON-Datei (alles) oder eine CSV pro Tag für die Auswertung (z. B. an Claude schicken).
   Enthält Ziele, Zyklus, Geräte/Gewichte, Tage (Check, Wasser, Gewicht, Ampel), Trainings (Übung, Sätze, Wdh., kg, Volumen, Dauer, leichte Woche, Anstrengung).
   Bewusst NICHT enthalten: Name, Kennwort/Hash, Extras (Kostüme), Riege, Design. Teilen über das Android-Teilen-Menü, sonst Downloads wie das Backup.
   3.26 B2 (format 2): zusätzlich CSV „pro Satz“ (eine Zeile je Satz, aus denselben Daten wie die JSON), Yoga-/Kampf-Einheiten der App, Hang-Tests und -Pausen,
   Aktivitäten (B1), Notizen (B4), Ziel-Wiederholungen je Übung, „im Ziel“ je Satz, tatsächliche Pausen und Abstände zwischen den Sätzen,
   geschätztes 1RM der Hauptübungen je Woche und Sätze pro Muskelgruppe und Woche (B6). Alle Uhrzeiten lokal wie in 3.25. */
const EXP={range:"4w",fmt:"json",pending:false};
const EXP_R={"4w":["4 Wochen",28],"12w":["12 Wochen",84],"all":["Alles",0]};
const AMP_W={g:"grün",y:"gelb",r:"rot"};
function expFrom(range,now){now=now||Date.now();const r=EXP_R[range]||EXP_R["4w"];if(r[1])return dkShift(dkey(now),-(r[1]-1));
  let k=dkey(now);for(const h of S.history)if(h&&h.date&&!isNaN(new Date(h.date))){const d=dkey(h.date);if(d<k)k=d}
  for(const d of Object.keys(dly().days))if(d<k)k=d;for(const b of bodyList())if(b.d<k)k=b.d;return k}
function expDays(from,to){const o=[];let k=from;let n=0;while(k<=to&&n<4000){o.push(k);k=dkShift(k,1);n++}return o}
const r2=v=>Math.round(v*100)/100;
/* 3.25 A10: lokale Uhrzeit mit Zeitzone statt UTC („2026-12-19T19:42:00+01:00“) */
function isoLocal(t){const d=new Date(t);const p=n=>String(Math.abs(n)).padStart(2,"0");const o=-d.getTimezoneOffset();
  return`${d.getFullYear()}-${p(d.getMonth()+1)}-${p(d.getDate())}T${p(d.getHours())}:${p(d.getMinutes())}:${p(d.getSeconds())}${o>=0?"+":"-"}${p(Math.trunc(o/60))}:${p(o%60)}`}
function hhmm(t){const d=new Date(t);return String(d.getHours()).padStart(2,"0")+":"+String(d.getMinutes()).padStart(2,"0")}
function hhmmss(t){const d=new Date(t);const p=n=>String(n).padStart(2,"0");return p(d.getHours())+":"+p(d.getMinutes())+":"+p(d.getSeconds())}
function expData(range,now){now=now||Date.now();const to=dkey(now),from=expFrom(range,now);const D=dly().days;const c=dlyCfg();const SB=sesByDay();const AU=appUnitsByDay();const body={};for(const b of bodyList())body[b.d]=+b.kg;
  const HG=typeof hgS==="function"?hgS():{tests:[],pauses:[]};const hT={},hP={};for(const x of HG.tests)hT[x.d]=x.s;for(const x of HG.pauses)hP[x.d]=x.n;const inR=k=>k>=from&&k<=to;
  const p=prog();const pr=S.profile||{};const W=pr.weights&&typeof pr.weights==="object"?pr.weights:{};const st=S.settings||{};
  const tage=expDays(from,to).map(k=>{const e=D[k]||{};const a=ampel(e,k);const H=SB[k]||[];const g=glassGoal(k);
    return{datum:k,wochentag:WDN[wdOf(k)-1],check:dlyFull(e),uebersprungen:!!e.skip,schlafH:e.sl!=null?e.sl:null,energie:e.en||null,muskelkater:e.mk||null,
      wasserGlaeser:e.wa!=null?e.wa:null,wasserZielGlaeser:g,wasserL:e.wa!=null?r2(e.wa*GLASS_ML/1000):null,gewichtKg:body[k]!=null?body[k]:null,
      ampel:a?AMP_W[a.l]:null,leichtereEinheit:e.amp&&e.amp.c?(e.amp.c==="lite"?"angenommen":"abgelehnt"):null,puenktlichImBettGestern:typeof e.bt==="boolean"?e.bt:null,trainingstag:isTrainDay(k),trainings:H.length,
      trainingUhrzeit:H.length?H.map(h=>hhmm(new Date(h.date).getTime()-(+h.dur||0)*1000)).join(" + "):null,
      aktivitaeten:actList(k).map(x=>({art:x.k,name:ACT_OF[x.k][1],dauerMin:x.min,haerte:x.h})),aktivitaetMin:actList(k).reduce((a,x)=>a+x.min,0)||null,
      yogaAppMin:(U=>U.length?U.reduce((a,u)=>a+u.min,0):null)((AU[k]||[]).filter(u=>u.art==="yoga")),kampfAppMin:(U=>U.length?U.reduce((a,u)=>a+u.min,0):null)((AU[k]||[]).filter(u=>u.art==="kampf")),
      hangTestSek:hT[k]!=null?hT[k]:null,hangPauseSaetze:hP[k]!=null?hP[k]:null,notiz:e.note||null,trainingNotiz:H.map(h=>typeof h.note==="string"?h.note:"").filter(Boolean).join(" | ")||null,taeglich:hkExpDay(k)}});
  const EFFW={easy:"leicht",ok:"passend",hard:"hart"};
  const trainings=S.history.map((h,i)=>({h,i})).filter(({h})=>h&&h.date&&!isNaN(new Date(h.date))&&dkey(h.date)>=from&&dkey(h.date)<=to).sort((a,b)=>new Date(a.h.date)-new Date(b.h.date)||a.i-b.i).map(({h})=>{
    const bw=bwAt(dkey(h.date));
    /* Abstand zum vorherigen Satz derselben Einheit (Pause + Satzdauer), aus den Zeitstempeln ab 3.26 */
    const ats=[];for(const l of h.log||[])if(l&&Array.isArray(l.sets))for(const s of l.sets)if(s&&s.done!==false&&typeof s.at==="number")ats.push(s.at);ats.sort((a,b)=>a-b);
    const gap=at=>{const i=ats.indexOf(at);return i>0?Math.round((at-ats[i-1])/1000):null};
    const ue=(h.log||[]).filter(l=>l&&EX[l.ex]&&Array.isArray(l.sets)).map(l=>{const e=EX[l.ex];const isT=e.type==="time";const sets=l.sets.filter(s=>s&&s.done!==false);
      const vol=isT?0:sets.reduce((a,s)=>a+setVol(l.ex,s,bw),0);const f=bwShare(l.ex);const z=Array.isArray(l.z)&&l.z.length===2?l.z:null;
      return{key:l.ex,name:e.n,typ:e.type,muskelgruppe:(typeof mgOf==="function"&&mgOf(l.ex))||null,anstrengung:EFFW[l.eff]||null,...(z?{zielVon:z[0],zielBis:z[1]}:{}),
        saetze:sets.map((s,j)=>({nr:j+1,kg:+s.w||0,...(isT?{sek:+s.r||0}:{wdh:+s.r||0}),...(z?{imZiel:+s.r>=z[0],oben:+s.r>=z[1]}:{}),
          ...(typeof s.at==="number"?{uhrzeit:hhmmss(s.at),abstandVorherSek:gap(s.at)}:{}),...(typeof s.rp==="number"?{pauseSek:s.rp}:{})})),volumenKg:r2(vol),
        ...(f?{koerpergewichtAnteil:f,koerpergewichtKg:bw}:{}),...(l.own4===1?{normalInLeichterWoche:true}:{})}});
    const wu=Array.isArray(h.warmup)?h.warmup.filter(x=>x&&EX[x.ex]&&Array.isArray(x.sets)).map(x=>({key:x.ex,name:EX[x.ex].n,saetze:x.sets.map(s=>({kg:+s.w||0,wdh:+s.r||0}))})):[];
    const t1=new Date(h.date).getTime(),t0=t1-(+h.dur||0)*1000;
    return{datum:dkey(h.date),zeit:isoLocal(t1),beginn:hhmm(t0),ende:hhmm(t1),einheit:h.plan||null,block:+h.week||null,zyklus:+h.cyc||null,kurz:!!h.quick,planEinheit:h.unit!==false&&!h.quick,
      leichteWoche:!!h.deload&&+h.week===4,entlastung:!!h.deload&&+h.week!==4,ampelLeichter:h.lite==="r"?"rot: −1 Satz, ca. 80 %":h.lite==="y"?"gelb: −1 Satz":null,wiedereinstieg:!!h.reentry,...(h.tb?{zeitwahlMin:h.tb,weggelassen:(h.tc||[]).filter(c=>EX[c[0]]).map(c=>({key:c[0],name:EX[c[0]].n,saetzePlan:c[1],saetzeHeute:c[2]}))}:{}),
      dauerMin:Math.round((+h.dur||0)/60),saetze:ue.reduce((a,u)=>a+u.saetze.length,0),volumenKg:r2(ue.reduce((a,u)=>a+u.volumenKg,0)),notiz:typeof h.note==="string"&&h.note?h.note:null,uebungen:ue,...(wu.length?{aufwaermsaetze:wu}:{})}});
  const tr=wTrend(now);const I=dlyInsights(now);
  const yoga=yLog().filter(y=>y&&y.date&&!isNaN(new Date(y.date))&&inR(dkey(y.date))).map(y=>({datum:dkey(y.date),zeit:isoLocal(new Date(y.date).getTime()),art:y.kind||null,woche:y.week||null,dauerMin:Math.round((+y.dur||0)/60),uebungen:+y.n||null}));
  const kampf=(typeof kfS==="function"?kfS().log:[]).filter(f=>inR(dkey(f.date))).map(f=>({datum:dkey(f.date),zeit:isoLocal(new Date(f.date).getTime()),schwerpunkt:f.focus,stufe:f.stage,kurz:!!f.quick,partner:!!f.partner,runden:f.rounds,dauerMin:Math.round((+f.dur||0)/60)}));
  const akt=[];for(const t of tage)for(const a of t.aktivitaeten)akt.push({datum:t.datum,...a});
  /* geschätztes 1RM (Epley) der Hauptübungen je Woche (Mo–So), bester Satz der Woche */
  const rmW={};for(const h of S.history){if(!h||!h.date||isNaN(new Date(h.date))||!inR(dkey(h.date))||!Array.isArray(h.log))continue;const ws=weekStart(new Date(h.date)).getTime();
    for(const l of h.log)if(l&&MAIN_LIFTS.includes(l.ex)&&Array.isArray(l.sets))for(const s of l.sets){const v=rmOf(l.ex,s);if(v==null)continue;const key=ws+"|"+l.ex;if(!(rmW[key]>=v))rmW[key]=v}}
  const e1rm=Object.entries(rmW).map(([k,v])=>{const[ws,ex]=k.split("|");return{woche:dkey(+ws),kw:isoWeek(+ws+3*DAYMS),uebung:ex,name:EX[ex].n,kg:Math.round(v*10)/10}}).sort((a,b)=>a.woche<b.woche?-1:a.woche>b.woche?1:a.uebung<b.uebung?-1:1);
  const mgw=typeof mgBandWeeks==="function"?mgBandWeeks(from,to).map(w=>({woche:dkey(w.ws),kw:isoWeek(w.ws+3*DAYMS),leichteWoche:w.light,trainings:w.n,gruppen:Object.fromEntries(MG.map(([k])=>[k,Math.round((w.g[k]||0)*10)/10]))})):[];
  return{app:"homegym",kind:"verlauf",format:2,appVer:APP_VER,by:"Homegym @ Joschy",erstellt:isoLocal(now),zeitzone:(()=>{try{return Intl.DateTimeFormat().resolvedOptions().timeZone||null}catch(e){return null}})(),
    zeitraum:{wahl:(EXP_R[range]||EXP_R["4w"])[0],von:from,bis:to,tage:tage.length},
    profil:{trainingsProWoche:st.goal||3,geraete:Array.isArray(pr.gear)?pr.gear.slice():[],kurzhantelPaareKg:Array.isArray(W.db)?W.db.slice():[],kettlebellsKg:Array.isArray(W.kb)?W.kb.slice():[],
      stangeKg:+st.bar||20,scheibenProSeite:st.plates?{...st.plates}:{},koerpergewichtAktuellKg:bodyList().length?+bodyList().pop().kg:null},
    ziele:{gewichtKg:{von:c.gLo,bis:c.gHi,tempoKgProMonat:c.rate,hinweisAbKgProMonat:r2(c.rate*1.5)},wasser:{glasMl:GLASS_ML,glaeser:c.glass,glaeserTrainingstag:c.glassT},
      schlaf:{schlafenszeit:c.bed,wecker:c.wake,vorschlagH:sleepSuggest()},wiegetag:WDN[c.wDay-1],erinnerungHandyWeg:c.rem?c.remT:null},
    zyklus:{block:p.block,erledigtImBlock:p.done.slice(),naechsteEinheit:nextUnit(),zyklus:p.cycle,planEinheitenGesamt:p.units,leichteWoche4:st.autoDeload!==false,entlastungVonHand:!!st.deload},
    regeln:{ampel:ampRuleTxt()+" Sonst Grün."+(c.ampRef==="fix"?" (Schlaf-Bezug fest 6,5 h)":" (Schlaf-Bezug persönlich: Ø der 14 Nächte davor, mind. 5 Einträge)"),
      leichtereEinheit:"Gelb: 1 Satz weniger pro Übung. Rot: zusätzlich ca. 80 % Gewicht. Bonus unverändert.",leichteWoche:"Block 4 = Einheiten von Block 3 mit ca. 60 % vom letzten Arbeitsgewicht (seit 3.27). Übungen ohne normale Einheit im Verlauf laufen dort normal mit Steigerung (normalInLeichterWoche). Kreuzheben und schwere Kniebeuge: letzter Satz bis zum Technikbruch statt bis zum Muskelversagen.",
      saetze:"Arbeitssätze bis zum Muskelversagen. Anstrengung je Übung beim letzten Satz: leicht = Versagen erst über dem Zielbereich, passend = Versagen im Zielbereich, hart = Versagen unter dem Ziel oder Technik brach ein. Alle Sätze am oberen Zielwert = Steigerung, auch nach hart. Ein RPE je Satz kennt die App nicht.",
      volumen:"Volumen = (Zusatzgewicht + Anteil Körpergewicht) × Wiederholungen der erledigten Sätze. Körpergewicht-Anteil je Übung (z. B. Klimmzug 1,0, Liegestütz 0,65) mit dem Gewicht dieses Tages, sonst 0. Halte-Übungen ohne Volumen.",
      zeit:"Uhrzeiten lokal mit Zeitzone; zeit/ende = Speichern am Trainingsende, beginn = Ende − Dauer.",
      saetzeDetail:"Ab 3.26 je Satz: uhrzeit (erledigt), abstandVorherSek = Zeit seit dem vorherigen Satz der Einheit (Pause + Satzdauer), pauseSek = tatsächliche Pause laut Pausen-Timer (früher weiter = kürzer), zielVon/zielBis = Ziel-Wiederholungen bzw. -Sekunden, imZiel = Ziel-Untergrenze erreicht, oben = obere Grenze erreicht. Ältere Einträge ohne diese Felder.",
      aktivitaeten:"Von Hand eingetragen (Kampfsport im Verein, Yoga-Kurs, Laufen, Sonstiges) mit Dauer und Härte 1–5. Nur Hinweis in der Ampel, ändert die Ampel-Farbe nicht.",
      zeitwahl:"zeitwahlMin = vor dem Start gewählte Zeit (30/45/60 min). weggelassen = deshalb nicht oder mit weniger Sätzen gemacht, gilt nicht als verfehlt.",
      taeglich:"Eigene Häkchen-Liste je Tag (Name, Menge, erledigt), ohne Bewertung durch die App.",
      notizen:"Freitext je Tag (Morgen-Check) und je Training (Fertig-Bildschirm/Verlauf), ohne Bewertung durch die App.",
      saetzeProMuskel:`Volle Arbeitssätze je Muskelgruppe und Woche (Zielband ${MG_BAND[0]}–${MG_BAND[1]}): Hauptgruppe 1, Bizeps beim Ziehen und Trizeps beim Drücken je 0,5; Sätze der leichten Woche/Entlastung (60 %) zählen nicht, außer Übungen, die nur in Block 4 vorkommen; Griffkraft/Hängen und Finisher zählen nicht.`},
    auswertung:{gewichtTrendKgProMonat:tr.ok?r2(tr.slope):null,zusammenhaenge:I.few?[]:I.items.map(x=>x.t),checks:tage.filter(t=>t.check).length,trainings:trainings.length},
    tage,trainings,yoga,kampf,hang:{tests:HG.tests.filter(x=>inR(x.d)).map(x=>({datum:x.d,sek:x.s})),pausen:HG.pauses.filter(x=>inR(x.d)).map(x=>({datum:x.d,saetze:x.n}))},
    aktivitaeten:akt,e1rmProWoche:e1rm,saetzeProMuskelUndWoche:mgw}}
function csvCell(v){if(v==null)return"";const s=typeof v==="boolean"?(v?"ja":"nein"):String(v);return/[",\n\r]/.test(s)?'"'+s.replace(/"/g,'""')+'"':s}
function expCsv(d){const SB={};for(const t of d.trainings)(SB[t.datum]=SB[t.datum]||[]).push(t);
  const head=["Datum","Wochentag","Schlaf (h)","Energie (1-5)","Muskelkater (1-5)","Wasser (Gläser)","Wasser-Ziel (Gläser)","Wasser (l)","Gewicht (kg)","Ampel","Leichtere Einheit","Pünktlich im Bett (gestern)","Training","Uhrzeit","Einheit","Block","Leichte Woche","Ampel-leichter","Sätze","Volumen (kg)","Dauer (min)","Anstrengung hart (Übungen)","Aktivitäten","Aktivität (min)","Yoga App (min)","Kampf App (min)","Hang-Test (s)","Notiz Tag","Notiz Training","Zeitwahl (min)","Häkchen"];
  const rows=d.tage.map(t=>{const T=SB[t.datum]||[];const effs=T.flatMap(x=>x.uebungen.map(u=>u.anstrengung)).filter(Boolean);
    return[t.datum,t.wochentag,t.schlafH,t.energie,t.muskelkater,t.wasserGlaeser,t.wasserZielGlaeser,t.wasserL,t.gewichtKg,t.ampel,t.leichtereEinheit,t.puenktlichImBettGestern,T.length?"ja":"nein",T.map(x=>x.beginn).join(" + "),T.map(x=>(x.kurz?"Kurz ":"")+(x.einheit||"")).join(" + "),
      T.map(x=>x.block).filter(Boolean).join(" + "),T.some(x=>x.leichteWoche||x.entlastung),T.length?T.some(x=>x.ampelLeichter):"",T.length?T.reduce((a,x)=>a+x.saetze,0):"",T.length?r2(T.reduce((a,x)=>a+x.volumenKg,0)):"",T.length?T.reduce((a,x)=>a+x.dauerMin,0):"",effs.length?effs.filter(e=>e==="hart").length+"/"+effs.length:"",
      t.aktivitaeten.map(a=>`${a.name} ${a.dauerMin} min H${a.haerte}`).join(" + "),t.aktivitaetMin,t.yogaAppMin,t.kampfAppMin,t.hangTestSek,t.notiz,t.trainingNotiz,T.map(x=>x.zeitwahlMin).filter(Boolean).join(" + "),(t.taeglich||[]).filter(x=>x.erledigt).map(x=>x.name).join(" + ")].map(csvCell).join(",")});
  return"\ufeff"+[head.map(csvCell).join(","),...rows].join("\r\n")+"\r\n"}
/* 3.26 B2a: eine Zeile je Satz (Arbeits- und Aufwärmsätze), gebaut aus denselben trainings[] wie die JSON → Summen stimmen überein */
function expCsvSets(d){const head=["Datum","Beginn","Einheit","Block","Zyklus","Kurz","Leichte Woche","Entlastung","Ampel-leichter","Übung","Key","Typ","Muskelgruppe","Art","Satz","kg","Wdh","Sek","Ziel von","Ziel bis","Im Ziel","Oben","Uhrzeit","Abstand vorher (s)","Pause (s)","Körpergewicht-Anteil","Volumen (kg)","Anstrengung (Übung)","Normal in leichter Woche","Notiz Training"];
  const rows=[];for(const t of d.trainings){const base=[t.datum,t.beginn,(t.kurz?"Kurz ":"")+(t.einheit||""),t.block,t.zyklus,t.kurz,t.leichteWoche,t.entlastung,t.ampelLeichter||""];
    for(const a of t.aufwaermsaetze||[])a.saetze.forEach((s,j)=>rows.push([...base,a.name,a.key,EX[a.key]?EX[a.key].type:"",(typeof mgOf==="function"&&mgOf(a.key))||"","Aufwärmen",j+1,s.kg,s.wdh,"","","","","","","","","","","","",t.notiz]));
    for(const u of t.uebungen){const isT=u.typ==="time";u.saetze.forEach(s=>{const vol=isT?0:r2(((+s.kg||0)+(u.koerpergewichtAnteil?u.koerpergewichtAnteil*u.koerpergewichtKg:0))*(+s.wdh||0));
      rows.push([...base,u.name,u.key,u.typ,u.muskelgruppe||"","Arbeit",s.nr,s.kg,isT?"":s.wdh,isT?s.sek:"",u.zielVon!=null?u.zielVon:"",u.zielBis!=null?u.zielBis:"",s.imZiel!=null?s.imZiel:"",s.oben!=null?s.oben:"",s.uhrzeit||"",s.abstandVorherSek!=null?s.abstandVorherSek:"",s.pauseSek!=null?s.pauseSek:"",u.koerpergewichtAnteil||"",vol,u.anstrengung||"",!!u.normalInLeichterWoche,t.notiz])})}}
  return"\ufeff"+[head.map(csvCell).join(","),...rows.map(r=>r.map(csvCell).join(","))].join("\r\n")+"\r\n"}
function expFile(range,fmt,now){now=now||Date.now();const d=expData(range,now);const day=dkey(now);
  return fmt==="csv"?{name:`homegym-verlauf-tage-${day}.csv`,mime:"text/csv",text:expCsv(d),d}:fmt==="csvs"?{name:`homegym-verlauf-saetze-${day}.csv`,mime:"text/csv",text:expCsvSets(d),d}:{name:`homegym-verlauf-${day}.json`,mime:"application/json",text:JSON.stringify(d,null,1),d}}
function expNat(){try{const A=window.Android;return A&&typeof A.shareFile==="function"?A:null}catch(e){return null}}
function expDownload(f){const A=window.Android;
  if(A&&typeof A.saveFile==="function"){try{EXP.pending=true;A.saveFile(f.text,f.name,f.mime);toast("Export wird gespeichert …");return}catch(e){EXP.pending=false}}
  try{const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([f.text],{type:f.mime+";charset=utf-8"}));a.download=f.name;document.body.appendChild(a);a.click();
    setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},1500);toast("Export gespeichert: "+f.name)}catch(e){toast("Export fehlgeschlagen")}}
{const _bk=window.hgBackupSaved;window.hgBackupSaved=function(ok,where){if(EXP.pending){EXP.pending=false;toast(ok?"Export gespeichert: "+where:"Export fehlgeschlagen"+(where?": "+where:""));return}if(_bk)_bk(ok,where)}}
window.hgShareFailed=function(){toast("Teilen nicht möglich – bitte „In Downloads speichern“")};
function openExport(){const f=expFile(EXP.range,EXP.fmt);const share=!!expNat();
  openSheet(`<div class="row between"><h2 style="font-size:24px">Verlauf exportieren</h2><button class="iconbtn" data-close aria-label="Schließen">${xIco}</button></div>
   <p class="muted" style="margin:0;font-size:13.5px">Eine Datei zum Auswerten, z. B. zum Schicken an Claude: Morgen-Checks, Wasser, Gewicht, Ampel, Aktivitäten, Notizen, Häkchen, Yoga/Kampf/Hängen und alle Trainings mit Sätzen, Gewichten und Volumen. Ohne Namen, Kennwort und Extras. Ändert nichts an deinen Daten.</p>
   <div class="field"><span class="label">Zeitraum</span><div class="seg">${Object.entries(EXP_R).map(([k,[l]])=>`<button data-exr="${k}" aria-pressed="${EXP.range===k}">${l}</button>`).join("")}</div></div>
   <div class="field"><span class="label">Format</span><div class="seg"><button data-exf="json" aria-pressed="${EXP.fmt==="json"}">JSON · alles</button><button data-exf="csv" aria-pressed="${EXP.fmt==="csv"}">CSV · pro Tag</button><button data-exf="csvs" aria-pressed="${EXP.fmt==="csvs"}">CSV · pro Satz</button></div>
    <span class="muted fine" id="expFmtTxt">${EXP.fmt==="json"?"Alles in einer Datei – am besten für Claude.":EXP.fmt==="csv"?"Eine Zeile je Tag (für Tabellen).":"Eine Zeile je Satz (für Tabellen)."}</span></div>
   <div class="muted fine" id="expInfo">${f.d.zeitraum.tage} Tage (${fDs(dT(f.d.zeitraum.von))} – ${fDs(dT(f.d.zeitraum.bis))}) · ${f.d.auswertung.checks} Morgen-Checks · ${f.d.trainings.length} Trainings<br>Datei: <b>${esc(f.name)}</b></div>
   ${share?`<button class="btn primary block" id="expShare">Teilen</button>`:""}<button class="btn${share?"":" primary"} block" id="expSave">${share?"In Downloads speichern":"Herunterladen"}</button>`);
  for(const b of document.querySelectorAll("[data-exr]"))b.onclick=()=>{EXP.range=b.dataset.exr;openExport()};
  for(const b of document.querySelectorAll("[data-exf]"))b.onclick=()=>{EXP.fmt=b.dataset.exf;openExport()};
  const sh=$("#expShare");if(sh)sh.onclick=()=>{const g=expFile(EXP.range,EXP.fmt);let ok=false;try{ok=!!expNat().shareFile(g.text,g.name,g.mime)}catch(e){hgErr("Export teilen",e)}if(!ok){toast("Teilen nicht möglich – Datei wird gespeichert");expDownload(g)}else closeSheet()};
  $("#expSave").onclick=()=>{expDownload(expFile(EXP.range,EXP.fmt));closeSheet()}}

/* ================= 3.25 · BACKUP-ERINNERUNG (@ Joschy) =================
   S.bkLast = Zeitpunkt des letzten erfolgreichen Backups (ISO), S.bkSnooze = „Später“ bis (ISO, 7 Tage).
   Hinweis auf der Startseite, wenn das letzte Backup älter als 28 Tage ist oder es noch keins gibt (ab 3 Trainings). Ein Tipp startet das Backup. */
const BK_DAYS=28;
function bkT(v){return typeof v==="string"&&!isNaN(new Date(v))?new Date(v).getTime():0}
function bkDue(now){now=now||Date.now();if(!(S.profile&&S.profile.name)||S.session)return false;if(bkT(S.bkSnooze)>now)return false;const last=bkT(S.bkLast);
  if(last)return now-last>BK_DAYS*DAYMS;return S.history.length>=3}
function bkHomeHtml(){if(!bkDue()||d2Info().show)return"";/* 3.29: nur ein Vorschlag auf einmal – erst die leichte Woche, danach das Backup */const last=bkT(S.bkLast);const d=last?Math.floor((Date.now()-last)/DAYMS):null;
  return`<div class="card bkhint" id="bkHint"><div class="row between"><div class="label">Backup</div><span class="tag">${d==null?"noch nie":"vor "+d+" Tagen"}</span></div>
   <div class="muted" style="font-size:13.5px">Deine Trainings, Rekorde und Morgen-Checks liegen nur auf diesem Handy. Ein Backup dauert einen Tipp.</div>
   <div class="row"><button class="btn primary" id="bkNow" style="flex:1">Backup machen</button><button class="btn ghost" id="bkLater">Später</button></div></div>`}
function bkHomeBind(){const n=$("#bkNow");if(n)n.onclick=()=>exportBackup();const l=$("#bkLater");if(l)l.onclick=()=>{S.bkSnooze=new Date(Date.now()+7*DAYMS).toISOString();save();renderHome()}}
function bkMark(){S.bkLast=new Date().toISOString();delete S.bkSnooze;save();if(typeof TAB!=="undefined"&&TAB==="home"&&!S.session&&$("#bkHint"))renderHome()}
