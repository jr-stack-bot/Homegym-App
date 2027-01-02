/* 3.39 (@ Joschy): 3D-Körper vor und nach dem Training. Zeigt, welche Muskeln der Trainingstag trifft; drehbar mit dem Finger, Tipp auf einen Muskelnamen dreht die Figur dorthin.
   WebGL ohne fremde Bibliothek, Modell aus koerper3d.js (erzeugt von tools/koerper_mesh.py). Ohne WebGL erscheint die gezeichnete Karte (mkMap).
   Es gibt genau EINE Zeichenfläche, sie wandert in den sichtbaren Platzhalter (.k3host): so entsteht beim Neuzeichnen der Startseite keine neue 3D-Umgebung.
   Nur Anzeige, speichert nichts. Nach K3_S Sekunden ohne Berührung steht die Figur still (Akku). */
const K3_S=40,K3_YAW={brust:.25,ruecken:3.45,schulter:.75,bizeps:.55,trizeps:2.5,vorn:-.35,hinten:3.5,waden:3.5,rumpf:.2};
const K3={cv:null,gl:null,off:false,host:null,yaw:-.5,vel:0,zm:0,zt:0,zy:.875,zu:0,lo:false,ms:0,nf:0,to:null,t0:0,last:0,touch:0,idle:0,raf:0,see:true,lv:new Float32Array(10),fl:new Float32Array(10),at:new Float32Array(10)};
const K3_Y={brust:1.35,ruecken:1.31,schulter:1.37,bizeps:1.26,trizeps:1.27,vorn:.78,hinten:.81,waden:.36,rumpf:1.16};
const K3_V=`attribute vec3 aP,aN,aA,aF;uniform mat4 uP;uniform vec2 uR;uniform vec3 uF;uniform float uT,uI,uL[10];varying vec3 vN,vW,vA,vF,vO;
/* macht proportion() aus tools/koerper_mesh.py am Kopf und im Bereich der Hose rückgängig: dort sitzen Haare, Gesicht und Stoff */
vec3 ur(vec3 p){float h=smoothstep(1.47,1.53,p.y);return vec3(p.x,p.y>.6&&p.y<1.09?(p.y-.012)/1.05:p.y+.035*h,p.z-.015*h);}
void main(){vec3 p=aP*2.;vO=ur(p);vec3 n=normalize(aN);int g=int(aA.x+.5);float l=0.;for(int i=0;i<9;i++)if(i==g)l=uL[i];
float b=smoothstep(1.02,1.3,p.y)*(1.-smoothstep(1.42,1.56,p.y));p+=n*b*.004*(1.+sin(uT*1.5))+n*uI*aA.y/255.;
float w=smoothstep(0.,.04,p.x-.165-(1.42-p.y)*.12)*(1.-smoothstep(1.34,1.46,p.y));float a=w*(.10+.022*sin(uT*.9+uF.x*.8)),ca=cos(a),sa=sin(a);vec2 d=p.xy-vec2(.19,1.42);p.xy=vec2(.19,1.42)+vec2(d.x*ca-d.y*sa,d.x*sa+d.y*ca);
p.x*=uF.x;n.x*=uF.x;
float h=smoothstep(1.47,1.60,p.y)*.16*sin(uT*.43),ch=cos(h),sh=sin(h);p.xz=vec2(p.x*ch+p.z*sh,p.z*ch-p.x*sh);n.xz=vec2(n.x*ch+n.z*sh,n.z*ch-n.x*sh);
p.x+=.010*sin(uT*.6)*smoothstep(.1,1.2,p.y);p.y*=uF.y;n.y*=uF.y;vA=vec3(l,aA.y/255.,aA.z/255.);vF=vec3((aF.x-128.)*.00126,aF.y/255.,aF.z/255.);
vec3 q=vec3(p.x*uR.x+p.z*uR.y,p.y,p.z*uR.x-p.x*uR.y);vN=vec3(n.x*uR.x+n.z*uR.y,n.y,n.z*uR.x-n.x*uR.y);vW=q;gl_Position=uP*vec4(q,1.);}`;
/* Licht: Hauptlicht links oben, Gegenlicht, zwei Studio-Leuchten als Spiegelung, Muskelfasern als feine Rillen, Lichtwelle entlang der aktiven Muskeln */
const K3_F=`#extension GL_OES_standard_derivatives : enable
precision highp float;varying vec3 vN,vW,vA,vF,vO;uniform vec3 uE,uB,uC,uC2;uniform float uT,uI,uS,uD,uM,uK,uZm;
/* Haaransatz, gleiche Formel wie hairline() in tools/koerper_mesh.py */
float hl(vec3 o){return o.y-1.634-.121*smoothstep(-.035,.05,o.z)-.007*smoothstep(.02,.05,o.x)*smoothstep(0.,.05,o.z);}
float st(float d,float w){return smoothstep(-w,w,d);}
/* weiches Rauschen für Haut, Brauen und Haare */
float hs(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float ns(vec3 p){vec3 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return mix(mix(mix(hs(i),hs(i+vec3(1,0,0)),f.x),mix(hs(i+vec3(0,1,0)),hs(i+vec3(1,1,0)),f.x),f.y),mix(mix(hs(i+vec3(0,0,1)),hs(i+vec3(1,0,1)),f.x),mix(hs(i+vec3(0,1,1)),hs(i+vec3(1,1,1)),f.x),f.y),f.z);}
float box(float a,float c,float w){return exp(-(a-c)*(a-c)/(w*w));}
void main(){vec3 N=normalize(vN),V=normalize(uE-vW);float l=vA.x*vA.y;
if(uI>0.){float a=l*pow(clamp(-dot(N,V),0.,1.),1.5)*(.8+.2*sin(uT*2.2))*uK;gl_FragColor=vec4(uC*a,uD*a);return;}
vec3 O=vO;float w=.0007+.0011/uZm;
/* Flächen: Haare, Hose, Schuhe, Augen, Brauen, Lippen – je Bildpunkt aus der Lage am Körper berechnet, darum scharf */
float head=smoothstep(1.555,1.60,O.y),ohr=length((O-vec3(.082,1.682,-.010))/vec3(.014,.034,.024));
float hn=head>0.?ns(vec3(O.x*900.,O.y*330.,O.z*330.)+9.):.5,hair=head*smoothstep(-.006,.014,hl(O)+(hn-.5)*.016)*smoothstep(1.,1.25,ohr),hose=st(.972+O.z*.10-O.y,w)*st(O.y-.705-O.x*.10,w)*step(O.x,.24),schuh=st(.098-O.z*.12-O.y,w);
float bund=hose*st(O.y-.944-O.z*.10,w),streif=hose*st(.010-abs(O.z+.004),w)*step(.11,O.x),sohle=schuh*st(.024-O.y,w);
vec2 a2=O.xy-vec2(.0305,1.6932);float auge=head*step(.05,O.z)*st(.01285-length(O-vec3(.031,1.693,.0655)),.00025),ir=st(.0061-length(a2),w*.7),pu=st(.0027-length(a2),w*.6);
float lid=head*step(.055,O.z)*(1.-auge)*st(.0010+w*.25-abs(a2.y-.0056+a2.x*a2.x*26.),.0008+w*.2)*step(abs(a2.x),.0140);
float br=head<.01?0.:head*step(.035,O.z)*(.55+.6*ns(vec3(O.x*1100.-O.y*900.,O.y*500.,1.)))*st(.0030*(1.1-.6*smoothstep(.03,.054,O.x))-abs(O.y-1.7150-(O.x-.03)*.10+(O.x-.034)*(O.x-.034)*9.),.0012)*smoothstep(.009,.015,O.x)*(1.-smoothstep(.050,.056,O.x));
float mx=abs(O.x)/.0245,my=O.y-1.6284,lo=sqrt(max(0.,1.-mx*mx)),lip=head*step(.055,O.z)*step(mx,1.)*st((my>0.?.0066*lo*(1.-.35*mx)-.0011*exp(-mx*mx*90.):.0088*lo)-abs(my),.0010);
float stoff=max(hose,schuh),haut=(1.-stoff)*(1.-hair)*(1.-auge);
float fs=vF.x*571.+sin(vF.y*17.)*.5,fw=vF.z*vA.y*uK*mix(.11,1.,l)*(1.-.6*hose*(1.-l));vec3 T=normalize(cross(N,vec3(.02,1.,.03)));
float rill=cos(fs)+.45*cos(fs*2.3+1.3);
#ifdef GL_OES_standard_derivatives
/* an der Grenze zweier Muskeln springt die Faserrichtung: dort glatt statt zackig */
rill*=1.-smoothstep(1.25,2.1,length(vec2(dFdx(fs),dFdy(fs)))/(571.*sqrt(dot(dFdx(O),dFdx(O))+dot(dFdy(O),dFdy(O)))+.001));
#endif
N=normalize(N+T*rill*.15*fw);
if(hair>.1)N=normalize(N+T*(hn-.5)*.55*hair*min(uZm-.2,1.));
float nv=clamp(dot(N,V),0.,1.);float ao=mix(mix(.24,.55,smoothstep(1.53,1.62,O.y)),1.,smoothstep(.40,1.,vA.z));
vec3 L1=normalize(vec3(-.55,.75,.75));float kr=dot(N,L1),k=clamp(kr,0.,1.),f=clamp(dot(N,normalize(vec3(.85,.1,.4))),0.,1.),up=.5+.5*N.y;
vec3 H=normalize(L1+V);float nh=clamp(dot(N,H),0.,1.);vec3 R=reflect(-V,N);float az=atan(R.x,R.z);
float env=(box(az,-1.05,.2)+.8*box(az,1.25,.16))*smoothstep(-.35,.35,R.y)*(1.-smoothstep(.75,.98,R.y));float fr=.04+.96*pow(1.-nv,5.);
float rim=pow(1.-nv,2.8),e=vA.y*(1.-vA.y)*4.;
/* Haut: weiches Licht, das rötlich um die Kanten läuft, Falten warm statt schwarz */
vec3 skin=uB*(1.-.05*sin(O.y*31.+O.x*23.)*sin(O.z*37.));if(head>0.)skin*=1.+head*(.07*(ns(O*140.)-.5)+.07*(ns(O*520.)-.5));skin=mix(skin,skin*vec3(1.05,.84,.80),head*(.22*exp(-dot((O-vec3(.04,1.668,.06))*38.,(O-vec3(.04,1.668,.06))*38.))+.28*exp(-dot((O-vec3(0.,1.662,.098))*60.,(O-vec3(0.,1.662,.105))*60.))));
skin=mix(skin,skin*vec3(.80,.80,.84),head*.20*smoothstep(1.655,1.625,O.y)*step(1.575,O.y)*smoothstep(-.01,.03,O.z));
skin*=1.-.30*head*step(.04,O.z)*exp(-pow((O.x-.031)/.019,2.)-pow((O.y-1.6915)/.0105,2.));/* Augenhöhle: kein heller Ring wie eine Brille */
skin=mix(skin,skin*(my>0.?vec3(.84,.62,.60):vec3(.95,.69,.66)),lip*.75);skin=mix(skin,skin*.30,head*step(.055,O.z)*st(.0006-abs(my),.0007)*(1.-smoothstep(.85,1.05,mx))*.85);skin=mix(skin,vec3(.10,.07,.055),max(br*.78,lid*.75));
vec3 wrap=clamp((vec3(kr)+vec3(.42,.22,.16))/vec3(1.42,1.22,1.16),0.,1.);vec3 aoc=pow(vec3(ao),vec3(.75,1.1,1.25));
vec3 lit=(vec3(.17,.16,.17)+.10*head+.13*up+1.02*wrap*wrap+.30*f)*aoc*(1.-.13*e*vA.x);
vec3 tuch=mix(vec3(.075,.085,.10),uC*.55,max(bund,streif)*.85);tuch=mix(tuch,mix(vec3(.12,.13,.15),vec3(.80),sohle),schuh);
vec3 alb=mix(skin,tuch,stoff);alb=mix(alb,vec3(.085,.062,.05)*(.65+.8*hn),hair);vec3 ay=mix(vec3(.66,.63,.60),mix(vec3(.25,.15,.08)*(1.25-.75*smoothstep(.0038,.0060,length(a2))),vec3(.015),pu),ir);
vec3 base=alb*lit;base=mix(base,ay*(.30+.55*wrap.x)*smoothstep(.0078,.0025,a2.y)+.55*st(.0009-length(a2-vec2(-.0016,.0018)),.0005),auge);
vec3 hot=mix(uC2*.8,uC,clamp(.08+k*1.1,0.,1.))*(.16+.1*up+.8*k+.24*f)*mix(.3,1.,ao)*(1.-.22*fw*(1.-rill)*.5);
float wv=pow(.5+.5*sin(6.2832*(vF.y*.9-uT*.34)),10.);hot+=uC*(.10+.04*sin(uT*2.2)+.42*wv*mix(.5,1.,vF.z))+vec3(.10)*wv;
hot=hot*.9+mix(skin,tuch,stoff)*lit*.16;/* die Haut schimmert durch das Leuchten */
float lh=l*mix(1.,.86,hose);/* schwach = Haut mit glimmenden Fasern (hilft mit), voll = leuchtender Muskel */
vec3 c=mix(mix(base,uC*(.38+.80*k)*ao,smoothstep(.04,.34,lh)*(.20+.50*smoothstep(-.2,1.,rill))),hot,smoothstep(.40,.72,lh))+(pow(nh,26.)*mix(.13*haut*(1.-.55*head)+.10*hair+.03*stoff,.34,l)+env*mix(.05+.05*hair,.18,l)*(.35+fr*3.)*(1.-.6*head))*ao*(1.-auge)+uC*rim*mix(.36,.16,uD)*(1.-.45*head)*(.35+.65*ao)*smoothstep(-.6,.5,N.y+.3);
float s=abs(vW.y-uS);c+=uC*(exp(-s*42.)*.9+exp(-s*9.)*.16);
float a=1.;if(uM<0.)a=.3*smoothstep(-.42,0.,vW.y);gl_FragColor=vec4(c*a,a);}`;
/* Lichtpunkte, die um die Figur aufsteigen */
const K3_PV=`attribute vec2 aQ;uniform mat4 uP;uniform float uT,uZ;varying float a;void main(){float i=aQ.x,r=.34+.42*fract(i*7.31),t=fract(i*3.77+uT*(.035+.04*fract(i*5.13)));float w=i*39.+uT*.12;gl_Position=uP*vec4(cos(w)*r,t*1.9,sin(w)*r,1.);a=smoothstep(0.,.15,t)*smoothstep(1.,.6,t)*(.35+.65*fract(i*11.7));gl_PointSize=uZ*(1.6+3.*fract(i*17.3));}`;
const K3_PF=`precision highp float;uniform vec3 uC;uniform float uD;varying float a;void main(){float d=length(gl_PointCoord-.5)*2.;float g=a*(exp(-d*d*5.)-.0067)*.8;gl_FragColor=vec4(uC*g,g*uD);}`;
const K3_GV=`attribute vec2 aQ;uniform mat4 uP;varying vec2 v;void main(){v=aQ*1.05;gl_Position=uP*vec4(v.x,0.,v.y,1.);}`;
const K3_GF=`precision highp float;varying vec2 v;uniform vec3 uC;uniform vec2 uR;uniform float uT,uD;float r(float d,float w){return smoothstep(w,0.,abs(d));}
void main(){float d=length(v),a=atan(v.y,v.x);float q=r(d-.56,.008)+.35*r(d-.44,.005);q+=.75*r(d-.63,.022)*step(.5,fract((a+uT*.12)*60./6.28318));
q+=.9*r(d-.72,.007)*smoothstep(.2,.9,sin(a*2.-uT*.5));q+=.34*exp(-d*d*9.);q*=smoothstep(1.,.7,d);q=min(q,1.)*mix(.8,.6,uD);vec2 o=vec2(v.x*uR.x-v.y*uR.y,v.y*uR.x+v.x*uR.y);o.x=abs(o.x);vec2 s=(o-vec2(.122,.045))/vec2(.085,.15);float sh=exp(-dot(s,s)*1.6)*mix(.75,.38,uD);/* Schatten unter den Füßen */
gl_FragColor=vec4(uC*q*(1.-sh),max(q*mix(.55,1.,uD),sh));}`;
function k3Init(){const cv=document.createElement("canvas");cv.className="k3cv";cv.setAttribute("aria-hidden","true");const gl=cv.getContext("webgl",{alpha:true,antialias:true,premultipliedAlpha:true,powerPreference:"low-power"});if(!gl)return false;
  K3.cv=cv;K3.gl=gl;k3Res();
  cv.addEventListener("webglcontextlost",e=>{e.preventDefault();cancelAnimationFrame(K3.raf);K3.raf=0;K3.r=null;k3Wait()});cv.addEventListener("webglcontextrestored",()=>{clearTimeout(K3.wt);try{k3Res();if(K3.lost){K3.lost=K3.off=false;for(const h of document.querySelectorAll(".k3host")){h.classList.remove("flat");h.innerHTML='<span class="k3tag" aria-live="polite"></span>'}k3Scan()}k3Kick()}catch(e){k3Fail(e)}});
  let px=0,pt=0,id=null,sx=0,sy=0,st=0;cv.addEventListener("pointerdown",e=>{id=e.pointerId;px=sx=e.clientX;sy=e.clientY;st=e.timeStamp;pt=e.timeStamp;K3.vel=0;K3.to=null;K3.touch=1;try{cv.setPointerCapture(id)}catch(_){}k3Kick()});
  cv.addEventListener("pointermove",e=>{if(e.pointerId!==id)return;const d=(e.clientX-px)*.0125,dt=Math.max(4,e.timeStamp-pt)/1000;K3.yaw+=d;K3.vel=K3.vel*.6+d/dt*.4;px=e.clientX;pt=e.timeStamp;k3Kick()});
  const up=e=>{if(e.pointerId!==id)return;id=null;K3.touch=0;K3.hold=performance.now()+2600;if(e.type==="pointerup"&&e.timeStamp-st<350&&Math.hypot(e.clientX-sx,e.clientY-sy)<9){K3.vel=0;const k=k3Pick(e.clientX,e.clientY);if(k&&!(K3.zt&&K3.zk===k))k3Look(k);else k3Out();return}if(e.timeStamp-pt>90)K3.vel=0;k3Kick()};cv.addEventListener("pointerup",up);cv.addEventListener("pointercancel",up);
  if(window.IntersectionObserver)(K3.io=new IntersectionObserver(L=>{K3.see=L[L.length-1].isIntersecting;if(K3.see)k3Kick(true)},{threshold:.15})).observe(cv);
  window.addEventListener("resize",()=>k3Kick(true));document.addEventListener("visibilitychange",()=>{if(!document.hidden){if(!K3.r&&!K3.off)k3Wait();k3Kick(true)}});return true}
/* 3D-Umgebung weg: 4 s sichtbar warten, dann die gezeichnete Karte; kommt sie später zurück, kehrt die Figur wieder */
function k3Wait(){clearTimeout(K3.wt);K3.wt=setTimeout(()=>{if(K3.r||K3.off||document.hidden)return;k3Fail(new Error("3D-Umgebung verloren"));K3.lost=true},4000)}
/* Modell und Programme in die Grafikkarte laden (auch nach einem Kontextverlust) */
function k3Res(){const gl=K3.gl;gl.getExtension("OES_standard_derivatives");const s=atob(K3_DATA),u=new Uint8Array(s.length);for(let i=0;i<u.length;i++)u[i]=s.charCodeAt(i);const[nv,ni]=new Uint32Array(u.buffer,0,2);
  const prog=(a,b)=>{const p=gl.createProgram();for(const[t,c]of[[gl.VERTEX_SHADER,a],[gl.FRAGMENT_SHADER,b]]){const h=gl.createShader(t);gl.shaderSource(h,c);gl.compileShader(h);if(!gl.getShaderParameter(h,gl.COMPILE_STATUS)&&!gl.isContextLost())throw new Error("3D-Shader: "+gl.getShaderInfoLog(h));gl.attachShader(p,h)}gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS)&&!gl.isContextLost())throw new Error("3D-Programm: "+gl.getProgramInfoLog(p));return p};
  const buf=(t,d)=>{const b=gl.createBuffer();gl.bindBuffer(t,b);gl.bufferData(t,d,gl.STATIC_DRAW);return b};let o=8;const cut=n=>{const x=u.subarray(o,o+n);o+=n;return x};
  const r={ni,p:prog(K3_V,K3_F),g:prog(K3_GV,K3_GF),u:{}};r.pos=buf(gl.ARRAY_BUFFER,cut(nv*6));r.idx=buf(gl.ELEMENT_ARRAY_BUFFER,cut(ni*2));r.nor=buf(gl.ARRAY_BUFFER,cut(nv*3));r.att=buf(gl.ARRAY_BUFFER,cut(nv*3));r.fib=buf(gl.ARRAY_BUFFER,cut(nv*3));r.q=prog(K3_PV,K3_PF);r.dot=buf(gl.ARRAY_BUFFER,new Float32Array(Array.from({length:84},(_,i)=>i%2?0:(i/2+.5)/42)));r.quad=buf(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]));
  for(const k of["uP","uR","uF","uT","uI","uL","uE","uB","uC","uC2","uS","uD","uM","uK","uZm"])r.u[k]=gl.getUniformLocation(r.p,k);for(const k of["uP","uC","uT","uD","uR","uZ"]){r.u["g"+k]=gl.getUniformLocation(r.g,k);r.u["q"+k]=gl.getUniformLocation(r.q,k)}K3.P3=new Int16Array(u.buffer.slice(8,8+nv*6));K3.G3=u.slice(8+nv*9+ni*2,8+nv*12+ni*2);K3.r=r}
function k3Fail(e){hgErr("3D-Figur",e);K3.off=true;cancelAnimationFrame(K3.raf);K3.raf=0;if(K3.cv)K3.cv.remove();for(const h of document.querySelectorAll(".k3host"))k3Flat(h)}
function k3Flat(h){const g=k3Map(h);h.classList.add("flat");h.innerHTML=mkMap(k=>g[k]>=1?"lv2":g[k]?"lv1":"lv0")}
const k3Map=h=>{const g={};for(const x of(h.dataset.k3||"").split(" ")){const[k,v]=x.split(":");if(k)g[k]=+v}return g};
/* Farben des Designs */
function k3Col(){const cs=getComputedStyle(document.documentElement);const hex=n=>{const m=/^#([0-9a-f]{6})/i.exec(cs.getPropertyValue(n).trim());const v=m?parseInt(m[1],16):0x36e2ff;return[v>>16&255,v>>8&255,v&255].map(x=>x/255)};const bg=hex("--bg"),c=hex("--arc"),c2=hex("--arc2");const day=bg[0]+bg[1]+bg[2]>1.5;
  return{day,c,c2,b:day?[.80,.60,.49]:[.72,.515,.41]}}/* b = Hautton */
function k3Draw(now){const{gl,r,cv}=K3;if(!r)return;const w=cv.clientWidth,h=cv.clientHeight;if(!w||!h)return;const q=Math.min(K3.lo?1.25:2,window.devicePixelRatio||1),W=Math.round(w*q),H=Math.round(h*q);if(cv.width!==W||cv.height!==H){cv.width=W;cv.height=H}
  const t=(now-K3.t0)/1000,C=K3.col||(K3.col=k3Col());gl.viewport(0,0,W,H);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  /* Kamera: leicht von oben, Blick auf die Körpermitte */
  const z=K3.zm,D=6.2,pit=.13-.05*z,cy=.875+(K3.zy-.875)*z,n=.5,f=20,F=(1+1.15*z)/Math.tan(.166),a=W/H,cp=Math.cos(pit),sp=Math.sin(pit);K3.pv={F,a,cp,sp,cy,D};const E=[0,cy+D*sp,D*cp];const A=-(f+n)/(f-n),B=-2*f*n/(f-n);
  const P=new Float32Array([F/a,0,0,0, 0,F*cp,-sp*A,sp, 0,-F*sp,-cp*A,cp, 0,-F*cp*cy,A*(sp*cy-D)+B,D-sp*cy]);
  P[6]=sp*A;P[7]=-sp;P[10]=cp*A;P[11]=-cp;P[14]=A*(-sp*cy-D)+B;P[15]=sp*cy+D;
  gl.enable(gl.BLEND);gl.enable(gl.CULL_FACE);gl.enable(gl.DEPTH_TEST);
  const fk=Math.min(1,Math.max(.25,(H*(1+1.15*z)/2.1*.011-2.2)/2.6));/* Fasern nur so stark, wie der Bildschirm sie sauber zeigen kann */
  const L=new Float32Array(10);for(let i=0;i<9;i++){const x=Math.min(1,Math.max(0,(t-K3.at[i])/.7));K3.fl[i]*=.965;L[i]=K3.lv[i]*x*x*(3-2*x)*(1+.0)+K3.fl[i]*.35*Math.abs(Math.sin(now/130))}
  const u=r.u,at=(p,n,b,s,ty,nm)=>{const l=gl.getAttribLocation(p,n);if(l<0)return;gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,s,ty,nm,0,0)};
  const body=()=>{gl.useProgram(r.p);at(r.p,"aP",r.pos,3,gl.SHORT,true);at(r.p,"aN",r.nor,3,gl.BYTE,true);at(r.p,"aA",r.att,3,gl.UNSIGNED_BYTE,false);at(r.p,"aF",r.fib,3,gl.UNSIGNED_BYTE,false);gl.uniform1f(u.uK,fk);gl.uniform1f(u.uZm,1+1.15*z);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,r.idx);gl.uniformMatrix4fv(u.uP,false,P);gl.uniform2f(u.uR,Math.cos(K3.yaw),Math.sin(K3.yaw));gl.uniform1f(u.uT,t);gl.uniform1fv(u.uL,L);gl.uniform3fv(u.uE,E);gl.uniform3fv(u.uB,C.b);gl.uniform3fv(u.uC,C.c);gl.uniform3fv(u.uC2,C.c2);gl.uniform1f(u.uD,C.day?1:0);gl.uniform1f(u.uS,t<2?t*1.25-.1:9)};
  const half=(y,inv)=>{for(const x of[1,-1]){gl.uniform3f(u.uF,x,y,1);gl.frontFace(x*y>0!==inv?gl.CCW:gl.CW);gl.drawElements(gl.TRIANGLES,r.ni,gl.UNSIGNED_SHORT,0)}};
  gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);if(!K3.lo){body();gl.uniform1f(u.uI,0);gl.uniform1f(u.uM,-1);half(-1,false)}gl.clear(gl.DEPTH_BUFFER_BIT);/* Spiegelung im Boden */
  gl.useProgram(r.g);gl.disable(gl.CULL_FACE);gl.depthMask(false);at(r.g,"aQ",r.quad,2,gl.FLOAT,false);gl.uniformMatrix4fv(u.guP,false,P);gl.uniform3fv(u.guC,C.c);gl.uniform1f(u.guT,t);gl.uniform1f(u.guD,C.day?1:0);gl.uniform2f(u.guR,Math.cos(K3.yaw),Math.sin(K3.yaw));gl.drawArrays(gl.TRIANGLE_STRIP,0,4);gl.depthMask(true);gl.enable(gl.CULL_FACE);
  body();gl.uniform1f(u.uM,1);gl.uniform1f(u.uI,0);half(1,false);
  gl.depthMask(false);gl.uniform1f(u.uK,.55);gl.uniform1f(u.uI,.014);half(1,true);if(!K3.lo){gl.uniform1f(u.uK,.3);gl.uniform1f(u.uI,.034);half(1,true)}/* Leuchten um die aktiven Muskeln */
  gl.useProgram(r.q);at(r.q,"aQ",r.dot,2,gl.FLOAT,false);gl.uniformMatrix4fv(u.quP,false,P);gl.uniform3fv(u.quC,C.c);gl.uniform1f(u.quT,t);gl.uniform1f(u.quD,C.day?1:0);gl.uniform1f(u.quZ,q*(1+z));gl.drawArrays(gl.POINTS,0,42);gl.depthMask(true)}
const k3Live=()=>{const o=$("#train");return K3.cv&&K3.cv.isConnected&&K3.see&&!document.hidden&&(!o||o.hidden||o.contains(K3.cv))&&!miVis("sheetBg")&&!miVis("onb")};
function k3Step(now){K3.raf=0;if(!k3Live())return;const dt=Math.min(.05,(now-K3.last)/1000);/* ruckelt es dauerhaft (unter etwa 24 Bildern je Sekunde), schaltet die Figur auf einfachere Darstellung */if(!K3.lo){const g=now-K3.last;K3.ms=g>0&&g<400?(K3.ms||16)*.93+g*.07:K3.ms;if(K3.ms>42&&++K3.nf>30)K3.lo=true;else if(!(K3.ms>42))K3.nf=0}
  K3.last=now;if(K3.zt&&now>K3.zu&&!K3.touch)k3Out();K3.zm+=(K3.zt-K3.zm)*Math.min(1,dt*4.5);if(Math.abs(K3.zt-K3.zm)<.002)K3.zm=K3.zt;const still=reduce&&!K3.touch;
  if(!K3.touch){if(K3.to!=null){const d=K3.to-K3.yaw;K3.yaw+=d*Math.min(1,dt*5.5);if(Math.abs(d)<.004){K3.to=null;K3.hold=now+2600}}
    else if(Math.abs(K3.vel)>.05){K3.yaw+=K3.vel*dt;K3.vel*=Math.exp(-dt*3)}else if(now>(K3.hold||0)&&!still)K3.yaw+=dt*.55}
  try{k3Draw(now)}catch(e){k3Fail(e);return}
  if(still&&K3.to==null&&K3.zm===K3.zt&&!K3.zt&&Math.abs(K3.vel)<=.05&&now-K3.t0>2600)return;if(now<K3.idle||K3.touch)K3.raf=requestAnimationFrame(k3Step)}
/* soft: nur wieder zeichnen, Uhr für den Stillstand nicht kürzen */
function k3Kick(soft){const n=performance.now();K3.idle=Math.max(K3.idle,n+(soft?4:K3_S)*1000);if(!K3.raf&&K3.cv){K3.last=n;K3.raf=requestAnimationFrame(k3Step)}}
function k3Scan(){const nc=$("#nextCard"),kh=$("#k3Home");if(nc&&kh){const a=$("#coCard")||$("#d2Card")||nc;if(a.nextElementSibling!==kh)a.after(kh)}/* Hinweise mit einer Entscheidung bleiben direkt unter der nächsten Einheit */const L=[...document.querySelectorAll(".k3host")],o=$("#train");const h=L.find(x=>o&&!o.hidden&&o.contains(x))||L.find(x=>!(o&&o.contains(x)));if(!h||h.classList.contains("flat"))return;
  if(!K3.cv&&!K3.off){try{if(!k3Init())K3.off=true}catch(e){k3Fail(e);return}}if(K3.off){k3Flat(h);return}
  for(const b of h.parentElement.querySelectorAll("[data-k3m]"))b.onclick=()=>k3Look(b.dataset.k3m);
  if(K3.cv.parentElement===h)return;h.appendChild(K3.cv);K3.col=null;if(K3.io){K3.see=false;K3.io.unobserve(K3.cv);K3.io.observe(K3.cv)}/* frische Meldung, ob die Figur wirklich zu sehen ist */
  const g=k3Map(h),key=h.dataset.k3+h.dataset.w;if(K3.key!==key){K3.key=key;K3.t0=performance.now();const top=(h.dataset.k3||"").split(":")[0];K3.yaw=(K3_YAW[top]||0)-.75;/* Start mit Blick auf den Muskel mit den meisten Sätzen */K3.vel=0;K3.to=null;K3.idle=0;K3.zm=K3.zt=0;K3.fl.fill(0);let n=0;K3.lv.fill(0);MG.forEach(([k],i)=>{K3.lv[i]=g[k]||0;K3.at[i]=g[k]?.9+n++*.22:0});k3Kick()}else k3Kick(true);if(K3.zt)k3Mark(K3.zk)}
/* Zu einem Muskel drehen und heranzoomen; ohne Berührung geht es nach 6 s zurück zur ganzen Figur */
function k3Look(k){const b=K3_YAW[k]||0,i=MG.findIndex(x=>x[0]===k);K3.to=b+Math.round((K3.yaw-b)/(2*Math.PI))*2*Math.PI;K3.vel=0;K3.fl[i]=1;K3.zk=k;K3.zy=K3_Y[k];K3.zt=1;K3.zu=performance.now()+6000;k3Mark(k);k3Kick()}
function k3Out(){K3.zt=0;K3.zk=null;K3.hold=performance.now()+700;k3Mark(null);k3Kick(true)}
function k3Mark(k){const h=K3.cv&&K3.cv.parentElement;if(!h)return;const c=h.parentElement;for(const b of c.querySelectorAll("[data-k3m]"))b.classList.toggle("on",b.dataset.k3m===k);const t=h.querySelector(".k3tag");if(!t)return;t.classList.toggle("on",!!k);if(!k)return;
  const b=c.querySelector(`[data-k3m="${k}"]`),n=b&&b.querySelector("b");t.textContent=MG.find(x=>x[0]===k)[1]+(n?` · ${n.textContent} ${+n.textContent===1?"Satz":"Sätze"}`:b?" · hilft mit":h.dataset.w==="vor"?" · heute nicht dran":" · heute nicht trainiert")}
/* Welcher Muskel liegt unter dem Finger? Nächster Modellpunkt im Umkreis, der vorn liegt */
function k3Pick(cx,cy){const v=K3.pv,r=K3.cv.getBoundingClientRect();if(!v||!K3.P3)return null;const X=cx-r.left,Y=cy-r.top,c=Math.cos(K3.yaw),s=Math.sin(K3.yaw),W=r.width/2,H=r.height/2;let best=null,bd=1e9;
  for(const m of[1,-1])for(let i=0,n=K3.G3.length/3;i<n;i++){let x=K3.P3[i*3]/32767*2,y=K3.P3[i*3+1]/32767*2;const w0=Math.min(1,Math.max(0,(x-.165-(1.42-y)*.12)/.04))*Math.min(1,Math.max(0,(1.46-y)/.12));if(w0){const ca=Math.cos(.1*w0),sa=Math.sin(.1*w0),dx=x-.19,dy=y-1.42;x=.19+dx*ca-dy*sa;y=1.42+dx*sa+dy*ca}x*=m;y-=v.cy;const z=K3.P3[i*3+2]/32767*2;const wx=x*c+z*s,wz=z*c-x*s;const ey=y*v.cp-wz*v.sp,ez=y*v.sp+wz*v.cp,w=v.D-ez;const px=W+wx*v.F/v.a/w*W,py=H-ey*v.F/w*H;const d=Math.hypot(px-X,py-Y);if(d<9){const q=w+d*.02;if(q<bd){bd=q;best=K3.G3[i*3]}}}
  return best!=null&&best<9?MG[best][0]:null}
/* Karte: g = Sätze je Muskelgruppe, sec = Gruppen, die nur mithelfen */
function k3Card(id,w,title,g,sec,note){const L=MG.filter(([k])=>g[k]).sort((a,b)=>g[b[0]]-g[a[0]]),M=MG.filter(([k])=>!g[k]&&sec.has(k));if(!L.length)return"";queueMicrotask(()=>{try{k3Scan()}catch(e){hgErr("3D-Figur",e)}});
  return`<div class="card k3card" id="${id}"><div class="row between"><div class="label">${title}</div><span class="muted fine">${note}</span></div>
   <div class="k3host" data-w="${w}" data-k3="${[...L.map(([k])=>k+":1"),...M.map(([k])=>k+":.38")].join(" ")}"><span class="k3tag" aria-live="polite"></span></div>
   <div class="k3chips">${L.map(([k,l])=>`<button class="chip" data-k3m="${k}">${l}<b class="num">${g[k]}</b></button>`).join("")}${M.map(([k,l])=>`<button class="chip sec" data-k3m="${k}">${l}<small>hilft mit</small></button>`).join("")}</div>
   <div class="muted fine">Zahl = Sätze. Dreh die Figur mit dem Finger. Tippe auf einen Muskel, dann zoomt sie heran.</div></div>`}
const k3Sec=L=>new Set(L.map(x=>mgSecOf(x)).filter(Boolean));
/* vor dem Training: Startseite, direkt unter der nächsten Einheit */
{const _h=renderHome;renderHome=function(){_h();try{const c=$("#nextCard"),I=HERO_IT;if(!c||!I)return;const g={};for(const i of I.items){const m=mgOf(i.ex);if(m)g[m]=(g[m]||0)+(+i.sets||0)}
  c.insertAdjacentHTML("afterend",k3Card("k3Home","vor",I.ss?"Das trainierst du gerade":"Diese Muskeln sind dran",g,k3Sec(I.items.map(i=>i.ex)),"Training "+I.key))}catch(e){hgErr("3D-Figur: Startseite",e)}};RENDER.home=renderHome}
/* Blatt geschlossen: Figur darunter weiterzeichnen */
{const _c=closeSheet;closeSheet=function(...a){const r=_c(...a);if(K3.cv)k3Kick(true);return r}}
