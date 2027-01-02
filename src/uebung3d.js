/* 3.40 (@ Joschy): 3D-Figur macht jede Übung vor. Die Bewegung kommt aus den gezeichneten Übungen (AN): deren Gelenke werden in Räumliche übersetzt,
   Körper und Farben aus k3.js / bewegung.js, Geräte als einfache Formen. Abschaltbar in den Einstellungen; ohne WebGL, mit Kostüm oder bei einem Fehler
   zeichnet renderCanvas wie bisher die Standardfigur. Nur Anzeige, speichert nichts.
   Maße: 1 Figur-Einheit = U3_K Meter. Seitenansicht: x → z (Blickrichtung), Vorderansicht: x → x. Nahe Seite = hand/knee/…, ferne Seite = hand2/knee2/… */
const U3_K=.0102,U3_N=64,U3_TH=.4507,U3_SH=.4897,U3_UA=.225,U3_FA=.338,U3_B=vs(K3_J[14],K3_J[13]),U3_G=vs(K3_J[18],K3_J[8]),U3_HM=vs([0,K3_J[11][1],K3_J[11][2]],K3_J[0]);
/* Feinheiten je Übung: g Griff (p Daumen innen, s Daumen außen, n Daumen vorn), gw halbe Griffbreite, fl Ellbogen nach außen, fw halber Fußabstand, fy Füße nach außen, yaw Blick */
const U3_X={};
const u3X=(o,keys)=>{for(const k of keys.split(" "))U3_X[k]={...(U3_X[k]||{}),...o}};
u3X({stuetz:1},"copenhagen chairdipx sideplank sideplankhip sideplankreach y_seitunterarm");/* stützt sich hoch: Rumpf nicht auf den Boden legen */
u3X({an:5},"pikepush y_pfau");
u3X({ue:0},"hindupush");
u3X({dr:1},"floordip lhspu");u3X({dr:2},"pikepush pikeelev");u3X({dr:3},"walltri");/* Arme beugen so weit wie in der Zeichnung: 1 Körper senkt sich, 2 Rumpf neigt sich, 3 Körper kippt um die Füße */
u3X({brust:1,palm:0,kopf:0},"crunch ballcrunch");/* Hände an die Brust */
u3X({kopf:0},"y_vorbeuge y_drehvorbeuge y_stehspagat");
u3X({ho:[0,.03,.17]},"jmpress");
u3X({fw:.17,fy:17},"squat pausesquat frontsquat goblet gobletpause kbgoblet zercher boxsquat airsquat airsquatx dbsquat thruster ohsquat jumpsquat squatcalf packsquat");
u3X({fw:.20,fy:20},"kbswing dbswing kbdl dbsnatch pullthrough mbslam kbclean");
u3X({g:"p"},"ohpdb dbohpstand dbbench incline dbfloor tatepress frontraise dbbentrow thruster ohpuni halfkneelpress dbbenchuni chestrow chestrowhold spidercurl rdl sglrdl dbdl bstance calf bottlefront");
u3X({g:"s"},"curl curlhold bbcurl ezcurl dragcurl yatesrow inclinecurl concentration waitercurl wristcurl chinup bandcurl trxcurl spidercurl zercher tablechin");
u3X({gr:.97},"boxing shadowbox");
const u3Fist=D=>D.eq.some(e=>/^kf(fist|glove)/.test(e.t));
u3X({ein:"v",gw:.045,g:"n",eo:[0,-.09,0]},"ohext goblet gobletpause cyclistsq dbswing");
u3X({eo:[0,-.02,0]},"dbswing");
u3X({ein:"l",gw:.045,eo:[0,0,0]},"dbpullover");
u3X({gw:.05},"kbswing kbdl kbgoblet");
u3X({solo:2,one:1},"kbfloor");
u3X({solo:1,one:1},"dbsnatch kbclean kbpress kbpushpress ohpuni suitcasedl suitcase ohcarry ohlunge waitercurl sglrdl landmine");
u3X({kbd:"o"},"kbclean kbpress kbpushpress kbfloor");
u3X({an:1},"deficitpush ringpush");
u3X({gw:.13},"packcurl packpress packrow");
u3X({hold:1,gw:.03},"pallof woodchop");
u3X({palm:1},"plankupdown");
u3X({g:"p",wrv:-45,wr0:20},"revwrist");
u3X({wrv:45},"wristcurl");
u3X({dreh:48,gw:.05,dp:-.1},"russtwist russtwistbw");
u3X({dreh:22},"boxing shadowbox bicycle");
u3X({hold:1,gw:.07},"doorrow doorrowuni assistsquat towelpost");
u3X({fw:.045,kx:.9,fy:38},"frogpump");
u3X({ho:[0,-.15,.03]},"goblet gobletpause cyclistsq");
u3X({ex:.07},"stepup");
u3X({an:"h"},"wallhs lhspu");
u3X({ein:"v",gw:.05,eo:[0,-.06,0]},"sumosquat");
u3X({fw:.27,fy:28},"sumodl");
u3X({px:.34,gwf:.34,hold:[0,1]},"sissy w_beinpendel f_hueftkreis");
u3X({hold:[1,0],hips:[1,0]},"w_beinpendelseit");
u3X({hold:1,gw:.07},"bandkick");
u3X({los:1},"y_vorbeuge y_halbsonne");
u3X({an:5},"y_delfin y_delfinwippe y_delfinkopf y_unterarmvor y_hundpedal y_hund3 y_pflug y_hundoffen");
u3X({los:1,ue:0},"y_stehspagat");
u3X({hips:1},"bandwalk curtsy y_hueftkreisen w_hufttor");
u3X({fest:1},"kbrow dbrow");
u3X({ho:[0,-.07,0]},"f_frosch");
u3X({ex:-.22},"w_bwsbank");
u3X({hold:1},"crossint bikeint rowint");
u3X({yaw:.75},"facepull cableface");
const U3_2={hand:"hand2",elbow:"elbow2",knee:"knee2",ankle:"ankle2",toe:"toe2"};
const u3Dir=(a,b)=>{const d=sub(b,a),l=Math.hypot(d[0],d[1])||1;return[d[0]/l,d[1]/l,l]};
/* Gelenke eines Bildes → räumliche Richtungen. Seite 0 = links im Modell (x > 0), 1 = rechts */
function u3Flat(D,o){const m=D.mx,P=a=>[a[0]*m,a[1]];
  if(D.front){const hm=vk([...add(o.hipL,o.hipR),0],.5),sm=vk([...add(o.shL,o.shR),0],.5),t=u3Dir(hm,sm);const S=[];
    for(const[k,s]of[["R",1],["L",-1]]){const up=sub(o["elb"+k],o["sh"+k]),fo=sub(o["hand"+k],o["elb"+k]);const z3=(v,l,sg)=>{const x=v[0]*s/l,y=v[1]/l,r=Math.hypot(x,y);if(r>=1)return[x/r,y/r,0];const k=Math.min(1,(1-r)/.07);return vn([x,y,sg*Math.sqrt(1-r*r)*k*k*(3-2*k)])};
      const th=sub(o["knee"+k],o["hip"+k]),sn=sub(o["ank"+k],o["knee"+k]);const dt=z3(th,L.th,D.X.tz||1),ds=z3(sn,L.sh,D.X.sz||1-2*Math.min(1,Math.abs(dt[2])/.22));
      S.push({kn:o["knee"+k][1],u:z3(up,L.ua,D.X.uz||1),f:z3(fo,L.fa,D.X.fz||1),t:dt,s:ds,foot:D.X.foot||0,hand:[o["hand"+k][0]*s,o["hand"+k][1]],toe:[o["ank"+k][0]*s,o["ank"+k][1]],ank:[o["ank"+k][0]*s,o["ank"+k][1]]})}
    S.forEach((q,i)=>{const v=sub(o[i?"handL":"handR"],o.head),c=t[1],n=t[0],x=v[0]*c-v[1]*n,y=v[0]*n+v[1]*c;q.kopf=[q.u[1]>.1?-6:5,y,Math.hypot(x,y)]});
    return{hip:[hm[0],hm[1]],sh:[sm[0],sm[1]],tor:0,rl:Math.atan2(t[0],t[1])/D2,hs:o._T&&o._T.tilt||0,shr:o.shY?Math.max(-4,o.shY-150):0,hd:0,S,lum:1,tho:-1.1}}
  const same=(a,b)=>Math.abs(b[0]-a[0]+3)<.7&&Math.abs(b[1]-a[1]-1.5)<.7;const g=(k,far)=>far&&!same(o[k],o[U3_2[k]])?o[U3_2[k]]:o[k];
  const hip=P(o.hip),sh=P(o.sh),t=u3Dir(hip,sh),tor=Math.atan2(t[1],t[0])/D2,hv=u3Dir(sh,P(o.head)),ha=Math.atan2(hv[1],hv[0])/D2;const S=[];
  const farArm=!same(o.hand,o.hand2)||!same(o.elbow,o.elbow2),farLeg=!same(o.knee,o.knee2)||!same(o.ankle,o.ankle2);
  for(const far of D.near?[1,0]:[0,1]){const q=(k,f)=>P(f?o[U3_2[k]]:o[k]),d=(a,b)=>{const v=u3Dir(a,b);return[0,v[1],v[0]]};const el=q("elbow",far&&farArm),h=q("hand",far&&farArm),kn=q("knee",far&&farLeg),an=q("ankle",far&&farLeg),to=q("toe",far&&farLeg),fd=u3Dir(an,to);
    S.push({kn:kn[1],u:d(sh,el),f:d(el,h),t:d(hip,kn),s:d(kn,an),foot:-Math.atan2(fd[1],fd[0])/D2,hand:h,toe:to,ank:an,elb:el[1]})}
  if(D.X.solo){const q=D.near?0:1;S[q]={...S[q],u:[.16,-.985,.03],f:[.06,-.98,.18],hand:[1e3,1e3],elb:1e3,lo:1};if(D.X.solo===2){S[q].u=[.5,-.05,Math.cos(tor*D2)*-.86];S[q].f=S[q].u}}
  for(const q of S){const v=sub(q.hand,P(o.head)),u=[hv[0],hv[1]],f=[hv[1],-hv[0]];q.kopf=[(v[0]*f[0]+v[1]*f[1])*(1),v[0]*u[0]+v[1]*u[1],Math.hypot(v[0],v[1])]}
  let hd=tor-ha;hd-=Math.round(hd/360)*360;return{hip,sh,tor,rl:0,hd,S,fa:farArm,lum:o._lum==null?1:o._lum,tho:o._tho==null?-1.1:o._tho}}
/* Ziel eines Gelenks im Raum: Maßstab, Boden auf 0. j: 0/1 Fußballen, 2/3 Hand, 4 Hüfte, 5 Schulter → [waagerecht, Höhe] */
const U3_Y=[.020,.020,.044,.044,.023,.01];
function u3Tgt(D,F,j){const p=j<2?F.S[j].toe:j<4?F.S[j-2].hand:j===4?F.hip:F.sh;let y=(p[1]-D.fl)*U3_K+(j>1&&j<4&&D.hold[j-2]?0:U3_Y[j]);if(j>1&&j<4&&!D.hold[j-2]&&D.sup&&!D.air){const b=D.sup(p,18),d=y-.044-b,m=b?.2:.14;y=b+.044+d*Math.min(1,Math.max(0,(Math.abs(d)-m*.75)/(m*.5)))}return[p[0]*U3_K,y]}
/* Lage desselben Gelenks relativ zur Hüftmitte, aus den Winkeln und den Maßen der 3D-Figur */
function u3Rel(D,F,j){const c=D.front?0:2;if(j===4)return[0,0];const sh=F.chord;if(j===5)return[sh[c],sh[1]];const S=F.S[j&1],sg=D.front?1:1;
  if(j<2){const b=qv(qX(S.foot),U3_B);return[S.t[c]*U3_TH+S.s[c]*U3_SH+(D.front?.094:b[2])*sg,S.t[1]*U3_TH+S.s[1]*U3_SH+b[1]-.002]}
  const fa=D.hold[j-2]||D.X.palm===0?U3_FA:.263;return[sh[c]*(D.front?(j===2?1:-1):1)+(D.front?.185:0)+S.u[c]*U3_UA+S.f[c]*fa,sh[1]+S.u[1]*U3_UA+S.f[1]*fa]}
/* Vorderansicht: rechte Seite rechnet gespiegelt */
const u3M=(D,j)=>D.front&&j<4&&j&1?-1:1;
const u3Chord=F=>{const q=qm(qX(90-F.tor),qZ(-F.rl));return qv(F.rl?qZ(-F.rl):qX(90-F.tor),[0,.411,-.008])};
function u3At(D,t){const o=D.L?yLoopPose(D.L,t).o:animPose(D.def,t,D.g).o;const F=u3Flat(D,o);F.o=o;F.chord=u3Chord(F);return F}
/* einmal je Übung: welche Hände und Füße stehen wann fest, woran hängt der Körper, Bildausschnitt, feste Geräte */
function u3Make(c){const def=c._def,L_=c._loop&&!c._still?c._loop:null,X=U3_X[c._ex]||U3_X[c._key]||{};const D={def,L:L_,g:"m"/* immer die Maße des Mannes */,X,front:def.view==="front",mx:def.flip?-1:1,near:!def.flip,key:c._key,ex:c._ex};
  D.T=L_?L_.T:cycT(def);const f0=floorOf(def);D.air=f0==null;D.fl=f0==null?0:f0;D.eq=def.eq||[];
  const held=(s)=>D.eq.some(e=>["plate","ezbar","bar","rackbar","abwheel","rings","towel","dipbars","table","bandHands","bandFront","rope"].includes(e.t)&&(e.t!=="plate"||e.at==="hand"||e.at==="hip")||(["db","kb","mball","cable","pack","lmbar","fplate","band","kband","towelpull"].includes(e.t)&&(!e.at||typeof e.at!=="string"||e.at===(D.front?(s?"handL":"handR"):"hand")||e.at===(D.front?"":"hand2"))));
  D.back=D.eq.some(e=>e.t==="plate"&&e.at==="back");D.hips=def.A.handTo==="hip"||X.hips;
  const N=U3_N,Q=D.Q=[];for(let i=0;i<N;i++)Q.push(u3At(D,(i+.01)/N*D.T));
  D.sep=!D.front&&(X.solo||Q.some(F=>F.fa));/* Arme machen Verschiedenes: ein einzelnes Gerät hält nur die nahe Hand */
  {const nr=D.near?1:0,one=e=>e.at==="hand2"||D.sep&&!X.two&&e.at==="hand"&&!D.eq.some(q=>q!==e&&q.at==="hand2")&&/^(db|kb|pack|mball|lmbar|cable|kband)$/.test(e.t);D.hold=[0,1].map(s=>X.hold!=null?(Array.isArray(X.hold)?X.hold[s===nr?0:1]:X.hold):held(s)&&(D.front||s===nr||!D.eq.some(one)||D.eq.some(e=>e.at==="hand2"))?1:0)}
  /* Füße und Hände stehen auf dem Boden oder auf Kiste, Stuhl, Bank: Auflage genau treffen */D.sup=(p,lim)=>{let y=0;for(let e of D.eq)if(e.t==="box"||e.t==="yblock"||e.t==="kfbagF"){if(e.t!=="box")e=e.t==="yblock"?{x:e.x-(e.w||16)/2,w:e.w||16,y:D.fl+(e.h||9)}:{x:e.x,w:e.w||86,y:D.fl+(e.h||30)};const x=p[0]*D.mx;if(x>e.x-5&&x<e.x+e.w+5&&Math.abs(p[1]-e.y)<lim)y=(e.y-D.fl)*U3_K}return y};
  D.ft=(F,j,q)=>q[1]-D.sup(F.S[j].toe,22)<.09||D.eq.some(e=>e.t==="wall"&&Math.abs(F.S[j].toe[0]*D.mx-e.x)<16);
  /* berührt die Hand Boden, Kiste, Wand oder Pfosten? */D.tou=(h,q)=>q[1]-D.sup(h,22)<.085&&!D.air||D.eq.some(e=>/wall|post|table/.test(e.t)&&(e.x!=null?Math.abs(h[0]*D.mx-e.x)<16:Math.abs(h[1]-e.y)<14));
  /* feste Punkte: Abschnitte, in denen sich ein Gelenk in der Zeichnung nicht bewegt */
  D.W=[0,1,2,3,4,5].map(j=>{const p=Q.map(F=>u3Tgt(D,F,j)),w=new Float32Array(N),d=i=>Math.hypot(p[(i+1)%N][0]-p[i][0],p[(i+1)%N][1]-p[i][1])<.0035;if(j>1&&j<4&&(X.los||Q[0].S[j-2].lo||!D.hold[j-2]&&!Q.some((F,i)=>i%4===0&&D.tou(F.S[j-2].hand,p[i]))))return w;if(j<2&&D.L&&p.every((q,i)=>!D.ft(Q[i],j,q)))return w;const all=p.every(q=>Math.hypot(q[0]-p[0][0],q[1]-p[0][1])<(D.L?.01:j<2&&def.fixFeet?.07:.03));if(all||X.fest&&j>1&&j<4&&!D.hold[j-2])return w.fill(1);
    if(!D.L||X.frei)return w;for(let i=0;i<N;i++){let n=0,k=i;while(d(k%N)&&n<N){n++;k++}let b=i;while(d((b-1+N)%N)&&n<N){n++;b--}if(n>=5&&(j>3||(j<2?D.ft(Q[i],j,p[i]):D.hold[j-2]||D.tou(Q[i].S[j-2].hand,p[i]))))w[i]=1}return w});
  const prim=X.an==="h"?(D.near?3:2):X.an!=null?X.an:D.front&&Math.abs(Q[0].rl)>60&&!/plank|copen/.test(D.key)?4:D.L||!def.anchor?null:def.anchor==="foot"?(D.W[D.near?1:0][0]?D.near?1:0:D.W[D.near?0:1][0]?D.near?0:1:D.near?1:0):def.anchor==="hand"?(!D.hold[D.near?1:0]&&!D.air&&D.W[D.near?1:0][0]?D.near?1:0:D.near?3:2):def.anchor==="shoulder"?5:4;
  D.H=[0,1,2,3,4,5].map(()=>Q.map(()=>[0,0]));D.P=new Uint8Array(N);
  /* Körperlage je Bild: r = Hüftmitte */
  const R=[];const ord=[D.near?1:0,D.near?0:1,D.near?3:2,D.near?2:3,5,4];let r=null;
  for(let n=0;n<N*(prim==null?2:1);n++){const i=n%N,F=Q[i];let j=prim;if(j==null){j=ord.find(k=>D.W[k][i]&&(k>3||(k<2?D.ft(F,k,u3Tgt(D,F,k)):D.tou(F.S[k-2].hand,u3Tgt(D,F,k)))));if(j==null||j===5&&F.hip[1]-D.fl<24&&F.sh[1]>F.hip[1]+20)j=4;/* im Sitzen trägt das Gesäß */
      const pv=(i-1+N)%N;if(r){const a=u3Tgt(D,F,j),b=u3Rel(D,F,j);if(D.P[pv]===j&&n)D.H[j][i]=D.H[j][pv];else D.H[j][i]=[u3M(D,j)*r[0]+b[0]-a[0],0]}}
    D.P[i]=j;const a=u3Tgt(D,F,j),b=u3Rel(D,F,j),h=D.H[j][i];r=R[i]=[u3M(D,j)*(a[0]+h[0]-b[0]),a[1]+h[1]-b[1]]}
  /* übrige feste Hände und Füße: Versatz aus dem Bild mit der größten Streckung */
  for(let j=0;j<4;j++){if(D.W[j].every(w=>!w))continue;let i=0;while(i<N&&D.W[j][i]&&D.W[j][(i-1+N)%N])i++;const s0=i%N;
    for(let n=0;n<N;){const c0=D.front?0:2,a=(s0+n)%N;if(!D.W[j][a]){n++;continue}let m=0;while(m<N-n&&D.W[j][(s0+n+m)%N])m++;let be=-1,bi=a;for(let k=0;k<m;k++){const q=(a+k)%N,b=u3Rel(D,Q[q],j),s=j>1?Q[q].chord:null,c_=D.front?0:2,l=s?Math.hypot(b[0]-s[c_],b[1]-s[1]):Math.hypot(b[0],b[1]);if(l>be){be=l;bi=q}}
      const t=u3Tgt(D,Q[bi],j),b=u3Rel(D,Q[bi],j),gr=j<2||!D.hold[j-2]&&Math.abs(t[1]-.044-D.sup(Q[bi].S[j-2].hand,22))<.01;if(gr&&j>1){/* flache Hand: so weit weg, dass der Arm gerade reicht */const sg=D.front?(j===2?1:-1):1,F=Q[bi],sx=F.chord[c0]*sg+(D.front?.185:0),sy=R[bi][1]+(D.lift0||0)+F.chord[1]-t[1],v=b[0]-sx,m=Math.sqrt(Math.max(0,.486**2-sy*sy));b[0]=sx+Math.sign(v)*Math.max(Math.min(Math.abs(v),m),Math.abs(v)*.9*Math.min(1,.486/Math.hypot(v,b[1]-F.chord[1])))}const h=[u3M(D,j)*R[bi][0]+b[0]-t[0],gr?0:R[bi][1]+b[1]-t[1]];for(let k=0;k<m;k++){const q=(a+k)%N;if(D.P[q]!==j)D.H[j][q]=h}n+=m}}
  D.R=R;
  /* Liegen und Sitzen: der tiefste Punkt von Rumpf und Gesäß berührt Boden oder Sitz */
  D.lift=null;if(!D.air&&!X.stuetz&&!D.eq.some(e=>/^(bench|benchF|machine|gymball|cross)$/.test(e.t))&&(D.L||D.P.every(j=>j>3)||Q.every(F=>F.S.some(q=>q.kn-D.fl<11)))){const V=u3Low(),st=D.L?2:4,l=new Array(N).fill(null),b=[new Float32Array(K3_Q),new Float32Array(K3_Q)];
    for(let i=0;i<N;i+=st){const F=Q[i],low=F.hip[1]-D.fl<14||F.sh[1]-D.fl<14||D.front&&Math.abs(F.rl)>50&&F.hip[1]-D.fl<30||D.eq.some(e=>e.t==="box"),kn=F.S.some(q=>q.kn-D.fl<11);if(D.L&&!low&&!kn&&D.P[i]<4){l[i]=0;continue}const Z=u3Pose(D,(i+.01)/N*D.T,b,[[],[]]);let lo=9;
      if(low)for(const s of[0,1])for(const v of V){const q=bwPoint(Z.b[s],K3.W3,v,K3.P3[v*3]/32767*2,K3.P3[v*3+1]/32767*2,K3.P3[v*3+2]/32767*2);let y=q[1];if(D.eq.some(e=>e.t==="box")){const w=q[2]/U3_K*D.mx,b=D.eq.find(e=>e.t==="box"&&w>e.x-2&&w<e.x+e.w+2&&q[1]>(e.y-D.fl)*U3_K-.16);if(b)y-=(b.y-D.fl)*U3_K;else if(q[1]>.14)continue}lo=Math.min(lo,y)}
      for(const s of[0,1]){const q=F.S[s];if(q.kn-D.fl<11)lo=Math.min(lo,Z.H[1]+q.t[1]*U3_TH-.07);else if(!kn&&!low&&q.toe[1]-D.fl<4)lo=Math.min(lo,Z.H[1]+u3Rel(D,F,s)[1]-.02)}
      if(lo>1)for(const s of[0,1])if(D.P[i]>3&&F.S[s].hand[1]-D.fl<12)lo=Math.min(lo,Z.J[s][6][1]-.50);
      if(D.front&&low&&Math.abs(F.rl)>50)lo=Math.min(lo,Z.J[0][6][1]-.055,Z.J[1][6][1]-.055);
      if(low&&D.L)lo=Math.min(lo,Z.J[0][12][1]-.05,Z.J[1][12][1]-.05);
      if(lo<(low&&(F.hip[1]-D.fl<14||F.sh[1]-D.fl<14)?.9:.45))l[i]=.002-lo}
    /* Hebung eines Nachbarbildes, umgerechnet auf den Haltepunkt von Bild i (Wechsel Fuß → Hüfte darf nicht springen) */
    const on=(n,i,v)=>{const j=D.P[i];if(D.P[n]===j)return v;return v+R[n][1]-(u3Tgt(D,Q[n],j)[1]+D.H[j][i][1]-u3Rel(D,Q[n],j)[1])};
    if(l.some(v=>v!=null)){const f=l.map((v,i)=>{if(v!=null)return v;let a=i,b=i;while(l[(a+N)%N]==null)a--;while(l[b%N]==null)b++;const A=on((a+N)%N,i,l[(a+N)%N]),B=on(b%N,i,l[b%N]);return A+(B-A)*(i-a)/(b-a)});D.lift=f.map((v,i)=>{let a=0;for(let q=-2;q<3;q++)a+=on((i+q+N)%N,i,f[(i+q+N)%N])*(3-Math.abs(q));return a/9});
    /* zweiter Blick: was vom Rumpf in schnellen Übergängen noch im Boden steckt */if(!D.eq.some(e=>e.t==="box")){const x=new Float32Array(N);let any=false;for(let i=0;i<N;i+=2){const F=Q[i];if(F.hip[1]-D.fl>24&&F.sh[1]-D.fl>24)continue;const Z=u3Pose(D,(i+.01)/N*D.T,b,[[],[]]);let y=0;for(const s of[0,1])for(const v of V)if(K3.W3[v*5]!==4)y=Math.min(y,bwPoint(Z.b[s],K3.W3,v,K3.P3[v*3]/32767*2,K3.P3[v*3+1]/32767*2,K3.P3[v*3+2]/32767*2)[1]);if(y<-.015){x[i]=x[(i+1)%N]=-y;any=true}}
      if(any)D.lift=D.lift.map((v,i)=>{let m=0;for(let q=-3;q<4;q++)m=Math.max(m,x[(i+q+N)%N]*(1-Math.max(0,Math.abs(q)-1)*.34));return v+m})}}}
  /* gestreckte Beine bleiben gestreckt: hängt der Körper an Schulter oder Hand, rücken die Füße so weit weg, wie das Bein lang ist */
  if(!D.front&&!D.air)for(let j=0;j<2;j++){if(D.W[j].every(w=>!w))continue;let i=0;while(i<N&&D.W[j][i]&&D.W[j][(i-1+N)%N])i++;const s0=i%N,b=[new Float32Array(K3_Q),new Float32Array(K3_Q)];
    for(let n=0;n<N;){const a=(s0+n)%N;if(!D.W[j][a]){n++;continue}let m=0;while(m<N-n&&D.W[j][(s0+n+m)%N])m++;let be=.93,bi=-1;for(let k=0;k<m;k++){const q=(a+k)%N,S=Q[q].S[j],c=vd(S.t,S.s);if(D.P[q]>1&&c>be){be=c;bi=q}}
      if(bi>=0){const Z=u3Pose(D,(bi+.01)/N*D.T,b,[[],[]]),q=u3Rel(D,Q[bi],j),t=u3Tgt(D,Q[bi],j),h=D.H[j][bi],l=Math.hypot(q[0],q[1])*.995,dy=Z.H[1]-t[1]-h[1],dx=Math.sqrt(Math.max(0,l*l-dy*dy)),x=t[0]+h[0]-Z.H[2];if(Math.abs(x)<dx-.01){const d=[h[0]+(Math.sign(q[0])*dx-x),h[1]];for(let k=0;k<m;k++){const q=(a+k)%N;if(D.P[q]!==j)D.H[j][q]=d}}}n+=m}}
  /* Ausschnitt und feste Geräte */
  D.cz=0;const B=[1e9,-1e9,1e9,-1e9,1e9,-1e9],inc=(p,w=.06)=>{for(let k=0;k<3;k++){B[k*2]=Math.min(B[k*2],p[k]-w);B[k*2+1]=Math.max(B[k*2+1],p[k]+w)}};const pts=D.pts=[];const st=c._still?[def.tempo[0]*.55]:Array.from({length:16},(_,i)=>(i+.5)/16*D.T);
  D.fix=D.eq.map(e=>u3Fix(D,e));const wl=D.front?null:D.eq.find(e=>e.t==="wall"),ws=wl?Math.sign(wl.x*D.mx-Q[0].hip[0])||1:0;let wz=null;const J=[[],[]],b=[new Float32Array(K3_Q),new Float32Array(K3_Q)];
  for(const t of st){const Z=u3Pose(D,t,b,J);for(const s of[0,1]){const m=s?-1:1;for(const k of[4,6,7,8,10,11,12,13,14])pts.push([J[s][k][0]*m,J[s][k][1],J[s][k][2],k===4?.16:k===6?.10:.07])}if(wl)for(const s of[0,1]){const q=Z.F.S[s];for(const[h,k,o]of[[q.hand,8,.066],[q.toe,14,.02],[q.ank,13,.05]])if(Math.abs(h[0]*D.mx-wl.x)<(k===8?9:12)){const z=(k===8&&!Z.hand[s].wall?Z.gr[s][2]:J[s][k][2])*ws+o;if(wz==null||z>wz)wz=z}}D.Z=Z;for(const p of u3Gear(D,Z,null))pts.push(p)}
  if(wz!=null){const i=D.eq.indexOf(wl);D.fix[i]=[wz*ws-wl.x*D.mx*U3_K,0];const x=wz*ws;pts.push([.5,1.9,x,.03],[-.5,0,x,.03])}
  if(def.mat){const ax=D.front?0:2,z=[1e9,-1e9];for(const p of pts)if(p[1]<.45){z[0]=Math.min(z[0],p[ax]);z[1]=Math.max(z[1],p[ax])}const h=Math.max(.6,(z[1]-z[0])/2+.06),m=(z[0]+z[1])/2;D.matZ=[m-h,m+h];for(const q of D.matZ)for(const w of[.34,-.34])pts.push(D.front?[q,0,w,.01]:[w,0,q,.01])}
  let z0=1e9,z1=-1e9,x0=1e9,x1=-1e9;for(const p of pts){z0=Math.min(z0,p[2]-p[3]);z1=Math.max(z1,p[2]+p[3]);x0=Math.min(x0,p[0]-p[3]);x1=Math.max(x1,p[0]+p[3])}D.cz=-(z0+z1)/2;D.cx=-(x0+x1)/2;if(!D.air)pts.push([-D.cx,0,-D.cz,.05]);
  /* Wand vor der Figur: etwas von hinten schauen, sonst verdeckt sie alles */D.yaw=X.yaw!=null?X.yaw*(def.flip&&!D.front?-1:1):wl&&ws*(def.flip?-1:1)>0?(def.flip?-1.9:1.9):D.front?-.28:def.flip?-1.02:1.02;return D}
/* Stichprobe der Hautpunkte von Rumpf und Gesäß */
function u3Low(){if(U3.low)return U3.low;const o=[];for(let i=0,n=K3.W3.length/5;i<n;i+=7)if(K3.W3[i*5]<5&&K3.W3[i*5+3]>120||K3.W3[i*5]===11&&K3.W3[i*5+3]<150)o.push(i);return U3.low=o}
/* Haltung zur Zeit t: Knochen beider Seiten nach b, Gelenke nach J */
const U3_P=bwP({});
function u3Pose(D,t,b,J){const N=U3_N,X=D.X;const F=u3At(D,t);let x=((t/D.T)%1+1)%1*N;const i0=Math.floor(x)%N,i1=(i0+1)%N,f=x-Math.floor(x);const c=D.front?0:2;
  const rf=i=>{const j=D.P[i],a=u3Tgt(D,F,j),q=u3Rel(D,F,j),h=D.H[j][i];return[u3M(D,j)*(a[0]+h[0]-q[0]),a[1]+h[1]-q[1]]};const ra=rf(i0),rb=D.P[i0]===D.P[i1]&&D.H[D.P[i0]][i0]===D.H[D.P[i1]][i1]?ra:rf(i1);let H=[0,ra[1]+(rb[1]-ra[1])*f,0];if(D.lift)H[1]+=D.lift[i0]+(D.lift[i1]-D.lift[i0])*f;H[c]=ra[0]+(rb[0]-ra[0])*f;
  const fix=j=>{const w0=D.W[j][i0],w1=D.W[j][i1],w=w0+(w1-w0)*f;if(w<=0)return null;const a=u3Tgt(D,F,j),h0=w0?D.H[j][i0]:D.H[j][i1],h1=w1?D.H[j][i1]:h0;return{w,x:a[0]+h0[0]+(h1[0]-h0[0])*f,y:a[1]+h0[1]+(h1[1]-h0[1])*f}};
  const fx=[0,1,2,3].map(fix);const p=Float64Array.from(U3_P),I=BW_I;const bow=(F.lum-1)*3.4,hunch=(F.tho+1.1)*-3.4;
  p[I.pt]=90-F.tor-bow*.5-hunch*.15;p[I.rl]=-F.rl;p[I.lf]=bow*.8;p[I.tf]=hunch*.7+bow*.2;if(D.front){p[I.pt]=0}p[I.nf]=F.hd*.55-hunch*.35;p[I.hf]=F.hd*.45-hunch*.2;const dr=X.dreh?X.dreh*(X.dz?1:1)*Math.sin((t/D.T+(X.dp||0))*2*Math.PI):0;if(dr)p[I.tt]=dr;if(X.wrv)D.wr=X.wrv*u3Load(D,t);
  const Z={F,t,hand:[],fix:fx,Hi:H,bb:b,JJ:J};let q0=qm(qX(p[I.pt]),qZ(p[I.rl]));
  let hk=0;for(let it=0;it<7;it++){const P0=vs(H,qv(q0,U3_HM));p[I.px]=P0[0]-K3_J[0][0];p[I.py]=P0[1]-K3_J[0][1];p[I.pz]=P0[2]-K3_J[0][2];Z.Hi=H;let mv=null;
    for(const s of[0,1]){const pp=Float64Array.from(p);const S=F.S[s],ss=s?"2":"1",m=s?-1:1;const aim=u3Arm(D,Z,F,S,s,fx[2+s],pp,dr*(s?-1:1));pp[I["e"+ss]]=aim.e;pp[I["a"+ss]]=aim.a;pp[I["cl"+ss]]=(X.cl||0)+(F.shr||0)*1.7;pp[I["pr"+ss]]=aim.pr;pp[I["gr"+ss]]=aim.gr;
      bwBones(pp,m,b[s],J[s],{hs:-(F.hs||0),fa:u3Fist(D),arm:aim.f,leg:(P11,q)=>u3Leg(D,F,S,s,fx[s],P11,q,pp,H)});Z.hand[s]=aim;
      const wf=fx[2+s]?fx[2+s].w:aim.gb||0;if(X.dr&&s===(D.near?1:0)){const h=S.hand,q=F.sh,e=Math.min(.99,Math.hypot(h[0]-q[0],h[1]-q[1])/60),v=vk(aim.dir,aim.d0-.488*e);v[0]=0;if(vl(v)>.004)mv=v}else if(!X.dr&&aim.miss>.004&&wf){const d=vk(aim.dir,aim.miss*wf);if(s)d[0]*=-1;if(!mv||vl(d)>vl(mv))mv=d}}
    /* der Kopf liegt auf dem Boden, nicht darin: Nacken beugen oder strecken */if(!D.air&&hk<3&&!D.eq.some(e=>/^(bench|benchF|machine|cross|box)$/.test(e.t))){const B=b[0],q4=[B[32],B[33],B[34],B[35]],c4=va(J[0][4],qv(q4,[-J[0][4][0],.10,-.01])),ny=qv(q4,[0,0,1])[1],dy=.10-c4[1];if(dy>.008&&qv(q4,[0,1,0])[1]<-.55){hk++;H=va(H,[0,dy,0]);it--;continue}if(dy>.008&&Math.abs(ny)>.35){hk++;p[I.nf]+=Math.sign(ny)*Math.min(25,dy/.2/D2);it--;continue}}
    {const e=F.S.findIndex((S,s)=>Z.hand[s].el);if(e>=0){const d=.045-J[e][7][1];const kz=F.S.some(q=>q.kn-D.fl<13)&&F.hip[1]-D.fl>26||!D.front&&D.P[i0]<2&&F.hip[1]-D.fl>40,h=F.chord;/* im Knien neigt sich der Rumpf zu den Unterarmen, die Knie bleiben am Boden */if(Math.abs(d)>.002&&it<(kz?4:2)){if(kz){p[I.pt]-=Math.max(-.3,Math.min(.3,h[2]*d/vd(h,h)))/D2;q0=qm(qX(p[I.pt]),qZ(p[I.rl]))}else H=va(H,[0,d,0]);continue}}}if(!mv||!X.dr&&D.P[i0]>1&&D.P[i0]<4)break;if(X.dr===1){H=va(H,mv);continue}/* gestreckter Körper (Liegestütz): er kippt als Ganzes um die Fußspitzen, die Beine bleiben gerade */const js=D.near?1:0;if(!D.front&&fx[js]&&(X.dr===3||Math.abs(F.S[js].t[1])<.72&&X.dr!==2)&&D.P[i0]<2&&vd(F.S[js].t,F.S[js].s)>.9){const f0=[0,fx[js].y,fx[js].x],rS=vs(va(H,F.chord),f0),l2=vd(rS,rS),w=(rS[2]*mv[1]-rS[1]*mv[2])/l2,rH=vs(H,f0);H=va(H,[0,w*rH[2],-w*rH[1]]);p[I.pt]-=w/D2;q0=qm(qX(p[I.pt]),qZ(p[I.rl]));continue}
    /* Vorbeuge: erst der Rumpf, dann die Knie */if(!D.front&&(D.P[i0]<2||F.S.some(q=>q.kn-D.fl<13)&&F.hip[1]-D.fl>26)&&it<3&&!D.hold[0]&&!D.hold[1]){const h=F.chord,w=Math.max(-.16,Math.min(.16,(h[2]*mv[1]-h[1]*mv[2])/vd(h,h)));if(Math.abs(w)>.02){p[I.pt]-=w/D2;q0=qm(qX(p[I.pt]),qZ(p[I.rl]));continue}}H=va(H,[D.front?mv[0]:0,mv[1],D.front?0:mv[2]])}
  Z.H=H;Z.J=J;Z.b=b;Z.gr=[0,1].map(s=>{const g=va(J[s][8],qv(J[s].q8,U3_G));return[g[0]*(s?-1:1),g[1],g[2]]});return Z}
/* weicher Ablauf: gewichtetes Mittel aus fünf Haltungen kurz vor und nach t. So springt nichts, wenn eine Hand aufsetzt oder ein Halt wechselt */
function u3Soft(D,t){const h=u3MixH(D),W=U3_MW,o=D.soft||(D.soft={b:[new Float32Array(K3_Q),new Float32Array(K3_Q)],q:[0,1,2,3,4].map(()=>({b:[new Float32Array(K3_Q),new Float32Array(K3_Q)],J:[[],[]]}))});
  const P=o.q.map((q,i)=>u3Pose(D,t+(i-2)*h+D.T,q.b,q.J)),M=P[2],Z={...M};const mix=f=>{const r=[0,0,0];P.forEach((p,i)=>{const v=f(p);r[0]+=v[0]*W[i];r[1]+=v[1]*W[i];r[2]+=v[2]*W[i]});return r};
  for(const s of[0,1]){const B=o.b[s],m=M.b[s];B.fill(0);P.forEach((p,i)=>{const a=p.b[s];for(let k=0;k<K3_Q;k+=8){const w=a[k]*m[k]+a[k+1]*m[k+1]+a[k+2]*m[k+2]+a[k+3]*m[k+3]<0?-W[i]:W[i];for(let e=0;e<8;e++)B[k+e]+=a[k+e]*w}});for(let k=0;k<K3_Q;k+=8){const l=1/(Math.hypot(B[k],B[k+1],B[k+2],B[k+3])||1);for(let e=0;e<8;e++)B[k+e]*=l}}
  Z.b=o.b;Z.J=[0,1].map(s=>{const j=M.J[s].map((v,i)=>Array.isArray(v)&&v.length===3?mix(p=>p.J[s][i]):v);for(const k of Object.keys(M.J[s]))if(!(k in j))j[k]=M.J[s][k];return j});Z.H=mix(p=>p.H);Z.gr=[0,1].map(s=>mix(p=>p.gr[s]));return u3Glatt(D,t,Z,M)}
/* Hand und Fuß ohne Ruck und nie im Boden: einmal je Übung den ganzen Ablauf ansehen und für beide Hände und Füße eine glatte Drehung festlegen.
   Jede Gruppe: Knochen davor, Gelenk, Knochen dahinter */
const U3_GL=[[7,8,[8,9,10,15,17,18,19,20,21,22,23,24,25,26,27,28,29]],[12,13,[13,14]]];
const u3Ort=(b,k,v)=>{const a=k*8,q=[b[a],b[a+1],b[a+2],b[a+3]],T=qm([b[a+4],b[a+5],b[a+6],b[a+7]],u3Cj(q));return va(qv(q,v),[2*T[0],2*T[1],2*T[2]])};/* wo ein Punkt des Knochens k wirklich liegt */
const u3Win=(a,b)=>2*Math.acos(Math.min(1,Math.abs(a[0]*b[0]+a[1]*b[1]+a[2]*b[2]+a[3]*b[3])))/D2;
const U3_MW=[.1,.24,.32,.24,.1],u3MixH=D=>D.L?.085:Math.min(.05,Math.max(.018,D.T*.016));
/* Ende des Knochens davor; sackt es beim Mischen zweier sehr verschiedener Haltungen ab, zählt das Gelenk selbst */
const u3Fest=(p,j)=>{const v=vs(j,p),l=vl(v),k=Math.min(1,Math.max(0,(l-.04)/.05));return k>0?va(p,vk(v,k)):p};
function u3GlPlan(D){const N=Math.min(480,Math.max(24,Math.round(D.T*(D.L?20:30)))),dt=D.T/N,BN=[7,8,12,13],A=[],b=[new Float32Array(K3_Q),new Float32Array(K3_Q)],J=[[],[]],o=[];
  for(let i=0;i<N;i++){u3Pose(D,i*dt+D.T,b,J);A.push(b.map(x=>{const c=new Float32Array(32);BN.forEach((k,m)=>c.set(x.subarray(k*8,k*8+8),m*8));return c}))}
  /* gleiche Mischung wie beim Zeichnen, aus den schon berechneten Haltungen */const hs=u3MixH(D)/dt,M=(i,s)=>{const c=A[i][s],r=new Float32Array(32);for(let e=0;e<5;e++){const x=i+(e-2)*hs,x0=Math.floor(x),f=x-x0;for(const[j,g]of[[x0,1-f],[x0+1,f]]){const a=A[((j%N)+N)%N][s],w=g*U3_MW[e];if(w>0)for(let k=0;k<32;k+=8){const v=a[k]*c[k]+a[k+1]*c[k+1]+a[k+2]*c[k+2]+a[k+3]*c[k+3]<0?-w:w;for(let m=0;m<8;m++)r[k+m]+=a[k+m]*v}}}for(let k=0;k<32;k+=8){const l=1/(Math.hypot(r[k],r[k+1],r[k+2],r[k+3])||1);for(let m=0;m<8;m++)r[k+m]*=l}return r};
  const X=[0,1].map(s=>A.map((_,i)=>M(i,s))),sub=(a,k)=>[a[k],a[k+1],a[k+2],a[k+3]],K=Math.max(2,Math.round(.3/dt)),H=Math.max(1,K>>1);
  /* Hanteln, Flaschen und Bänder je Hand: nur glätten. Stange oder beide Hände an einem Gerät: Griff bleibt fest */const frei=D.front&&D.eq.filter(e=>/^(db|pack|kband|cable)$/.test(e.t)).length===D.hold[0]+D.hold[1]&&D.eq.every(e=>/^(db|pack|kband|cable|wall)$/.test(e.t));
  for(let n=0;n<4;n++){const s=n&1,hand=n<2;const halt=hand&&D.hold[s];if(halt&&!frei){o.push(null);continue}
    const pk=hand?0:16,ck=hand?8:24,G=U3_GL[n>>1],Q0=X[s].map(a=>sub(a,ck)),JP=A.map(a=>u3Ort(a[s],pk>>3,K3_J[G[1]])),P=X[s].map((a,i)=>{let j=[0,0,0];for(let e=0;e<5;e++){const x=Math.round(i+(e-2)*hs);j=va(j,vk(JP[((x%N)+N)%N],U3_MW[e]))}return u3Fest(u3Ort(a,pk>>3,K3_J[G[1]]),j)}),F=hand?X[s].map(a=>qv(sub(a,0),[0,-1,0])):null,
      pt=[[.045,-.02,0],[-.045,-.02,0]].map(v=>va(U3_B,v)),hp=[[0,-.185,0],[.04,-.15,.01],[-.04,-.15,.01]];
    let Q=Q0.map(q=>[...q]);const grenz=()=>{if(halt)return;for(let i=0;i<N;i++){let d=Q[i];
        if(hand){/* Handgelenk knickt höchstens 95° */const h=qv(d,[0,-1,0]),w=Math.acos(u3Cl(vd(h,F[i]),-1,1))/D2;if(w>95){const a=vx(h,F[i]),l=vl(a);if(l>1e-3){const g=(w-95)/2*D2,z=vk(a,Math.sin(g)/l);d=qm([z[0],z[1],z[2],Math.cos(g)],d)}}}
        if(!D.air&&P[i][1]<.24){const m=(hand?-.02:-.025)-P[i][1];for(let e=0;e<4;e++){let a=null;for(const v of hand?hp:pt){const c=qv(d,v);if(!a||c[1]<a[1])a=c}if(a[1]>=m-.001)break;const l=vl(a),y=Math.min(m,l*.9),r=Math.hypot(a[0],a[2]);if(r<1e-3)break;const k=Math.sqrt(l*l-y*y)/r;d=qm(qArc(vk(a,1/l),vk([a[0]*k,y,a[2]*k],1/l)),d)}}
        Q[i]=d}},
      glatt=(von,max)=>{const sp=Q.map((q,i)=>u3Win(q,Q[(i+1)%N])/dt);if(Math.max(...sp)<max)return false;const w=sp.map((_,i)=>{let m=0;for(let k=-K;k<=K;k++)m=Math.max(m,(Math.min(sp[(i+k+2*N)%N],900)-von)/250*Math.min(1,(K+1-Math.abs(k))/(K*.6)));return Math.min(1,Math.max(0,m))});
        let L=[];for(let i=-2*H;i<N+2*H;i++){let q=Q[(i+2*N)%N];const a=L[L.length-1];if(a&&a[0]*q[0]+a[1]*q[1]+a[2]*q[2]+a[3]*q[3]<0)q=q.map(v=>-v);L.push(q)}
        for(let z=0;z<2;z++){const R=L;L=R.map((_,i)=>{const r=[0,0,0,0];for(let k=-H;k<=H;k++){const q=R[Math.min(R.length-1,Math.max(0,i+k))];for(let e=0;e<4;e++)r[e]+=q[e]}return qn(r)})}
        Q=Q.map((q,i)=>w[i]>0?qNl(q,L[i+2*H],w[i]):q);return true};
    grenz();for(let z=0;z<5&&glatt(200,320);z++)grenz();
    /* nur dort eingreifen, wo sich etwas geändert hat, mit weichem Rand */const ab=Q.map((q,i)=>u3Win(q,Q0[i])>.5),E=4;if(!ab.some(Boolean)){o.push(null);continue}
    o.push({q:Q,w:ab.map((_,i)=>{let m=0;for(let k=-E-3;k<=E+3;k++)if(ab[(i+k+2*N)%N])m=Math.max(m,Math.min(1,(E+4-Math.abs(k))/E));return m})})}
  D.gl={N,dt,o}}
function u3Glatt(D,t,Z,M){if(!D.gl)u3GlPlan(D);const G=D.gl,x=((t/G.dt)%G.N+G.N)%G.N,i=Math.floor(x)%G.N,j=(i+1)%G.N,f=x-Math.floor(x);
  for(let n=0;n<4;n++){const s=n&1,o=G.o[n];if(n<2&&D.hold[s]&&!o)continue;const w=o?o.w[i]*(1-f)+o.w[j]*f:0,b=Z.b[s],c=M.b[s],[pb,cb,li]=U3_GL[n>>1],Q=(y,k)=>Array.from(y.subarray(k*8,k*8+4)),h=Q(b,cb),g=w>0?qNl(h,qNl(o.q[i],o.q[j],f),w):h,J0=Z.J[s][cb],P=u3Fest(u3Ort(b,pb,K3_J[cb]),J0),pc=u3Ort(c,cb,K3_J[cb]),R=qm(g,u3Cj(Q(c,cb))),d=qm(g,u3Cj(h));
    /* alles hinter dem Gelenk bleibt fest daran, auch zwischen zwei Haltungen: sonst zerknittern Finger bei schnellen Drehungen */
    for(const k of li){const a=k*8,q=qm(R,Q(c,k)),v=va(P,qv(R,vs(u3Ort(c,k,[0,0,0]),pc))),e=qm([v[0],v[1],v[2],0],q);for(let m=0;m<4;m++){b[a+m]=q[m];b[a+4+m]=e[m]/2}const p=Z.J[s][k];if(p&&k!==cb)Z.J[s][k]=va(P,qv(d,vs(p,J0)))}Z.J[s][cb]=P;
    if(n>1&&!D.air&&P[1]<.26){/* Zehen biegen sich am Boden hoch, statt hineinzustechen */const B=u3Ort(b,13,K3_J[14]),q=Q(b,14),lo=a=>{const z=qm(q,qX(-a));return B[1]+Math.min(qv(z,[0,-.016,.085])[1],qv(z,[0,.035,.07])[1])};if(lo(0)<-.02){let a=95,z=0;if(lo(95)>-.02)for(let e=0;e<6;e++){const m=(a+z)/2;if(lo(m)>-.02)a=m;else z=m}const y=qm(q,qX(-a)),v=vs(B,qv(y,K3_J[14])),e=qm([v[0],v[1],v[2],0],y);for(let m=0;m<4;m++){b[112+m]=y[m];b[116+m]=e[m]/2}}}
    if(n<2&&w>0){/* Unterarm dreht mit */const u=qm(Q(b,7),u3Cj(BW_C.fa)),r=qm(u3Cj(u),qm(g,u3Cj(BW_C.ha))),l=Math.hypot(r[1],r[3]);if(l>.02){const q=qm(qm(u,[0,r[1]/l,0,r[3]/l]),BW_C.fa),e=qm([...vs(P,qv(q,K3_J[8])),0],q),y=q[0]*b[128]+q[1]*b[129]+q[2]*b[130]+q[3]*b[131]<0?-1:1;for(let m=0;m<4;m++){b[128+m]=q[m]*y;b[132+m]=e[m]/2*y}}const gp=va(P,qv(d,vs([Z.gr[s][0]*(s?-1:1),Z.gr[s][1],Z.gr[s][2]],J0)));Z.gr[s]=[gp[0]*(s?-1:1),gp[1],gp[2]];for(const k of["q8","f8"])if(Z.J[s][k])Z.J[s][k]=qm(d,Z.J[s][k])}}
  return Z}
/* Bein: Fußballen als Ziel, Knie in die Richtung der Zeichnung */
function u3Leg(D,F,S,s,fx,P11,q0,pp,H){const X=D.X,fy=(X.fy!=null?X.fy:7),m=s?-1:1;const fq=qX(S.foot),c=D.front?0:2;const Kn=va(P11,vk(S.t,U3_TH)),An=va(Kn,vk(S.s,U3_SH));let B=va(An,qv(fq,U3_B));
  if(!D.front)B[0]=X.fw!=null?X.fw:.118;if(fx){const t=[...B];t[c]=fx.x;t[1]=fx.y;if(D.front&&X.fw!=null)t[0]=X.fw;B=va(vk(B,1-fx.w),vk(t,fx.w))}if(!D.air){B[1]=Math.max(B[1],.014);/* Knien: der Spann liegt auf, nicht darunter */const ay=B[1]-qv(fq,U3_B)[1];if(ay<.042)B[1]+=.042-ay}
  /* hängt der Körper an Händen oder Schulter, rutscht ein gestrecktes Bein nach außen, statt einzuknicken */if(!D.front&&!D.air&&X.an===5){const v=vs(va(An,qv(fq,U3_B)),P11),y=B[1]-P11[1],k=Math.min(1,Math.max(0,(vd(S.t,S.s)-.86)/.08))*Math.min(1,Math.max(0,(B[1]-(P11[1]+v[1])-.005)/.03))*Math.min(1,Math.abs(v[2])/.12)*(1-(fx?fx.w:0));if(k>0){const l=Math.hypot(v[1],v[2]),z=Math.sign(v[2])*Math.sqrt(Math.max(0,l*l-y*y));B[2]+=(P11[2]+z-B[2])*k}}
  const flat=!D.air&&S.foot>8?Math.min(1,Math.max(0,(.16-B[1])/.05))*Math.min(1,Math.max(0,(112-S.foot)/20)):0;/* Zehen bleiben am Boden, wenn die Ferse hochgeht */const box=fx&&S.foot>8&&S.foot<120?fx.w:0;const tp=S.foot*(1-Math.max(flat,box));
  const fd=Math.abs(S.foot)>60?.3:1;const yq=qY(fy*fd);/* Knie: Ausschlag aus der Zeichnung, dazu leicht in Fußrichtung */const dl=vs(An,P11),n=vn(dl),e=vs(Kn,P11),dv=vs(e,vk(n,vd(e,n)));const hf=vn(vx(n,qv(q0,[1,0,0])));/* Vorderseite des Beins, gleich wie weit die Hüfte beugt *//* fast gestreckte Knie beugen nie nach hinten */const bk=Math.min(0,vd(dv,hf))*Math.min(1,Math.max(0,(.2-vl(dv))/.08)),dw=vs(dv,vk(hf,bk));const k=va(vk(dw,1/U3_TH),va(vk(hf,.08),[X.kx!=null?X.kx:.10*Math.min(1,vl(dv)*4),0,0]));
  const kv=vn(k);let f0=qm(yq,fq),t0=qm(yq,qX(tp)),An0=vs(B,qv(f0,U3_B)),kn=D.air||D.front?kv:u3Hoch(P11,An0,U3_TH,U3_SH,kv,.05);
  /* Der Knöchel bleibt, wo er ist. Steht der Fuß, bleibt er stehen; sonst dreht er nur so weit, wie ein Sprunggelenk kann */
  const[a1,a2,an]=bwIK(P11,An0,U3_TH,U3_SH,kn),R01=(v,a,z)=>Math.min(1,Math.max(0,(v-a)/(z-a))),fl=D.air?0:R01(B[1],.10,.055)*R01(S.foot,-52,-38)*R01(S.foot,90,74)*(D.front?R01(-a2[1],.35,.6):1);/* 1 = Fuß steht, fließender Übergang beim Abheben */
  if(fl>0&&!D.front){/* weit vorgelehntes, fast gestrecktes Bein (Krieger): Bein und Fuß nach außen gedreht, Ferse unten */const v=qv(u3Cj(f0),a2),o=fl*R01(S.foot,20,8)*Math.min(48,Math.max(0,Math.atan2(-v[2],-v[1])/D2-34)*3)*R01(vl(dv),.13,.06);if(o>0){const y=qY(o);f0=qm(y,f0);t0=qm(y,t0);kn=qv(y,kn)}}
  /* von vorn gezeichnet gehen die Knie zur Seite: bei hängendem Unterschenkel zählt dann die Blickrichtung */const fS=qF(a2,vx(a2,vx(an,a1))),vf=D.front?R01(-a2[1],.45,.7):0,ft=u3Fg(vf>0?qNl(fS,qF(a2,[0,0,1]),vf):fS,f0),set=w=>{const f=w<=0?f0:w<1?qNl(f0,ft,w):ft,b=va(An0,qv(f,U3_B));let t=qm(f,qm(u3Cj(f0),t0));if(box)t=qNl(t,t0,box);let lo=b[1]-.02;for(const[q,v]of[[f,[.045,-.02,0]],[f,[-.045,-.02,0]],[t,[0,-.016,.085]],[t,[0,.035,.07]]])lo=Math.min(lo,b[1]+qv(q,v)[1]);return{f,b,t,k:kn,lo}};
  /* nicht in den Boden: dann dreht der Fuß nur so weit, wie Platz ist */let o=set(1-fl);if(!D.air&&fl<1&&o.lo<-.012){const m=Math.min(-.012,set(0).lo);let a=0,z=1-fl;for(let i=0;i<6;i++){const w=(a+z)/2,q=set(w);if(q.lo<m-.001)z=w;else a=w}o=set(a)}return o}
const qNl=(a,b,t)=>{const s=a[0]*b[0]+a[1]*b[1]+a[2]*b[2]+a[3]*b[3]<0?-1:1,q=[0,1,2,3].map(i=>a[i]*(1-t)*s+b[i]*t),l=Math.hypot(...q)||1;return q.map(v=>v/l)};
/* Beugerichtung k so um die Achse a→z drehen, dass das Gelenk dazwischen über dem Boden bleibt (r1, r2 = Längen) */
function u3Hoch(a,z,r1,r2,k,min){const d=vs(z,a),l=Math.min(vl(d),r1+r2-1e-4)||1e-4,n=vn(d),c=(r1*r1-r2*r2+l*l)/(2*l),r=Math.sqrt(Math.max(0,r1*r1-c*c));let u=vs(k,vk(n,vd(k,n)));if(r<.02||vl(u)<1e-4)return k;u=vn(u);const y0=a[1]+n[1]*c;if(y0+r*u[1]>=min)return k;const v=vx(n,u),o=v[0]>=0?1:-1;let bq=u;for(let w=.04;w<3.1;w+=.04){const q=va(vk(u,Math.cos(w)),vk(v,o*Math.sin(w)));if(y0+r*q[1]>=min)return q;if(q[1]>bq[1])bq=q}return bq}
/* Arm: Griffpunkt als Ziel. Liefert Drehungen für Oberarm, Unterarm und Hand */
function u3Arm(D,Z,F,S,s,fx,pp,dr){const X=D.X,c=D.front?0:2,hold=D.hold[s],hips=(Array.isArray(D.hips)?D.hips[s]:D.hips)&&!(X.gwf&&s===(D.near?0:1));const A={gr:hold||D.back?1:X.gr!=null?X.gr:u3Fist(D)?.97:.26,miss:0};
  if(D.front){/* Arm über den Kopf: nicht weiter hinüber, als die Schulter kann */const a=F.rl*D2*(s?-1:1),o=[Math.cos(a),-Math.sin(a)],h=[Math.sin(a),Math.cos(a)],x=S.u[0]*o[0]+S.u[1]*o[1],y=S.u[0]*h[0]+S.u[1]*h[1];A.cl=(v,g)=>{const x=v[0]*o[0]+v[1]*o[1],y=v[0]*h[0]+v[1]*h[1];if(y<0||x>-g)return v;return[v[0]+(-g-x)*o[0],v[1]+(-g-x)*o[1],v[2]]};if(y>0&&x<-.2)S={...S,u:vn(A.cl(S.u,.2))}}
  const t2=qv(qm(qX(pp[BW_I.pt]),qX(pp[BW_I.lf]+pp[BW_I.tf])),[0,-1,0]),ud=S.u;const el=Math.acos(Math.max(-1,Math.min(1,vd(ud,t2))))/D2;A.e=el;A.a=Math.abs(ud[0])>.5?85:vd(ud,[0,-t2[2],t2[1]])<0?8:150;A.pr=(el>60&&el<130&&!D.front?6:0);
  const palm=!hold&&!D.back&&!hips&&(fx&&fx.y<1.3&&X.palm!==0||X.palm);let pw=palm?1:0;const wa=!D.front&&D.eq.find(e=>e.t==="wall"),wd=wa&&Math.abs(S.hand[0]*D.mx-wa.x)<12?Math.sign(wa.x*D.mx-F.hip[0]):0;A.wall=wd;const pd=wd?[.05,1,0]:X.pd||(D.front?[.2,0,1]:[.1,-.02,1]),pn=wd<0?[1,0,0]:[-1,0,0];if(wd)pw=1;
  A.f=(P6,q2)=>{let E=va(P6,vk(ud,U3_UA)),T=va(E,vk(S.f,U3_FA));const gw=X.gwf!=null&&s===(D.near?0:1)?X.gwf:X.gw!=null?X.gw:D.front?null:hold?D.eq.some(e=>e.t==="plate"||e.t==="ezbar"||e.t==="bar"||e.t==="rackbar")?.27:.215:palm?.235:.225;
    let L2=U3_FA,pole,g=X.g||(hold?(D.under?"s":D.eq.some(e=>["plate","bar","rackbar","ezbar","abwheel","dipbars"].includes(e.t))?"p":"n"):"n");
    if(D.back){T=va(P6,qv(q2,[X.gw!=null?X.gw-.185:.13,-.01,-.11]));E=va(P6,qv(q2,[.12,-.2,-.06]));g="b"}
    else if(hips){T=va(vs(P6,[0,0,0]),qv(q2,[-.035,-.35,.02]));E=va(P6,qv(q2,[.2,-.12,-.12]));g="h"}
    else if(X.brust){T=va(P6,qv(q2,[-.09,-.09,.135]));E=va(P6,qv(q2,[.13,-.2,.03]));g="c"}
    else{if(gw!=null){const dx=gw-P6[0],r=vs(T,P6);r[0]=0;const k=Math.sqrt(Math.max(.1,1-dx*dx/((U3_UA+U3_FA)**2)));T=va(P6,[dx,r[1]*k,r[2]*k])}
      if(dr){/* Hände drehen mit dem Rumpf mit */const ax=qv(qX(90-F.tor),[0,1,0]),q=qa(ax[0],ax[1],ax[2],dr),ms=[0,P6[1],P6[2]],m0=[.1849,0,0],f=v=>va(ms,qv(q,va(m0,v)));const b=vs(T,P6);T=va([0,P6[1],P6[2]],qv(q,va([.1849,0,0],b)));E=va([0,P6[1],P6[2]],qv(q,va([.1849,0,0],vs(E,P6))))}
      if(X.ho)T=va(T,X.ho);const rk=Math.min(1,(54-Math.abs(F.rl))/12);if(D.front&&!fx&&rk>0){/* vor dem Körper, nicht darin */const y=qv(qZ(F.rl),vs(T,Z.Hi))[1],k=Math.min(1,Math.max(0,(.235-T[0])/.06))*Math.min(1,Math.max(0,(y+.30)/.1))*Math.min(1,Math.max(0,(.62-y)/.12)),bh=Math.min(1,Math.max(0,(S.u[1]-.55)/.2))*Math.min(1,Math.max(0,(-.1-S.f[1])/.2)),zv=P6[2]+(X.vz||.215),zh=P6[2]-.11;T[2]+=rk*(Math.max(0,zv-T[2])*k*(1-bh)+Math.min(0,zh-T[2])*bh);const x0=T[0],z0=T[2];const lo=X.gw||.045;if(T[0]<lo)T[0]=T[0]<-.06?T[0]:lo-(lo-T[0])*((lo-T[0])/(lo+.06));if(T[0]<0&&s)T[2]+=.06*Math.min(1,-T[0]/.05);T[0]=x0+(T[0]-x0)*rk;T[2]=z0+(T[2]-z0)*rk}if(fx){const q=[...T];q[c]=fx.x;q[1]=fx.y;if(D.front&&gw!=null)q[0]=gw;T=va(vk(T,1-fx.w),vk(q,fx.w))}}
    if(A.cl){const v=vs(T,P6),l=vl(v);T=va(P6,A.cl(v,.3*l))}
    /* Hand am Kopf */let kw=0,kq=null;if(S.kopf&&!hold&&!D.back&&!hips&&!palm&&!u3Fist(D)&&X.kopf!==0){kw=Math.min(1,Math.max(0,((X.kopf||17)-S.kopf[2])/4));if(kw){const B=Z.bb[s],J4=Z.JJ[s][4],q4=[B[32],B[33],B[34],B[35]],lim=(v,a,b)=>Math.min(b,Math.max(a,v*U3_K)),z=lim(S.kopf[0],-.10,.11),y=lim(S.kopf[1],-.09,.13);const la=Math.max(.045,.112*Math.sqrt(Math.max(0,1-(z/.135)**2-(Math.max(0,y-.04)/.16)**2))),t=va(J4,qv(q4,[la,.075+y,.015+z]));T=va(vk(T,1-kw),vk(t,kw));const w=qv(q4,vn([-la,0,-z])),d=vn(qv(q4,[-.35,.45,z>.03?.1:-.8]));kq=qF(d,vn(vx(w,d)))}}
    /* in der Zeichnung liegt die Hand auf, hier noch ohne festen Punkt: bis auf den Boden führen */if(!wd&&!fx&&!hold&&!D.front&&!D.back&&!hips&&!D.air){const b=D.sup(S.hand,18),g=Math.min(1,Math.max(0,(9-(S.hand[1]-D.fl)+b/U3_K)/4));if(g){T[1]+=(b+.044-T[1])*g;A.gb=g}}
    /* Hand nahe am Boden: flach auflegen */if(!wd&&!hold&&!D.back&&!hips&&!palm&&!D.air&&X.palm!==0){const b=D.sup([T[c]/U3_K,0],1e3);pw=Math.min(1,Math.max(0,(.24-(T[1]-b))/.14));if(pw){L2+=(.263-L2)*pw;T[1]=Math.max(T[1],b+.044)}}if(pw)A.gr+=(-.06-A.gr)*Math.min(1,Math.max(0,(pw-.55)/.4));
    /* Unterarm liegt auf */const ue=X.ue!==0&&palm&&!D.front&&Math.abs(S.f[1])<.35&&(S.elb-D.fl)<9&&!D.air;const us=!!X.stuetz&&D.front&&!hold&&!D.air&&S.u[1]<-.6&&Math.abs(S.f[1])<.6&&P6[1]<.5;A.el=ue||us;if(us){L2=.263;T=va(E,vk(vn([S.f[0],0,.35]),L2));T[1]=.045;A.miss=0}if(ue){L2=.263;T=va(E,vn([-.25,0,S.f[2]]).map(v=>v*L2));T[1]=.045;A.miss=0}
    if(palm&&!ue&&!us){L2=.263;if(!fx)T=va(E,vk(S.f,L2));else if(!D.air)T[1]=Math.max(T[1],.044)}
    const ln=vn(vs(T,P6)),e=vs(E,P6),dv=vs(e,vk(ln,vd(e,ln)));pole=va(vk(dv,1/U3_UA),[X.fl!=null?X.fl:D.front||ue?0:.22,0,0]);/* Seitlage: der untere Arm liegt auf dem Boden, Ellbogen nach vorn */if(D.front&&!D.air&&!hold&&!us&&Math.abs(F.rl)>46&&P6[1]<.40){T[1]=Math.max(T[1],.05);const w=Math.min(1,(Math.abs(F.rl)-46)/8)*Math.min(1,(.40-P6[1])/.06);pole=va(vk(pole,1-w),[0,.25*w,w])}if(us)pole=vk(ud,1);{const w=Math.min(1,(.035-vl(dv))/.025);if(w>0)pole=va(pole,vk(qv(q2,[.3,0,-1]),.12*w))}
    if(!D.air&&!hold)pole=u3Hoch(P6,T,U3_UA,L2,pole,.045);let tg=T,r;const d0=vl(vs(T,P6));A.miss=ue||us?0:Math.max(0,d0-(U3_UA+L2)*.9985);A.dir=ln;A.d0=d0;
    for(let i=0;i<(hold||D.back?3:1);i++){const[d1,d2,n]=bwIK(P6,tg,U3_UA,g==="h"||g==="c"?.263:L2,pole);const fv=vk(n,-1),f6=qF(d1,fv),f7=qF(d2,fv);let f8;
      /* Zeigt der Unterarm auf der Unterlage in die Gegenrichtung (Arme über dem Kopf, Hände hinten an der Wand), liegt die Hand in seiner Richtung, nicht umgeknickt */let pe=pd;if(!X.pd){const h=wd?[d2[0],d2[1],0]:[d2[0],0,d2[2]],l=vl(h),c=vd(h,pd)/(l*vl(pd)||1),k=Math.min(1,Math.max(0,(l-.6)/.2))*Math.min(1,Math.max(0,(.25-c)/.45));if(k>0)pe=vn(va(vk(pd,(1-k)*.999),vk(h,k/l)))}
      if(palm){f8=qF(pe,pn)}else if(g==="c")f8=qF(vn(qv(q2,[-.9,.35,.05])),vn(qv(q2,[.3,.9,.1])));else if(g==="h")f8=qF(vn(qv(q2,[-.25,-.35,.9])),vn(qv(q2,[.1,.9,.3])));
      else{const q=g==="p"||g==="b"?[-1,0,0]:g==="s"?[1,0,0]:vx([1,0,0],vk(d2,-1));let w=q;if(X.gd)w=qv(q2,X.gd);const dh=D.wr?qv(qa(1,0,0,D.wr),d2):d2;f8=qF(dh,w);if(kq)f8=qNl(f8,kq,kw);if(pw)f8=qNl(f8,qF(pe,pn),pw)}
      r=[f6,f7,f8];if(hold||D.back){const el_=va(P6,vk(d1,U3_UA)),wr=va(el_,vk(d2,.2625)),gp=va(wr,qv(qm(f8,BW_C.ha),U3_G));const er=vs(T,gp);if(A.miss<.01&&i<2)tg=va(tg,er)}
      if(i===(hold||D.back?2:0)){/* Verdrehung zwischen Unterarm und Hand: was über das Maß geht, macht der ganze Arm aus der Schulter mit */const pg=Math.min(1,Math.max(0,(pw-.3)/.4)),dr_=u3Tw(r[1],r[2]),x=Math.max(0,Math.abs(dr_)-65)*Math.min(1,(180-Math.abs(dr_))/25);if(x>1){const st=Math.min(1,Math.max(0,(vd(d1,d2)-.35)/.6)),w=-Math.sign(dr_)*Math.min(x,150*st*(1-.6*Math.max(0,ln[1])))*(hold||D.back?1:pg)*D2,ax=vn(vs(va(P6,va(vk(d1,U3_UA),vk(d2,L2))),P6));let p2=qv(qa(ax[0],ax[1],ax[2],w/D2),n);if(!D.air&&!hold)p2=u3Hoch(P6,tg,U3_UA,L2,p2,.045);const[e1,e2,m]=bwIK(P6,tg,U3_UA,g==="h"||g==="c"?.263:L2,p2);const fw=vk(m,-1);r[0]=qF(e1,fw);r[1]=qF(e2,fw)}
        if(!hold&&!D.back){r[2]=pg<1?qNl(u3Hg(r[1],r[2]),r[2],pg):r[2];/* Fingerspitzen nie im Boden */if(!D.air){const hd=qv(r[2],[0,-1,0]),hy=P6[1]+qv(r[0],[0,-U3_UA,0])[1]+qv(r[1],[0,-.2625,0])[1],m=Math.max(-.999,(.022-hy)/.185);if(hd[1]<m&&m<.6){const l=Math.hypot(hd[0],hd[2])||1e-3,w=Math.sqrt(1-m*m)/l;r[2]=qm(qArc(hd,[hd[0]*w,m,hd[2]*w]),r[2])}}}}}
    pp[BW_I["gr"+(s?"2":"1")]]=A.gr;return r};return A}
const u3Cj=q=>[-q[0],-q[1],-q[2],q[3]],u3Cl=(v,a,b)=>Math.min(b,Math.max(a,v)),u3Wp=a=>((a+540)%360+360)%360-180;
/* Drehung der Hand um die Achse des Unterarms in Grad: 0 = Daumen zur Ellenbeuge, + nach außen */
function u3Tw(f7,f8){const q=qm(u3Cj(f7),f8);return u3Wp(2*Math.atan2(q[1],q[3])/D2)}
/* Handgelenk: beugen bis 65°, strecken bis 70°, seitlich 30°/22°, drehen bis 85°. Liegt die Hand flach auf, gilt stattdessen die Fläche */
function u3Hg(f7,f8){let q=qm(u3Cj(f7),f8);const v=qv(u3Cj(q),[0,-1,0]),b=Math.atan2(v[0],-v[1])/D2,a=Math.asin(u3Cl(v[2],-1,1))/D2,b2=u3Cl(b,-70,65),a2=u3Cl(a,-30,22);if(a2!==a||b2!==b){const c=Math.cos(a2*D2),z=[Math.sin(b2*D2)*c,-Math.cos(b2*D2)*c,Math.sin(a2*D2)];q=qm(q,u3Cj(qArc(v,z)))}
  const t=u3Wp(2*Math.atan2(q[1],q[3])/D2),t2=Math.abs(t)>140?Math.sign(t)*85*(180-Math.abs(t))/40:u3Cl(t,-85,85);/* halb herum gibt es keine richtige Seite: dort fließend wechseln statt umspringen */if(t2!==t)q=qm(qY(t2-t),q);return qm(f7,q)}
/* Sprunggelenk: Fuß bleibt zum Schienbein in den Grenzen eines echten Gelenks (anziehen 30°, im Stand 42°, strecken 88°, drehen 28°, kippen 20°) */
function u3Fg(fS,f){const q=qm(u3Cj(fS),f),z=qv(q,[0,0,1]);let p=Math.atan2(z[1],z[2])/D2;if(p>110)p-=360;const y=Math.asin(u3Cl(z[0],-1,1))/D2;/* was nach Beugen und Drehen übrig bleibt, ist Kippen */const R=qm(u3Cj(qm(qX(-p),qY(y))),q),r=u3Wp(2*Math.atan2(R[2],R[3])/D2);return qm(fS,qm(qm(qX(-u3Cl(p,-85,30)),qY(u3Cl(y,-28,28))),qZ(Math.abs(r)>100?0:u3Cl(r,-20,20))))}

/* ---- Geräte ---- einfache Formen, je Bild neu aufgebaut (wenige Dreiecke). Farbe r g b, m = 1 Metall, 0 matt */
const U3_C={st:[.62,.65,.69,1],dk:[.20,.21,.24,.4],gu:[.15,.16,.18,.2],po:[.16,.17,.19,.2],ho:[.46,.33,.22,.1],wa:[.30,.34,.38,0],se:[.72,.28,.18,0],gold:[.86,.64,.22,1],wr:[.80,.80,.78,0]};
class U3Net{constructor(){this.a=[]}
  tri(a,b,c,na,nb,nc,k){for(const[p,n]of[[a,na],[b,nb],[c,nc]])this.a.push(p[0],p[1],p[2],n[0],n[1],n[2],k[0],k[1],k[2],k[3])}
  /* Drehkörper von a nach b; P = [Radius, Anteil 0…1] */
  rev(a,b,P,k,n=16){const d=vs(b,a),l=vl(d)||1e-4,z=vk(d,1/l),x=vn(Math.abs(z[1])<.9?vx(z,[0,1,0]):vx(z,[1,0,0])),y=vx(z,x);for(let i=0;i<P.length-1;i++){const[r0,t0]=P[i],[r1,t1]=P[i+1],dl=Math.hypot(r1-r0,(t1-t0)*l)||1,nr=(t1-t0)*l/dl,nz=-(r1-r0)/dl;let v=null;for(let j=0;j<=n;j++){const w=j/n*2*Math.PI,q=va(vk(x,Math.cos(w)),vk(y,Math.sin(w))),N=va(vk(q,nr),vk(z,nz)),A=va(va(a,vk(z,t0*l)),vk(q,r0)),B=va(va(a,vk(z,t1*l)),vk(q,r1));if(v){this.tri(v[0],A,v[1],v[2],N,v[2],k);this.tri(v[1],A,B,v[2],N,N,k)}v=[A,B,N]}}}
  cyl(a,b,r,k,n=14){this.rev(a,b,[[0,0],[r,0],[r,1],[0,1]],k,n)}
  ball(c,r,k,n=18){const m=n/2,P=(i,j)=>{const a=i/n*2*Math.PI,b=j/m*Math.PI;const N=[Math.sin(b)*Math.cos(a),Math.cos(b),Math.sin(b)*Math.sin(a)];return[va(c,vk(N,r)),N]};for(let j=0;j<m;j++)for(let i=0;i<n;i++){const A=P(i,j),B=P(i+1,j),C=P(i,j+1),E=P(i+1,j+1);this.tri(A[0],B[0],C[0],A[1],B[1],C[1],k);this.tri(C[0],B[0],E[0],C[1],B[1],E[1],k)}}
  /* Kasten: Mitte, halbe Maße, Achsen x y z */
  box(c,h,k,q){const ax=[[1,0,0],[0,1,0],[0,0,1]].map(v=>q?qv(q,v):v);for(let i=0;i<3;i++)for(const s of[1,-1]){const n=vk(ax[i],s),u=vk(ax[(i+1)%3],h[(i+1)%3]),v=vk(ax[(i+2)%3],h[(i+2)%3]),m=va(c,vk(n,h[i])),p=(a,b)=>va(m,va(vk(u,a),vk(v,b)));const A=p(-1,-1),B=p(1,-1),C=p(1,1),E=p(-1,1);this.tri(A,B,C,n,n,n,k);this.tri(A,C,E,n,n,n,k)}}
  /* Ring um Mitte c, Achse z */
  ring(c,ax,R,r,k,n=22,m=8){const z=vn(ax),x=vn(Math.abs(z[1])<.9?vx(z,[0,1,0]):vx(z,[1,0,0])),y=vx(z,x);const P=(i,j)=>{const a=i/n*2*Math.PI,b=j/m*2*Math.PI,d=va(vk(x,Math.cos(a)),vk(y,Math.sin(a))),N=va(vk(d,Math.cos(b)),vk(z,Math.sin(b)));return[va(va(c,vk(d,R)),vk(N,r)),N]};for(let i=0;i<n;i++)for(let j=0;j<m;j++){const a=P(i,j),b=P(i+1,j),e=P(i,j+1),f=P(i+1,j+1);this.tri(a[0],b[0],e[0],a[1],b[1],e[1],k);this.tri(e[0],b[0],f[0],e[1],b[1],f[1],k)}}
  /* Schlauch durch Punkte */
  tube(p,r,k,n=7){for(let i=0;i<p.length-1;i++)this.rev(p[i],p[i+1],[[r,0],[r,1]],k,n);for(let i=1;i<p.length-1;i++)this.ball(p[i],r,k,8)}}
const u3Hex=(v,m=0)=>{const x=/^#([0-9a-f]{6})/i.exec(v||"");const n=x?parseInt(x[1],16):0x3ee6ff;return[(n>>16&255)/255*.9,(n>>8&255)/255*.9,(n&255)/255*.9,m]};
/* Zeichnungspunkt → Raum, hx = seitliche Lage */
const u3Pt=(D,p,hx=0,dx=0,dy=0)=>D.front?[p[0]*U3_K+dx,(p[1]-D.fl)*U3_K+dy,hx]:[hx,(p[1]-D.fl)*U3_K+dy,p[0]*D.mx*U3_K+dx];
/* feste Geräte rücken dorthin, wo die 3D-Figur sie berührt (Arme und Rumpf sind kürzer als in der Zeichnung) */
function u3Fix(D,e){const X=D.X,W=D.W;let x0,x1,y;if(e.t==="box"||e.t==="chairback"||e.t==="table"){const b=e.t==="box"?e:e.t==="table"?{x:e.x0,w:e.x1-e.x0,y:e.y}:D.eq.find(q=>q.t==="box")||e;x0=b.x;x1=b.x+(b.w||10);y=b.y}else if(e.x!=null){x0=x1=e.x;y=null}else if(e.from){x0=x1=e.from[0];y=e.from[1]}else if(e.at&&typeof e.at!=="string"){x0=x1=e.at[0];y=e.at[1]}else return[0,0];
  if(X.ex!=null&&e.t!=="band"&&e.t!=="cable")return[X.ex,X.ey||0];let best=null,bd=7;
  for(let i=0;i<U3_N;i+=4){const F=D.Q[i];for(let j=0;j<6;j++){const p=j<2?[F.S[j].toe,F.S[j].ank]:j<4?[F.S[j-2].hand]:j===4?[F.hip]:[F.sh];for(const q of p){const px=q[0]*D.mx,dx=Math.max(0,x0-px,px-x1),dy=y==null?0:j<4?Math.abs(q[1]-y):Math.max(0,Math.abs(q[1]-y-9)-4);const d=Math.hypot(dx,dy*1.3)+(j>3?1.5:0)+(D.W[j][i]?0:3);if(d<bd){bd=d;best=[j,i]}}}}
  if(!best)return[0,0];const[j,i]=best,F=D.Q[i],c=D.front?0:2;if(j<4)return D.W[j][i]?[D.P[i]===j?D.H[j][i][0]:D.H[j][i][0],D.hold[j-2]?D.H[j][i][1]:0]:[u3M(D,j)*D.R[i][0]+u3Rel(D,F,j)[0]-u3Tgt(D,F,j)[0],0];
  const a=u3Tgt(D,F,j),b=u3Rel(D,F,j);return[D.R[i][0]+b[0]-a[0],D.R[i][1]+b[1]-a[1]]}
/* Hantelscheiben auf einer Achse: c Mitte, u Richtung, hl = halbe Stangenlänge */
function u3Bar(G,c,u,D,e,o={}){const gold=ANW.bb&&ANW.gold,k=gold?U3_C.gold:U3_C.st,hl=o.hl||.98,in_=o.in||.66;const P=(t)=>va(c,vk(u,t));if(!o.bend)G.cyl(P(-in_),P(in_),.0135,k);else G.tube([P(-in_),P(-.19),va(P(-.11),[0,.03,.02]),va(P(-.04),[0,-.01,0]),va(P(.04),[0,-.01,0]),va(P(.11),[0,.03,.02]),P(.19),P(in_)],.0135,k);
  const pl=ANW.bb&&ANW.plates&&ANW.plates.length?ANW.plates:ANW.bb?[]:[e.r&&e.r<15?10:20];for(const s of[1,-1]){G.cyl(P(s*in_),P(s*(in_+.02)),.030,k);G.cyl(P(s*in_),P(s*hl),.023,k);let t=in_+.022;for(const kg of pl.slice(0,5)){const r=kg>=20?.215:kg>=15?.19:kg>=10?.16:kg>=5?.125:.095,w=kg>=20?.045:kg>=10?.036:.026,col=u3Hex(CSS["--p"+(kg>=25?25:kg>=20?20:kg>=15?15:kg>=10?10:5)]||CSS["--p20"]);
      G.rev(P(s*t),P(s*(t+w)),[[.024,0],[r*.34,0],[r*.36,.16],[r*.86,.16],[r*.9,0],[r*.97,0],[r,.12],[r,.88],[r*.97,1],[r*.9,1],[r*.86,.84],[r*.36,.84],[r*.34,1],[.024,1]],[col[0]*.8,col[1]*.8,col[2]*.8,.22],26);t+=w+.003}}}
function u3Db(G,c,ax,kg){const q=Math.min(1.35,Math.max(.62,Math.cbrt((kg||10)/12))),r=.049*q,w=.060*q,g=.062;const P=t=>va(c,vk(ax,t));G.cyl(P(-g),P(g),.0135,U3_C.st);for(const s of[1,-1])G.rev(P(s*g),P(s*(g+w)),[[.016,0],[r*.84,0],[r,.14],[r,.86],[r*.84,1],[r*.42,1],[r*.40,.95],[0,.95]],U3_C.po,22)}
/* alle Geräte eines Bildes. G = null: nur die Außenpunkte für den Ausschnitt */
function u3Gear(D,Z,G){const out=[],X=D.X,N=G||{tri(){},rev(){},cyl(){},ball(){},box(){},ring(){},tube(){}};const[g0,g1]=Z.gr,nr=D.near?1:0,gn=Z.gr[nr],gf=Z.gr[1-nr],mid=vk(va(g0,g1),.5),y0=0,J=Z.J;const ac=CSS["--accent"];const inc=(p,w=.05)=>out.push([p[0],p[1],p[2],w]);
  const side=a=>D.front?(a==="handL"?1:0):a==="hand2"?1-nr:nr,at=a=>Z.gr[side(a)],ja=(a)=>{const s=D.front?(/L$/.test(a)?1:0):/2$/.test(a)?1-nr:nr,k=a.startsWith("ank")?13:a.startsWith("knee")?12:a.startsWith("elb")?7:a.startsWith("toe")?14:8;const p=J[s][k];return[p[0]*(s?-1:1),p[1],p[2]]};
  const hax=s=>{const v=qv(J[s].f8,[0,0,1]);return[v[0]*(s?-1:1),v[1],v[2]]},hdn=s=>{const v=qv(J[s].f8,[0,-1,0]);return[v[0]*(s?-1:1),v[1],v[2]]};const c=D.front?0:2;
  const band=(a,b,w=.011,col=U3_C.se)=>N.tube([a,b],w,col,6);const back=s=>(D.front?1:1);
  D.eq.forEach((e,ei)=>{const[fx,fy]=D.fix[ei],two=typeof e.at!=="string"||e.at==="hand";
    switch(e.t){
      case"plate":{if(e.at==="hand"){if(!e.ax&&!ANW.bb){/* einzelne Scheibe in beiden Händen */const a=vn(vs(g0,g1)),w=.022,u=Math.abs(vl(vs(g0,g1)))>.05?[0,0,1]:[1,0,0];const n=vn(vx(a,vn(vs(mid,va(vk(va([J[0][6][0],J[0][6][1],J[0][6][2]],[-J[1][6][0],J[1][6][1],J[1][6][2]]),.5),[0,0,0])))));N.rev(va(mid,vk(n,-w)),va(mid,vk(n,w)),[[.03,0],[.16,0],[.175,.2],[.175,.8],[.16,1],[.03,1]],u3Hex(CSS["--p10"],.2),26);inc(mid,.18);break}
          const u=vn(vs(g0,g1));u3Bar(N,mid,u,D,e);inc(va(mid,vk(u,.8)),.2);inc(va(mid,vk(u,-.8)),.2)}
        else{let p,u=[1,0,0];if(e.at==="back")p=mid;else if(e.at==="hip"){const q=qm(qX(90-Z.F.tor),[0,0,0,1]);p=va(Z.H,qv(q,[0,.02,.135]))}else p=va(vk(va(ja("elbow"),ja("elbow2")),.5),[0,.02,.05]);u3Bar(N,p,u,D,e);inc(va(p,[.8,0,0]),.2);inc(va(p,[-.8,0,0]),.2)}break}
      case"ezbar":{const u=vn(vs(g0,g1));u3Bar(N,mid,u,D,e,{bend:1,in:.36,hl:.56});inc(va(mid,vk(u,.5)),.16);inc(va(mid,vk(u,-.5)),.16);break}
      case"db":{if(!/hand/.test(e.at||"hand"))break;const both=!D.front&&e.at==="hand"&&!D.eq.some(q=>q.at==="hand2"&&q.t==="db")&&!X.one&&(!D.sep||X.two);if(X.ein){/* eine Hantel in beiden Händen */const d=X.ein==="q"?[1,0,0]:X.ein==="l"?vn(vs(mid,Z.F.sh?vk(va([J[0][6][0],J[0][6][1],J[0][6][2]],[-J[1][6][0],J[1][6][1],J[1][6][2]]),.5):mid)):[0,1,0];const p=va(mid,X.eo||[0,0,0]);u3Db(N,p,d,ANW.db);inc(p,.14);break}
          for(const s of both?[0,1]:[side(e.at||"hand")]){u3Db(N,Z.gr[s],hax(s),ANW.db);inc(Z.gr[s],.12)}break}
      case"kb":{const s=side(e.at||"hand"),pr=D.eq.some(q=>q!==e&&q.t==="kb"),one=X.one||pr||D.sep;const p=one?Z.gr[s]:mid;let d=[0,-1,0];if(X.kbd)d=X.kbd==="o"?vn(X.solo===2?[s?-.9:.9,-.3,0]:[s?-.55:.55,-.75,-.25]):X.kbd;const b=va(p,vk(d,.125)),r=.088,a=one?hax(s):[1,0,0];const l=va(p,vk(a,.055)),l2=va(p,vk(a,-.055));N.tube([va(b,vk(a,.062)),l,l2,va(b,vk(a,-.062))],.0135,U3_C.st,8);N.ball(b,r,U3_C.po);N.ring(b,d,r*.985,.006,u3Hex(ac,.1));inc(b,.1);break}
      case"mball":{const r=(e.r||9)*U3_K;let p;if(/ankle/.test(e.at||"")){p=vk(va(ja("ankle"),ja("ankle2")),.5);p=[p[0],e.dy<0?r:p[1],p[2]];p=va(p,[0,e.dy<0?0:0,(e.dx||0)*D.mx*U3_K])}else p=D.sep&&!X.two?gn:mid;N.ball(p,r,e.c==="gym"?[.16,.33,.68,.15]:U3_C.po);if(e.c!=="gym")N.ring(p,[.3,1,.2],r*.98,.006,U3_C.se);inc(p,r);break}
      case"pack":{const s=side(e.at||"hand"),sg=D.eq.some(q=>q!==e&&q.t==="pack"),p=sg||X.one||D.sep?Z.gr[s]:mid,w=(e.w||15)*U3_K/2,h=(e.h||18)*U3_K/2,dy=(e.dy!=null?e.dy:10)*U3_K,col=u3Hex(e.col||"#4a5a3a");if(w<.05)N.rev(va(p,[0,-dy-h,0]),va(p,[0,-dy+h,0]),[[0,0],[w,0],[w,.72],[w*.45,.86],[w*.45,1],[0,1]],col,16);else{N.box(va(p,[0,-dy,0]),[X.one||sg?w*.7:w*1.1,h,w*.62],col);N.tube([va(p,[-.05,-dy+h,0]),va(p,[-.02,0,0]),va(p,[.02,0,0]),va(p,[.05,-dy+h,0])],.008,U3_C.dk)}inc(va(p,[0,-dy,0]),h);break}
      case"fplate":{const s=side(e.at),p=va(Z.gr[s],[0,(e.dy||0)*U3_K*.5-.1,0]);N.rev(va(p,[-.018,0,0]),va(p,[.018,0,0]),[[.02,0],[.14,0],[.15,.2],[.15,.8],[.14,1],[.02,1]],u3Hex(CSS[e.c||"--p10"],.2),26);inc(p,.15);break}
      case"lmbar":{const pv=u3Pt(D,[e.px,D.fl+2],0,fx,0),pr=X.one||D.sep?gn:mid,d=vn(vs(pr,pv)),en=va(pr,vk(d,X.lm||.16));N.cyl(pv,en,.0145,U3_C.st);N.box(va(pv,[0,-.01,0]),[.09,.018,.09],U3_C.dk);N.rev(va(pr,vk(d,(X.lm||.16)-.06)),va(pr,vk(d,(X.lm||.16)-.015)),[[.02,0],[.15,0],[.16,.15],[.16,.85],[.15,1],[.02,1]],u3Hex(CSS["--p20"],.2),26);inc(pv,.08);inc(en,.17);break}
      case"bar":case"rackbar":{const p=e.t==="bar"?[0,mid[1],mid[2]]:mid,hw=e.t==="bar"?.62:.66;if(e.t==="bar"&&D.fixBar)p[1]=D.fixBar;N.cyl(va(p,[-hw,0,0]),va(p,[hw,0,0]),.0155,U3_C.st);if(e.t==="bar")for(const s of[1,-1]){N.box(va(p,[s*hw,.17,0]),[.02,.19,.02],U3_C.dk);inc(va(p,[s*hw,.1,0]),.05)}
          else for(const s of[1,-1]){N.box([s*(hw-.06),(p[1]+.35)/2,p[2]-.075],[.03,(p[1]+.35)/2,.03],U3_C.dk);N.box(va(p,[s*(hw-.06),-.03,-.02]),[.022,.012,.06],U3_C.dk);N.box([s*(hw-.06),.02,p[2]-.02],[.035,.02,.28],U3_C.dk);inc([s*hw,p[1]+.3,p[2]-.07],.05);inc([s*hw,0,p[2]-.07],.05)}break}
      case"box":{const w=e.w*U3_K/2,top=Math.max(.02,(e.y-D.fl)*U3_K+Math.max(-.12,Math.min(.12,fy))),cx=(e.x+e.w/2)*(D.front?1:D.mx)*U3_K+fx,hw=D.front?.16:X.bw||.24;const C=D.front?[cx,top,0]:[0,top,cx],H=(a,b,h)=>D.front?[a,h,b]:[b,h,a];
          if(top>.24){N.box(va(C,[0,-.03,0]),H(w,hw,.03),U3_C.gu);N.box(va(C,[0,-.068,0]),H(w*.96,hw*.92,.008),U3_C.dk);for(const a of[1,-1])for(const b of[1,-1])N.box(va([C[0],(top-.07)/2,C[2]],H(a*(w-.03),b*(hw-.03),0)),[.018,(top-.07)/2,.018],U3_C.dk)}else N.box([C[0],top/2,C[2]],H(w,hw,top/2),U3_C.gu);for(const a of[1,-1]){inc(va(C,H(a*w,hw,0)),.02);inc(va(C,H(a*w,-hw,0)),.02)}break}
      case"chairback":{const b=D.eq.find(q=>q.t==="box"),y=(e.y-D.fl)*U3_K,x=e.x*D.mx*U3_K+fx,h=(e.h||42)*U3_K,l=(e.lean||0)*U3_K*D.mx;for(const s of[1,-1])N.cyl([s*.19,y,x],[s*.19,y+h,x+l],.016,U3_C.ho);for(const t of[.45,.72,.95])N.box([0,y+h*t,x+l*t],[.19,.032,.009],U3_C.ho);inc([0,y+h,x+l],.06);break}
      case"table":{const y=(e.y-D.fl)*U3_K+fy,a=e.x0*D.mx*U3_K+fx,b=e.x1*D.mx*U3_K+fx;N.box([0,y-.018,(a+b)/2],[.45,.018,Math.abs(b-a)/2],U3_C.ho);for(const lx of e.legs||[e.x0+4,e.x1-4])for(const s of[1,-1])N.box([s*.40,(y-.036)/2,lx*D.mx*U3_K+fx],[.022,(y-.036)/2,.022],U3_C.ho);inc([.45,y,a],.02);inc([-.45,y,b],.02);break}
      case"post":{const x=e.x*D.mx*U3_K+fx,h=Math.min(2.1,(e.h||200)*U3_K);const c=D.front?[e.x*U3_K+fx,h/2,0]:[X.px||0,h/2,x];N.box(c,[.045,h/2,(e.w||5)*U3_K/2],U3_C.ho);inc([c[0],h,c[2]],.04);inc([c[0],0,c[2]],.04);break}
      case"wall":{const x=e.x*(D.front?1:D.mx)*U3_K+fx,sg=D.front?Math.sign(e.x):Math.sign(x-Z.H[2])||1;const C=D.front?[x+sg*.03,.98,0]:[0,.98,x+sg*.03];N.box(C,D.front?[.03,.98,.6]:[.62,.98,.03],U3_C.wa);inc([C[0],1.9,C[2]],.05);inc([C[0],0,C[2]],.05);break}
      case"band":{const a=D.X.from?D.X.from:u3Pt(D,e.from,0,fx,0);if(two){band(a,g0);band(a,g1)}else band(a,at(e.at));if(a[1]<.05)N.box([a[0],.012,a[2]],[.05,.012,.05],U3_C.dk);else N.ball(a,.02,U3_C.dk);inc(a,.04);break}
      case"kband":{const col=U3_C.se;const go=(from,a)=>{const f=D.front?[from[0]*U3_K,(from[1]-D.fl)*U3_K,X.bz||0]:u3Pt(D,from,X.bx||0,fx,0),p=/hand/.test(a)?at(a):ja(a);band(f,p);N.ball(f,.02,U3_C.dk);inc(f,.04)};if(typeof e.at==="string")go(e.from,e.at);if(e.at2)go(e.from2||e.from,e.at2);break}
      case"bandHands":{N.tube([g0,g1],.011,U3_C.se,6);break}
      case"bandFront":{const f=[0,g0[1]*0+1.35,1.5];for(const g of[g0,g1])band(f,g);N.ball(f,.025,U3_C.dk);break}
      case"kneeband":{const a=ja("kneeR"),b=ja("kneeL");N.tube([va(a,[.06,.05,0]),va(a,[0,.05,.065]),va(b,[0,.05,.065]),va(b,[-.06,.05,0]),va(b,[0,.05,-.065]),va(a,[0,.05,-.065]),va(a,[.06,.05,0])],.012,U3_C.se,6);break}
      case"cable":{const f=u3Pt(D,e.from,X.bx||0,fx,0);if(D.front){const p=at(e.at);N.tube([f,p],.005,U3_C.st,5)}else if(e.bar){N.tube([f,mid],.005,U3_C.st,5);const u=vn(vs(g0,g1)),l=vl(vs(g0,g1))/2+.07;N.cyl(va(mid,vk(u,-l)),va(mid,vk(u,l)),.0135,U3_C.st)}else{N.tube([f,mid],.005,U3_C.st,5);N.cyl(g0,g1,.012,U3_C.dk)}N.rev(va(f,[-.012,0,0]),va(f,[.012,0,0]),[[0,0],[.045,0],[.038,.5],[.045,1],[0,1]],U3_C.dk);inc(f,.05);break}
      case"rings":{const f=u3Pt(D,e.from,0,fx,0);for(const s of[0,1]){const g=Z.gr[s],x=(s?-1:1)*.25;N.tube([[x,f[1],f[2]],va(g,[0,.10,0])],.009,[.55,.16,.12,0],5);N.ring(va(g,[0,-.0,0]),vx(hax(s),[0,1,0]).map((v,i)=>v+[0,0,.001][i]),.085,.013,U3_C.ho)}inc([.25,f[1],f[2]],.03);break}
      case"towel":{for(const s of[0,1]){const g=Z.gr[s],t=D.barY||g[1]+.28;N.tube([[g[0],t,g[2]],va(g,[0,-.12,0])],.017,U3_C.wr,7)}N.cyl([-.62,D.barY||mid[1]+.28,mid[2]],[.62,D.barY||mid[1]+.28,mid[2]],.0155,U3_C.st);break}
      case"towelpull":{const f=u3Pt(D,e.from,0,fx,0);if(X.fuss){const q=ja("toe");N.tube([q,mid],.018,U3_C.wr,7)}else N.tube([f,mid],.018,U3_C.wr,7);break}
      case"towelpad":{const p=vk(va(ja("ankle"),ja("ankle2")),.5);N.box([0,.008,p[2]+.02],[.2,.008,.11],U3_C.wr);break}
      case"abwheel":{const r=.095,p=[0,r,mid[2]];for(const s of[.018,-.018])N.rev([s-.012,r,p[2]],[s+.012,r,p[2]],[[.02,0],[r*.94,0],[r,.25],[r,.75],[r*.94,1],[.02,1]],U3_C.dk,26);N.cyl([-.18,r,p[2]],[.18,r,p[2]],.0135,U3_C.st);break}
      case"grip":{for(const g of[g0,g1]){}break}
      case"dipbars":{for(const s of[0,1]){const g=Z.gr[s],x=g[0],y=D.dipY||(D.dipY=g[1]);N.cyl([x,y,g[2]-.30],[x,y,g[2]+.36],.0175,U3_C.st);for(const a of[-.26,.32])N.box([x,y/2,g[2]+a],[.02,y/2,.02],U3_C.dk);N.box([x,.015,g[2]+.03],[.03,.015,.4],U3_C.dk);inc([x,y,g[2]-.3],.03);inc([x,0,g[2]+.4],.03)}break}
      case"gymball":{const r=e.r*U3_K,p=u3Pt(D,[e.x,e.y],0,fx,0);p[1]=r;N.ball(p,r,[.14,.30,.66,.25]);inc(p,r);break}
      case"rope":{const an=vk(va(ja("ankle"),ja("ankle2")),.5),air=an[1]>.115,hd=J[0][4];const A=g0,B=g1,M=air?[0,.01,an[2]+.04]:[0,hd[1]+.32,hd[2]+.12];const pts=[];for(let i=0;i<=14;i++){const t=i/14,w=Math.sin(t*Math.PI);pts.push([A[0]+(B[0]-A[0])*t+(t<.5?1:-1)*w*(1-w)*.35,A[1]+(M[1]-A[1])*Math.pow(w,.62),A[2]+(M[2]-A[2])*w])}N.tube(pts,.006,U3_C.se,5);for(const s of[0,1])N.cyl(va(Z.gr[s],vk(hax(s),-.05)),va(Z.gr[s],vk(hax(s),.07)),.012,U3_C.dk);inc(M,.02);break}
      case"bag":{const z=e.x*U3_K*D.mx+fx,r=.17,x=X.px||0;N.rev([x,.42,z+r],[x,1.72,z+r],[[0,0],[r*.8,0],[r,.05],[r,.95],[r*.8,1],[0,1]],U3_C.gu,26);N.ring([x,1.5,z+r],[0,1,0],r,.006,u3Hex(ac,.1));N.ring([x,.7,z+r],[0,1,0],r,.006,u3Hex(ac,.1));for(let i=0;i<4;i++){const a=i*1.571+.4;N.tube([[x+Math.cos(a)*r*.75,1.72,z+r+Math.sin(a)*r*.75],[x,2.02,z+r]],.005,U3_C.st,5)}inc([x,1.95,z+r],.05);inc([x,.4,z+r],r);break}
      case"tread":{N.box([0,.045,.02],[.30,.035,.72],U3_C.dk);N.box([0,.082,.02],[.245,.004,.70],U3_C.gu);for(const s of[1,-1]){N.tube([[s*.30,.08,.62],[s*.30,1.10,.50]],.022,U3_C.dk);N.tube([[s*.30,1.02,.50],[s*.30,1.0,.12]],.018,U3_C.st)}N.box([0,1.16,.52],[.30,.085,.02],U3_C.dk,qX(-25));inc([.3,1.2,.52],.05);inc([0,0,-.68],.05);inc([0,0,.72],.05);break}
      case"cross":{N.box([0,.03,.02],[.06,.03,.5],U3_C.dk);N.tube([[0,.05,.42],[0,1.45,.46]],.028,U3_C.dk);N.box([0,1.5,.45],[.1,.07,.02],U3_C.dk);for(const s of[0,1]){const q=s?-1:1,f=J[s][14],g=Z.gr[s];N.box([f[0]*q,f[1]-.035,f[2]-.06],[.055,.012,.15],U3_C.st);N.tube([g,[g[0]*.8,.75,.36],[f[0]*q,f[1]-.05,f[2]+.08]],.016,U3_C.st)}N.rev([-.03,.24,-.42],[.03,.24,-.42],[[0,0],[.20,0],[.21,.3],[.21,.7],[.20,1],[0,1]],U3_C.dk,28);inc([0,1.55,.45],.06);inc([0,0,-.62],.03);break}
      case"machine":u3Machine(D,Z,N,e,inc,ja,mid);break;
      case"rackpin":{for(const s of[1,-1]){const z=e.x*D.mx*U3_K+fx;N.box([s*.5,.95,z-.08],[.03,.95,.03],U3_C.dk);N.cyl([s*.5,(e.y-D.fl)*U3_K-.03,z-.1],[s*.5,(e.y-D.fl)*U3_K-.03,z+.3],.016,U3_C.st);inc([s*.5,1.9,z-.08],.04)}break}
      case"bench":case"benchF":{const F=D.Q[0],T=F.tor,q=qX(90-T),f=e.t==="benchF",up=qv(q,[0,1,0]),n=qv(q,[0,0,f?1:-1]);const H0=[0,0,0];H0[1]=D.R[0][1];H0[2]=D.R[0][0];const m=va(va(H0,vk(up,f?.20:.27)),vk(n,f?.155:.150)),hl=f?.33:.42;N.box(m,[.14,hl,.032],U3_C.gu,q);N.box(va(m,vk(n,.04)),[.10,hl*.96,.010],U3_C.dk,q);const lo=va(va(H0,vk(up,-.03)),vk(n,.150));if(!f&&T<165){N.box([0,lo[1]-.02,lo[2]+.16*Math.sign(1)],[.14,.032,.17],U3_C.gu);inc([0,lo[1],lo[2]+.3],.03)}
          const e1=va(m,vk(up,hl*.8)),e0=va(m,vk(up,-hl*.75));for(const p of[e1,e0]){const y=Math.max(.03,p[1]-.04);N.box([0,y/2,p[2]],[.022,y/2,.03],U3_C.dk);N.box([0,.018,p[2]],[.22,.018,.025],U3_C.dk)}N.box([0,.05,(e0[2]+e1[2])/2],[.022,.018,Math.abs(e0[2]-e1[2])/2],U3_C.dk);inc(va(m,vk(up,hl)),.06);inc(va(m,vk(up,-hl)),.06);break}
      default:{const f=U3_EQ[e.t];if(f)f(D,Z,N,e,inc,ja,mid)}}});
  if(D.def.mat){const lie=D.front,P=D.pts;if(D.matZ){const[a,b]=D.matZ,m=(a+b)/2,h=(b-a)/2;for(const q of[a,b])for(const w of[.34,-.34])inc(lie?[q,0,w]:[w,0,q],.01);if(G)N.box(lie?[m,.004,0]:[0,.004,m],lie?[h,.004,.34]:[.34,.004,h],[...k3Col().c.map(v=>v*.18+.05),0])}}
  return out}
const U3_EQ={
  /* Boxhandschuh über der Faust */
  kfglove(D,Z,N,e,inc,ja,mid,s=D.near?1:0){const J=Z.J[s],m=s?-1:1,f=v=>{const q=qv(J.f8,v);return[q[0]*m,q[1],q[2]]},g=Z.gr[s],a=f([0,-1,0]),o=f([-1,0,0]),c=va(g,vk(o,-.008)),k=[.68,.07,.07,.3];N.rev(va(c,vk(a,-.075)),va(c,vk(a,.082)),[[.040,0],[.046,.10],[.060,.28],[.068,.50],[.066,.70],[.052,.87],[.030,.96],[0,1]],k,20);N.rev(va(c,vk(a,-.125)),va(c,vk(a,-.066)),[[.040,0],[.047,.08],[.045,.92],[.036,1]],[.86,.86,.86,0],18);const th=va(c,f([-.030,.0,.052]));N.rev(va(th,vk(a,-.045)),va(th,vk(a,.045)),[[0,0],[.018,.12],[.025,.4],[.024,.7],[.014,.93],[0,1]],k,12);inc(g,.1)},
  kfglove2(D,Z,N,e,inc,ja,mid){U3_EQ.kfglove(D,Z,N,e,inc,ja,mid,D.near?0:1)},
  kfgloveF(D,Z,N,e,inc,ja,mid){for(const s of[0,1])U3_EQ.kfglove(D,Z,N,e,inc,ja,mid,s)},
  kffist(){},kfrim(){},
  /* Sack auf dem Boden */
  kfbagF(D,Z,N,e,inc){const x=e.x*D.mx*U3_K,w=(e.w||86)*U3_K,r=(e.h||30)*U3_K/2;N.rev([0,r,x],[0,r,x+w*D.mx],[[0,0],[r*.8,0],[r,.05],[r,.95],[r*.8,1],[0,1]],U3_C.gu,26);N.ring([0,r,x+w*.84*D.mx],[0,0,1],r,.008,U3_C.se);inc([0,r,x],r);inc([0,r,x+w*D.mx],r)},
  /* Pratze und Unterarm der Partnerperson */
  kfmitt(D,Z,N,e,inc){const t=D.mitt||(D.mitt=(()=>{/* dort, wo der Schlag ankommt */let b=null;if(!e.v)for(let i=0;i<U3_N;i++)for(const s of[0,1]){const g=D.Q[i].S[s].hand;if(!b||g[0]*D.mx>b[0]*D.mx){const q=u3Pose(D,(i+.01)/U3_N*D.T,[new Float32Array(K3_Q),new Float32Array(K3_Q)],[[],[]]).gr[s];b=[g[0],q]}}return b?[0,b[1][1],b[1][2]+.10*D.mx]:[0,(e.y-D.fl)*U3_K,e.x*D.mx*U3_K]})()),m=D.mx,y=[.86,.70,.16,.15];for(const x of e.v?[0]:[.10,-.10]){const c=[x,t[1],t[2]];if(e.v){N.box(c,[.11,.035,.11],y);N.box(va(c,[0,.03,0]),[.09,.02,.09],U3_C.dk)}else{N.rev(va(c,[0,0,-.002*m]),va(c,[0,0,.05*m]),[[0,0],[.10,0],[.118,.3],[.118,.7],[.095,1],[0,1]],y,24);N.rev(va(c,[0,0,-.006*m]),c,[[0,0],[.034,0],[.034,1]],U3_C.dk,16)}N.tube([va(c,[0,e.v?.02:0,.05*m]),va(c,[x*.6,-.06,.30*m])],.036,[.50,.33,.24,0],10);N.tube([va(c,[x*.6,-.06,.30*m]),va(c,[x*1.3,.16,.46*m])],.05,[.16,.24,.32,0],10);inc(c,.12);inc(va(c,[x,.1,.42*m]),.06)}},
  ystrap(D,Z,N,e,inc,ja,mid){const a=ja("ankle"),b=ja("toe"),p=va(vk(va(a,vk(b,1.4)),1/2.4),vk(vn(vs(b,a)),0)),n=vn(vx([1,0,0],vs(b,a)));const q=va(p,vk(n,.05));for(const g of Z.gr)N.tube([g,va(q,[g[0]>0?.03:-.03,0,0])],.008,[.72,.55,.16,0],6)},
  yblock(D,Z,N,e,inc){const w=(e.w||16)*U3_K/2,h=(e.h||9)*U3_K/2;let x=e.x*D.mx*U3_K;for(const s of D.near?[1,0]:[0,1]){const i=D.W[2+s].findIndex((w,i)=>w&&Math.abs(D.Q[i].S[s].hand[0]-e.x*D.mx)<14);if(i>=0){x=u3Tgt(D,D.Q[i],2+s)[0]+D.H[2+s][i][0]+.05*D.mx;break}}N.box([D.X.bx||0,h,x],[D.X.bw||.14,h,w],[.42,.31,.63,0]);inc([0,h,x],w)}
};
function u3Machine(D,Z,N,e,inc,ja,mid){const K=e.kind;
  if(K==="bike"){const s=Z.H,c=[0,.28,s[2]+.20];N.box([0,.03,.1+s[2]],[.05,.03,.62],U3_C.dk);N.tube([[0,.06,c[2]],c,[0,s[1]-.12,s[2]-.02]],.028,U3_C.dk);N.box([0,s[1]-.10,s[2]-.02],[.10,.028,.14],U3_C.gu);N.tube([c,[0,.9,c[2]+.38],[0,1.1,c[2]+.34]],.026,U3_C.dk);N.tube([[-.24,mid[1],mid[2]],[.24,mid[1],mid[2]]],.016,U3_C.st);N.tube([[0,1.05,c[2]+.35],[0,mid[1],mid[2]]],.018,U3_C.dk);N.rev([-.03,.29,c[2]+.42],[.03,.29,c[2]+.42],[[0,0],[.2,0],[.215,.3],[.215,.7],[.2,1],[0,1]],U3_C.dk,28);
    for(const a of["ankle","ankle2"]){const t=ja(a==="ankle"?"toe":"toe2"),x=Math.sign(t[0]);N.tube([[x*.05,c[1],c[2]],[x*.07,t[1]-.03,t[2]-.03]],.012,U3_C.st);N.box([t[0],t[1]-.03,t[2]-.03],[.05,.01,.045],U3_C.dk)}inc([0,1.15,c[2]+.36],.05);inc([0,0,c[2]+.65],.03);return}
  if(K==="rower"){const s=Z.H,t=ja("toe"),z=t[2]+.1;N.box([0,.09,z-.55],[.035,.025,1.0],U3_C.dk);N.box([0,.04,z-1.5],[.18,.02,.03],U3_C.dk);N.box([0,s[1]-.13,s[2]],[.15,.025,.13],U3_C.gu);N.box([0,(s[1]-.155+.115)/2,s[2]],[.05,Math.max(.01,(s[1]-.155-.115)/2),.08],U3_C.dk);N.rev([-.06,.34,z+.36],[.06,.34,z+.36],[[0,0],[.25,0],[.27,.2],[.27,.8],[.25,1],[0,1]],U3_C.dk,28);for(const q of["toe","toe2"]){const p=ja(q);N.box(va(p,[0,-.0,.045]),[.055,.13,.012],U3_C.dk,qX(-38))}N.tube([mid,[0,.45,z+.25]],.005,U3_C.st,5);N.cyl(va(mid,[-.26,0,0]),va(mid,[.26,0,0]),.0135,U3_C.st);inc([0,.5,z+.4],.2);inc([0,0,z-1.5],.03);return}
  /* Beinstrecker, Beincurl */const s=Z.H;if(e.seat!==false){N.box([0,s[1]-.125,s[2]+.16],[.20,.035,.27],U3_C.gu);N.box([0,s[1]+.22,s[2]-.19],[.19,.30,.03],U3_C.gu,qX(-12));for(const a of[-.1,.36])for(const q of[1,-1])N.box([q*.17,(s[1]-.16)/2,s[2]+a],[.02,(s[1]-.16)/2,.02],U3_C.dk);N.box([0,.015,s[2]+.13],[.2,.015,.4],U3_C.dk);inc([0,s[1]+.5,s[2]-.25],.04)}
  const k=vk(va(ja("knee"),ja("knee2")),.5),a=vk(va(ja("ankle"),ja("ankle2")),.5),d=qv(D.mx<0||K==="legcurl"||D.def.flip?[0,0,0,1]:[0,0,0,1],[0,0,0]),f=K==="legext"&&!D.def.flip?.085:-.085,sh=vn(vs(a,k)),n=vx([1,0,0],sh),p=va(va(a,vk(sh,-.05)),vk(n,(D.def.flip?-1:1)*-f));for(const q of[1,-1])N.tube([[q*.22,k[1],k[2]],[q*.22,p[1],p[2]]],.014,U3_C.st);N.cyl([-.22,p[1],p[2]],[.22,p[1],p[2]],.042,U3_C.gu)}
/* ---- Zeichnen ---- */
const U3_GV=`attribute vec3 aP,aN;attribute vec4 aC;uniform mat4 uP;uniform vec2 uR;uniform vec3 uO;varying vec3 vN,vW;varying vec4 vC;void main(){vec3 p=aP+uO;vec3 q=vec3(p.x*uR.x+p.z*uR.y,p.y,p.z*uR.x-p.x*uR.y);vN=vec3(aN.x*uR.x+aN.z*uR.y,aN.y,aN.z*uR.x-aN.x*uR.y);vW=q;vC=aC;gl_Position=uP*vec4(q,1.);}`;
const U3_GF=`precision highp float;varying vec3 vN,vW;varying vec4 vC;uniform vec3 uE,uC;uniform float uD;void main(){vec3 N=normalize(vN),V=normalize(uE-vW);if(dot(N,V)<0.)N=-N;vec3 L=normalize(vec3(-.55,.75,.75));float k=max(dot(N,L),0.),nh=max(dot(N,normalize(L+V)),0.),m=vC.a;vec3 R=reflect(-V,N);float e=smoothstep(-.2,.9,R.y);
vec3 c=vC.rgb*(.30+.14*N.y+.85*k+.15*max(dot(N,vec3(.85,.1,.4)),0.));c=mix(c,vC.rgb*(.16+1.05*e+.35*k),step(.9,m)*.8);c+=pow(nh,mix(14.,60.,m))*mix(.07,.75,m);c+=uC*pow(1.-max(dot(N,V),0.),3.)*mix(.22,.08,uD);gl_FragColor=vec4(c,1.);}`;
const U3={c:null,off:false,ms:0,n:0};
/* Blickmatrix: Ausschnitt so groß, dass alles über den ganzen Ablauf hineinpasst */
function u3Cam(D,W,H,yaw,pit){const c=Math.cos(yaw),s=Math.sin(yaw),cp=Math.cos(pit),sp=Math.sin(pit),Dk=6.2;let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;for(const p of D.pts){const X=p[0]+D.cx,Z=p[2]+D.cz,x=X*c+Z*s,z=Z*c-X*s,y=p[1];const ey=y*cp-z*sp,ez=y*sp+z*cp,w=Dk/(Dk-ez),r=p[3]*w;x0=Math.min(x0,x*w-r);x1=Math.max(x1,x*w+r);y0=Math.min(y0,ey*w-r);y1=Math.max(y1,ey*w+r)}
  const k=Math.min(W/(x1-x0),H/(y1-y0),H/1.25);/* Pixel je Meter */return{k,mx:(x0+x1)/2,my:(y0+y1)/2}}
function u3Draw(c,now,D,t,W,H,top,bot){const{gl,r,cv}=K3,dpr=Math.min(U3.lo?1.25:2,window.devicePixelRatio||1),w=Math.round(W*dpr),h=Math.round(H*dpr);/* Fläche nie verkleinern: gezeichnet wird unten links hinein, das spart Umbauten und lässt die Figur der Startseite in Ruhe */if(cv.width<w)cv.width=w;if(cv.height<h)cv.height=h;U3.ow=w;U3.oh=h
  if(!r.u3){const p=k3Prog(gl,U3_GV,U3_GF);r.u3={p,b:gl.createBuffer()};for(const k of["uP","uR","uO","uE","uC","uD"])r.u3[k]=gl.getUniformLocation(p,k)}
  const th=document.documentElement.getAttribute("data-theme");if(U3.th!==th){U3.th=th;U3.col=null}const C=U3.col||(U3.col=k3Col()),mini=W<110;const Z=c._still?u3Pose(D,t,BW.b2||(BW.b2=[new Float32Array(K3_Q),new Float32Array(K3_Q)]),U3.J||(U3.J=[[],[]])):u3Soft(D,t);
  const yaw=D.yaw+(c._u3y||0)+(c._still||reduce?0:.09*Math.sin(now/2900)),pit=D.X.pit!=null?D.X.pit:.15,ca=u3Cam(D,W-(mini?4:20),H-top-bot,D.yaw+(c._u3y||0),pit),Dk=6.2,n=.5,f=20,cp=Math.cos(pit),sp=Math.sin(pit);
  /* Pixel je Meter → Brennweite; Bildmitte verschoben, damit Beschriftungen frei bleiben */const kx=ca.k*2/W,ky=ca.k*2/H,ox=-ca.mx*kx,oy=-ca.my*ky+((bot-top)/H),A=-(f+n)/(f-n),B=-2*f*n/(f-n);
  /* Auge bei (0, D sin, D cos); Blick auf den Nullpunkt. clip.w = D − ez */const P=new Float32Array(16);const set=(col,x,y,z)=>{const ey=y*cp-z*sp,ez=y*sp+z*cp,w1=-ez;P[col*4]=x*kx*Dk+ox*w1;P[col*4+1]=ey*ky*Dk+oy*w1;P[col*4+2]=A*ez;P[col*4+3]=w1};set(0,1,0,0);set(1,0,1,0);set(2,0,0,1);P[12]=ox*Dk;P[13]=oy*Dk;P[14]=-A*Dk+B;P[15]=Dk;
  const E=[0,Dk*sp,Dk*cp],R=[Math.cos(yaw),Math.sin(yaw)],O=[D.cx,0,D.cz];gl.viewport(0,0,w,h);gl.clearColor(0,0,0,0);gl.depthMask(true);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.enable(gl.DEPTH_TEST);
  const at=(p,nm,b,s,ty,no,sd=0,of=0)=>{const l=gl.getAttribLocation(p,nm);if(l<0)return;gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,s,ty,no,sd,of)};const u=r.u;
  if(!D.air){/* Boden mit Schatten */const sd=[],sw=(p,m,rr)=>sd.push(p[0]*m+O[0],p[2]+O[2],rr*(1+p[1]*.6),Math.max(0,1-p[1]*1.3));for(const[k,m]of[[0,1],[1,-1]]){const q=Z.J[k],a=vk(va(q[13],q[14]),.5);a[1]=Math.max(0,a[1]-.05);sw(a,m,.105);sw(q[8],m,.07)}const q=Z.J[0];sw([0,Math.max(0,Z.H[1]-.12),Z.H[2]],1,.20);sw([q[2][0],Math.max(0,q[2][1]-.12),q[2][2]],1,.22);
    gl.useProgram(r.g);gl.disable(gl.CULL_FACE);gl.depthMask(false);at(r.g,"aQ",r.quad,2,gl.FLOAT,false);gl.uniformMatrix4fv(u.guP,false,P);gl.uniform3fv(u.guC,C.c);gl.uniform1f(u.guT,(now-c._t0)/1000);gl.uniform1f(u.guD,C.day?1:0);gl.uniform2f(u.guR,R[0],R[1]);gl.uniform4fv(u.guH,sd);gl.drawArrays(gl.TRIANGLE_STRIP,0,4);gl.depthMask(true)}
  const G=new U3Net();u3Gear(D,Z,G);if(G.a.length){const g=r.u3;gl.useProgram(g.p);gl.bindBuffer(gl.ARRAY_BUFFER,g.b);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(G.a),gl.DYNAMIC_DRAW);at(g.p,"aP",g.b,3,gl.FLOAT,false,40,0);at(g.p,"aN",g.b,3,gl.FLOAT,false,40,12);at(g.p,"aC",g.b,4,gl.FLOAT,false,40,24);gl.uniformMatrix4fv(g.uP,false,P);gl.uniform2fv(g.uR,R);gl.uniform3fv(g.uO,O);gl.uniform3fv(g.uE,E);gl.uniform3fv(g.uC,C.c);gl.uniform1f(g.uD,C.day?1:0);gl.disable(gl.CULL_FACE);gl.drawArrays(gl.TRIANGLES,0,G.a.length/10);for(const nm of["aP","aN","aC"]){const l=gl.getAttribLocation(g.p,nm);if(l>=0)gl.disableVertexAttribArray(l)}}
  /* Körper: aktive Muskeln leuchten, am stärksten unter Spannung */
  const mu=D.mu||(D.mu=u3Mus(D.ex||D.key)),ph=u3Load(D,t),L=new Float32Array(10),act=new Float32Array(11);MG.forEach(([k],i)=>{L[i]=mu[k]||0;act[i]=(mu[k]||0)*(.15+.85*ph)});
  gl.enable(gl.CULL_FACE);gl.useProgram(r.p);at(r.p,"aP",r.pos,3,gl.SHORT,true);at(r.p,"aN",r.nor,3,gl.BYTE,true);at(r.p,"aA",r.att,3,gl.UNSIGNED_BYTE,false);at(r.p,"aF",r.fib,3,gl.UNSIGNED_BYTE,false);at(r.p,"aB",r.bw,3,gl.UNSIGNED_BYTE,false,5,0);at(r.p,"aW",r.bw,2,gl.UNSIGNED_BYTE,true,5,3);
  const px=ca.k*dpr;gl.uniform1f(u.uK,Math.min(1,Math.max(.2,(px*.011-2.2)/2.6)));gl.uniform1f(u.uZm,Math.max(.6,px/480));gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,r.idx);gl.uniform2f(u.uR,R[0],R[1]);gl.uniform1f(u.uT,(now-c._t0)/1000);gl.uniform1fv(u.uL,L);gl.uniform3fv(u.uE,E);gl.uniform3fv(u.uB,C.b);gl.uniform3fv(u.uC,C.c);gl.uniform3fv(u.uC2,C.c2);gl.uniform1f(u.uD,C.day?1:0);gl.uniform1f(u.uS,9);gl.uniform1f(u.uM,1);
  /* Verschiebung zur Bildmitte steckt in der Matrix */const Q=Float32Array.from(P),tx=O[0]*R[0]+O[2]*R[1],tz=O[2]*R[0]-O[0]*R[1];for(let i=0;i<4;i++)Q[12+i]=P[12+i]+P[i]*tx+P[8+i]*tz;gl.uniformMatrix4fv(u.uP,false,Q);gl.uniform3fv(u.uE,[E[0]-tx,E[1],E[2]-tz]);
  const half=inv=>{for(const s of[0,1]){const V=Float32Array.from(act);V[9]=Z.J[s].up;V[10]=Z.J[s].tw;gl.uniform4fv(u.uQ,Z.b[s]);gl.uniform1fv(u.uV,V);gl.uniform3f(u.uF,s?-1:1,1,1);gl.frontFace(!s!==inv?gl.CCW:gl.CW);gl.drawElements(gl.TRIANGLES,r.ni,gl.UNSIGNED_SHORT,0)}};
  gl.uniform1f(u.uI,0);half(false);if(!U3.lo&&!mini){gl.depthMask(false);gl.uniform1f(u.uK,.5);gl.uniform1f(u.uI,.012);half(true);gl.depthMask(true)}gl.frontFace(gl.CCW);U3.last={ca,Z,P}}
/* Muskeln der Übung: Hauptgruppe voll, mithelfende schwach */
function u3Mus(k){const g={},m=EX[k]&&mgOf(k);if(m){g[m]=1;const s=mgSecOf(k);if(s&&s!==m)g[s]=.38}return g}
const u3Load=(D,t)=>{const d=D.def;if(D.L||!d.tempo||d.gait)return .6;const[a,b,c2]=d.tempo;const x=((t%D.T)+D.T)%D.T;return x<a?.25+.5*x/a:x<a+b?.9:x<a+b+c2?1-.5*(x-a-b)/c2:.35};
/* ---- Einbindung ---- 3D, wenn eingeschaltet und möglich, sonst die Standardfigur */
const u3Set=()=>S&&S.settings&&S.settings.f3!==0;
function u3On(c){if(!u3Set()||U3.off||K3.off||c._u3n||!c._def||S.settings.fig==="f")return false;if(cosPick(c,c._g)||rgPick(c,c._g))return false;if(!K3.r){if(K3.cv)return false;/* 3D-Umgebung gerade weg */try{if(!k3Init()){K3.off=true;return false}}catch(e){k3Fail(e);return false}}return true}
function u3Render(c,now){const dpr=Math.min(window.devicePixelRatio||1,2),W=c.clientWidth,H=c.clientHeight;if(!W||!H)return;const w=Math.round(W*dpr),h=Math.round(H*dpr);if(c.width!==w||c.height!==h){c.width=w;c.height=h}
  animCtx(c,now);const time=reduce?0:(now-c._t0)/1000*animSpd();phaseAt.still=!!c._still;
  try{let D=c._u3;if(!D||D.def!==c._def||D.ex!==c._ex||D.L!==(c._loop&&!c._still?c._loop:null)||D.st!==!!c._still)(D=c._u3=u3Make(c)).st=!!c._still;
    const t=c._still?D.def.tempo[0]*.55:time,mini=W<110,ov=c._ovK===W+"x"+H?c._ov:(c._ovK=W+"x"+H,c._ov=ovBands(c));u3Draw(c,now,D,t,W,H,Math.max(mini?2:10,ov.t),Math.max(mini?2:10,ov.b));
    const x=c.getContext("2d");x.setTransform(1,0,0,1,0,0);x.clearRect(0,0,w,h);x.drawImage(K3.cv,0,K3.cv.height-U3.oh,U3.ow,U3.oh,0,0,w,h);
    if(c._ph){const r=c._loop&&!c._still?yLoopPose(c._loop,time):animPose(D.def,t,c._g),l=r.lbl!=null?r.lbl:(D.def.ph[r.ph]||"");if(c._ph.textContent!==l)c._ph.textContent=l}c._done=true;if(c._still)c._u3=null;/* Vorschaubild fertig: Speicher frei */else if(!mini&&!reduce)u3Slow(c,now)}
  finally{phaseAt.still=false;if(K3.cv){if(!K3.cv.isConnected||u3Under()){U3.dy=1;u3Watch()}else{U3.dy=0;k3Draw(now)}}/* dieselbe Fläche ist gerade sichtbar: ihr eigenes Bild sofort zurück */}}
/* Training, Yoga oder Kampf liegen ganz über der Muskelfigur: sie wird dann nicht mitgezeichnet. Sobald sich die Ebenen ändern (schließen, minimieren), kommt ihr Bild noch vor dem nächsten Bildaufbau zurück. Ein Blatt ist durchscheinend, dort zeichnet sie weiter mit */
function u3Under(){const t=animTop();return!!t&&t.id!=="sheetBg"&&!t.contains(K3.cv)}
function u3Back(){if(!U3.dy||!K3.cv||!K3.cv.isConnected||u3Under())return;U3.dy=0;try{k3Draw(performance.now());k3Kick(true)}catch(e){hgErr("3D-Figur",e)}}
function u3Watch(){if(U3.mo)return;const m=U3.mo=new MutationObserver(u3Back);m.observe(document.body,{attributes:true,attributeFilter:["class"]});for(const id of ANIM_LAYERS){const e=document.getElementById(id);if(e)m.observe(e,{attributes:true,attributeFilter:["hidden"]})}}
/* Ruckelt es auf diesem Gerät über längere Zeit, wird 3D erst einfacher gezeichnet, dann bis zum nächsten Start durch die Standardfigur ersetzt */
function u3Slow(c,now){const d=now-(c._u3l||0);c._u3l=now;if(!(d>4&&d<4000))return;const e=Math.min(d,400);if(!U3.n)U3.tt=0;U3.ms=U3.n?U3.ms+(e-U3.ms)*.04:e;U3.tt+=e;if(++U3.n<120&&!(U3.n>=20&&U3.tt>6000))return;if(!U3.lo){if(U3.ms>42){U3.lo=1;U3.n=0}}else if(U3.ms>60){U3.off=U3.slow=true;u3Redo()}}
/* nach dem Umschalten: alle Figuren neu zeichnen */
function u3Redo(){for(const c of RUN){c._u3=null;c._u3n=0;c._done=false}animKick()}
function u3Choose(on){S.settings.f3=on?1:0;U3.off=U3.slow=false;U3.lo=U3.n=0;save();u3Redo()}
/* ein Bild zeichnen, egal welche Figur */
function figDraw(c,now){if(u3On(c)){try{u3Render(c,now);return}catch(e){c._u3n=1;hgErr("3D-Übung "+c._key,e)}}renderCanvas(c,now)}
