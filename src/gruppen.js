/* ================= GRUPPEN · EINSTELLUNGEN ZUM AUFKLAPPEN (@ Joschy) =================
   Homegym 3.34 @ Joschy. Wird von tools/build_html.py an der Stelle des Markers GRUPPEN in app.html eingesetzt (nach HAKEN, vor BOOT).
   Die Karten der Einstellungen werden wie bisher gezeichnet und danach in einklappbare Gruppen verschoben: keine ID und kein Knopf ändert sich.
   Datensicherung bleibt oben offen. Auf/Zu merkt sich SET_OPEN (app.html), solange die App läuft; „Alle aufklappen“ gilt für alle Gruppen.
   Unter jedem Namen steht kurz, was gerade eingestellt ist (SG_SUM). setGo(sel) springt aus der App in eine Karte und klappt deren Gruppe auf;
   im Text reicht data-setgo="#karte". */
const SG=[["g_check","Morgen-Check, Schlaf & Wasser",["#dlySetCard"]],["g_hk","Tägliche Häkchen",["#hkSet"]],["g_ziel","Ziele, Coach & Kalender",["#goalSetCard","#coSetCard","#calCard"]],
  ["g_band","Schlaf vom Band & Pulsmesser",["#hcCard","#hrCard"]],["g_train","Training, Ton & Figur",["#v-set .card:has([data-goal])"]],["g_look","Design & Profil",["#themeCard","#profForm"]]];
for(const g of SG)SET_SECS.push(g[0]);
const SG_SUM={
  g_check:()=>{const c=dlyCfg();return`Schlafenszeit ${c.bed} · ${c.glass} Gläser · Ziel ${f1(c.gLo)}–${f1(c.gHi)} kg`},
  g_hk:()=>{const h=hk(),n=h.list.length;return h.on?`an · ${n} ${n===1?"Eintrag":"Einträge"}${h.rem?" · Erinnerung "+h.remT:""}`:"aus"},
  g_ziel:()=>{const n=Object.keys(plus().goals||{}).length;return`${n?n+(n===1?" Kraftziel":" Kraftziele"):"kein Kraftziel"} · Coach ${coOn()?"an":"aus"}`},
  g_band:()=>{const a=[];if($("#hcCard"))a.push(`Schlaf vom Band: ${hcOn("sleep")?"an":"aus"}`);if($("#hrCard")&&HR.st&&HR.st.av)a.push(`Pulsmesser: ${HR.st.paired?"gemerkt":"keiner"}`);return a.join(" · ")},
  g_train:()=>`${S.settings.goal}× pro Woche · Block ${progBlock()} · Stimme ${{jai:"JAI",phone:"Handy",off:"aus"}[voiceMode()]||"aus"}`,
  g_look:()=>(THEMES.find(t=>t[0]===curTheme())||THEMES[0])[1],
  gear:()=>`${myGear().length} Geräte`,
  extras:()=>exS().u?"freigeschaltet":"mit Kennwort",
  bar:()=>`${fmtKg(+S.settings.bar||20)} kg Stange`,
  yoga:()=>"24-Wochen-Plan"};
function sgSums(){for(const d of document.querySelectorAll("#v-set details.setsec")){const f=SG_SUM[d.dataset.sec],s=d.querySelector("summary");if(!f||!s)continue;let t="";try{t=f()}catch(e){hgErr("Einstellungen: Gruppe",e)}
    let e=s.querySelector(".gsum");if(!e){const l=s.querySelector(".label"),w=document.createElement("span");w.className="gtx";l.replaceWith(w);w.append(l);e=document.createElement("small");e.className="gsum";w.append(e)}e.textContent=t;e.hidden=!t}}
{const _r=renderSet;renderSet=function(){_r();let last=$("#bkCard");if(!last)return;$("#v-set > .row").after(last);
  for(const[id,t,L]of SG){const E=L.map(q=>$(q)).filter(Boolean);if(!E.length)continue;last.insertAdjacentHTML("afterend",setSecOpen(id,t)+"</details>");last=last.nextElementSibling;last.append(...E)}
  sgSums();bindSetSecs()};RENDER.set=renderSet}
/* Karte wurde einzeln neu gezeichnet oder umgeschaltet (Band, Pulsmesser, Design): Zeile nachziehen */
{const _l=lkCard;lkCard=function(id,html){const r=_l(id,html);if(TAB==="set")sgSums();return r}}
{const _a=applyTheme;applyTheme=function(k){_a(k);if(typeof TAB!=="undefined"&&TAB==="set")sgSums()}}
/* Sprung in eine Karte: Blatt zu, laufendes Training minimieren, Gruppe auf, hinscrollen */
function setGo(sel){if(!$("#sheetBg").hidden)closeSheet();if(!miniOn()&&miWhich())miniGo();if(TAB!=="set")go("set");const e=$(sel);if(!e)return false;const d=e.closest("details.setsec");
  if(d&&!d.open){SET_OPEN.add(d.dataset.sec);d.open=true}const top=(d&&d.querySelector(".card")===e.closest(".card")?d:e).getBoundingClientRect().top+window.scrollY-12;window.scrollTo(0,Math.max(0,top));return true}
document.addEventListener("click",e=>{const b=e.target.closest&&e.target.closest("[data-setgo]");if(b){e.preventDefault();setGo(b.dataset.setgo)}});
{const _c=coReportHtml;coReportHtml=function(){return _c().replace("(Einstellungen)",'(<button type="button" class="linkbtn setgo" data-setgo="[data-goal]">Einstellungen</button>)')}}
{const st=document.createElement("style");st.textContent=`.gtx{display:flex;flex-direction:column;gap:3px;min-width:0}.gsum{font-size:13px;line-height:1.3;color:var(--muted);overflow-wrap:anywhere}
details.setsec[open]>.card+.card{border-top:1px solid var(--line);border-radius:0}.linkbtn.setgo{display:inline;min-height:0;padding:0;font:inherit}`;document.head.appendChild(st)}
