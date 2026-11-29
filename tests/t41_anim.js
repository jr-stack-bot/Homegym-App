/* Homegym 3.15 @ Joschy – t41: Animationsprüfung der Kampf-Übungen (Ruck, Boden, Sack). Liefert [key,figur,ruck,boden,wo,sack,sprung,wo] */
()=>{const R={hip:7,sh:6,head:8.5,knee:4,knee2:4,elbow:3,elbow2:3,toe:0,toe2:0,ankle:0,ankle2:0,hand:0,hand2:0};
 const RF={handR:0,handL:0,ankR:0,ankL:0,kneeR:4,kneeL:4,elbR:3,elbL:3,hipR:7,hipL:7,head:8.5};
 const pts=o=>{const m={};for(const q in o){const v=o[q];if(Array.isArray(v)&&v.length===2&&typeof v[0]==='number'&&q[0]!=='_')m[q]=v}return m};
 const out=[];for(const k of KF_KEYS){const def=AN['f_'+k];for(const g of['m','f']){const T=cycT(def);let prev=null,pv=null,pa=null,jerk=0,stp=0,stpAt='',at='',pen=0,penAt='',bag=0,bagAt='',lo=1e9;
  const fl=floorOf(def)||0;const B=def.eq.find(e=>e.t==='bag');const BF=def.eq.find(e=>e.t==='kfbagF');
  for(let t=0;t<T*2.2;t+=1/60){const o=animPose(def,t,g).o;const m=pts(o);
   for(const q in m){const r=(o.front?RF[q]:R[q]);if(r==null)continue;const y=m[q][1]-fl-r;if(-y>pen){pen=-y;penAt=q+'@'+(t%T).toFixed(2)}lo=Math.min(lo,y);
     if(B&&m[q][1]>40&&m[q][1]<178){const d=m[q][0]+r-B.x;if(d>bag){bag=d;bagAt=q+'@'+(t%T).toFixed(2)}}
     if(BF&&m[q][0]>BF.x&&m[q][0]<BF.x+(BF.w||86)){const d=(BF.h||30)-(m[q][1]-r);if(d>bag){bag=d;bagAt=q+'F@'+(t%T).toFixed(2)}}}
   if(prev&&pv){const A={};for(const q in m){if(!prev[q]||!pv[q])continue;A[q]=[m[q][0]-2*prev[q][0]+pv[q][0],m[q][1]-2*prev[q][1]+pv[q][1]];
     {const sd=Math.hypot(m[q][0]-prev[q][0],m[q][1]-prev[q][1]);if(sd>stp){stp=sd;stpAt=q+'@'+(t%T).toFixed(2)}}if(pa&&pa[q]){const j=Math.hypot(A[q][0]-pa[q][0],A[q][1]-pa[q][1]);if(j>jerk){jerk=j;at=q+'@'+(t%T).toFixed(2)}}}pa=A}
   pv=prev;prev=m}
  out.push([k,g,+jerk.toFixed(2),+pen.toFixed(1),penAt,+bag.toFixed(1),+stp.toFixed(2),stpAt])}}
 return out}
