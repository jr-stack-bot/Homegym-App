/* Homegym 3.29 @ Joschy – realistische Testdaten: 8 Wochen, 2–3 Krafteinheiten (Ende 18:45–20:50), 66–72 min echt, Sa Kampfsport, ab und zu Yoga, Schlaf 5–7 h. Übungen aus planItems. */
(o)=>{o=o||{};const now=Date.now();let seed=o.seed||11;const rnd=()=>{seed=(seed*9301+49297)%233280;return seed/233280};const dk0=todayKey();
 const st={settings:{...DEF.settings,voiceMode:'off',goal:3,...(o.settings||{})},history:[],next:0,session:null,protein:{d:'',g:0,log:[]},body:[],
  profile:{name:'Joschy',gear:[...JOSCHYGEAR],gearV:3,preset:'joschy',db37:1,db318:1,weights:{db:[...JOSCHY_DB],kb:[8,12,16],band:[]}},daily:{v:1,days:{}},plan327:1};
 const W0={bench:75,benchpause:65,ohpdb:16,lateral:6,pushdown:0,ohext:12.5,chestrow:20,dbrow:25,curl:12.5,bbcurl:30,hammer:12.5,squat:85,pausesquat:75,deadlift:105,rdl:25,revlunge:12.5,calf:25,hipthrust:70,goblet:25,stepup:12.5,row:55,dbbench:22.5,incline:20};
 const days=st.daily.days;const P='ABC';let u=0,block=o.start||1,cyc=1;const done=[];const N=o.days||56;
 for(let i=N;i>=1;i--){const k=dkShift(dk0,-i);const wd=wdOf(k);
  if(rnd()<.85){const sl=Math.round((5+rnd()*2.2)*2)/2;days[k]={sl,en:Math.max(1,Math.min(5,Math.round(sl-3.2+rnd()*1.2))),mk:1+Math.floor(rnd()*3),wa:Math.floor(5+rnd()*7),t:dT(k)+6.2*36e5}}
  if(wd===6)days[k]={...(days[k]||{}),act:[{k:'kampf',min:90,h:4}]};if(wd===7&&rnd()<.4)days[k]={...(days[k]||{}),act:[{k:'yoga',min:20,h:2}]};
  if(wd===1)st.body.push({d:k,kg:Math.round((71.2+(N-i)*.02+rnd()*.3)*10)/10});
  if(wd===2||wd===4||(wd===7&&rnd()<.55)){const p=P[u%3];const items=planItems(p,false,block);
   const end=new Date(dT(k));const late=rnd()<.25;end.setHours(late?20:19,late?40+Math.floor(rnd()*15):Math.floor(rnd()*50),0,0);
   const log=items.map(it=>{const e=EX[it.ex];const base=(W0[it.ex]!=null?W0[it.ex]:10)*(1+u*.004);let w=e.type==='bw'||e.type==='time'||e.type==='band'?0:wNear(it.ex,base*(block===4?.6:1));
     const sets=[];for(let s=0;s<it.sets;s++)sets.push({w,r:e.type==='time'?(it.blk?8+Math.floor(u/3)+Math.floor(rnd()*4):it.lo):Math.max(it.lo-1,Math.round(it.hi-s*.9-rnd()*1.5)),done:true});
     const l={ex:it.ex,sets,z:[it.lo,it.hi]};const q=rnd();if(q<.75)l.eff=q<.1?'easy':q<.6?'ok':'hard';return l});
   const rec={date:end.toISOString(),plan:p,day:p,week:block,dur:(o.dur||3960)+Math.floor(rnd()*360),unit:true,cyc,log};if(block===4)rec.deload=true;st.history.push(rec);
   u++;done.push(p);if(done.length>=3){done.length=0;block=block%4+1;if(block===1)cyc++}}}
 if(o.today)days[dk0]=o.today;else delete days[dk0];
 st.prog={v:1,block:o.block||block,done:o.done||done.slice(),cycle:cyc,units:u,dlLeft:0,dlAt:0};
 if(o.goals!==false)st.plus={v:1,goals:{bench:95,deadlift:140},d2:{},cal:{days:[2,4,7],t:'17:30',wk:4}};
 st.bkLast=new Date(now-(o.bkDays||10)*864e5).toISOString();if(o.hang!==false)st.hang={v:1,tests:[{d:dkShift(dk0,-45),s:8},{d:dkShift(dk0,-17),s:14}],pauses:[]};return st}
