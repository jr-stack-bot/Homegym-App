/* Homegym 3.28 @ Joschy – Prüfhilfe für t37/t40/t41 (Abnahme 3.27, Gegenprobe g4/g5/g6).
   In den Einheiten, die gegen die alte Version nur in Hauptübung und Griff-Block verglichen werden (gerade Zyklen = Rotation,
   C-Tag ohne Geräte), prüft sie jede Nebenübung gegen den gewohnten Plan derselben Einheit (gleiche App, Rotation aus):
   - gleiche Übung: gleiche Wiederholungen;
   - andere Übung (Rotation): Herkunft = Plan-Platz (orig, lo0/hi0), Wiederholungen nach der Regel repsFor, Übung im Pool des Tages (DAYEX);
   - Sätze 2..Plan-Sätze (nie 1).
   P = {G:{name:[gear]}, cyc:[…], ws:[…], km:[…], rf:[…], none:'name des Sets ohne Geräte'} */
(P)=>{const keep=JSON.stringify(S);const bad=[];let n=0,nr=0;const KR=kxRound;
 const rel=(gn,c,d)=>c%2===0||(gn===P.none&&d==='C');
 try{for(const [gn,g] of Object.entries(P.G))for(const ws of P.ws)for(const km of P.km)for(const rf of P.rf)for(const c of P.cyc)for(let w=1;w<=4;w++)for(const d of DAYS)for(const q of [false,true]){
  if(!rel(gn,c,d))continue;
  S.profile={name:'J',gear:[...g],preset:'x',kbMix:km};S.settings.restF=rf;S.settings.warmSets=ws;S.prog={v:1,block:w,done:[],cycle:c,units:0,dlLeft:0,dlAt:4};S.history=[];if(S.hang)S.hang.base=null;
  const it=planItems(d,q,w);kxRound=()=>0;let base;try{base=planItems(d,q,w)}finally{kxRound=KR}
  const key=[gn,ws,km,rf,c,w,d,q].join('|');const plan=dayDef(w,d).items;n++;
  for(const x of it){if(x.fin||x.blk||!(x.slot>0))continue;const b=base.find(y=>y.slot===x.slot&&!y.fin);
   const ps=Math.max((plan[x.slot]||[])[1]||0,b?b.sets:0,2);
   if(!(x.sets>=2&&x.sets<=ps))bad.push([key,x.ex,'Sätze',x.sets,ps]);
   if(!b){bad.push([key,x.ex,'kein Plan-Platz',x.slot]);continue}
   if(x.ex===b.ex){if(x.lo!==b.lo||x.hi!==b.hi)bad.push([key,x.ex,'Wdh.',x.lo,x.hi,b.lo,b.hi]);continue}
   nr++;const e=repsFor({...b},x.ex);
   if(!x.rot||x.orig!==b.ex||x.lo0!==b.lo||x.hi0!==b.hi)bad.push([key,x.ex,'Herkunft',x.orig,b.ex]);
   if(x.lo!==e.lo||x.hi!==e.hi)bad.push([key,x.ex,'Wdh. (Regel)',x.lo,x.hi,e.lo,e.hi]);
   if(!(DAYEX[d]||[]).includes(x.ex))bad.push([key,x.ex,'nicht im Pool von '+d])}}}
 finally{kxRound=KR;S=JSON.parse(keep);save()}
 return{n,nr,nbad:bad.length,bad:bad.slice(0,6)}}
