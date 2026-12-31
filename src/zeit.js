/* ================= ZEIT · „WIE VIEL ZEIT HAST DU HEUTE?“ (@ Joschy) =================
   Homegym 3.33 @ Joschy. Wird von tools/build_html.py an der Stelle des Markers ZEIT in app.html eingesetzt (nach MINI, vor BOOT).
   Ersetzt „Komplett/Kurz“: 30, 45, 60 Minuten oder „Alles“. „Alles“ = Einheit genau wie im Plan. Vorauswahl ist immer „Alles“:
   die Wahl steht nur im Arbeitsspeicher (ZT), gilt für einen Start und nur am selben Tag.

   Gekürzt wird nach geschätzter Dauer (estSecs × „dein Tempo“, inkl. Aufwärmen, Aufwärmsätzen und Pausen), in dieser Reihenfolge:
     1 Bonus, danach Griffkraft/Hängen   2 kleine Übungen (ein Gelenk, Rumpf, Waden)   3 Sätze der Nebenübungen (nie unter 2)   4 Nebenübungen
   Nie angetastet: Aufwärmen, Aufwärmsätze, Hauptübung (erste Übung) mit allen Sätzen, Pausen. Passt es dann noch nicht, steht die ehrliche Zahl da.
   Bleibt danach Zeit übrig, bekommen Nebenübungen Sätze zurück bzw. die zuletzt gestrichene Übung kommt mit mindestens 2 Sätzen wieder
   (Griffkraft/Hängen nur ganz oder gar nicht: die Stufen dort zählen feste Sätze).

   Daten (alle Felder optional):
     S.session.tb Minuten, tc [[Übung, Sätze im Plan, Sätze heute (0 = weggelassen), Art (ztKind)]], te geschätzte Minuten; Übung mit weniger Sätzen: item.tn = Sätze im Plan
     Verlauf: tb, tc wie oben; je Übung tn = Sätze im vollen Plan (n = geplante Sätze dieser Einheit speichert 3.32 ohnehin)
   Die Einheit zählt im Zyklus. Weggelassenes gilt nie als verfehlt: Die Steigerung misst an den damals geplanten Sätzen (n, setsNeed in app.html); wirklich
   abgebrochene Sätze zählen weiter als nicht geschafft. Alte Verläufe mit „Kurz“ (quick) bleiben, wie sie sind. */
const ZT={m:0,dk:""};const ZT_M=[30,45,60];
function ztSel(){return ZT.m&&ZT.dk===todayKey()&&!S.session?ZT.m:0}
function ztSet(m){ZT.m=ZT_M.includes(m)?m:0;ZT.dk=todayKey()}
function ztF(){const P=paceInfo();return P?P.f:1}
function ztSec(items){return estReal(items,false)*ztF()}/* 3.36: mit den echten Pausen (mindestens 2 min) */
function ztSmall(x){return EX[x.ex].type==="time"||ISO.includes(SUB[x.ex])||ISOX.has(x.ex)||SUB[x.ex]==="core"||CAT[x.ex]==="rumpf"||["bi","tri","raise","rear","calf"].includes(SUB[x.orig])}
function ztKind(x,i){return i===0?0:x.fin?(x.blk?2:1):ztSmall(x)?3:4}/* 0 Hauptübung, 1 Bonus, 2 Griffkraft, 3 klein, 4 Nebenübung */
function ztCut(items,m){const LIM=m*60;const L=items.map((x,i)=>({x:{...x},k:ztKind(x,i),n:x.sets,on:true}));const list=()=>L.filter(o=>o.on).map(o=>o.x);const fits=()=>ztSec(list())<=LIM;let last=null;
  const drop=k=>{for(let i=L.length-1;i>0&&!fits();i--)if(L[i].on&&L[i].k===k){L[i].on=false;last=L[i]}};
  drop(1);drop(2);drop(3);
  const side=L.filter(o=>o.k===4);const min=o=>Math.min(2,o.n);
  while(!fits()){let b=null;for(const o of side)if(o.x.sets>min(o)&&(!b||o.x.sets>=b.x.sets))b=o;if(!b)break;b.x.sets--}
  drop(4);
  /* übrige Zeit nutzen: erst Sätze der gebliebenen Nebenübungen, sonst die zuletzt gestrichene Übung etwas kürzer */
  for(const o of side)while(o.on&&o.x.sets<o.n){o.x.sets++;if(!fits()){o.x.sets--;break}}
  if(last&&last.k!==4&&last.k!==2&&side.every(o=>o.on&&o.x.sets===o.n))for(let n=last.n-1;n>=2;n--){last.x.sets=n;last.on=true;if(fits())break;last.on=false}
  const out=L.filter(o=>o.on).map(o=>o.x.sets<o.n?{...o.x,tn:o.n}:o.x);
  return{m,items:out.map((x,i)=>({...x,slot:i})),cut:L.filter(o=>!o.on||o.x.sets<o.n).map(o=>[o.x.ex,o.n,o.on?o.x.sets:0,o.k]),min:Math.max(1,Math.round(ztSec(out)/60)),over:!fits()}}
/* was heute auf der Startseite steht: mit angenommener Ampel-Wahl schon auf die leichtere Einheit gerechnet, genau wie beim Start */
function ztPlan(day,week){const m=ztSel();if(!m)return null;let it=planItems(day,false,week);const a=ampToday();if(a&&ampChoice()==="lite")it=liteItems(it,a.l);return ztCut(it,m)}
function ztNames(z,max){const off=z.cut.filter(c=>!c[2]);const nb=off.filter(c=>c[3]!==1).map(c=>EX[c[0]].n);const L=[...(off.some(c=>c[3]===1)?["Bonus"]:[]),...nb];return max&&L.length>max?[...L.slice(0,max-1),`${L.length-max+1} weitere`]:L}
function ztCutTxt(z,max){const off=ztNames(z,max),less=z.cut.filter(c=>c[2]);if(!z.cut.length)return"Die ganze Einheit passt rein.";
  return[off.length?`Heute ohne: ${off.join(" · ")}.`:"",less.length?`Weniger Sätze: ${less.map(c=>`${EX[c[0]].n} ${c[2]} statt ${c[1]}`).join(" · ")}.`:""].filter(Boolean).join(" ")}
/* kurz, ersetzt die Zeile mit der Dauer (höchstens 2 Zeilen, damit der Start-Knopf sichtbar bleibt) */
function ztLine(z){const N=ztNames(z);const b=N[0]==="Bonus",off=N.length-(b?1:0),less=z.cut.filter(c=>c[2]).length;const o=[];if(b)o.push("ohne Bonus");if(off)o.push(off===1?"1 Übung weniger":off+" Übungen weniger");if(less)o.push(less+" kürzer");
  return`ca. ${z.min} Min.${z.over?" · kürzer geht es heute nicht":o.length?" · "+o.join(", "):" · alles passt rein"}`}
function ztSegHtml(z){const m=ztSel();return`<div class="ztbox"><span class="label" id="ztLbl">Wie viel Zeit hast du heute?</span><div class="seg" id="ztSeg" role="group" aria-labelledby="ztLbl">${[...ZT_M,0].map(v=>`<button type="button" data-zt="${v}" aria-pressed="${m===v}"${v?` aria-label="${v} Minuten"`:""}>${v?v+" Min.":"Alles"}</button>`).join("")}</div>
  ${z?`<div class="muted fine" id="ztNote">${z.over?`<b>${z.m} Minuten reichen heute nicht ganz.</b> `:""}${esc(ztCutTxt(z))}${z.cut.length?" Zählt als ganze Einheit.":""}</div>`:""}</div>`}
function ztBind(){for(const b of document.querySelectorAll("[data-zt]"))b.onclick=()=>{ztSet(+b.dataset.zt);renderHome()}}
/* beim Start: genau einmal anwenden, danach steht die Auswahl wieder auf „Alles“ */
function ztTake(items){const m=ztSel();ZT.m=0;return m?ztCut(items,m):null}
function ztSes(z){return z?{tb:z.m,tc:z.cut,te:z.min}:{}}
function ztRec(ss,rec){if(!ZT_M.includes(ss.tb))return;rec.tb=ss.tb;if(Array.isArray(ss.tc)&&ss.tc.length)rec.tc=ss.tc.map(c=>c.slice());
  for(const l of rec.log){const it=ss.items.find(x=>x.ex===l.ex);if(it&&it.tn>it.sets)l.tn=it.tn}}
function ztTcOk(tc){return Array.isArray(tc)?tc.filter(c=>Array.isArray(c)&&EX[c[0]]&&Number.isInteger(c[1])&&c[1]>0&&c[1]<=30&&Number.isInteger(c[2])&&c[2]>=0&&c[2]<c[1]&&Number.isInteger(c[3])).map(c=>c.slice(0,4)).slice(0,20):[]}
function ztNorm(h){if(h.tb!=null&&!ZT_M.includes(h.tb))delete h.tb;if(h.tc!=null){const t=h.tb?ztTcOk(h.tc):[];if(t.length)h.tc=t;else delete h.tc}
  if(Array.isArray(h.log))for(const l of h.log)if(l&&l.tn!=null&&!(Number.isInteger(l.tn)&&l.tn>0&&l.tn<=30))delete l.tn}
{const _s=sanitize3;sanitize3=function(st){_s(st);for(const h of st.history)ztNorm(h);const ss=st.session;if(ss){ztNorm(ss);if(ss.te!=null&&!(Number.isInteger(ss.te)&&ss.te>0&&ss.te<400))delete ss.te;for(const it of ss.items||[])if(it.tn!=null&&!(Number.isInteger(it.tn)&&it.tn>0&&it.tn<=30))delete it.tn}return st}}
/* weggelassene Sätze einer Muskelgruppe: der Coach rechnet sie mit, damit er nach einem kurzen Tag nicht „zu wenig Sätze“ meldet */
function ztMiss(h,f){return Array.isArray(h.tc)?h.tc.reduce((a,c)=>a+(EX[c[0]]&&c[3]>2&&f(c[0])?c[1]-c[2]:0),0):0}
/* Hinweis im Training: beim ersten Aufwärm-Schritt */
function ztTag(ss){if(!ss||!ss.tb)return"";const z={cut:(ss.tc||[]).filter(c=>EX[c[0]])};
  return`<div class="hint" id="ztHint"><b>${ss.tb} Minuten gewählt${ss.te?` · ca. ${ss.te} Min.`:""}</b> ${esc(ztCutTxt(z))}</div>`}
{const _w=warmView;warmView=function(){const h=_w();const ss=S.session;if(!ss.tb||ss.wi!==0)return h;const i=h.lastIndexOf('<div class="row" style="margin-top:auto">');return i<0?h:h.slice(0,i)+ztTag(ss)+h.slice(i)}}
{const st=document.createElement("style");st.textContent=`.ztbox{display:flex;flex-direction:column;gap:6px}#ztSeg button{padding:9px 2px;text-transform:none;letter-spacing:.02em;font-size:15.5px}#nextCard #estLine.zt{color:var(--fg)}
@media(max-height:820px){#ztLbl{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}}/* niedrige Bildschirme: Auswahl bleibt ohne Scrollen sichtbar */`;document.head.appendChild(st)}
/* Start der App: der alte Schalter „Kurz“ hat keinen Knopf mehr und darf nicht hängen bleiben */
function ztBoot(){if(S.settings.quick){S.settings.quick=false;save()}}
