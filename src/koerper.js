/* 3.39 (@ Joschy): Muskelkarte. Ein gezeichneter Körper von vorn und hinten, eingefärbt nach erledigten Arbeitssätzen je Muskelgruppe (MG, mgOf).
   Verlauf → Muskeln: letzte 7 Tage gegen das Plan-Soll (viel = mehr als doppelt so viel). Fertig-Bildschirm: diese Einheit.
   Nur Anzeige: liest S.history bzw. S.session, speichert nichts. Jede Form ist die rechte Körperhälfte um x = 0 und wird gespiegelt. */
const MK_SIL="M0 23H5C5 29 8 32 14 33.5 21 35 25.5 38.5 26.5 46 27.5 54 28.5 60 30.5 68 33 77 35 85 37 94 38.5 99 39 104 36.5 107 34.5 108 33 105 32.5 101 30 92 27 84 25 77 23 70 21.5 63 20.5 57 20 65 18 72 17 80 16.5 86 18.5 93 20 100 21.5 112 20.5 126 18 138 17.5 144 19 152 18 162 17 174 14.5 184 13.5 194 13.5 199 17 202 16 205H6C5 200 6 194 5.5 188 5 176 4 164 4.5 152 4 140 2.5 124 1 108L0 106Z";
const MK_ARM="M20.2 53C22 51.5 25.6 51.5 26.6 55 28 61 28.4 66 28.2 70 26 72 24 70.5 23 67.5 21.4 62 20.2 57 20.2 53Z",MK_DELT="M14.5 35.2C21 35.8 25 39.5 25.6 46.5 24.6 50.5 21.4 51.6 19.4 48.8 18.4 44 16.4 40 13.2 37Z";
const MK={v:{schulter:[MK_DELT],brust:["M.9 38.5C5.5 36.4 10.5 37 13.4 39.4 17 43 18.8 47 18.3 51 14 56.4 5.6 57 .9 54Z"],bizeps:[MK_ARM],
   rumpf:["M.8 58.6H5.4Q7.6 58.6 7.6 60.6V63Q7.6 65 5.4 65H.8Z","M.8 66.4H5.4Q7.6 66.4 7.6 68.4V70.8Q7.6 72.8 5.4 72.8H.8Z","M.8 74.2H5.4Q7.6 74.2 7.6 76.2V78.6Q7.6 80.6 5.4 80.6H.8Z","M.8 82H7.2C7 89 4.4 95 .8 99Z","M9.4 58.6C13 57.8 16 57 18.6 55.6 18 64 16 72 15.4 80 15 86 12.4 91 9.4 93.4 9.2 82 9.6 70 9.4 58.6Z"],
   vorn:["M10.4 97.5C14.6 93.6 18 96.6 19 103.6 20.3 116 19 128 16 137.4 12.8 136 11.2 126 10.3 116 9.7 109 9.2 102 10.4 97.5Z","M2.4 108C5.6 103 8 107 8.7 116 9.5 126 10.6 132 12.8 138.4 9.4 143.6 6 140.6 5.2 134 4 125 2.8 116 2.4 108Z"],
   waden:["M12.8 150C16.4 150 17.6 158 16.6 167 15.6 176 14 182 12.6 186 11.6 175 11.4 162 12.8 150Z","M6 152C8.6 152 9.8 159 9.5 167 9.2 174 8.4 179 7.4 183 6 174 5.2 162 6 152Z"]},
 h:{schulter:[MK_DELT],trizeps:[MK_ARM],ruecken:["M.9 26.5C3.4 30 8 34 13.4 36.8 12 43 6.4 52 .9 63Z","M15.4 41.5C18.6 45.6 20.2 51 19.6 56 18.6 64 16.4 72 12.4 78 7.4 76 3.4 72.6 1.9 68.4 7 60 12 50.6 15.4 41.5Z"],
   hinten:["M.9 92C6.6 86.6 16 85.4 18.9 93 20.4 101 18.4 107.6 12.4 109.8 6.4 111 2 108 .9 104Z","M3.6 113C8 112.6 10.2 114 10.6 120 11 130 10 138 8 144.4 5.5 140 4.2 126 3.6 113Z","M12.2 113C16 112 19.4 109.6 19.6 114 19.9 124 18.4 134 16.2 143.4 13.6 140 12.6 126 12.2 113Z"],
   waden:["M5.6 150C9 146.8 10.6 152 10.6 160 10.6 168 9.2 174 7.6 178.4 5.5 170 4.7 160 5.6 150Z","M12 150C16 146.8 18.4 154 17.4 163 16.4 172 14.2 177 12.7 180.4 11.6 170 11.4 160 12 150Z"]}};
function mkSide(s,lv){const half=Object.keys(MK[s]).map(k=>`<g class="mk ${lv(k)}" data-mkg="${k}">${MK[s][k].map(d=>`<path d="${d}"/>`).join("")}</g>`).join("");
  const B=`<path class="mksil" d="${MK_SIL}"/>${half}`;return`<svg viewBox="-42 0 84 208" aria-hidden="true"><ellipse class="mksil" cx="0" cy="13.5" rx="8.2" ry="10.8"/><g>${B}</g><g transform="scale(-1 1)">${B}</g></svg>`}
const mkMap=lv=>`<div class="mkmap"><figure>${mkSide("v",lv)}<figcaption>vorn</figcaption></figure><figure>${mkSide("h",lv)}<figcaption>hinten</figcaption></figure></div>`;
const mkCount=(logs,ok)=>{const g={};for(const log of logs)for(const l of log||[]){const m=l&&EX[l.ex]&&mgOf(l.ex);if(!m||!Array.isArray(l.sets))continue;const n=l.sets.filter(ok).length;if(n)g[m]=(g[m]||0)+n}return g};
/* Verlauf → Muskeln */
/* Kalendertage (heute und die 6 davor): gleicher Wochentag wie letzte Woche zählt nicht doppelt */
function mkWeek(){const now=Date.now(),a=dkShift(todayKey(),-6);const H=S.history.filter(h=>{if(!hOk(h))return false;const t=new Date(h.date).getTime();return t<=now&&dkey(t)>=a});return mkCount(H.map(h=>h.log),sDone)}
function mkCard(){const g=mkWeek(),soll=mgSoll();const lv=k=>{const v=g[k]||0;return!v?"lv0":!soll[k]||v<Math.round(soll[k]*MG_PLAN_MIN)?"lv1":v<=2*soll[k]?"lv2":"lv3"};/* bei 4 Einheiten in 7 Tagen kommt ein Tag zweimal vor, das ist noch im Plan */
  const off=MG.filter(([k])=>!g[k]&&soll[k]).map(x=>x[1]);const all=!Object.keys(g).length;
  return`<div class="card" id="mkCard"><div class="row between"><div class="label">Deine Muskeln</div><span class="muted fine">letzte 7 Tage</span></div>${mkMap(lv)}
   <div class="mkleg"><span><i class="lv0"></i>frei</span><span><i class="lv1"></i>wenig</span><span><i class="lv2"></i>im Plan</span><span><i class="lv3"></i>viel</span></div>
   <div class="muted fine" id="mkTxt">${all?"In den letzten 7 Tagen kein Krafttraining.":off.length?`Noch ohne eigenen Satz: ${off.join(", ")}.`:"Alle Muskelgruppen aus deinem Plan waren dran."} Farben nach deinem Trainingsplan, Mithilfe bei anderen Übungen zählt hier nicht.</div></div>`}
{const _m=mgView;mgView=function(){const h=_m();return S.history.length&&h.includes('id="mgNow"')?mkCard()+h:h}}
/* Fertig-Bildschirm: was diese Einheit trainiert hat, als 3D-Figur (k3.js) */
function mkDone(ss){const ok=s=>s&&s.done,n=Object.values(mkCount([ss.log],ok)).reduce((a,b)=>a+b,0);return k3Card("mkDone","nach","Das hast du trainiert",mkCount([ss.log],ok),k3Sec(ss.log.filter(l=>l.sets.some(ok)).map(l=>l.ex)),n+(n===1?" Satz":" Sätze"))}
