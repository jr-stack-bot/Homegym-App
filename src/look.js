/* ================= LOOK · NEUES AUSSEHEN (@ Joschy) =================
   Homegym 3.38 @ Joschy. Wird von tools/build_html.py an der Stelle des Markers LOOK in app.html eingesetzt (nach GRUPPEN, vor BOOT).
   Nur Aussehen: Karten mit Tiefe, weichere Auswahl, Symbole vor den Bereichen, Figur der nächsten Übung auf der Startseite.
   Farben und Rundungen kommen aus den Design-Variablen in app.html, darum passt alles zu jedem der 8 Designs. */
/* Figur der ersten (bzw. laufenden) Übung neben „Nächste Einheit“. Der Kennbuchstabe bleibt als Marke darauf. */
let HERO_IT=null;/* 3.39: gezeigte Einheit, auch für die 3D-Figur (k3.js) */
function heroFig(ss,items,key){HERO_IT={ss,items,key};const i=ss?Math.min(ss.ei||0,items.length-1):0,it=items[Math.max(0,i)];
  return`<div class="hero"${it&&EX[it.ex]?` data-hero="${it.ex}"`:""}><canvas aria-hidden="true"></canvas><div class="plan-letter">${key}</div></div>`}
const HERO_S=30;/* danach bleibt die Figur stehen (Akku), beim nächsten Neuzeichnen der Startseite bewegt sie sich wieder */
let HERO_OFF=0,HERO_T=null;/* Startzeit der Bewegung: bleibt beim Neuzeichnen der Startseite gleich, sonst spränge die Figur bei jedem Tipp */
function heroDraw(){const h=$("#v-home .hero[data-hero]"),c=h&&h.querySelector("canvas");if(!c||c._def)return;const ex=h.dataset.hero,a=animOf(ex);if(!AN[a])return;const m=S.settings.barCol,ss=S.session;
  const barCol=m==="silver"||m==="gold"?m:ss&&ss.barCol||(S.history.length%2?"gold":"silver");/* wie barColOf(), aber ohne ins laufende Training zu schreiben */
  attachAnim(c,a,{ex,barCol,still:!!ss});if(ss){renderCanvas(c,c._t0);return}/* im Training ruht sie: bewegt wird nur die große Figur */
  if(HERO_T&&HERO_T.ex===ex)c._t0=HERO_T.t;else HERO_T={ex,t:c._t0};renderCanvas(c,performance.now());/* sofort zeichnen, sonst blitzt beim Neuzeichnen ein leeres Feld auf */
  clearTimeout(HERO_OFF);HERO_OFF=setTimeout(()=>{RUN.delete(c)},HERO_S*1000)}
{const _h=renderHome;renderHome=function(){_h();try{heroDraw()}catch(e){hgErr("Startseite: Figur",e)}};RENDER.home=renderHome}
/* Symbole: eine Zeichnung je Bereich, eingefärbt über die Designfarbe (CSS-Maske) */
const LK_I={
  y:"M12 5.2a1.9 1.9 0 1 0 0-.1M12 8.5v5M12 9.5l-5 3.5M12 9.5l5 3.5M4 19c3 .8 5.5-1 8-5.5 2.5 4.5 5 6.3 8 5.5M8 19h8",
  hg:"M3 4h18M8.5 4v6.5M15.5 4v6.5M8.5 10.5c0 2 1.5 3 3.5 3s3.5-1 3.5-3M12 13.5v3.5M12 17l-2.5 4M12 17l2.5 4",
  kf:"M7 11V7.5A2.5 2.5 0 0 1 9.5 5H15a4 4 0 0 1 4 4v3.5a5 5 0 0 1-2 4V20H8v-3.5C5.5 15.5 5 13.5 5 12.5A1.8 1.8 0 0 1 7 11zM7 11h5M8 17h9",
  g_check:"M12 3v2.5M5.6 6.6l1.7 1.7M18.4 6.6l-1.7 1.7M3 14h2.5M18.5 14H21M7.5 14a4.5 4.5 0 0 1 9 0M3 18.5h18",
  g_hk:"M4 6.5l1.8 1.8L9 5M12.5 7H20M4 13l1.8 1.8L9 11.5M12.5 13.5H20M12.5 19.5H20M5 19.5h2",
  g_ziel:"M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 16.5a4.5 4.5 0 1 0 0-9 4.5 4.5 0 0 0 0 9zM12 12h.01",
  g_band:"M3 12h4l2.5-6 4 12 2.5-6h5",
  g_train:"M2 12h3M19 12h3M5 8v8M19 8v8M8 6v12M16 6v12M8 12h8",
  g_look:"M12 3a9 9 0 1 0 0 18c1.5 0 2-1 1.7-2.2-.4-1.7.6-2.8 2.3-2.8H18a3 3 0 0 0 3-3c0-5.5-4-10-9-10zM7.5 12h.01M9.5 8h.01M14.5 8h.01",
  gear:"M4 20V5M20 20V5M4 9h16M7 6.5v5M17 6.5v5M2.5 20H7M17 20h4.5",
  extras:"M12 3.5l2.5 5.3 5.8.7-4.3 4 1.2 5.8L12 16.4l-5.2 2.9L8 13.5l-4.3-4 5.8-.7z",
  bar:"M12 20a8 8 0 1 0 0-16 8 8 0 0 0 0 16zM12 14.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5z",
  yoga:"M12 20c-5 0-8-2.5-9-6 2.5-.3 4.5.3 6 1.5C8 12 9.5 8 12 5c2.5 3 4 7 3 10.5 1.5-1.2 3.5-1.8 6-1.5-1 3.5-4 6-9 6z"};
const lkMask=d=>`url("data:image/svg+xml,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#000" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="${d}"/></svg>`)}")`;
{const st=document.createElement("style");st.id="lkStyle";st.textContent=`
/* Tiefe: Karten heller am oberen Rand, weicher Schatten darunter */
:root{--lift:0 14px 30px -20px rgba(0,0,0,.9);--edge:inset 0 1px 0 rgba(255,255,255,.055)}
[data-theme="day"]{--lift:0 10px 24px -16px rgba(20,50,75,.35);--edge:inset 0 1px 0 #fff}
body{background:radial-gradient(760px 460px at 12% -6%,rgba(var(--ac),.15),transparent 68%),radial-gradient(620px 520px at 108% 62%,rgba(var(--ac),.06),transparent 70%),var(--bg);background-attachment:fixed}
.card,.stepper,.libitem,.histitem,details.tip,details.setsec,.empty{background:linear-gradient(180deg,rgba(var(--ac),.05),transparent 110px),var(--panel);box-shadow:var(--edge),var(--lift)}
[data-theme="day"] :is(.card,.stepper,.libitem,.histitem,details.tip,details.setsec){box-shadow:var(--edge),var(--lift)}
details.setsec>.card{background:none;box-shadow:none}
.label{letter-spacing:.12em}
/* Auswahl: getönt statt weißer Block */
.seg{background:rgba(var(--ac),.05);border-color:var(--line)}
.seg button{border-radius:calc(var(--rb) - 3px)}
.seg button[aria-pressed="true"],.chip[aria-pressed="true"]{background:rgba(var(--ac),.2);color:var(--fg);box-shadow:inset 0 0 0 1.5px rgba(var(--ac),.75)}
.chip[aria-pressed="true"]{border-color:transparent}
.chip{font-family:var(--body);font-size:14px;background:rgba(var(--ac),.05);border-color:var(--line)}
/* Knöpfe */
.btn{letter-spacing:.05em}.btn.small{letter-spacing:.05em}.btn.ghost{background:rgba(var(--ac),.03)}
.btn.primary{letter-spacing:.11em;min-height:54px;box-shadow:0 12px 26px -12px rgba(var(--ac),.75)}
.btn:not(:disabled):active,.chip:not(:disabled):active,.iconbtn:active,.libitem:active,.stepper .ctl button:active{transform:scale(.975);filter:brightness(1.12)}
.btn,.chip,.iconbtn,.libitem{transition:transform .12s,filter .12s}
/* Leiste unten: Marke hinter dem Symbol */
.tabs{border-top-color:var(--line)}
.tabs button svg{position:relative}
.tabs button[aria-current="page"] svg{filter:none}
.tabs button[aria-current="page"]::before{top:3px;left:50%;right:auto;width:54px;height:30px;margin-left:-27px;border-radius:calc(var(--rs)*1.4);background:rgba(var(--ac),.17);box-shadow:none}
/* Startseite: Figur der nächsten Übung */
.nexthead{display:flow-root;overflow-wrap:anywhere}
.hero{position:relative;float:right;margin:0 0 4px 14px;width:112px;height:102px;border-radius:var(--rb);border:1px solid var(--line);background:radial-gradient(ellipse at 50% 92%,rgba(var(--ac),.3),transparent 62%),var(--stage)}
.hero canvas{position:absolute;left:-9%;top:-14%;width:118%;height:118%;clip-path:inset(11.9% 7.6% 3.4% 7.6% round var(--rb))}/* Kachel schneidet nur die Figur ab, der Buchstabe ragt über die Ecke und verdeckt sie nicht */
.hero .plan-letter{position:absolute;left:-10px;top:-8px;box-shadow:0 0 0 3px var(--bg);min-width:26px;height:26px;padding:0 6px;display:grid;place-items:center;border-radius:calc(var(--rs)*.7);background:var(--arc);color:var(--accent-ink);font-family:var(--hud);font-weight:700;font-size:18px;line-height:1;text-shadow:none}
#nextCard{border-color:var(--line2)}
.pbar,.progress{height:9px;border-radius:9px}.progress{height:5px}.pbar span,.progress span{border-radius:inherit;background:linear-gradient(90deg,var(--arc2),var(--arc))}
.week i{width:34px;height:34px}.week i.on{box-shadow:0 0 14px -2px rgba(var(--ac),.7)}.week i.today{border-color:var(--arc);border-width:2px}
.stat .num{font-size:26px}
#nextCard #estLine{font-size:13.5px}
.row:has(>#pgFood){flex-wrap:nowrap!important;gap:6px}.row:has(>#pgFood)>.chip{flex:1 1 auto;padding:5px 2px;min-width:44px;white-space:nowrap}
/* Übungsbild und Training */
.stage{background:radial-gradient(ellipse 62% 30% at 50% 90%,rgba(var(--ac),.26),transparent 70%),radial-gradient(ellipse at 50% 30%,rgba(var(--ac),.07),transparent 65%),var(--stage);box-shadow:var(--edge)}
.stage .readout{font-family:var(--display);font-weight:600;letter-spacing:.1em}
.libitem canvas{border-radius:calc(var(--rs)*.9)}
.setchip{font-family:var(--hud);font-size:14px}.setchip.cur{border-color:var(--arc);background:rgba(var(--ac),.1)}
.stepper .ctl button{background:rgba(var(--ac),.08);border-color:var(--line)}
.hint{border:1px solid var(--line);border-left:3px solid var(--arc);background:rgba(var(--ac),.05);box-shadow:none}
.iconbtn{border-color:var(--line)}
.sheet{border-radius:calc(var(--r)*1.2) calc(var(--r)*1.2) 0 0;border-top-color:var(--line2)}
/* Symbole vor den einklappbaren Bereichen */
.mkmap{display:flex;justify-content:center;gap:26px}.mkmap figure{margin:0;text-align:center}.mkmap svg{height:248px;display:block}.mkmap figcaption{font-size:12px;color:var(--muted);margin-top:4px}
.mksil{fill:rgba(var(--ac),.1);stroke:rgba(var(--ac),.16);stroke-width:.5}
.mk path{stroke:var(--bg);stroke-width:.7;fill:rgba(var(--ac),.14);transition:fill .3s}.mk.lv1 path{fill:rgba(var(--ac),.45)}.mk.lv2 path{fill:var(--arc)}.mk.lv3 path{fill:var(--warn)}
.mkleg{display:flex;flex-wrap:wrap;justify-content:center;gap:6px 16px;font-size:12.5px;color:var(--muted)}.mkleg i{display:inline-block;width:12px;height:12px;border-radius:4px;margin-right:6px;vertical-align:-1px;background:rgba(var(--ac),.16)}.mkleg .lv1{background:rgba(var(--ac),.45)}.mkleg .lv2{background:var(--arc)}.mkleg .lv3{background:var(--warn)}
.k3card{overflow:hidden;position:relative}.k3host{position:relative;height:clamp(300px,54vh,420px);margin:2px -16px 6px;background:radial-gradient(46% 46% at 50% 46%,rgba(var(--ac),.17),transparent 100%);-webkit-mask:linear-gradient(transparent,#000 7%,#000 93%,transparent);mask:linear-gradient(transparent,#000 7%,#000 93%,transparent)}.k3host.flat{height:auto;margin:10px 0;-webkit-mask:none;mask:none}
.k3cv{position:absolute;inset:0;width:100%;height:100%;touch-action:pan-y;cursor:grab}
.k3tag{position:absolute;left:50%;bottom:22px;z-index:1;transform:translate(-50%,8px);padding:7px 14px;border-radius:99px;font-size:14px;font-weight:600;white-space:nowrap;background:linear-gradient(var(--panel2),var(--panel2)),var(--bg);border:1px solid rgba(var(--ac),.55);color:var(--fg);opacity:0;transition:opacity .25s,transform .25s;pointer-events:none}.k3tag.on{opacity:1;transform:translate(-50%,0)}.k3chips .chip.on{background:rgba(var(--ac),.2);box-shadow:inset 0 0 0 1.5px rgba(var(--ac),.75)}
.k3ex{position:absolute;left:0;right:0;top:4px;text-align:center;font-size:15px;font-weight:600;letter-spacing:.02em;color:var(--arc);opacity:0;transition:opacity .5s;pointer-events:none}.k3ex.on{opacity:1}.k3chips{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:10px}.k3chips .chip{display:inline-flex;align-items:center;gap:8px;min-height:44px}.k3chips .chip b{color:var(--arc)}.k3chips .chip::before{content:"";width:9px;height:9px;border-radius:50%;background:var(--arc);box-shadow:0 0 8px rgba(var(--ac),.8)}.k3chips .chip.sec::before{opacity:.45;box-shadow:none}.k3chips .chip small{font-size:12px;color:var(--muted)}
details.wie>summary{list-style:none;cursor:pointer;min-height:44px;display:flex;align-items:center;gap:8px;color:var(--arc);font-size:14px}details.wie>summary::-webkit-details-marker{display:none}details.wie>summary::after{content:"";width:7px;height:7px;border-right:2px solid;border-bottom:2px solid;transform:rotate(45deg) translate(-2px,-2px);transition:transform .2s}details.wie[open]>summary::after{transform:rotate(225deg) translate(-2px,-2px)}
.foldhead,details.setsec>summary{position:relative}.foldhead{padding-left:54px}details.setsec>summary{padding-left:70px;gap:12px}
.foldhead::before,details.setsec>summary::before{content:"";position:absolute;left:0;top:50%;width:42px;height:42px;margin-top:-21px;border-radius:calc(var(--rs)*1.1);background:rgba(var(--ac),.12)}
.foldhead::after,details.setsec>summary::after{content:"";position:absolute;left:10px;top:50%;width:22px;height:22px;margin-top:-11px;background:var(--arc);-webkit-mask:var(--ico) center/contain no-repeat;mask:var(--ico) center/contain no-repeat}
details.setsec>summary::before{left:14px}details.setsec>summary::after{left:24px}
${Object.keys(LK_I).map(k=>`#fh_${k},details.setsec[data-sec="${k}"]>summary{--ico:${lkMask(LK_I[k])}}`).join("\n")}
/* Wechsel zwischen den Bereichen weich einblenden */
main>section:not([hidden]),.overlay:not([hidden])>.inner,.sheet-bg:not([hidden]){animation:lkIn .2s ease-out}
@keyframes lkIn{from{opacity:.25}}
@media(max-width:379px){.hero{width:80px;height:78px;margin-left:14px}.hero canvas{left:-5%;top:-8%;width:110%;height:110%;clip-path:inset(7.3% 4.5% 1.8% 4.5% round var(--rb))}.hero .plan-letter{left:-9px;top:-7px;min-width:22px;height:22px;padding:0 4px;font-size:15px}#nextCard{gap:9px}#nextCard>.nexthead{margin-top:-2px}#nextCard .nexthead h2{font-size:20px!important}.row:has(>#pgFood){gap:5px}.row:has(>#pgFood)>.chip{font-size:13px}.hello h1{font-size:33px}.hgMark{width:56px}}
@media(max-width:379px){details.setsec>summary{padding-left:56px;gap:8px}details.setsec>summary::before{left:10px;width:36px;height:36px;margin-top:-18px}details.setsec>summary::after{left:18px;width:20px;height:20px;margin-top:-10px}}
@media(max-height:700px){.progress{height:3px}.hero{width:80px;height:74px}.btn.primary{min-height:48px}}
@media (prefers-reduced-motion:reduce){main>section,.overlay>.inner,.sheet-bg{animation:none!important}}
`;document.body.appendChild(st)}/* ans Ende von <body>: das Grund-CSS steht dort auch, nur so gilt dieses hier zuletzt */
