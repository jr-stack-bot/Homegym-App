/* ================= VERBINDUNGEN · AUTOMATISCHES BACKUP · SCHLAF & PULS VOM BAND · LIVE-PULS (@ Joschy) =================
   Homegym @ Joschy. Wird von tools/build_html.py an der Stelle des Markers LINK in app.html eingesetzt (nach PLUS, vor BOOT).
   Hängt sich wie plus.js nur von außen an vorhandene Funktionen. Ohne die Brücke window.AndroidLink (Browser, ältere APK) passiert nichts.

   Daten (alle Felder optional, Backup-Format bleibt 5; 3.29 und älter lassen sie stehen oder verwerfen sie):
     S.link = {v:1, hc:true, mx:100–230, age:10–99}   hc = Schlaf/Puls aus Health Connect an, mx = Maximalpuls, age = Alter für den Schätzwert
     S.daily.days[Tag].slb = {m,s,e,np,p}              m = genauer Schlaf in Minuten vom Band, s/e = Beginn/Ende, np = Nickerchen (min),
                                                       p:1 = Joschy hat den Wert nicht selbst geändert (darf nachträglich aktualisiert werden)
     S.history[i].hr / S.fight.log[i].hr = {q:"ble"|"hc", a:Ø, m:max, n:Werte, s:Sekunden mit Puls, x:Maximalpuls, z:[5 × Sekunden], p:[Sek, Puls, …] (≤ 120 Punkte)}
   Ordner, Freigabe und Pulsmesser gehören zum Gerät und liegen nur nativ (LinkBridge.java), nie in S. */
function lkNat(){try{const A=window.AndroidLink;return A&&typeof A.bkStatus==="function"?A:null}catch(e){return null}}
function lkCall(fn,...a){const A=lkNat();if(!A||typeof A[fn]!=="function")return null;try{const r=A[fn](...a);return typeof r==="string"?(r?JSON.parse(r):null):r}catch(e){return null}}
const LK_ON={};/* Antworten der Android-Seite: Art → Funktion */
window.hgLink=function(type,o){try{if(LK_ON[type])LK_ON[type](o||{})}catch(e){hgErr("Verbindung "+type,e)}};
const lkInt=(v,lo,hi)=>Number.isInteger(v)&&v>=lo&&v<=hi;
function linkNorm(l){const o={v:1};if(!l||typeof l!=="object"||Array.isArray(l))return o;if(l.hc===true)o.hc=true;if(lkInt(l.mx,100,230))o.mx=l.mx;if(lkInt(l.age,10,99))o.age=l.age;return o}
function link(){return linkNorm(S.link)}/* nur lesen; geschrieben wird mit linkSet, unbenutzt entsteht kein Feld */
function linkSet(k,v){const l=linkNorm({...link(),[k]:v});if(Object.keys(l).length>1)S.link=l;else delete S.link;save()}
function lkCard(id,html){const el=$("#"+id);if(el){el.outerHTML=html();return true}return false}
const lkAgo=t=>{const k=dkey(t),d=k===todayKey()?"heute":k===dkShift(todayKey(),-1)?"gestern":fDs(t);return`${d}, ${hhmm(t)} Uhr`};

/* ================= 1 · Automatisches Backup ================= */
/* Nach jedem gespeicherten Training (auch Yoga/Kampf) und höchstens 1× am Tag nach dem Morgen-Check. Inhalt = backupText() wie beim Backup von Hand, ohne Fotos. */
const AB={st:null};
const AB_ERR={perm:"Android hat den Zugriff auf den Ordner entzogen. Wähl ihn bitte neu.",dir:"Der Ordner ist nicht mehr da. Wähl bitte einen neuen.",full:"Der Speicher ist voll. Schaff etwas Platz, dann klappt es wieder.",io:"Die Datei ließ sich nicht schreiben. Beim nächsten Training versuche ich es wieder."};
function abRead(){AB.st=lkCall("bkStatus");const s=AB.st;/* Erinnerung (28 Tage) und Anzeige richten sich nach dem neuesten Backup, egal ob automatisch oder von Hand */
  if(s&&s.last>bkT(S.bkLast)&&s.last<=Date.now()+DAYMS){S.bkLast=new Date(s.last).toISOString();delete S.bkSnooze;save()}return s}
/* keine Trainings und keine eigenen Einträge (das Gewicht aus der Einrichtung zählt nicht) */
function abEmpty(){return!S.history.length&&!kfS().log.length&&!yS().log.length&&!Object.keys(dly().days).length&&!hgS().tests.length&&!hgS().pauses.length&&!(S.meas||[]).length&&(S.body||[]).length<2}
function abSave(reason){if(!lkNat()||window.__hgLock)return false;const s=lkCall("bkStatus");if(!s||!s.set)return false;
  if(abEmpty())return false;/* leere App: gute alte Stände nicht verdrängen */
  if(reason==="check"&&s.check===todayKey())return false;lkCall("bkWrite",backupText(),reason);return true}
function abRow(){const s=AB.st;if(!s)return"";
  return`<div class="field" id="abBox"><span class="label">Automatisch sichern</span>${s.pick?`<span class="fine lkerr" id="abPickErr">Der zuletzt gewählte Ordner ließ sich nicht nutzen${s.set?", es bleibt beim bisherigen":""}. Wähl bitte einen anderen, zum Beispiel unter „Dokumente“.</span>`:""}${s.set?`<span class="fine" id="abTxt">${s.last?`Zuletzt gesichert: <b>${esc(lkAgo(s.last))}</b>`:"Noch nichts gesichert"} · Ordner „${esc(s.name||"?")}“</span>
    ${s.err?`<span class="fine lkerr" id="abErr">${esc(AB_ERR[s.err]||AB_ERR.io)}</span>`:""}<span class="muted fine">Nach jedem Training und einmal täglich nach dem Morgen-Check. Die letzten 10 Stände bleiben, dazu der erste aus jedem der letzten 12 Monate. Fotos sind nicht dabei.</span>
    <div class="row" style="gap:8px;flex-wrap:wrap"><button class="btn small" id="abNow">Jetzt sichern</button><button class="btn small ghost" id="abPick">Ordner ${s.err?"neu wählen":"ändern"}</button><button class="btn small ghost" id="abOff">Aus</button></div>`
   :`<span class="muted fine">Einmal einen Ordner wählen, dann sichert die App nach jedem Training und einmal täglich nach dem Morgen-Check von selbst. Tipp: ein Ordner, den dein NAS oder deine Cloud mitsichert.</span><button class="btn small" id="abPick" style="align-self:flex-start">Ordner wählen</button>`}</div>`}
function abBind(){const b=(id,f)=>{const e=$(id);if(e)e.onclick=f};b("#abPick",()=>lkCall("bkChoose"));
  b("#abNow",()=>{if(abEmpty()){openSheet(`<h2 style="font-size:24px">Noch nichts zu sichern</h2><p class="muted" style="margin:0" id="abNone">Die App hat noch keine Trainings und keine Einträge. Damit ein leerer Stand keine guten Backups verdrängt, wird jetzt nichts geschrieben. Willst du alte Daten zurückholen: Backup erstellen / wiederherstellen.</p><button class="btn block" data-close>OK</button>`);return}lkCall("bkWrite",backupText(),"hand");AB.say=true;toast("Sichere …")});
  b("#abOff",()=>confirmSheet("Automatisches Backup aus?","Die vorhandenen Dateien im Ordner bleiben.","Ausschalten",()=>{AB.say=false;lkCall("bkForget");abRead();abDraw()}))}
function abDraw(){if(lkCard("abBox",abRow))abBind();const t=$("#bkLastTag");if(t&&bkT(S.bkLast))t.textContent="zuletzt "+fDs(bkT(S.bkLast));if(TAB==="home"&&!S.session&&($("#bkHint")||$("#abHint")||(AB.st&&AB.st.err)))lkHome()}
/* Startseite nur neu zeichnen, wenn gerade nichts eingegeben wird */
function lkHome(){if(TAB==="home"&&$("#sheetBg").hidden&&(miniOn()||$("#train").hidden&&$("#fight").hidden)&&!(DLY_FORM&&document.contains(DLY_FORM.root)))renderHome()}
LK_ON.bk=()=>{const s=abRead();if(AB.say){AB.say=false;toast(s&&s.err?"Backup hat nicht geklappt":"Backup gesichert ✓")}abDraw()};
LK_ON.bkPick=LK_ON.bkCancel=()=>{abRead();abDraw()};
LK_ON.bkFolder=()=>{const s=abRead();if(s&&s.set&&!s.err){AB.say=true;if(!abSave("hand")){AB.say=false;toast("Ordner gemerkt ✓")}}abDraw()};
{const _h=bkHomeHtml;bkHomeHtml=function(){const s=AB.st;if(!(s&&s.set&&s.err)||S.session)return _h();
  return`<div class="card" id="abHint"><div class="row between"><span class="fine"><b>Automatisches Backup pausiert.</b> ${esc(AB_ERR[s.err]||AB_ERR.io)}</span><button class="btn small ghost" id="abGo">Ansehen</button></div>${bkDue()?`<button class="btn small" id="bkNow">Backup von Hand machen</button>`:""}</div>`}}
{const _b=bkHomeBind;bkHomeBind=function(){_b();const g=$("#abGo");if(g)g.onclick=()=>{setGo("#abBox")}}}
{const _s=dlySave;dlySave=function(d){const e=_s(d);if(d.dk===todayKey())abSave("check");return e}}
{const _f=yFinish;yFinish=function(...a){const r=_f(...a);abSave("train");return r}}
{const _rs=renderSet;renderSet=function(){_rs();const c=$("#bkCard");if(c&&lkNat()){lkSync();c.insertAdjacentHTML("beforeend",abRow());abBind();($("#v-set #calCard")||c).insertAdjacentHTML("afterend",hcCard()+hrCard());hcBind();hrBind()}};RENDER.set=renderSet}
{const st=document.createElement("style");st.textContent=`.lkerr{color:var(--warn)}.lkband{border-color:var(--arc);color:var(--arc)}
.hrmini{display:inline-block;font-family:var(--hud);font-size:15px;font-weight:600;color:var(--fg);white-space:nowrap}#clock.hron{display:inline-block;margin-right:12px}
.hrbig{display:flex;align-items:center;gap:10px;padding:6px 12px;border:1px solid var(--line2);border-radius:var(--r);background:var(--panel)}.hrbig .hrh{color:var(--red);font-size:20px}.hrbig .hrn{font-size:36px;line-height:1;min-width:2.1em}
.hrr{flex:1;min-width:0;display:flex;flex-direction:column;gap:4px}.hrz{display:grid;grid-template-columns:repeat(5,1fr);gap:3px}.hrz i{font-style:normal;font-size:12px;line-height:16px;text-align:center;border-radius:4px;color:var(--muted);border-bottom:4px solid var(--z)}.hrz i.on{background:var(--z);color:#071018;font-weight:700}
.hrbars{display:grid;grid-template-columns:auto 1fr auto;gap:4px 10px;align-items:center;font-size:13px}.hrbars .b{height:10px;border-radius:5px;background:var(--line);overflow:hidden}.hrbars .b i{display:block;height:100%}
.hrsvg{width:100%;height:auto;display:block}.hrsvg text{font-size:12px;fill:var(--muted)}.hrsvg .g{stroke:var(--line2);fill:none}.hrsvg .l{stroke:var(--red);stroke-width:2;fill:none;stroke-linejoin:round}
@media (max-height:800px){#trainInner:has(.hrbig) .stage canvas{height:196px}}
@media (max-height:700px){#trainInner:has(.hrbig) .stage canvas{height:104px}#fightInner:has(.hrbig) .stage canvas{height:180px}}`;document.head.appendChild(st)}
/* Training gespeichert (Kraft): erst wie bisher speichern, dann Puls anhängen und sichern */
{const _d=bindDone;bindDone=function(){_d();const b=$("#saveS");if(!b)return;const f=b.onclick;b.onclick=e=>{const ss=S.session,n=S.history.length,t=sesEnd(ss);/* 3.34: auch der Puls endet mit dem Training, nicht mit dem späten Tipp */const hr=lkBeforeSave(ss,t);f(e);
  if(S.history.length>n){lkSaved(S.history[S.history.length-1],hr);abSave("train")}}}}
{const _f=kfFinish;kfFinish=function(early){const r=S.frun,n=kfS().log.length,t=Date.now();const hr=r?lkBeforeSave({start:r.start,kf:1},t):null;_f(early);
  const L=kfS().log;if(L.length>n){lkSaved(L[L.length-1],hr);abSave("train")}}}

/* ================= 2 · Schlaf und Trainingspuls aus Health Connect ================= */
/* Nur an, wenn Joschy es in den Einstellungen einschaltet und Android 14+ Health Connect mitbringt. Gelesen wird nur bei offener App. */
const HC={st:null,sl:{},q:{},pq:{}};
const hcOn=k=>!!(link().hc&&HC.st&&HC.st.av&&HC.st[k]);
const slH=m=>Math.min(14,Math.round(m/30)/2);/* Minuten → halbe Stunden */
const hMin=m=>`${Math.floor(m/60)} h ${String(m%60).padStart(2,"0")} min`;
function slbNorm(b){if(!b||typeof b!=="object"||Array.isArray(b))return null;const o={};if(lkInt(b.m,1,1439))o.m=b.m;
  if(o.m&&lkInt(b.s,1,4e12)&&lkInt(b.e,1,4e12)&&b.e>b.s){o.s=b.s;o.e=b.e}if(o.m&&lkInt(b.np,1,1439))o.np=b.np;if(b.p===1)o.p=1;return o.m||o.p?o:null}
{const _n=dlyNorm;dlyNorm=function(d){const o=_n(d);const D=d&&d.days;if(D)for(const k of Object.keys(o.days)){const b=o.days[k].sl!=null&&D[k]?slbNorm(D[k].slb):null;if(b)o.days[k].slb=b}return o}}
/* Nacht auf den Tag dk anfragen; höchstens alle 3 s dieselbe */
function hcAskSleep(dk){if(!hcOn("sleep")||dk>todayKey()||dk<dkShift(todayKey(),-29))return;const n=Date.now();if(HC.q[dk]&&n-HC.q[dk]<3e3)return;HC.q[dk]=n;lkCall("hcSleep",dk)}
LK_ON.sleep=o=>{if(!validDk(o.d)||o.err)return;const b=slbNorm(o);if(!b||!b.m)return;delete b.p;HC.sl[o.d]=b;hcApply(o.d)};
function hcApply(dk){const b=HC.sl[dk];if(!b)return;
  for(const d of DLY_DRAFTS)if(d&&d.dk===dk){d.slB=b;if(!d.slT)d.sl=slH(b.m)}
  const e=dlyDay(dk);
  if(e&&e.sl!=null&&e.slb&&e.slb.p&&(e.slb.m!==b.m||e.slb.np!==b.np)){/* mit dem Vorschlag gespeichert, die Band-Daten kamen später */
    const a0=ampel(e,dk),old=e.sl;const n=dlyPut(dk,{sl:slH(b.m),slb:{...b,p:1}});const a1=ampel(n,dk);if(n.amp&&!S.session&&!trainedOn(dk)&&(!a1||!a0||a1.l!==a0.l))delete n.amp;save();
    if(n.sl!==old)toast(`Schlaf vom Band: ${fH(n.sl)}`);if(TAB==="hist"&&HSUB==="alltag"&&$("#sheetBg").hidden)renderHsub();lkHome()}
  const f=DLY_FORM;if(f&&f.d&&f.d.dk===dk&&f.root&&document.contains(f.root))slDraw(f)}
function slDraw(f){const act=document.activeElement;const id=act&&f.root.contains(act)&&act.id;const at=id&&act.selectionStart;
  f.root.innerHTML=dlyFormHtml(f.d,f.sheet);if(f.sheet)for(const b of f.root.querySelectorAll("[data-close]"))b.onclick=closeSheet;dlyFormBind(f.root,f.d,f.sheet,f.after);
  const n=id==="dNote"?$("#dNote"):null;if(n){n.focus();try{n.setSelectionRange(at,at)}catch(e){}}}
{const _d=dlyDraft;dlyDraft=function(dk){const d=_d(dk);const e=dlyDay(dk);d.slT=!!(e&&e.sl!=null&&!(e.slb&&e.slb.p));if(e&&e.slb&&e.slb.m)d.slB=e.slb;
  if(hcOn("sleep")){const b=HC.sl[dk];if(b){d.slB=b;if(!d.slT)d.sl=slH(b.m)}hcAskSleep(dk)}return d}}
function slHint(d){const b=d.slB;if(!b||!b.m)return hcOn("sleep")&&!d.slT&&d.dk>=dkShift(todayKey(),-1)?" · Vom Band ist noch nichts da, der Wert kommt nach.":"";
  const t=`${hMin(b.m)} geschlafen${b.s?` (${hhmm(b.s)}–${hhmm(b.e)})`:""}`,np=b.np?` Dazu ${b.np} min Nickerchen, nicht mitgezählt.`:"";
  return d.sl===slH(b.m)?`<span class="tag lkband">vom Band</span> ${t}.${np}`:`<button type="button" class="linkbtn" id="dSlBand">Vom Band: ${t} → ${fH(slH(b.m))} übernehmen</button>${np}`}
{const _h=dlyFormHtml;dlyFormHtml=function(d,sheet){const h=_h(d,sheet);const x=slHint(d);if(!x)return h;
  return h.replace(/(<span class="muted fine" id="dSlHint">)([\s\S]*?)(<\/span>\s*<\/div>)/,(m,a,t,z)=>a+(d.slB&&d.slB.m?x:t+x)+z)}}
{const _b=dlyFormBind;dlyFormBind=function(root,d,sheet,after){_b(root,d,sheet,after);
  for(const b of root.querySelectorAll("[data-dsl],#dSlSug")){const f=b.onclick;b.onclick=e=>{d.slT=true;f.call(b,e)}}
  const x=root.querySelector("#dSlBand");if(x)x.onclick=()=>{d.slT=false;d.sl=slH(d.slB.m);slDraw({root,d,sheet,after})}}}
{const _s=dlySave;dlySave=function(d){const e=dlyDay(d.dk)||{};const near=d.dk>=dkShift(todayKey(),-1);
  const b=d.slB&&d.slB.m?{...d.slB}:{};if(!d.slT&&(b.m||(hcOn("sleep")&&near)))b.p=1;else delete b.p;
  const n=slbNorm(b);if(e.slb||n)dlyPut(d.dk,{slb:n||undefined});return _s(d)}}
/* ---- Puls je Einheit ---- */
function hrNorm(r){if(!r||typeof r!=="object"||Array.isArray(r)||!lkInt(r.a,25,250)||!lkInt(r.m,25,250)||r.m<r.a)return null;const o={q:r.q==="ble"?"ble":"hc",a:r.a,m:r.m,n:lkInt(r.n,1,1e6)?r.n:1,s:lkInt(r.s,0,1e6)?r.s:0};
  if(lkInt(r.x,100,230)&&Array.isArray(r.z)&&r.z.length===5&&r.z.every(v=>lkInt(v,0,1e6))){o.x=r.x;o.z=r.z.slice()}
  if(Array.isArray(r.p)&&r.p.length>=2&&r.p.length%2===0&&r.p.every(v=>lkInt(v,0,1e6)))o.p=r.p.slice(0,240);return o}
/* Zeitraum einer Einheit; wurde sie lange unterbrochen (über 3 h), ab kurz vor dem ersten Satz */
function hrSpan(h){const to=new Date(h.date).getTime();let from=to-(+h.dur||0)*1000;if(to-from>108e5){const at=(h.log||[]).flatMap(l=>l&&Array.isArray(l.sets)?l.sets:[]).map(s=>s&&s.at).filter(t=>typeof t==="number"&&t>from&&t<=to);from=Math.max(from,(at.length?Math.min(...at):to)-12e5)}return{from,to}}
/* Einheiten der letzten 3 Tage ohne Puls nachladen; unvollständige aus Health Connect noch einmal (das Band überträgt oft erst später) */
function hcPulses(){if(!hcOn("hr"))return;const n=Date.now(),lim=n-3*DAYMS;
  for(const h of[...S.history.slice(-6),...kfS().log.slice(-3)]){if(!h||!(new Date(h.date).getTime()>lim)||!(+h.dur>=60))continue;const r=h.hr,w=hrSpan(h);if(r&&(r.q==="ble"||r.s>=.8*(w.to-w.from)/1000))continue;
    if(HC.pq[h.date]&&n-HC.pq[h.date]<6e4)continue;HC.pq[h.date]=n;lkCall("hcPulse",h.date,w.from,w.to,link().mx||0)}}
LK_ON.pulse=o=>{if(o.err||!(o.n>=3))return;const h=S.history.find(x=>x&&x.date===o.id)||kfS().log.find(x=>x.date===o.id);if(!h||(h.hr&&(h.hr.q==="ble"||h.hr.n>=o.n)))return;const r=hrNorm({...o,q:"hc"});if(r){h.hr=r;save()}};
LK_ON.hc=s=>{HC.st=s;const ok=s.sleep||s.hr;if(ok)linkSet("hc",true);toast(ok?s.sleep&&s.hr?"Schlaf und Puls freigegeben ✓":s.sleep?"Schlaf freigegeben, Puls nicht":"Puls freigegeben, Schlaf nicht":"Nichts freigegeben");
  lkCard("hcCard",hcCard);hcBind();lkCard("hrCard",hrCard);hrBind();lkSync()};
LK_ON.noPage=()=>toast("Diese Seite gibt es auf dem Gerät nicht");
function hcSync(){HC.st=lkCall("hcStatus");if(!hcOn("sleep")&&!hcOn("hr"))return;const t=todayKey();
  for(const k of[t,dkShift(t,-1)]){const e=dlyDay(k);if(k===t?!e||e.sl==null||(e.slb&&e.slb.p):e&&e.slb&&e.slb.p)hcAskSleep(k)}hcPulses()}
function hcCard(){const s=HC.st;if(!s||!s.av)return"";const on=link().hc&&(s.sleep||s.hr);
  return`<div class="card" id="hcCard"><div class="row between"><div class="label">Schlaf & Puls vom Band</div>${on?`<span class="tag">an</span>`:""}</div>
   ${on?`<span class="fine" id="hcTxt">Schlaf: <b>${s.sleep?"freigegeben":"nicht freigegeben"}</b> · Puls: <b>${s.hr?"freigegeben":"nicht freigegeben"}</b></span>
    <span class="muted fine">Der Schlaf der letzten Nacht steht als Vorschlag im Morgen-Check, du kannst ihn immer ändern. Nach dem Training kommt der Puls dazu, wenn kein Pulsmesser verbunden war.</span>
    <div class="row" style="gap:8px;flex-wrap:wrap">${s.sleep&&s.hr?"":`<button class="btn small" id="hcAsk">Rest freigeben</button>`}<button class="btn small ghost" id="hcOpen">Freigaben ansehen</button><button class="btn small ghost" id="hcOff">Aus</button></div>`
   :`<span class="muted fine">Homegym liest Schlaf und Puls aus Health Connect. Dort landen sie, wenn du in Mi Fitness die Verbindung zu Health Connect einschaltest. Alles bleibt auf dem Handy.</span>
    <div class="row" style="gap:8px;flex-wrap:wrap"><button class="btn small" id="hcAsk">Einschalten</button><button class="btn small ghost" id="hcOpen">Health Connect öffnen</button></div>`}</div>`}
function hcBind(){const b=(id,f)=>{const e=$(id);if(e)e.onclick=f};
  b("#hcAsk",()=>{if(HC.st.sleep&&HC.st.hr)LK_ON.hc(HC.st);else lkCall("hcAsk")});b("#hcOpen",()=>lkCall("hcOpen"));
  b("#hcOff",()=>{linkSet("hc");lkCard("hcCard",hcCard);hcBind();lkCard("hrCard",hrCard);hrBind();toast("Ausgeschaltet. Die Freigabe selbst nimmst du in Health Connect zurück.")})}
{const _n=kfNorm;kfNorm=function(f){const o=_n(f);if(f&&Array.isArray(f.log)){const M=new Map();for(const l of f.log)if(kfLogOk(l)){const r=hrNorm(l.hr);if(r)M.set(new Date(l.date).toISOString(),r)}for(const l of o.log)if(M.has(l.date))l.hr=M.get(l.date)}return o}}

/* ================= 3 · Live-Puls (Pulsmesser über Bluetooth) ================= */
/* Verbindung und Aufzeichnung laufen nativ (HeartRate.java); hier wird nur einmal pro Sekunde der Stand geholt, solange ein Trainings-Bildschirm offen ist.
   Zonen: 50/60/70/80/90 % vom Maximalpuls. Schätzwert 208 − 0,7 × Alter (Tanaka), änderbar. Nur zur Orientierung. */
const HR={st:null,t:null,key:"",scan:null,test:0};
const HRZ=["sehr leicht","leicht","mittel","hart","sehr hart"];const HRC=["#7f95a3","#2f9be0","#2fb36a","#f2a72d","#e0453b"];
const hrMaxEst=a=>Math.round(208-.7*a);
const hrZone=(b,mx)=>{if(!mx)return 0;const p=Math.floor(b*100/mx);return p<50?0:p>=90?5:Math.floor(p/10)-4};
const hrReady=()=>!!(HR.st&&HR.st.av&&HR.st.paired);
function hrSync(){HR.st=lkCall("hrStatus")}
/* Text zum Zustand; Zahl nur, wenn sie frisch ist (≤ 12 s) */
function hrView(s){if(!s)return{b:0,t:""};if(s.st==="bt")return{b:0,t:"Bluetooth ist aus"};if(s.st==="perm")return{b:0,t:"Bluetooth nicht erlaubt"};
  if(s.st==="on"&&s.nc)return{b:0,t:"kein Hautkontakt"};if(s.st==="on"&&s.bpm>0&&s.age>=0&&s.age<=12e3)return{b:s.bpm,t:""};return{b:0,t:s.st==="on"?"warte auf Puls":s.st==="wait"?"verbinde neu …":"verbinde …"}}
function hrStart(key){if(!lkNat())return;hrSync();if(!hrReady())return;HR.key=key;lkCall("hrStart",key);clearInterval(HR.t);HR.t=setInterval(hrTick,1000);hrTick()}
/* Kennung der laufenden Einheit, auch wenn sie minimiert ist; "" = keine. Test, Suche und Rückkehr aus dem Menü setzen damit Verbindung und Aufzeichnung fort
   (mehrfach aufrufen ist unschädlich: HeartRate.start verbindet nur einmal und lädt die bisherige Kurve dieses Trainings) */
function hrRun(){const vis=id=>{const e=$(id);return!!e&&!e.hidden};return S.frun&&S.frun.ph!=="done"&&vis("#fight")?"k"+S.frun.start:S.session&&S.session.phase!=="done"&&vis("#train")?"t"+S.session.start:""}
function hrResume(){const k=hrRun();if(k)hrStart(k)}
function hrStop(clear){if(!HR.key)return;clearInterval(HR.t);HR.t=null;HR.key="";lkCall("hrStop");if(clear)lkCall("hrClear")}
function hrTick(){if(document.hidden)return;hrSync();hrPaint()}
function hrPaint(){const v=hrView(HR.st);const mx=link().mx||0;const z=v.b?hrZone(v.b,mx):0;
  for(const m of document.querySelectorAll(".hrmini")){m.innerHTML=`<i style="font-style:normal;color:${z?HRC[z-1]:"var(--red)"}">♥</i> ${v.b||"–"}`;m.setAttribute("aria-label",v.b?`Puls ${v.b}`:`Puls: ${v.t}`)}
  for(const g of document.querySelectorAll(".hrbig")){g.querySelector(".hrn").textContent=v.b||"–";g.querySelector(".hrs").textContent=v.b?(mx?(z?`Zone ${z} · ${HRZ[z-1]}`:"unter Zone 1"):"Maximalpuls einstellen für Zonen"):v.t;
    g.querySelectorAll(".hrz i").forEach((e,i)=>e.classList.toggle("on",i===z-1))}}
const hrMini=()=>`<span class="hrmini" role="status" aria-live="off">♥ –</span>`;
const hrBig=()=>`<div class="hrbig" role="group" aria-label="Puls"><span class="hrh" aria-hidden="true">♥</span><span class="hrn num">–</span><div class="hrr"><span class="hrs fine"></span><span class="hrz" aria-hidden="true">${HRC.map((c,i)=>`<i style="--z:${c}">${i+1}</i>`).join("")}</span></div></div>`;
function hrMount(root,big){if(!root||!HR.key||!hrReady()||root.querySelector(".hrmini,.hrbig"))return;
  if(big){const p=root.querySelector(".progress");if(p)p.insertAdjacentHTML("afterend",hrBig())}
  else{const c=root.querySelector("#clock");if(c){c.classList.add("hron");c.insertAdjacentHTML("afterend",hrMini())}else{const l=root.querySelector(".tbar .label");if(l)l.insertAdjacentHTML("afterend",hrMini())}}
  hrPaint()}
{const _r=renderTrain;renderTrain=function(){_r();const ss=S.session;if(!ss||ss.phase==="done")return;const it=ss.phase==="work"&&ss.items[ss.ei];hrMount($("#trainInner"),ss.phase==="warm"||(it&&CAT[it.ex]==="cardio"))};Object.assign(renderTrain,_r)}
{const _r=renderRest;renderRest=function(){_r();hrMount($("#restInner"),false)}}
{const _r=kfRender;kfRender=function(){_r();if(S.frun&&S.frun.ph!=="done")hrMount($("#fightInner"),true)}}
{const _o=openTrain;openTrain=function(){if(S.session)sesGap(S.session);if(S.session&&S.session.phase!=="done")hrStart("t"+S.session.start);_o()}}
{const _c=closeTrain;closeTrain=function(){hrStop(!S.session);_c()}}
{const _o=kfOpen;kfOpen=function(){if(S.frun&&S.frun.ph!=="done")hrStart("k"+S.frun.start);_o()}}
{const _c=kfClose;kfClose=function(){hrStop(!S.frun);_c()}}
/* vor dem Speichern: Zusammenfassung der Live-Aufzeichnung; bei zu wenig Werten (Band zu spät verbunden) null, dann hilft Health Connect */
function lkBeforeSave(ss,to){if(!ss||!lkNat())return null;const from=+ss.start;const r=lkCall("hrFinish",(ss.kf?"k":"t")+from,from,to,link().mx||0);const o=r&&hrNorm({...r,q:"ble"});return o&&o.s>=60&&o.s>=.1*(to-from)/1000?o:null}
function lkSaved(rec,hr){if(hr){rec.hr=hr;save()}else setTimeout(hcPulses,1500)}
{const _f=kfFinish;kfFinish=function(early){_f(early);hrStop(true)}}
/* ---- Anzeige in den Trainingsdetails ---- */
function hrZones(h){const mx=h.x||link().mx;if(h.z)return{mx:h.x,z:h.z};if(!mx||!h.p)return null;const z=[0,0,0,0,0],n=h.p.length/2;for(let i=1;i<h.p.length;i+=2){const k=hrZone(h.p[i],mx);if(k)z[k-1]+=h.s/n}return{mx,z:z.map(Math.round)}}
function hrSvg(p){if(!p||p.length<6)return"";const W=320,H=96,L=30,T=8,B=16;let t0=p[0],t1=p[p.length-2],lo=250,hi=0;for(let i=1;i<p.length;i+=2){lo=Math.min(lo,p[i]);hi=Math.max(hi,p[i])}lo=Math.floor(lo/10)*10;hi=Math.max(lo+20,Math.ceil(hi/10)*10);
  const X=t=>L+(W-L-4)*(t-t0)/Math.max(1,t1-t0),Y=v=>T+(H-T-B)*(1-(v-lo)/(hi-lo));let d="";const gap=Math.max(180,3*(t1-t0)/120);for(let i=0;i<p.length;i+=2)d+=(i&&p[i]-p[i-2]<=gap?"L":"M")+X(p[i]).toFixed(1)+" "+Y(p[i+1]).toFixed(1);
  return`<svg class="hrsvg" viewBox="0 0 ${W} ${H}" role="img" aria-label="Pulsverlauf zwischen ${lo} und ${hi}"><path class="g" d="M${L} ${Y(lo)}H${W}M${L} ${Y(hi)}H${W}"/><text x="${L-5}" y="${Y(hi)+4}" text-anchor="end">${hi}</text><text x="${L-5}" y="${Y(lo)}" text-anchor="end">${lo}</text><text x="${L}" y="${H-2}">0</text><text x="${W}" y="${H-2}" text-anchor="end">${Math.round(t1/60)} min</text><path class="l" d="${d}"/></svg>`}
function hrHtml(h){const Z=hrZones(h);const tot=Z?Math.max(1,...Z.z):1;const mm=s=>s>=60?Math.round(s/60)+" min":s+" s";
  return`<div class="card" id="hHr"><div class="row between"><div class="label">Puls</div><span class="tag">${h.q==="ble"?"live gemessen":"vom Band"}</span></div>
   <div class="row" style="gap:18px"><span><b class="num" style="font-size:24px">${h.a}</b> Ø</span><span><b class="num" style="font-size:24px">${h.m}</b> max</span></div>${hrSvg(h.p)}
   ${Z?`<div class="hrbars">${Z.z.map((s,i)=>`<span>Zone ${i+1}</span><span class="b"><i style="width:${Math.round(100*s/tot)}%;background:${HRC[i]}"></i></span><span class="num">${mm(s)}</span>`).join("")}</div><span class="muted fine">Zonen ab 50, 60, 70, 80 und 90 % von ${Z.mx} (Maximalpuls). Zur Orientierung, keine medizinische Aussage.</span>`
     :`<span class="muted fine">Mit einem Maximalpuls in den <button type="button" class="linkbtn setgo" data-setgo="#hrCard">Einstellungen</button> siehst du hier auch die Zonen.</span>`}</div>`}
{const _o=openHist;openHist=function(i){_o(i);const h=S.history[i];if(!h||!h.hr)return;const n=$("#hNoteBox");if(n)n.insertAdjacentHTML("beforebegin",hrHtml(h.hr))}}
{const _k=kfHistView;kfHistView=function(){const h=_k();const L=kfS().log.filter(l=>l.hr).slice(-12).reverse();if(!L.length)return h;
  return h+`<div class="card" id="kfHr"><div class="label">Puls beim Kämpfen</div>${L.map(l=>`<div class="row between fine"><span>${new Date(l.date).toLocaleDateString("de-DE",{weekday:"short",day:"numeric",month:"short"})}</span><span class="num">Ø ${l.hr.a} · max ${l.hr.m}</span></div>`).join("")}</div>`}}
/* ---- Einstellungen: Pulsmesser, Maximalpuls ---- */
function hrCard(){const s=HR.st;if(!s)return"";const ble=s.av,hc=hcOn("hr");if(!ble&&!hc)return"";const L=link();const est=L.age?hrMaxEst(L.age):null;
  const stp=(k,v,l)=>`<div class="stepper" style="flex:1 1 150px;min-width:0"><span class="label" style="font-size:12px">${l}</span><div class="ctl"><button type="button" data-hrs="${k}" data-d="-1" aria-label="${l} weniger">−</button><span class="val" style="font-size:22px" id="hr_${k}">${v||"–"}</span><button type="button" data-hrs="${k}" data-d="1" aria-label="${l} mehr">+</button></div></div>`;
  return`<div class="card" id="hrCard"><div class="row between"><div class="label">Pulsmesser</div>${ble&&s.paired?`<span class="tag">gemerkt</span>`:""}</div>
   ${!ble?"":s.paired?`<span class="fine" id="hrTxt"><b>${esc(s.name||"Pulsmesser")}</b> verbindet sich beim Trainingsstart von selbst und trennt sich am Ende.</span>${HR.test?hrBig():""}
    <div class="row" style="gap:8px;flex-wrap:wrap"><button class="btn small" id="hrTest">${HR.test?"Test beenden":"Jetzt testen"}</button><button class="btn small ghost" id="hrNew">Anderer</button><button class="btn small ghost" id="hrDel">Entfernen</button></div>`
   :`<span class="muted fine">Zeigt den Puls live im Training. Geht mit Brustgurten und Smartbands, die ihren Puls per Bluetooth senden. Am Band vorher die Herzfrequenz-Übertragung einschalten. Manche Bänder senden ihren Puls nicht und erscheinen hier nicht. Dann gilt „Schlaf & Puls vom Band“: Der Puls kommt nach dem Training dazu.</span><button class="btn small" id="hrNew" style="align-self:flex-start">Pulsmesser verbinden</button>`}
   ${s.paired||hc?`<div class="field"><span class="label">Puls-Zonen</span><div class="row" style="flex-wrap:wrap">${stp("mx",L.mx,"Maximalpuls")}${stp("age",L.age,"Alter")}</div>
    ${est&&L.mx!==est?`<button type="button" class="linkbtn" id="hrEst">Schätzwert ${est} übernehmen</button>`:""}<span class="muted fine">Aus dem Alter geschätzt (208 − 0,7 × Alter). Der echte Wert kann gut 10 Schläge abweichen: Kennst du ihn, trag ihn ein.</span></div>`:""}</div>`}
function hrBind(){const b=(id,f)=>{const e=$(id);if(e)e.onclick=f};const re=()=>{hrSync();lkCard("hrCard",hrCard);hrBind()};
  b("#hrNew",()=>{hrTestEnd();lkCall("hrAsk")});b("#hrDel",()=>confirmSheet("Pulsmesser entfernen?","Er verbindet sich dann nicht mehr von selbst. Gespeicherte Werte bleiben.","Entfernen",()=>{hrTestEnd();lkCall("hrForget");re()}));
  b("#hrTest",()=>{if(HR.test){hrTestEnd();re();return}HR.test=Date.now();re();lkCall("hrStart",hrRun());clearInterval(HR.t);HR.t=setInterval(()=>{if(TAB!=="set"||document.hidden||!$("#hrCard .hrbig")||Date.now()-HR.test>12e4){hrTestEnd();re();return}hrTick()},1000);hrTick()});
  b("#hrEst",()=>{linkSet("mx",hrMaxEst(link().age));re()});
  for(const x of document.querySelectorAll("[data-hrs]"))x.onclick=()=>{const L=link(),k=x.dataset.hrs,d=+x.dataset.d;const v=k==="mx"?L.mx?Math.max(100,Math.min(230,L.mx+d)):L.age?hrMaxEst(L.age):180:L.age?Math.max(10,Math.min(99,L.age+d)):40;linkSet(k,v);
    if(HR.test){const e=$("#hr_"+k);if(e)e.textContent=v;hrPaint()}else re()}}
function hrTestEnd(){if(!HR.test)return;HR.test=0;clearInterval(HR.t);HR.t=null;if(hrRun())hrResume();else lkCall("hrStop")}
LK_ON.ble=s=>{HR.st=s;if(!s.perm){openSheet(`<h2 style="font-size:24px">Bluetooth nicht erlaubt</h2><p class="muted" style="margin:0">Ohne die Berechtigung „Geräte in der Nähe“ findet die App keinen Pulsmesser. Du kannst sie in den App-Einstellungen von Android erlauben.</p><button class="btn block" data-close>OK</button>`);return}hrFind()};
LK_ON.bt=s=>{HR.st=s;if(HR.scan&&s.bt)hrFind()};
/* Suche als Blatt; schließt es sich, endet auch die Suche */
function hrFind(){clearInterval(HR.scan);lkCall("hrScan",true);
  openSheet(`<div class="row between"><h2 style="font-size:24px">Pulsmesser suchen</h2><button class="iconbtn" data-close aria-label="Schließen">${xIco}</button></div><p class="muted fine" style="margin:0">Band anlegen und die Herzfrequenz-Übertragung einschalten bzw. Brustgurt umlegen. Ein Brustgurt darf dabei mit keiner anderen App verbunden sein.</p><div id="hrList" style="display:flex;flex-direction:column;gap:8px"></div><div class="muted fine">Homegym @ Joschy</div>`);
  let last="";const end=()=>{clearInterval(HR.scan);HR.scan=null;lkCall("hrScan",false);hrResume()};/* die Suche trennt den Pulsmesser: läuft ein Training, danach wieder verbinden */const t0=Date.now();
  const draw=()=>{const l=$("#hrList");if(!l||$("#sheetBg").hidden){end();return}const s=lkCall("hrStatus")||{};HR.st=s;const F=s.found||[];
    const h=s.err==="bt"?`<div class="hint">Bluetooth ist aus.</div><button class="btn primary block" id="hrBt">Bluetooth einschalten</button>`:F.map(f=>`<button class="btn block" data-hrp="${+f.i}">${esc(f.n)}</button>`).join("")+(s.scan||Date.now()-t0<1500?`<div class="muted fine">Suche läuft …</div>`:`<div class="hint">${s.err?"Die Suche ließ sich nicht starten. Warte kurz und versuch es noch einmal.":F.length?"Suche beendet.":"Nichts gefunden. Sendet dein Band keinen Puls per Bluetooth, nimm „Schlaf & Puls vom Band“."}</div><button class="btn small ghost" id="hrAgain">Noch einmal suchen</button>`);
    if(h===last)return;last=h;l.innerHTML=h;const a=$("#hrAgain");if(a)a.onclick=hrFind;const bt=$("#hrBt");if(bt)bt.onclick=()=>lkCall("hrEnable");
    for(const b of l.querySelectorAll("[data-hrp]"))b.onclick=()=>{const ok=lkCall("hrPair",+b.dataset.hrp);end();closeSheet();hrSync();toast(ok?"Pulsmesser gemerkt ✓":"Bitte noch einmal suchen");lkCard("hrCard",hrCard);hrBind()}};
  HR.scan=setInterval(draw,600);draw()}
/* ---- Export: Puls je Training, Schlaf vom Band; nur wenn es Werte gibt ---- */
{const _e=expData;expData=function(range,now){const d=_e(range,now);try{const D=dly().days,px=r=>{const Z=hrZones(r);return{durchschnitt:r.a,maximum:r.m,quelle:r.q==="ble"?"Pulsmesser live":"Health Connect",sekundenMitPuls:r.s,...(Z?{maximalpuls:Z.mx,sekundenJeZone:Z.z}:{}),...(r.p?{verlauf:Array.from({length:r.p.length/2},(_,i)=>({sek:r.p[2*i],puls:r.p[2*i+1]}))}:{})}};
    const by=(L,a)=>{const M=new Map();for(const h of L)if(h&&h.hr)M.set(isoLocal(new Date(h.date).getTime()),h.hr);for(const t of a){const r=M.get(t.zeit);if(r)t.puls=px(r)}return M.size};
    const n=by(S.history,d.trainings)+by(kfS().log,d.kampf);let b=0;for(const t of d.tage){const x=D[t.datum]&&D[t.datum].slb;if(x&&x.m){b++;t.schlafBandMin=x.m;if(x.s){t.schlafBandVon=hhmm(x.s);t.schlafBandBis=hhmm(x.e)}if(x.np)t.nickerchenMin=x.np}}
    if(n)d.regeln.puls="Puls je Einheit: Ø zeitgewichtet, Zonen ab 50/60/70/80/90 % vom eingestellten Maximalpuls, Verlauf auf höchstens 120 Punkte gemittelt. Keine medizinische Aussage.";
    if(b)d.regeln.schlafBand="schlafBandMin = genauer Schlaf vom Band ohne Wachphasen; schlafH = gerundeter oder von Hand geänderter Wert aus dem Morgen-Check."}catch(e){hgErr("Export: Band-Werte",e)}return d}}
{const _c=expCsv;expCsv=function(d){const t=_c(d);const P={};for(const x of d.trainings)if(x.puls)(P[x.datum]=P[x.datum]||[]).push(x.puls);const hp=Object.keys(P).length>0,hs=d.tage.some(x=>x.schlafBandMin!=null);if(!hp&&!hs)return t;
  const L=t.split("\r\n");if(L.length!==d.tage.length+2)return t;L[0]+=(hs?",Schlaf Band (min),Nickerchen (min)":"")+(hp?",Puls Ø,Puls max":"");
  d.tage.forEach((x,i)=>{const p=P[x.datum];L[i+1]+=(hs?","+csvCell(x.schlafBandMin)+","+csvCell(x.nickerchenMin):"")+(hp?","+csvCell(p?p.map(q=>q.durchschnitt).join(" + "):"")+","+csvCell(p?Math.max(...p.map(q=>q.maximum)):""):"")});return L.join("\r\n")}}
function lkSync(){if(!lkNat())return;abRead();hcSync();hrSync()}
{const _r=window.appResume;window.appResume=function(){if(_r)_r();try{const e0=AB.st&&AB.st.err;lkSync();if(TAB==="set"){abDraw();lkCard("hcCard",hcCard);hcBind();if(!HR.test&&!HR.scan){lkCard("hrCard",hrCard);hrBind()}}else if((AB.st&&AB.st.err)!==e0)abDraw()}catch(e){hgErr("Verbindungen abgleichen",e)}}}
{const _s=sanitize3;sanitize3=function(st){_s(st);if(st.link!=null){st.link=linkNorm(st.link);if(Object.keys(st.link).length<2)delete st.link}for(const h of st.history)if(h.hr!=null){const r=hrNorm(h.hr);if(r)h.hr=r;else delete h.hr}return st}}
function linkBoot(){if(S.link!=null){const n=linkNorm(S.link);if(JSON.stringify(n)!==JSON.stringify(S.link)||Object.keys(n).length<2){S.link=n;if(Object.keys(n).length<2)delete S.link;save()}}try{lkSync();/* Seite neu geladen, ohne dass ein Training offen ist: alte Verbindung lösen */
  if(HR.st&&HR.st.st&&HR.st.st!=="off"&&!S.frun&&!(S.session&&S.session.restEnd>Date.now()))lkCall("hrStop")}catch(e){hgErr("Verbindungen starten",e)}}
