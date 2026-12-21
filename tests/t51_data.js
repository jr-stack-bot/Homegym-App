/* Homegym 3.28 @ Joschy – Testdaten für t51 und Screenshots: 8 Wochen mit Morgen-Checks, Trainings (Mo/Mi/Fr), späten Trainings, Gewicht.
   o = {red: Anzahl roter Tage in den letzten 7 Tagen, hard: Anzahl Einheiten „hart & Ziel verfehlt“ in den letzten 7 Tagen, block, goals} */
(o)=>{o=o||{};const now=Date.now();const dk0=todayKey();const sh=(n)=>dkShift(dk0,n);
 const st={settings:{...DEF.settings,voiceMode:'off'},history:[],next:0,session:null,protein:{d:'',g:0,log:[]},body:[],
  profile:{name:'Joschy',gear:[...JOSCHYGEAR],gearV:3,preset:'joschy',db37:1,db318:1,weights:{db:[...JOSCHY_DB],kb:[8,12,16],band:[]}},daily:{v:1,days:{}},plan327:1};
 const plans=['A','B','C'];let u=0;const lateD=[];
 for(let i=55;i>=1;i--){const k=sh(-i);const wd=wdOf(k);
  const red=o.red&&i<=7&&i<=o.red;
  st.daily.days[k]={sl:red?5:(i%5===0?6.5:7.5),en:red?2:(i%4===0?3:4),mk:i%6===0?3:2,wa:i%3===0?8:10,t:dT(k)};
  if(wd===1||wd===3||wd===5){const p=plans[u%3];const late=i%9===0;const end=new Date(dT(k));end.setHours(late?21:18,late?5:40,0,0);
   const g=u/3;const ex=p==='A'?'bench':p==='B'?'deadlift':'squat';const base=p==='A'?75:p==='B'?110:90;const w=base+Math.floor(g)*2.5;
   const hard=o.hard&&i<=6&&st.history.filter(h=>h._hard).length<o.hard;
   st.history.push({date:end.toISOString(),plan:p,day:p,week:(Math.floor(u/3)%4)+1,dur:3500,unit:true,...(hard?{_hard:1}:{}),
    log:[{ex,eff:hard?'hard':'ok',z:[5,8],sets:[{w,r:hard?4:8,done:true},{w,r:hard?4:7,done:true},{w,r:6,done:true}]},{ex:'lateral',eff:'ok',sets:[{w:10,r:12,done:true},{w:10,r:12,done:true}]}]});
   if(late)lateD.push(sh(-i+1));u++}
  if(wd===1)st.body.push({d:k,kg:70+(55-i)*0.02})}
 for(const k of lateD)if(st.daily.days[k])st.daily.days[k].sl=6;
 for(const h of st.history)delete h._hard;
 st.prog={v:1,block:o.block||2,done:[],cycle:1,units:u,dlLeft:0,dlAt:0};
 if(o.goals)st.plus={v:1,goals:o.goals,d2:{},cal:{days:null,t:'17:30',wk:4}};
 return st}
