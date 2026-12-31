/* ================= HÄKCHEN · TÄGLICH ABHAKEN (@ Joschy) =================
   Homegym 3.33 @ Joschy. Wird von tools/build_html.py an der Stelle des Markers HAKEN in app.html eingesetzt (nach ZEIT, vor BOOT).
   Eine eigene Liste zum Abhaken im Morgen-Check, auf der Startseite und (nachträglich) in Verlauf → Alltag. Reine Merkliste:
   keine Empfehlung zu Menge, Wirkung oder Einnahme.

   Daten: S.hk = {v:1, on, list:[{id,n,a,p,wd,s}], days:{"JJJJ-MM-TT":[id,…]}, rem, remT, old:[{id,n,a}]}
     n Name · a Menge (frei) · p "d" täglich | "w" einmal pro Woche · wd Wochentag 1–7 (nur w) · s ab diesem Tag · old gelöschte Einträge (Name für den Export)
     Wöchentlich: erscheint am gewählten Wochentag und bleibt sichtbar, bis es abgehakt ist, höchstens bis zum nächsten gleichen Wochentag.
     rem/remT  Erinnerung (Vorgabe aus, 20:00), nur wenn an dem Tag noch etwas offen ist
   tip 1 = Hinweis „Tägliche Häkchen einrichten“ weggetippt
   Am Anfang ist die Liste leer und die Funktion aus. Eingerichtet wird sie in der App (hkSetup): neutrale Beispiele, alphabetisch und ohne Mengen, dazu eigene
   Einträge. Fehlt S.hk, ist nichts eingerichtet; gespeichert wird erst nach einem Tipp. Persönliche Listen gehören nie in den Code.
   hkNorm ist tolerant und idempotent. Ältere Versionen lassen das Feld unberührt. */
const HK_MAX=12,HK_WK=["Mo","Di","Mi","Do","Fr","Sa","So"];
const HK_EX=["Eisen","Kreatin","Magnesium","Omega-3","Vitamin B12","Vitamin D","Vitamin D + K2","Zink"];/* nur Beispiele: alphabetisch, ohne Mengen, keine Empfehlung */
const hkTxt=(v,n)=>typeof v==="string"?v.replace(/[\u0000-\u001f\u2028\u2029]+/g," ").trim().slice(0,n):"";
function hkNorm(d){const obj=v=>!!v&&typeof v==="object"&&!Array.isArray(v);const o={v:1,on:false,list:[],days:{},rem:false,remT:"20:00"};if(!obj(d))return o;
  o.on=d.on===true;if(d.tip===1)o.tip=1;o.rem=d.rem===true;if(TIMERE.test(String(d.remT)))o.remT=String(d.remT);const ids=new Set();const idOk=v=>typeof v==="string"&&/^h\d{1,6}$/.test(v)&&!ids.has(v);
  for(const x of Array.isArray(d.list)?d.list:[]){if(o.list.length>=HK_MAX)break;if(!obj(x)||!idOk(x.id)||!hkTxt(x.n,28))continue;ids.add(x.id);
    o.list.push({id:x.id,n:hkTxt(x.n,28),a:hkTxt(x.a,20),p:x.p==="w"?"w":"d",wd:Number.isInteger(x.wd)&&x.wd>=1&&x.wd<=7?x.wd:7,s:validDk(x.s)?x.s:"2000-01-01"})}
  const old=[];for(const x of Array.isArray(d.old)?d.old:[])if(obj(x)&&idOk(x.id)&&hkTxt(x.n,28)){ids.add(x.id);old.push({id:x.id,n:hkTxt(x.n,28),a:hkTxt(x.a,20)})}if(old.length)o.old=old.slice(-40);
  if(obj(d.days))for(const k of Object.keys(d.days).filter(k=>validDk(k)&&Array.isArray(d.days[k])).sort().slice(-4000)){const a=[...new Set(d.days[k].filter(i=>ids.has(i)))];if(a.length)o.days[k]=a}
  return o}
/* Hinweis auf der Startseite: einmalig, wegtippbar, mit der niedrigsten Dringlichkeit aller Hinweise (coHome, höchstens einer auf einmal) */
function hkTipDue(){return!!(S.profile&&S.profile.name)&&S.history.length>0&&!hk().on&&!hk().list.length&&!hk().tip&&!(hk().old||[]).length}
function hkTipHtml(){return`<div class="card" id="hkTip"><div class="label">Tägliche Häkchen einrichten</div><div class="muted" style="font-size:13.5px">Etwas, das du jeden Tag abhaken willst? Einmal antippen, dann steht es im Morgen-Check.</div><div class="row" style="gap:8px;flex-wrap:wrap"><button class="btn small" id="hkTipGo" style="flex:1 1 150px">Einrichten</button><button class="btn small ghost" id="hkTipNo" style="flex:1 1 120px">Nein danke</button></div></div>`}
function hk(){return S.hk&&S.hk.v===1&&S.hk.days&&Array.isArray(S.hk.list)?S.hk:S.hk==null?hkNorm(null):(S.hk=hkNorm(S.hk))}
function hkDone(id,dk){const a=hk().days[dk];return!!a&&a.includes(id)}
function hkFrom(it,dk){return dkShift(dk,-((wdOf(dk)-it.wd+7)%7))}/* letzter gewählter Wochentag bis dk */
/* steht der Eintrag an diesem Tag da? */
function hkDue(it,dk){if(hkDone(it.id,dk))return true;if(it.p!=="w")return dk>=it.s;const f=hkFrom(it,dk);if(f<it.s)return false;for(let i=0;i<7;i++)if(hkDone(it.id,dkShift(f,i)))return false;return true}
function hkItems(dk){const h=hk();return h.on?h.list.filter(it=>hkDue(it,dk)):[]}
function hkTap(id,dk){const D=hk().days;const a=(D[dk]||[]).slice();const i=a.indexOf(id);if(i>=0)a.splice(i,1);else a.push(id);if(a.length)D[dk]=a;else delete D[dk];save();if(hk().rem)remSync();return i<0}
/* ---- Erinnerung: läuft über den vorhandenen Mechanismus (remSync → Reminder.java). quiet = bis einschließlich diesem Tag ist nichts offen. ---- */
const HK_REM_T="Häkchen für heute",HK_REM_X="In deiner täglichen Liste ist noch etwas offen.";
function hkQuiet(){const t=todayKey();let q="";for(let i=0;i<8;i++){const dk=dkShift(t,i);if(hkItems(dk).some(it=>!hkDone(it.id,dk)))break;q=dk}return q}
function hkRem(){const x=hk();const[h,m]=x.remT.split(":").map(Number);const on=x.on&&x.rem&&x.list.length>0;return{on,h,m,title:HK_REM_T,text:HK_REM_X,quiet:on?hkQuiet():""}}
/* ---- Zeile mit Häkchen: im Morgen-Check und auf der Startseite ---- */
const HK_OK=`<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.6 4.6L19 7.5"/></svg>`;
function hkGrid(dk){const L=hkItems(dk);const c=L.length===3||L.length>4?3:2;
  return`<div class="hkg c${c}" data-hkd="${dk}">${L.map(it=>`<button type="button" class="hkb" data-hk="${it.id}" aria-pressed="${hkDone(it.id,dk)}" aria-label="${esc(it.n+(it.a?", "+it.a:""))} abhaken"><i>${HK_OK}</i><span><b>${esc(it.n)}</b>${it.a||it.p==="w"?`<small>${esc(it.a||"1× pro Woche")}</small>`:""}</span></button>`).join("")}</div>`}
function hkRow(dk){return hkItems(dk).length?`<div class="field" id="hkRow"><span class="label">Täglich</span>${hkGrid(dk)}</div>`:""}
function hkBind(root,after){for(const g of root.querySelectorAll(".hkg"))for(const b of g.querySelectorAll("[data-hk]"))b.onclick=()=>{const on=hkTap(b.dataset.hk,g.dataset.hkd);b.setAttribute("aria-pressed",String(on));vib(15);if(after)after()}}
function hkCnt(dk){const L=hkItems(dk);const n=L.filter(it=>hkDone(it.id,dk)).length;return n===L.length?"alles abgehakt ✓":`${n} von ${L.length}`}
/* Startseite: eigene kleine Karte unter der nächsten Einheit (der Start-Knopf bleibt oben); solange der Morgen-Check offen ist, stehen die Häkchen dort */
function hkHomeHtml(){if(typeof CO_X!=="undefined"&&CO_X&&CO_X.k==="hk")return hkTipHtml();const dk=todayKey();if(!(S.profile&&S.profile.name)||!hkItems(dk).length)return"";const e=dlyDay(dk);if(DLY_OPEN||(!dlyFull(e)&&!(e&&e.skip)))return"";
  return`<div class="card" id="hkCard"><div class="row between"><div class="label">Täglich</div><span class="muted fine" id="hkCnt">${hkCnt(dk)}</span></div>${hkGrid(dk)}</div>`}
/* 3.36: Startseite über Mitternacht offen: der erste Tipp gilt noch für den angezeigten Tag, danach steht der neue Tag da */
function hkHomeBind(){const g=$("#hkTipGo"),no=$("#hkTipNo");if(g)g.onclick=hkSetup;if(no)no.onclick=()=>{const h=S.hk=hkNorm(S.hk);h.tip=1;save();renderHome();toast("Geht jederzeit in den Einstellungen")};const c=$("#hkCard");if(c)hkBind(c,()=>{const g=c.querySelector(".hkg"),dk=g?g.dataset.hkd:todayKey();const n=$("#hkCnt");if(n)n.textContent=hkCnt(dk);if(dk!==todayKey()){toast("Zählt noch für gestern");setTimeout(()=>{if(TAB==="home"&&$("#sheetBg").hidden&&c.isConnected)renderHome()},900)}})}
/* ---- Verlauf → Alltag: eine Woche Mo–So ---- */
let HK_W=0;
function hkWeekCard(){const h=hk();if(!h.on||!h.list.length)return"";const t=todayKey();const mo=dkShift(t,1-wdOf(t)-7*HK_W);const D=[0,1,2,3,4,5,6].map(i=>dkShift(mo,i));
  const row=it=>{const n=D.filter(k=>hkDone(it.id,k)).length;const m=D.filter(k=>k<=t&&(k>=it.s||hkDone(it.id,k))).length;
    const c=D.map((k,i)=>{const on=hkDone(it.id,k),off=!on&&(k>t||!hkDue(it,k));return`<button type="button" class="hkc${on?" on":off?" off":""}" ${k>t?"disabled":`data-hkdk="${k}"`} aria-label="${esc(it.n)}, ${WDN[i]}: ${on?"abgehakt":off?"nicht dran":"offen"}">${on?HK_OK:""}</button>`}).join("");
    return`<div class="hkwr"><span class="hkn">${esc(it.n)}</span>${c}<span class="num hkz">${it.p==="w"?(n?"✓":"–"):`${n}/${m}`}</span></div>`};
  return`<div class="card" id="hkWeek"><div class="row between"><div class="label">Täglich abgehakt</div></div><div class="seg"><button type="button" data-hkw="0" aria-pressed="${HK_W===0}">Diese Woche</button><button type="button" data-hkw="1" aria-pressed="${HK_W===1}">Letzte Woche</button></div>
   <div class="hkw"><div class="hkwr hkh"><span></span>${HK_WK.map(d=>`<span>${d}</span>`).join("")}<span></span></div>${h.list.map(row).join("")}</div>
   <div class="muted fine">Tippe auf einen Tag, um nachzutragen.</div></div>`}
function hkWeekBind(){for(const b of document.querySelectorAll("[data-hkw]"))b.onclick=()=>{HK_W=+b.dataset.hkw;renderHsub()};for(const b of document.querySelectorAll("[data-hkdk]"))b.onclick=()=>hkDaySheet(b.dataset.hkdk)}
function hkDaySheet(dk){const L=hkItems(dk);openSheet(`<div class="row between"><h2 style="font-size:24px">${esc(new Date(dT(dk)).toLocaleDateString("de-DE",{weekday:"long",day:"numeric",month:"long"}))}</h2><button class="iconbtn" data-close aria-label="Schließen">${xIco}</button></div>
   ${L.length?hkGrid(dk):`<p class="muted" style="margin:0">An diesem Tag stand nichts auf der Liste.</p>`}<button class="btn primary block" id="hkDayOk">Fertig</button>`);
  hkBind($("#sheet"));const f=()=>{closeSheet();if(TAB==="hist")renderHsub()};$("#hkDayOk").onclick=f;const x=$("#sheet [data-close]");if(x)x.onclick=f}
/* ---- Export (daily.js): Liste je Tag, auch gelöschte Einträge, die an dem Tag abgehakt waren ---- */
function hkExpDay(dk){if(S.hk==null)return null;const h=hk();const L=h.list.filter(it=>h.on?hkDue(it,dk):hkDone(it.id,dk)).concat((h.old||[]).filter(it=>hkDone(it.id,dk)));return L.length?L.map(it=>({name:it.n,menge:it.a||null,erledigt:hkDone(it.id,dk)})):null}
/* ---- Einstellungen ---- */
function hkSetHtml(){const h=hk();const A=remNat();const s=REM.st||{};
  return`<div class="card" id="hkSet"><div class="label">Tägliche Häkchen</div><div class="seg"><button type="button" data-hkon="1" aria-pressed="${h.on}">An</button><button type="button" data-hkon="0" aria-pressed="${!h.on}">Aus</button></div>
   <span class="muted fine">Deine eigene Liste zum Abhaken im Morgen-Check. Die App merkt sich nur die Häkchen und gibt keine Empfehlungen dazu.</span>
   ${h.on?`${h.list.map(it=>`<button type="button" class="hkedit" data-hke="${it.id}"><span><b>${esc(it.n)}</b><small class="muted">${esc([it.a,it.p==="w"?"jeden "+WDN[it.wd-1]:"täglich"].filter(Boolean).join(" · "))}</small></span><span class="linkbtn" aria-hidden="true">Ändern</span></button>`).join("")||`<div class="empty">Noch nichts auf der Liste.</div>`}
   ${h.list.length<HK_MAX?`<button type="button" class="btn small" id="hkAdd">+ Hinzufügen</button>`:""}
   <div class="field"><span class="label">Erinnerung, wenn noch etwas offen ist</span><div class="seg"><button type="button" data-hkrem="1" aria-pressed="${h.rem}">An</button><button type="button" data-hkrem="0" aria-pressed="${!h.rem}">Aus</button></div>
   ${h.rem?`<label class="field" for="hkT"><span class="muted fine">Uhrzeit</span><input type="time" id="hkT" value="${h.remT}" step="300"></label>${!A?`<span class="muted fine">Die Erinnerung gibt es nur in der Android-App.</span>`:s.notif===false?`<span class="muted fine">Benachrichtigungen sind für Homegym ausgeschaltet.</span><button type="button" class="btn small ghost" id="hkNotif">Benachrichtigungen erlauben</button>`:""}`:""}</div>`:""}</div>`}
function hkSetBind(){if(S.hk==null)S.hk=hkNorm(null);const h=hk();const re=ask=>{save();remSync(!!ask);renderSet()};
  for(const b of document.querySelectorAll("[data-hkon]"))b.onclick=()=>{h.on=b.dataset.hkon==="1";re();if(h.on&&!h.list.length)hkSetup()};for(const b of document.querySelectorAll("[data-hkrem]"))b.onclick=()=>{h.rem=b.dataset.hkrem==="1";re(h.rem)};
  const t=$("#hkT");if(t)t.onchange=()=>{if(TIMERE.test(t.value)){h.remT=t.value;re()}else t.value=h.remT};const n=$("#hkNotif");if(n)n.onclick=()=>{try{const A=remNat();typeof A.openNotificationSettings==="function"?A.openNotificationSettings():remSync(true)}catch(e){hgErr("Häkchen: Benachrichtigungen",e)}};
  const a=$("#hkAdd");if(a)a.onclick=hkSetup;for(const b of document.querySelectorAll("[data-hke]"))b.onclick=()=>hkEdit(b.dataset.hke)}
/* Einrichten und Hinzufügen: antippen, auf Wunsch Menge und Rhythmus, speichern */
function hkSetup(){const h=S.hk=hkNorm(S.hk);const R=[];const has=n=>h.list.some(x=>x.n.toLowerCase()===n.toLowerCase());const free=()=>HK_MAX-h.list.length-R.length;
  const add=(n,own)=>{if(free()<1){toast(`Höchstens ${HK_MAX} Einträge`);return}R.push({n,own,a:"",p:"d",wd:7})};
  const draw=foc=>{const sh=$("#sheet");const y=sh.scrollTop;sh.innerHTML=`<div class="row between"><h2 style="font-size:24px">Tägliche Häkchen</h2><button class="iconbtn" data-close aria-label="Schließen">${xIco}</button></div>
     <p class="muted" style="margin:0;font-size:13.5px">Tippe an, was du abhaken willst. Das sind nur Beispiele, keine Empfehlung.</p>
     <div class="row" style="flex-wrap:wrap;gap:6px" id="hkEx">${HK_EX.filter(n=>!has(n)).map(n=>`<button type="button" class="chip" data-hkx="${esc(n)}" aria-pressed="${R.some(r=>r.n===n&&!r.own)}">${esc(n)}</button>`).join("")}<button type="button" class="chip" id="hkOwn">+ Eigener Eintrag</button></div>
     ${R.map((r,i)=>`<div class="hknew" data-hkr="${i}"><div class="row between">${r.own?`<input type="text" data-hkf="n" maxlength="28" value="${esc(r.n)}" placeholder="Name" aria-label="Name" autocomplete="off">`:`<b>${esc(r.n)}</b>`}<button type="button" class="iconbtn" data-hkrm="${i}" aria-label="${esc(r.n||"Eintrag")} entfernen">${xIco}</button></div>
       <input type="text" data-hkf="a" maxlength="20" value="${esc(r.a)}" placeholder="Menge (optional)" aria-label="Menge, optional" autocomplete="off">
       <div class="seg"><button type="button" data-hkq="d" aria-pressed="${r.p==="d"}">Täglich</button><button type="button" data-hkq="w" aria-pressed="${r.p==="w"}">Wöchentlich</button></div>
       ${r.p==="w"?`<div class="seg wd7">${HK_WK.map((d,k)=>`<button type="button" data-hkv="${k+1}" aria-pressed="${r.wd===k+1}">${d}</button>`).join("")}</div>`:""}</div>`).join("")}
     <button class="btn primary block" id="hkOk"${R.length?"":" disabled"}>${R.length?`${R.length} ${R.length===1?"Eintrag":"Einträge"} speichern`:"Speichern"}</button>`;
    sh.scrollTop=y;for(const b of sh.querySelectorAll("[data-close]"))b.onclick=closeSheet;
    for(const b of sh.querySelectorAll("[data-hkx]"))b.onclick=()=>{const i=R.findIndex(r=>r.n===b.dataset.hkx&&!r.own);if(i>=0)R.splice(i,1);else add(b.dataset.hkx,false);draw()};
    $("#hkOwn").onclick=()=>{const k=R.length;add("",true);draw(R.length>k)};for(const b of sh.querySelectorAll("[data-hkrm]"))b.onclick=()=>{R.splice(+b.dataset.hkrm,1);draw()};
    for(const box of sh.querySelectorAll("[data-hkr]")){const r=R[+box.dataset.hkr];for(const f of box.querySelectorAll("[data-hkf]"))f.oninput=()=>{r[f.dataset.hkf]=f.value};
      for(const b of box.querySelectorAll("[data-hkq]"))b.onclick=()=>{r.p=b.dataset.hkq;draw()};for(const b of box.querySelectorAll("[data-hkv]"))b.onclick=()=>{r.wd=+b.dataset.hkv;draw()}}
    if(foc){const L=sh.querySelectorAll('[data-hkf="n"]');L[L.length-1].focus()}
    $("#hkOk").onclick=()=>{const bad=R.findIndex(r=>!hkTxt(r.n,28));if(bad>=0){toast("Bitte einen Namen eingeben");sh.querySelector(`[data-hkr="${bad}"] [data-hkf="n"]`).focus();return}
      let m=0;for(const x of[...h.list,...(h.old||[])])m=Math.max(m,+x.id.slice(1));for(const r of R)h.list.push({id:"h"+(++m),n:hkTxt(r.n,28),a:hkTxt(r.a,20),p:r.p,wd:r.wd,s:todayKey()});
      h.on=true;save();remSync();closeSheet();if(TAB==="set")renderSet();else if(TAB==="home")renderHome();toast("Gespeichert, steht ab jetzt im Morgen-Check")}};
  openSheet("");draw()}
function hkEdit(id){const h=hk();const it=h.list.find(x=>x.id===id);if(!it)return;const E={n:it.n,a:it.a,p:it.p,wd:it.wd};
  const draw=()=>{$("#sheet").innerHTML=`<div class="row between"><h2 style="font-size:24px">Eintrag ändern</h2><button class="iconbtn" data-close aria-label="Schließen">${xIco}</button></div>
     <label class="field" for="hkN"><span class="label">Name</span><input type="text" id="hkN" maxlength="28" value="${esc(E.n)}" autocomplete="off"></label>
     <label class="field" for="hkA"><span class="label">Menge <small class="opt">optional</small></span><input type="text" id="hkA" maxlength="20" value="${esc(E.a)}" autocomplete="off"></label>
     <div class="seg"><button type="button" data-hkp="d" aria-pressed="${E.p==="d"}">Täglich</button><button type="button" data-hkp="w" aria-pressed="${E.p==="w"}">Wöchentlich</button></div>
     ${E.p==="w"?`<div class="field"><span class="label">Wochentag</span><div class="seg wd7">${HK_WK.map((d,i)=>`<button type="button" data-hkwd="${i+1}" aria-pressed="${E.wd===i+1}">${d}</button>`).join("")}</div><span class="muted fine">Erscheint an diesem Tag und bleibt stehen, bis du es abgehakt hast.</span></div>`:""}
     <button class="btn primary block" id="hkSave">Speichern</button><button class="btn ghost block" id="hkDel">Löschen</button>`;
    for(const b of document.querySelectorAll("#sheet [data-close]"))b.onclick=closeSheet;const ni=$("#hkN"),ai=$("#hkA");ni.oninput=()=>{E.n=ni.value};ai.oninput=()=>{E.a=ai.value};
    for(const b of document.querySelectorAll("[data-hkp]"))b.onclick=()=>{E.p=b.dataset.hkp;draw()};for(const b of document.querySelectorAll("[data-hkwd]"))b.onclick=()=>{E.wd=+b.dataset.hkwd;draw()};
    const end=t=>{save();remSync();closeSheet();if(TAB==="set")renderSet();toast(t)};
    $("#hkSave").onclick=()=>{const n=hkTxt(E.n,28),a=hkTxt(E.a,20);if(!n){toast("Bitte einen Namen eingeben");ni.focus();return}
      if(it.p!==E.p||(E.p==="w"&&it.wd!==E.wd))it.s=todayKey();Object.assign(it,{n,a,p:E.p,wd:E.wd});end(n+" gespeichert")};
    $("#hkDel").onclick=()=>confirmSheet("Eintrag löschen?",`„${it.n}“ verschwindet aus der Liste. Alte Häkchen bleiben im Export.`,"Löschen",()=>{h.list=h.list.filter(x=>x!==it);h.old=[...(h.old||[]),{id:it.id,n:it.n,a:it.a}].slice(-40);end(it.n+" gelöscht")})};
  openSheet("");draw()}
/* ================= HAKEN ================= */
{const _s=sanitize3;sanitize3=function(st){_s(st);if(st.hk!=null)st.hk=hkNorm(st.hk);return st}}
{const _c=coHome;coHome=function(now){return _c(now)||(!S.session&&!miniOn()&&hkTipDue()?{k:"hk"}:null)}}
function hkBoot(){let ch=false;if(S.hk!=null){const n=hkNorm(S.hk);if(JSON.stringify(n)!==JSON.stringify(S.hk)){S.hk=n;ch=true}}if(ch)save();if(S.hk&&S.hk.rem)remSync()}
{const st=document.createElement("style");st.textContent=`.hkg{display:grid;gap:8px;grid-template-columns:repeat(2,minmax(0,1fr))}.hkg.c3{grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}
.hkg.c3 .hkb{padding:5px}.hkg.c3 .hkb b{font-size:12.5px;letter-spacing:-.01em;white-space:normal;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow-wrap:anywhere;line-height:1.15}
.hkb{display:flex;align-items:center;gap:6px;min-height:48px;padding:5px 7px;border:1px solid var(--line2);border-radius:var(--rs);text-align:left;color:var(--fg);min-width:0}.hkb>span{min-width:0;display:flex;flex-direction:column;line-height:1.2}.hkb b,.hkb small{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.hkb b{font-size:13.5px;font-weight:600}.hkb small{font-size:12px;color:var(--muted)}
.hkb i{flex:none;width:18px;height:18px;border:1.5px solid var(--line2);border-radius:5px;display:grid;place-items:center}.hkb svg,.hkc svg{width:15px;height:15px;fill:none;stroke:currentColor;stroke-width:3;stroke-linecap:round;stroke-linejoin:round}.hkb i svg{opacity:0}
.hkb[aria-pressed="true"]{border-color:var(--good)}.hkb[aria-pressed="true"] i{background:var(--good);border-color:var(--good);color:var(--bg)}.hkb[aria-pressed="true"] i svg{opacity:1}
@media(max-width:399px){.hkg.c3{gap:4px}.hkg.c3 .hkb{padding:4px 3px;gap:4px}.hkg.c3 .hkb b{letter-spacing:-.025em}.hkg.c3 .hkb i{width:14px;height:14px}.hkw .hkwr{grid-template-columns:minmax(0,1fr) repeat(7,22px) 28px}}
.hkw{display:flex;flex-direction:column;gap:2px}.hkwr{display:grid;grid-template-columns:minmax(0,1fr) repeat(7,minmax(0,26px)) 34px;gap:3px;align-items:center}.hkh{font-size:12px;color:var(--muted);text-align:center}.hkn{font-size:13px;line-height:1.2;overflow-wrap:anywhere}.hkz{font-size:12px;text-align:right}
.hkc{height:44px;display:grid;place-items:center;position:relative;color:var(--bg)}.hkc::before{content:"";position:absolute;width:20px;height:20px;border:1.5px solid var(--line2);border-radius:5px}.hkc svg{position:relative}.hkc.on::before{background:var(--good);border-color:var(--good)}.hkc.off::before{border-style:dotted;opacity:.45}
.hknew{display:flex;flex-direction:column;gap:8px;padding:10px 12px;border:1px solid var(--line2);border-radius:var(--rs)}.hknew .row>input{flex:1;min-width:0}
.hkedit{display:flex;align-items:center;justify-content:space-between;gap:10px;min-height:52px;padding:6px 12px;border:1px solid var(--line2);border-radius:var(--rs);text-align:left;color:var(--fg)}.hkedit>span:first-child{display:flex;flex-direction:column;min-width:0;overflow-wrap:anywhere}.hkedit small{font-size:12.5px}`;document.head.appendChild(st)}
