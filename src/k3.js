/* 3.39 (@ Joschy): 3D-Körper vor und nach dem Training. Zeigt, welche Muskeln der Trainingstag trifft; drehbar mit dem Finger, Tipp auf einen Muskelnamen dreht die Figur dorthin.
   WebGL ohne fremde Bibliothek, Modell aus koerper3d.js (erzeugt von tools/koerper_mesh.py). Ohne WebGL erscheint die gezeichnete Karte (mkMap).
   Es gibt genau EINE Zeichenfläche, sie wandert in den sichtbaren Platzhalter (.k3host): so entsteht beim Neuzeichnen der Startseite keine neue 3D-Umgebung.
   Sie macht zufällige Übungen zu den Muskeln des Tages vor (bewegung.js). Nur Anzeige, speichert nichts. Nach K3_S Sekunden ohne Berührung steht die Figur still (Akku). */
const K3_S=90,K3_YAW={brust:.25,ruecken:3.45,schulter:.75,bizeps:.55,trizeps:2.5,vorn:-.35,hinten:3.5,waden:3.5,rumpf:.2};
const K3={cv:null,gl:null,off:false,host:null,yaw:-.5,vel:0,zm:0,zt:0,cx:0,cy:.885,zo:0,zu:0,lo:false,ms:0,nf:0,to:null,t0:0,last:0,touch:0,idle:0,raf:0,see:true,lv:new Float32Array(10),fl:new Float32Array(10),at:new Float32Array(10)};
const /* Blickpunkt beim Heranzoomen: Knochen und Lage am Körper, wandert in der Übung mit */K3_A={brust:[2,1.37],ruecken:[2,1.33],schulter:[2,1.39],bizeps:[2,1.28],trizeps:[2,1.29],vorn:[0,.80],hinten:[0,.83],waden:[12,.38],rumpf:[1,1.18]};
const K3_V=`attribute vec3 aP,aN,aA,aF,aB;attribute vec2 aW;uniform mat4 uP;uniform vec2 uR;uniform vec3 uF;uniform vec4 uQ[60];uniform float uT,uI,uL[10],uV[11];varying vec3 vN,vW,vA,vF,vO;varying vec4 vR;varying float vK;
/* macht proportion() aus tools/koerper_mesh.py am Kopf und im Bereich der Hose rückgängig: dort sitzen Haare, Gesicht und Stoff */
vec3 ur(vec3 p){float h=smoothstep(1.48,1.54,p.y);return vec3(p.x,p.y>.65&&p.y<1.12?(p.y-.042)/1.05:p.y+.019*h,p.z-.015*h);}
void main(){vec3 p=aP*2.;vO=ur(p);vR=vec4(p,p.x>.25&&p.y<1.?smoothstep(.985,.93,p.y)*clamp(-aN.x*1.5,-1.,1.):0.);/* Hand: 1 Handfläche, -1 Handrücken */vec3 n=normalize(aN);int g=int(aA.x+.5);float l=0.,m=0.;for(int i=0;i<9;i++)if(i==g){l=uL[i];m=uV[i];}
/* Muskel spannt sich an: Bauch wird dicker, am Ansatz bleibt er flach */
float e=aA.y/255.,t=aF.y/255.,am=g==3?.012:g==4?.008:g==8?.002:g==1?.005:.006;vK=m;float sp=e*m*am;p+=n*sp*sin(3.1416*clamp(t,0.,1.));if(g>2&&g<8)n=normalize(n+vec3(0.,sp*3.1416*cos(3.1416*t)/.27,0.));
/* gehobener Arm: Innenseite wird schlanker, sonst hängt sie durch */
float wa=(aB.x==6.?aW.x:0.)+(aB.y==6.?aW.y:0.)+(aB.z==6.?1.-aW.x-aW.y:0.);
/* Oberarm dreht sich, der Schultermuskel bleibt: die Drehung verteilt sich bis zum Ellbogen */
if(wa>.01){vec3 sj=vec3(.184,1.424,-.010),u=normalize(vec3(-.072,.213,-.012)),q=p-sj;float h=-dot(q,u)/.225,w=-uV[10]*wa*(1.-smoothstep(.05,1.,h)),c=cos(w),s=sin(w);p=sj+q*c+cross(u,q)*s+u*dot(u,q)*(1.-c);n=n*c+cross(u,n)*s+u*dot(u,n)*(1.-c);}
if(uV[9]>0.){vec3 ax=vec3(.072,-.213,.012),c=vec3(.184,1.424,-.010)+ax*clamp(dot(p-vec3(.184,1.424,-.010),ax)/.0507,0.,1.);float ix=p.x-c.x;p.x-=ix*.52*uV[9]*wa*smoothstep(0.,.05,-ix);
/* Arm oben: Schulterkappe, Brust und Flanke quellen nicht hervor */
vec3 sj=vec3(.184,1.424,-.010),q=p-sj;p-=q*vec3(.20,.07,.10)*uV[9]*smoothstep(.15,.05,length(q))*smoothstep(.0,.5,wa);
float fl=uV[9]*(1.-wa)*smoothstep(.09,.17,p.x)*smoothstep(1.12,1.22,p.y)*(1.-smoothstep(1.34,1.43,p.y));p.x-=.020*fl;p.z-=(p.z+.01)*.14*fl;
vec2 ah=(p.xy-vec2(.186,1.270))/vec2(.050,.085);float aw=uV[9]*exp(-dot(ah,ah));p.y+=.085*aw;p.x-=.012*aw;}
float b=smoothstep(1.02,1.3,p.y)*(1.-smoothstep(1.42,1.53,p.y))*(1.-smoothstep(.15,.19,p.x));p+=n*b*.004*(1.+sin(uT*1.5))+n*uI*e;
/* Skelett: bis zu drei Knochen je Punkt, als Dual-Quaternionen gemischt (Gelenke knicken nicht ein) */
int i0=int(aB.x+.5)*2,i1=int(aB.y+.5)*2,i2=int(aB.z+.5)*2;vec4 q0=uQ[i0],q1=uQ[i1],q2=uQ[i2];float w1=dot(q0,q1)<0.?-aW.y:aW.y,w2=max(0.,1.-aW.x-aW.y);if(dot(q0,q2)<0.)w2=-w2;
vec4 r=q0*aW.x+q1*w1+q2*w2,d=uQ[i0+1]*aW.x+uQ[i1+1]*w1+uQ[i2+1]*w2;float le=1./length(r);r*=le;d*=le;
p+=2.*cross(r.xyz,cross(r.xyz,p)+r.w*p)+2.*(r.w*d.xyz-d.w*r.xyz+cross(r.xyz,d.xyz));n+=2.*cross(r.xyz,cross(r.xyz,n)+r.w*n);
p.x*=uF.x;n.x*=uF.x;p.y*=uF.y;n.y*=uF.y;vA=vec3(l,e,mix(aA.z/255.,1.,uV[9]*.35*smoothstep(.16,.06,length(aP*2.-vec3(.20,1.30,0.)))));vF=vec3((aF.x-128.)*.00126,t,aF.z/255.);
vec3 q=vec3(p.x*uR.x+p.z*uR.y,p.y,p.z*uR.x-p.x*uR.y);vN=vec3(n.x*uR.x+n.z*uR.y,n.y,n.z*uR.x-n.x*uR.y);vW=q;gl_Position=uP*vec4(q,1.);}`;
/* Kurzhanteln: Drehkörper entlang der Griffachse */
const K3_HV=`attribute vec3 aP,aN;uniform mat4 uP;uniform vec2 uR;uniform vec3 uF,uO;uniform vec4 uA;varying vec3 vN,vW,vO;vec3 ro(vec3 v){return v+2.*cross(uA.xyz,cross(uA.xyz,v)+uA.w*v);}
void main(){vO=aP;vec3 p=ro(aP*uF.z)+uO,n=ro(aN);p.x*=uF.x;n.x*=uF.x;p.y*=uF.y;n.y*=uF.y;vec3 q=vec3(p.x*uR.x+p.z*uR.y,p.y,p.z*uR.x-p.x*uR.y);vN=vec3(n.x*uR.x+n.z*uR.y,n.y,n.z*uR.x-n.x*uR.y);vW=q;gl_Position=uP*vec4(q,1.);}`;
const K3_HF=`precision highp float;varying vec3 vN,vW,vO;uniform vec3 uE,uC;uniform float uM;void main(){vec3 N=normalize(vN),V=normalize(uE-vW),L=normalize(vec3(-.55,.75,.75));float k=max(dot(N,L),0.),h=pow(max(dot(N,normalize(L+V)),0.),40.),z=abs(vO.z),g=step(z,.0585)*step(length(vO.xy),.018),ri=step(.0015,abs(z-.088))*.0+smoothstep(.0035,.0025,abs(z-.088));
vec3 c=mix(vec3(.085,.09,.10),vec3(.50,.52,.55),g)*(.35+.9*k)+h*mix(.28,.8,g);c=mix(c,uC*(.5+.6*k),ri*(1.-g));c+=uC*pow(1.-max(dot(N,V),0.),3.)*.3;float a=uM<0.?.3*smoothstep(-.42,0.,vW.y):1.;gl_FragColor=vec4(c*a,a);}`;
/* Licht: Hauptlicht links oben, Gegenlicht, zwei Studio-Leuchten als Spiegelung, Muskelfasern als feine Rillen, Lichtwelle entlang der aktiven Muskeln */
const K3_F=`#extension GL_OES_standard_derivatives : enable
precision highp float;varying vec3 vN,vW,vA,vF,vO;varying vec4 vR;varying float vK;uniform vec3 uE,uB,uC,uC2;uniform float uT,uI,uS,uD,uM,uK,uZm;
/* Haaransatz, gleiche Formel wie hairline() in tools/koerper_mesh.py */
float hl(vec3 o){return o.y-1.634-.121*smoothstep(-.035,.05,o.z)-.007*smoothstep(.02,.05,o.x)*smoothstep(0.,.05,o.z);}
float st(float d,float w){return smoothstep(-w,w,d);}
/* weiches Rauschen für Haut, Brauen und Haare */
float hs(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float ns(vec3 p){vec3 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return mix(mix(mix(hs(i),hs(i+vec3(1,0,0)),f.x),mix(hs(i+vec3(0,1,0)),hs(i+vec3(1,1,0)),f.x),f.y),mix(mix(hs(i+vec3(0,0,1)),hs(i+vec3(1,0,1)),f.x),mix(hs(i+vec3(0,1,1)),hs(i+vec3(1,1,1)),f.x),f.y),f.z);}
/* Fingernagel: x = Nagel, y = Rand dunkler. Die Werte stehen fest im Text, das spart Speicher auf schwachen Grafikchips */
vec2 nag(vec2 o,vec3 R,vec3 c,vec3 d,vec3 h,float w){vec3 q=R-c;float a=dot(q,d)/.0062,b=dot(q,cross(d,h))/w,r=pow(a*a*a*a+b*b*b*b,.25),s=step(-.0035,dot(q,h));return vec2(max(o.x,s*(1.-smoothstep(.90,1.04,r))),o.y*(1.-.30*s*smoothstep(.95,1.06,r)*(1.-smoothstep(1.06,1.30,r))));}
float box(float a,float c,float w){return exp(-(a-c)*(a-c)/(w*w));}
void main(){vec3 N=normalize(vN),V=normalize(uE-vW);float l=vA.x*vA.y;
if(uI>0.){float a=l*pow(clamp(-dot(N,V),0.,1.),1.5)*(.65+.12*sin(uT*2.2)+.7*vK)*uK;gl_FragColor=vec4(uC*a,uD*a);return;}
vec3 O=vO;float w=.0007+.0011/uZm;
/* Flächen: Haare, Hose, Schuhe, Augen, Brauen, Lippen – je Bildpunkt aus der Lage am Körper berechnet, darum scharf */
float head=smoothstep(1.555,1.60,O.y),ohr=length((O-vec3(.082,1.682,-.010))/vec3(.014,.034,.024));
float hn=head>0.?ns(vec3(O.x*900.,O.y*330.,O.z*330.)+9.):.5,hair=head*smoothstep(-.006,.014,hl(O)+(hn-.5)*.016)*smoothstep(1.,1.25,ohr),hose=st(.972+O.z*.10-O.y,w)*st(O.y-.705-O.x*.10,w)*step(O.x,.24),schuh=st(.098-O.z*.12-O.y,w);
float bund=hose*st(O.y-.944-O.z*.10,w),streif=hose*st(.010-abs(O.z+.004),w)*step(.11,O.x),sohle=schuh*st(.024-O.y,w);
vec2 a2=O.xy-vec2(.0305,1.6932);float auge=head*step(.05,O.z)*st(.01285-length(O-vec3(.031,1.693,.0655)),.00025),ir=st(.0061-length(a2),w*.7),pu=st(.0027-length(a2),w*.6);
float bl=fract(uT*.21+.08*sin(uT*.13));bl=smoothstep(0.,.014,bl)*smoothstep(.042,.026,bl);auge*=step(a2.y,.0085-.019*bl);/* Blinzeln */
float lid=head*step(.055,O.z)*(1.-auge)*st(.0010+w*.25-abs(a2.y-.0056+a2.x*a2.x*26.),.0008+w*.2)*step(abs(a2.x),.0140);
float br=head<.01?0.:head*step(.035,O.z)*(.55+.6*ns(vec3(O.x*1100.-O.y*900.,O.y*500.,1.)))*st(.0030*(1.1-.6*smoothstep(.03,.054,O.x))-abs(O.y-1.7150-(O.x-.03)*.10+(O.x-.034)*(O.x-.034)*9.),.0012)*smoothstep(.009,.015,O.x)*(1.-smoothstep(.050,.056,O.x));
float mx=abs(O.x)/.0245,my=O.y-1.6284,lo=sqrt(max(0.,1.-mx*mx)),lip=head*step(.055,O.z)*step(mx,1.)*st((my>0.?.0066*lo*(1.-.35*mx)-.0011*exp(-mx*mx*90.):.0088*lo)-abs(my),.0010);
float stoff=max(hose,schuh),haut=(1.-stoff)*(1.-hair)*(1.-auge);
float fs=vF.x*571.+sin(vF.y*17.)*.5,fw=vF.z*vA.y*uK*mix(.11+.45*vK,1.+.35*vK,l)*(1.-.6*hose*(1.-l));vec3 T=normalize(cross(N,vec3(.02,1.,.03)));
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
/* Hände: helle Handfläche mit Linien und Beugefalten, Knöchelfalten außen, Fingernägel */
float na=0.;if(vR.x>.25&&vR.y<.97){vec3 R=vR.xyz;float hf=smoothstep(.1,.7,vR.w),hr=smoothstep(.1,.7,-vR.w),wl=.0007+.0004/uZm;
vec2 nn=vec2(0.,1.);
${[0,1,2,3,4].map(i=>"nn=nag(nn,R,"+[0,1,2].map(k=>"vec3("+K3_N.slice(i*9+k*3,i*9+k*3+3).map(v=>v.toFixed(4)).join()+")").join()+(i===4?",.0062":",.0050")+");").join("")}na=nn.x;skin*=nn.y;
skin=mix(skin,skin*vec3(1.16,1.04,1.02)+.035,hf*.9);
float z=R.z-.05,li=max(st(wl-abs(R.y-.898-z*.55-z*z*9.),wl)*step(-.022,z)*step(z,.030),max(st(wl-abs(R.y-.914-z*.75+z*z*7.),wl)*step(-.018,z)*step(z,.036),st(wl-abs(z-.012+(R.y-.915)*(R.y-.915)*9.),wl)*step(abs(R.y-.915+.004),.026)));
skin*=1.-.26*hf*li;}
skin=mix(skin,skin*vec3(1.16,1.10,1.10)+vec3(.085,.07,.07),na);
vec3 wrap=clamp((vec3(kr)+vec3(.42,.22,.16))/vec3(1.42,1.22,1.16),0.,1.);vec3 aoc=pow(vec3(ao),vec3(.75,1.1,1.25));
vec3 lit=(vec3(.17,.16,.17)+.10*head+.13*up+1.02*wrap*wrap+.30*f)*aoc*(1.-.13*e*vA.x);
vec3 tuch=mix(vec3(.075,.085,.10),uC*.55,max(bund,streif)*.85);tuch=mix(tuch,mix(vec3(.12,.13,.15),vec3(.80),sohle),schuh);
vec3 alb=mix(skin,tuch,stoff);alb=mix(alb,vec3(.085,.062,.05)*(.65+.8*hn),hair);vec3 ay=mix(vec3(.66,.63,.60),mix(vec3(.25,.15,.08)*(1.25-.75*smoothstep(.0038,.0060,length(a2))),vec3(.015),pu),ir);
vec3 base=alb*lit;base=mix(base,ay*(.30+.55*wrap.x)*smoothstep(.0078,.0025,a2.y)+.55*st(.0009-length(a2-vec2(-.0016,.0018)),.0005),auge);
vec3 hot=mix(uC2*.8,uC,clamp(.08+k*1.1,0.,1.))*(.16+.1*up+.8*k+.24*f)*mix(.3,1.,ao)*(1.-.22*fw*(1.-rill)*.5);
float wv=pow(.5+.5*sin(6.2832*(vF.y*.9-uT*.34)),10.);hot+=uC*(.10+.04*sin(uT*2.2)+.42*wv*mix(.5,1.,vF.z))+vec3(.10)*wv;
hot=hot*(.58+.34*vK)+mix(skin,tuch,stoff)*lit*.16;/* die Haut schimmert durch das Leuchten */
float lh=l*mix(1.,.86,hose)*(1.-(1.-hose)*smoothstep(.925,.94,O.y)*(1.-smoothstep(.985,1.02,O.y))*smoothstep(.06,.01,O.z));/* schwach = Haut mit glimmenden Fasern (hilft mit), voll = leuchtender Muskel */
vec3 c=mix(mix(base,uC*(.38+.80*k)*ao,smoothstep(.04,.34,lh)*(.52+.32*smoothstep(-.2,1.,rill))),hot,smoothstep(.40,.72,lh))+(pow(nh,26.)*mix(.13*haut*(1.-.55*head)+.10*hair+.03*stoff,.34,l)+env*mix(.05+.05*hair,.18,l)*(.35+fr*3.)*(1.-.6*head))*ao*(1.-auge)+uC*rim*mix(.36,.16,uD)*(1.-.45*head)*(.35+.65*ao)*smoothstep(-.6,.5,N.y+.3);
c=mix(c,tuch*lit+uC*(.05+.13*k)*ao,stoff*.93*smoothstep(.04,.40,lh));/* Hose bleibt Hose: der Stoff leuchtet nur schwach */
float s=abs(vW.y-uS);c+=uC*(exp(-s*42.)*.9+exp(-s*9.)*.16);
float a=1.;if(uM<0.)a=.3*smoothstep(-.42,0.,vW.y);gl_FragColor=vec4(c*a,a);}`;
/* Lichtpunkte, die um die Figur aufsteigen */
const K3_PV=`attribute vec2 aQ;uniform mat4 uP;uniform float uT,uZ;varying float a;void main(){float i=aQ.x,r=.34+.42*fract(i*7.31),t=fract(i*3.77+uT*(.035+.04*fract(i*5.13)));float w=i*39.+uT*.12;gl_Position=uP*vec4(cos(w)*r,t*1.9,sin(w)*r,1.);a=smoothstep(0.,.15,t)*smoothstep(1.,.6,t)*(.35+.65*fract(i*11.7));gl_PointSize=uZ*(1.6+3.*fract(i*17.3));}`;
const K3_PF=`precision highp float;uniform vec3 uC;uniform float uD;varying float a;void main(){float d=length(gl_PointCoord-.5)*2.;float g=a*(exp(-d*d*5.)-.0067)*.8;gl_FragColor=vec4(uC*g,g*uD);}`;
const K3_GV=`attribute vec2 aQ;uniform mat4 uP;varying vec2 v;void main(){v=aQ*1.05;gl_Position=uP*vec4(v.x,0.,v.y,1.);}`;
const K3_GF=`precision highp float;varying vec2 v;uniform vec3 uC;uniform vec2 uR;uniform vec4 uH[6];uniform float uT,uD;float r(float d,float w){return smoothstep(w,0.,abs(d));}
void main(){float d=length(v),a=atan(v.y,v.x);float q=r(d-.56,.008)+.35*r(d-.44,.005);q+=.75*r(d-.63,.022)*step(.5,fract((a+uT*.12)*60./6.28318));
q+=.9*r(d-.72,.007)*smoothstep(.2,.9,sin(a*2.-uT*.5));q+=.34*exp(-d*d*9.);q*=smoothstep(1.,.7,d);q=min(q,1.)*mix(.8,.6,uD);vec2 o=vec2(v.x*uR.x-v.y*uR.y,v.y*uR.x+v.x*uR.y);float sh=0.;for(int i=0;i<6;i++){vec2 s=(o-uH[i].xy)/uH[i].z;sh=max(sh,uH[i].w*exp(-dot(s,s)*1.5));}sh*=mix(.78,.40,uD);/* Schatten unter Füßen, Händen und Rumpf */
gl_FragColor=vec4(uC*q*(1.-sh),max(q*mix(.55,1.,uD),sh));}`;
function k3Init(){const cv=document.createElement("canvas");cv.className="k3cv";cv.setAttribute("aria-hidden","true");const gl=cv.getContext("webgl",{alpha:true,antialias:true,premultipliedAlpha:true,powerPreference:"low-power"});if(!gl)return false;
  K3.cv=cv;K3.gl=gl;k3Res();
  cv.addEventListener("webglcontextlost",e=>{e.preventDefault();cancelAnimationFrame(K3.raf);K3.raf=0;K3.r=null;k3Wait()});cv.addEventListener("webglcontextrestored",()=>{clearTimeout(K3.wt);try{k3Res();if(K3.lost){K3.lost=K3.off=false;for(const h of document.querySelectorAll(".k3host")){h.classList.remove("flat");h.innerHTML='<span class="k3tag" aria-live="polite"></span>'}k3Scan()}k3Kick();u3Redo()/* Übungsbilder, die inzwischen gezeichnet wurden, wieder in 3D */}catch(e){k3Fail(e)}});
  let px=0,pt=0,id=null,sx=0,sy=0,st=0;cv.addEventListener("pointerdown",e=>{id=e.pointerId;px=sx=e.clientX;sy=e.clientY;st=e.timeStamp;pt=e.timeStamp;K3.vel=0;K3.to=null;K3.touch=1;K3.man=true;try{cv.setPointerCapture(id)}catch(_){}k3Kick()});
  cv.addEventListener("pointermove",e=>{if(e.pointerId!==id)return;const d=(e.clientX-px)*.0125,dt=Math.max(4,e.timeStamp-pt)/1000;K3.yaw+=d;K3.vel=K3.vel*.6+d/dt*.4;px=e.clientX;pt=e.timeStamp;k3Kick()});
  const up=e=>{if(e.pointerId!==id)return;id=null;K3.touch=0;K3.hold=performance.now()+2600;if(e.type==="pointerup"&&e.timeStamp-st<350&&Math.hypot(e.clientX-sx,e.clientY-sy)<9){K3.vel=0;const k=k3Pick(e.clientX,e.clientY);if(k&&!(K3.zt&&K3.zk===k))k3Look(k);else k3Out();return}if(e.timeStamp-pt>90)K3.vel=0;k3Kick()};cv.addEventListener("pointerup",up);cv.addEventListener("pointercancel",up);
  if(window.IntersectionObserver)(K3.io=new IntersectionObserver(L=>{K3.see=L[L.length-1].isIntersecting;if(K3.see)k3Kick(true)},{threshold:.15})).observe(cv);
  window.addEventListener("resize",()=>k3Kick(true));document.addEventListener("visibilitychange",()=>{if(!document.hidden){if(!K3.r&&!K3.off)k3Wait();k3Kick(true)}});return true}
/* 3D-Umgebung weg: 4 s sichtbar warten, dann die gezeichnete Karte; kommt sie später zurück, kehrt die Figur wieder */
function k3Wait(){clearTimeout(K3.wt);K3.wt=setTimeout(()=>{if(K3.r||K3.off||document.hidden)return;k3Fail(new Error("3D-Umgebung verloren"));K3.lost=true},4000)}
function k3Prog(gl,a,b){const p=gl.createProgram();for(const[t,c]of[[gl.VERTEX_SHADER,a],[gl.FRAGMENT_SHADER,b]]){const h=gl.createShader(t);gl.shaderSource(h,c);gl.compileShader(h);if(!gl.getShaderParameter(h,gl.COMPILE_STATUS)&&!gl.isContextLost())throw new Error("3D-Shader: "+gl.getShaderInfoLog(h));gl.attachShader(p,h)}gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS)&&!gl.isContextLost())throw new Error("3D-Programm: "+gl.getProgramInfoLog(p));return p}
/* Modell und Programme in die Grafikkarte laden (auch nach einem Kontextverlust) */
function k3Res(){const gl=K3.gl;gl.getExtension("OES_standard_derivatives");const s=atob(K3_DATA),u=new Uint8Array(s.length);for(let i=0;i<u.length;i++)u[i]=s.charCodeAt(i);const[nv,ni]=new Uint32Array(u.buffer,0,2);
  const buf=(t,d)=>{const b=gl.createBuffer();gl.bindBuffer(t,b);gl.bufferData(t,d,gl.STATIC_DRAW);return b};let o=8;const cut=n=>{const x=u.subarray(o,o+n);o+=n;return x};
  const prog=(a,b)=>k3Prog(gl,a,b),r={ni,p:prog(K3_V,K3_F),g:prog(K3_GV,K3_GF),u:{}};r.pos=buf(gl.ARRAY_BUFFER,cut(nv*6));r.idx=buf(gl.ELEMENT_ARRAY_BUFFER,cut(ni*2));r.nor=buf(gl.ARRAY_BUFFER,cut(nv*3));r.att=buf(gl.ARRAY_BUFFER,cut(nv*3));r.fib=buf(gl.ARRAY_BUFFER,cut(nv*3));const kn=k3Finger(cut(nv*5),new Int16Array(u.buffer.slice(8,8+nv*6)));r.bw=buf(gl.ARRAY_BUFFER,kn);K3.W3=kn.slice();r.h=prog(K3_HV,K3_HF);{const H=k3Hantel();r.hn=H.length/6;r.hb=buf(gl.ARRAY_BUFFER,H)}r.q=prog(K3_PV,K3_PF);r.dot=buf(gl.ARRAY_BUFFER,new Float32Array(Array.from({length:84},(_,i)=>i%2?0:(i/2+.5)/42)));r.quad=buf(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]));
  for(const k of["uP","uR","uF","uT","uI","uL","uE","uB","uC","uC2","uS","uD","uM","uK","uZm","uV","uQ"])r.u[k]=gl.getUniformLocation(r.p,k);for(const k of["uP","uR","uF","uO","uA","uE","uC","uM"])r.u["h"+k]=gl.getUniformLocation(r.h,k);r.u.guH=gl.getUniformLocation(r.g,"uH");for(const k of["uP","uC","uT","uD","uR","uZ"]){r.u["g"+k]=gl.getUniformLocation(r.g,k);r.u["q"+k]=gl.getUniformLocation(r.q,k)}K3.P3=new Int16Array(u.buffer.slice(8,8+nv*6));K3.G3=u.slice(8+nv*9+ni*2,8+nv*12+ni*2);K3.r=r}
/* Jeder Finger bekommt drei eigene Knochen (18 bis 29): Punkte dem nächsten Finger zuordnen und an den Gelenken weich überblenden */
function k3Finger(w,P){for(let i=0,n=w.length/5;i<n;i++){const o=i*5,x=P[i*3]/32767*2,y=P[i*3+1]/32767*2,z=P[i*3+2]/32767*2;if(x<.28||y>.905||y<.7)continue;let fi=0,da=0;const g=[w[o+3],w[o+4],255-w[o+3]-w[o+4]];for(let k=0;k<3;k++){const b=w[o+k];if(b===9||b===10)fi+=g[k];else if(b===15||b===17)da+=g[k]}if(da>fi||da>90)continue;
  let bd=9,bf=0;K3_FJ.forEach((F,f)=>{for(let s=0;s<3;s++){const a=F[s],d=vs(F[s+1],a),q=vs([x,y,z],a),t=Math.min(1,Math.max(0,vd(q,d)/vd(d,d))),l=vl(vs(q,vk(d,t)));if(l<bd){bd=l;bf=f}}});
  const F=K3_FJ[bf],st=(j,r)=>{const a=vn(vs(F[j+1],F[j])),b=j?vn(vs(F[j],F[j-1])):[0,-1,0],c=Math.min(1,Math.max(0,.5+vd(vs([x,y,z],F[j]),vn(va(a,b)))/(2*r)));return c*c*(3-2*c)},s0=st(0,.0095),s1=st(1,.0055),s2=st(2,.0045),B=18+bf*3,v=[[8,1-s0],[B,s0*(1-s1)],[B+1,s0*s1*(1-s2)],[B+2,s0*s1*s2]].sort((a,b)=>b[1]-a[1]).slice(0,3),m=v[0][1]+v[1][1]+v[2][1];
  for(let k=0;k<3;k++)w[o+k]=v[k][0];w[o+3]=Math.round(v[0][1]/m*255);w[o+4]=Math.min(255-w[o+3],Math.round(v[1][1]/m*255))}return w}
/* Kurzhantel als Drehkörper (Radius, Lage) → Dreiecke mit Normalen */
function k3Hantel(){const P=[[0,-.1185],[.034,-.1185],[.043,-.110],[.043,-.066],[.036,-.058],[.0125,-.058],[.0112,-.02],[.0112,.02],[.0125,.058],[.036,.058],[.043,.066],[.043,.110],[.034,.1185],[0,.1185]],o=[],n=20;for(let i=0;i<P.length-1;i++){const[a,z]=P[i],[b,y]=P[i+1],l=Math.hypot(b-a,y-z)||1,nr=(y-z)/l,nz=-(b-a)/l;for(let j=0;j<n;j++){const w=k=>k*2*Math.PI/n,v=(r,q,k)=>o.push(Math.cos(w(k))*r,Math.sin(w(k))*r,q,Math.cos(w(k))*nr,Math.sin(w(k))*nr,nz);v(a,z,j);v(a,z,j+1);v(b,y,j);v(b,y,j);v(a,z,j+1);v(b,y,j+1)}}return new Float32Array(o)}
function k3Fail(e){hgErr("3D-Figur",e);K3.off=true;cancelAnimationFrame(K3.raf);K3.raf=0;if(K3.cv)K3.cv.remove();for(const h of document.querySelectorAll(".k3host"))k3Flat(h)}
function k3Flat(h){const g=k3Map(h);h.classList.add("flat");h.innerHTML=mkMap(k=>g[k]>=1?"lv2":g[k]?"lv1":"lv0")}
const k3Map=h=>{const g={};for(const x of(h.dataset.k3||"").split(" ")){const[k,v]=x.split(":");if(k)g[k]=+v}return g};
/* Farben des Designs */
function k3Col(){const cs=getComputedStyle(document.documentElement);const hex=n=>{const m=/^#([0-9a-f]{6})/i.exec(cs.getPropertyValue(n).trim());const v=m?parseInt(m[1],16):0x36e2ff;return[v>>16&255,v>>8&255,v&255].map(x=>x/255)};const bg=hex("--bg"),c=hex("--arc"),c2=hex("--arc2");const day=bg[0]+bg[1]+bg[2]>1.5;
  return{day,c,c2,b:day?[.80,.60,.49]:[.72,.515,.41]}}/* b = Hautton */
function k3Draw(now){const{gl,r,cv}=K3;if(!r)return;const w=cv.clientWidth,h=cv.clientHeight;if(!w||!h)return;const q=Math.min(K3.lo?1.25:2,window.devicePixelRatio||1),W=Math.round(w*q),H=Math.round(h*q);if(cv.width!==W||cv.height!==H){cv.width=W;cv.height=H}
  const t=(now-K3.t0)/1000,C=K3.col||(K3.col=k3Col());gl.viewport(0,0,W,H);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  /* Kamera: leicht von oben, Blick auf die Körpermitte */
  const z=K3.zm,D=6.2,pit=.13-.05*z,cy=K3.cy,cx=K3.cx,n=.5,f=20,F=(1+1.15*z)*(1-K3.zo)/Math.tan(.166),a=W/H,cp=Math.cos(pit),sp=Math.sin(pit);K3.pv={F,a,cp,sp,cy,cx,D};const E=[cx,cy+D*sp,D*cp];const A=-(f+n)/(f-n),B=-2*f*n/(f-n);
  const P=new Float32Array([F/a,0,0,0, 0,F*cp,-sp*A,sp, 0,-F*sp,-cp*A,cp, 0,-F*cp*cy,A*(sp*cy-D)+B,D-sp*cy]);
  P[6]=sp*A;P[7]=-sp;P[10]=cp*A;P[11]=-cp;P[14]=A*(-sp*cy-D)+B;P[15]=sp*cy+D;P[12]=-cx*F/a;bwPose(t);const V=[0,1].map(k=>BW.act.map(x=>x*(BW.side&&BW.x?BW.side[k]:1)));V[0][9]=BW.J[0].up;V[1][9]=BW.J[1].up;V[0][10]=BW.J[0].tw;V[1][10]=BW.J[1].tw;/* Schatten: Füße, Hände, Becken, Brust – je höher, desto schwächer */const sd=[],sw=(p,m,r)=>sd.push(p[0]*m,p[2],r*(1+p[1]*.6),Math.max(0,1-p[1]*1.5));for(const[k,m]of[[0,1],[1,-1]]){const J=BW.J[k],f=vk(va(J[13],J[14]),.5);f[1]=Math.max(0,f[1]-.05);sw(f,m,.105);sw(J[8],m,.07)}{const J=BW.J[0];sw([J[0][0],Math.max(0,J[0][1]-.12),J[0][2]],1,.20);sw([J[2][0],Math.max(0,J[2][1]-.12),J[2][2]],1,.22)}
  gl.enable(gl.BLEND);gl.enable(gl.CULL_FACE);gl.enable(gl.DEPTH_TEST);
  const fk=Math.min(1,Math.max(.25,(H*(1+1.15*z)/2.1*.011-2.2)/2.6));/* Fasern nur so stark, wie der Bildschirm sie sauber zeigen kann */
  const L=new Float32Array(10);for(let i=0;i<9;i++){const x=Math.min(1,Math.max(0,(t-K3.at[i])/.7));K3.fl[i]*=.965;L[i]=K3.lv[i]*x*x*(3-2*x)*(1+.0)+K3.fl[i]*.35*Math.abs(Math.sin(now/130))}
  const u=r.u,at=(p,n,b,s,ty,nm,sd=0,of=0)=>{const l=gl.getAttribLocation(p,n);if(l<0)return;gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,s,ty,nm,sd,of)};
  const body=()=>{gl.useProgram(r.p);at(r.p,"aP",r.pos,3,gl.SHORT,true);at(r.p,"aN",r.nor,3,gl.BYTE,true);at(r.p,"aA",r.att,3,gl.UNSIGNED_BYTE,false);at(r.p,"aF",r.fib,3,gl.UNSIGNED_BYTE,false);at(r.p,"aB",r.bw,3,gl.UNSIGNED_BYTE,false,5,0);at(r.p,"aW",r.bw,2,gl.UNSIGNED_BYTE,true,5,3);gl.uniform1f(u.uK,fk);gl.uniform1f(u.uZm,1+1.15*z);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,r.idx);gl.uniformMatrix4fv(u.uP,false,P);gl.uniform2f(u.uR,Math.cos(K3.yaw),Math.sin(K3.yaw));gl.uniform1f(u.uT,t);gl.uniform1fv(u.uL,L);gl.uniform3fv(u.uE,E);gl.uniform3fv(u.uB,C.b);gl.uniform3fv(u.uC,C.c);gl.uniform3fv(u.uC2,C.c2);gl.uniform1f(u.uD,C.day?1:0);gl.uniform1f(u.uS,t<2?t*1.25-.1:9)};
  const half=(y,inv)=>{for(const x of[1,-1]){const k=x>0?0:1;gl.uniform4fv(u.uQ,BW.b[k]);gl.uniform1fv(u.uV,V[k]);gl.uniform3f(u.uF,x,y,1);gl.frontFace(x*y>0!==inv?gl.CCW:gl.CW);gl.drawElements(gl.TRIANGLES,r.ni,gl.UNSIGNED_SHORT,0)}};
  const hantel=(y,m)=>{if(BW.h<.02)return;gl.useProgram(r.h);at(r.h,"aP",r.hb,3,gl.FLOAT,false,24,0);at(r.h,"aN",r.hb,3,gl.FLOAT,false,24,12);gl.uniformMatrix4fv(u.huP,false,P);gl.uniform2f(u.huR,Math.cos(K3.yaw),Math.sin(K3.yaw));gl.uniform3fv(u.huE,E);gl.uniform3fv(u.huC,C.c);gl.uniform1f(u.huM,m);gl.disable(gl.CULL_FACE);for(const x of[1,-1]){const J=BW.J[x>0?0:1],o=va(J[8],qv(J.q8,vs(K3_J[18],K3_J[8])));gl.uniform3f(u.huF,x,y,BW.h);gl.uniform3fv(u.huO,o);gl.uniform4fv(u.huA,J.f8);gl.drawArrays(gl.TRIANGLES,0,r.hn)}gl.enable(gl.CULL_FACE)};
  gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);if(!K3.lo){hantel(-1,-1);body();gl.uniform1f(u.uI,0);gl.uniform1f(u.uM,-1);half(-1,false)}gl.clear(gl.DEPTH_BUFFER_BIT);/* Spiegelung im Boden */
  gl.useProgram(r.g);gl.disable(gl.CULL_FACE);gl.depthMask(false);at(r.g,"aQ",r.quad,2,gl.FLOAT,false);gl.uniformMatrix4fv(u.guP,false,P);gl.uniform3fv(u.guC,C.c);gl.uniform1f(u.guT,t);gl.uniform1f(u.guD,C.day?1:0);gl.uniform2f(u.guR,Math.cos(K3.yaw),Math.sin(K3.yaw));gl.uniform4fv(u.guH,sd);gl.drawArrays(gl.TRIANGLE_STRIP,0,4);gl.depthMask(true);gl.enable(gl.CULL_FACE);
  hantel(1,1);body();gl.uniform1f(u.uM,1);gl.uniform1f(u.uI,0);half(1,false);
  gl.depthMask(false);gl.uniform1f(u.uK,.55);gl.uniform1f(u.uI,.014);half(1,true);if(!K3.lo){gl.uniform1f(u.uK,.3);gl.uniform1f(u.uI,.034);half(1,true)}/* Leuchten um die aktiven Muskeln */
  gl.useProgram(r.q);at(r.q,"aQ",r.dot,2,gl.FLOAT,false);gl.uniformMatrix4fv(u.quP,false,P);gl.uniform3fv(u.quC,C.c);gl.uniform1f(u.quT,t);gl.uniform1f(u.quD,C.day?1:0);gl.uniform1f(u.quZ,q*(1+z));gl.drawArrays(gl.POINTS,0,42);gl.depthMask(true)}
const k3Live=()=>{return K3.cv&&K3.cv.isConnected&&K3.see&&!document.hidden&&!u3Under()&&!miVis("sheetBg")&&!miVis("onb")};
function k3Step(now){K3.raf=0;if(!k3Live())return;const dt=Math.min(.05,(now-K3.last)/1000);/* ruckelt es dauerhaft (unter etwa 24 Bildern je Sekunde), schaltet die Figur auf einfachere Darstellung */if(!K3.lo){const g=now-K3.last;K3.ms=g>0&&g<400?(K3.ms||16)*.93+g*.07:K3.ms;if(K3.ms>42&&++K3.nf>30)K3.lo=true;else if(!(K3.ms>42))K3.nf=0}
  K3.last=now;if(K3.zt&&now>K3.zu&&!K3.touch)k3Out();K3.zm+=(K3.zt-K3.zm)*Math.min(1,dt*4.5);if(Math.abs(K3.zt-K3.zm)<.002)K3.zm=K3.zt;const still=reduce&&!K3.touch,end=now>=K3.idle;k3Bew(dt,now,still,end);
  if(!K3.touch){if(K3.to!=null){const d=K3.to-K3.yaw;K3.yaw+=d*Math.min(1,dt*5.5);if(Math.abs(d)<.004){K3.to=null;K3.hold=now+2600}}
    else if(Math.abs(K3.vel)>.05){K3.yaw+=K3.vel*dt;K3.vel*=Math.exp(-dt*3)}else if(now>(K3.hold||0)&&!still){if(!BW.x)K3.yaw+=dt*.45;else if(!K3.man)K3.yaw+=dt*.16*Math.sin((now-K3.t0)/2600)}}
  try{k3Draw(now)}catch(e){k3Fail(e);return}
  if(still&&K3.to==null&&K3.zm===K3.zt&&!K3.zt&&Math.abs(K3.vel)<=.05&&now-K3.t0>2600)return;if(!end||K3.touch||BW.x)K3.raf=requestAnimationFrame(k3Step)}
/* Übungen und mitwandernde Kamera */
function k3Bew(dt,now,still,end){const was=BW.x;if(end&&was&&!was.e){was.e=1;bwStop()}bwStep(dt,0,reduce||still||end||K3.idle-now<9000);const x=BW.x;
  if(x!==was){const e=K3.cv.parentElement.querySelector(".k3ex");if(e){if(x)e.textContent=x.X.n;e.classList.toggle("on",!!x)}if(x){K3.man=false;if(!K3.touch&&(!K3.zt||x.X.via&&x.k!=="liege"))k3Turn(x.X.yaw)}}
  k3Cam(Math.min(1,dt*6))}
function k3Cam(f){const x=BW.x;let tx=0,ty=.885,zo=0;const c=Math.cos(K3.yaw),s=Math.sin(K3.yaw),z=K3.zm;if(x){const k=bwE(Math.min(1,x.t/x.T0,(x.T2-x.t)/(x.T2-x.T1)));if(x.X.cy)ty+=(x.X.cy-ty)*k;if(x.X.zo){zo=x.X.zo*k*(1-z);ty+=zo*1.4}else if(x.X.via&&K3.pv)zo=Math.max(0,1-K3.pv.a/.94)*k*(1-z);/* schmale Karte: liegende Figur ganz zeigen */}
  if(z>0&&K3.zk0&&BW.J[0].length){const[b,y]=K3_A[K3.zk0],q=[0,1].map(k=>{const B=BW.b[k],r=[B[b*8],B[b*8+1],B[b*8+2],B[b*8+3]],J=K3_J[b],v=va(BW.J[k][b],qv(r,[b>4?0:-J[0],y-J[1],0]));return[v[0]*(k?-1:1),v[1],v[2]]}),m=vk(va(q[0],q[1]),.5);tx=(m[0]*c+m[2]*s)*z;ty+=(m[1]-ty)*z}
  K3.zo+=(zo-K3.zo)*f;K3.cx+=(tx-K3.cx)*f;K3.cy+=(ty-K3.cy)*f}
const k3Turn=b=>{K3.to=b+Math.round((K3.yaw-b)/(2*Math.PI))*2*Math.PI;K3.vel=0};
/* soft: nur wieder zeichnen, Uhr für den Stillstand nicht kürzen */
function k3Kick(soft){const n=performance.now();K3.idle=Math.max(K3.idle,n+(soft?4:K3_S)*1000);if(!K3.raf&&K3.cv){K3.last=n;K3.raf=requestAnimationFrame(k3Step)}}
function k3Scan(){k3Host();u3Back()}
function k3Host(){const nc=$("#nextCard"),kh=$("#k3Home");if(nc&&kh){const a=$("#coCard")||$("#d2Card")||nc;if(a.nextElementSibling!==kh)a.after(kh)}/* Hinweise mit einer Entscheidung bleiben direkt unter der nächsten Einheit */const L=[...document.querySelectorAll(".k3host")],o=$("#train");const h=L.find(x=>o&&!o.hidden&&o.contains(x))||L.find(x=>!(o&&o.contains(x)));if(!h||h.classList.contains("flat"))return;
  if(!K3.cv&&!K3.off){try{if(!k3Init())K3.off=true}catch(e){k3Fail(e);return}}if(K3.off){k3Flat(h);return}
  for(const b of h.parentElement.querySelectorAll("[data-k3m]"))b.onclick=()=>k3Look(b.dataset.k3m);
  if(K3.cv.parentElement===h)return;h.appendChild(K3.cv);if(!h.querySelector('.k3ex'))h.insertAdjacentHTML('beforeend','<span class="k3ex" aria-hidden="true"></span>');K3.col=null;if(K3.io){K3.see=false;K3.io.unobserve(K3.cv);K3.io.observe(K3.cv)}/* frische Meldung, ob die Figur wirklich zu sehen ist */
  const g=k3Map(h),key=h.dataset.k3+h.dataset.w;if(K3.key!==key){K3.key=key;K3.t0=performance.now();const top=(h.dataset.k3||"").split(":")[0];K3.yaw=(K3_YAW[top]||0)-.75;/* Start mit Blick auf den Muskel mit den meisten Sätzen */K3.vel=0;K3.to=null;K3.idle=0;K3.zm=K3.zt=0;K3.cx=K3.zo=0;K3.cy=.885;BW.x=null;BW.h=0;BW.p.set(BW_ST);BW.act.fill(0);BW.side=null;BW.L=Object.keys(g).filter(k=>g[k]>=1);BW.q=h.dataset.w==='nach'?'pose':null;BW.nx=2.6;K3.fl.fill(0);let n=0;K3.lv.fill(0);MG.forEach(([k],i)=>{K3.lv[i]=g[k]||0;K3.at[i]=g[k]?.9+n++*.22:0});k3Kick()}else k3Kick(true);{const e=h.querySelector('.k3ex'),x=BW.x;if(x)e.textContent=x.X.n;e.classList.toggle('on',!!x)}if(K3.zt)k3Mark(K3.zk)}
/* Zu einem Muskel drehen und heranzoomen; dazu macht sie eine Übung für diesen Muskel; nach 11 s geht es zurück zur ganzen Figur */
function k3Look(k){const b=K3_YAW[k]||0,i=MG.findIndex(x=>x[0]===k);K3.to=b+Math.round((K3.yaw-b)/(2*Math.PI))*2*Math.PI;K3.vel=0;K3.fl[i]=1;K3.zk=K3.zk0=k;K3.zt=1;K3.zu=performance.now()+11000;if(!reduce){const x=BW.x,da=x&&x.X.m[0]===k;if(!da||x.t>x.T1-4)BW.q=bwPick(k);if(x&&!da)bwStop();BW.nx=.3}k3Mark(k);k3Kick()}
function k3Out(){K3.zt=0;K3.zk=null;K3.hold=performance.now()+700;k3Mark(null);k3Kick(true)}
function k3Mark(k){const h=K3.cv&&K3.cv.parentElement;if(!h)return;const c=h.parentElement;for(const b of c.querySelectorAll("[data-k3m]"))b.classList.toggle("on",b.dataset.k3m===k);const t=h.querySelector(".k3tag");if(!t)return;t.classList.toggle("on",!!k);if(!k)return;
  const b=c.querySelector(`[data-k3m="${k}"]`),n=b&&b.querySelector("b");t.textContent=MG.find(x=>x[0]===k)[1]+(n?` · ${n.textContent} ${+n.textContent===1?"Satz":"Sätze"}`:b?" · hilft mit":h.dataset.w==="vor"?" · heute nicht dran":" · heute nicht trainiert")}
/* Welcher Muskel liegt unter dem Finger? Nächster Modellpunkt im Umkreis, der vorn liegt */
function k3Pick(cx,cy){const v=K3.pv,r=K3.cv.getBoundingClientRect();if(!v||!K3.P3)return null;const X=cx-r.left,Y=cy-r.top,c=Math.cos(K3.yaw),s=Math.sin(K3.yaw),W=r.width/2,H=r.height/2;let best=null,bd=1e9;
  for(const m of[1,-1])for(let i=0,n=K3.G3.length/3;i<n;i++){const p=bwPoint(BW.b[m>0?0:1],K3.W3,i,K3.P3[i*3]/32767*2,K3.P3[i*3+1]/32767*2,K3.P3[i*3+2]/32767*2),x=p[0]*m,y=p[1]-v.cy,z=p[2];const wx=x*c+z*s-v.cx,wz=z*c-x*s;const ey=y*v.cp-wz*v.sp,ez=y*v.sp+wz*v.cp,w=v.D-ez;const px=W+wx*v.F/v.a/w*W,py=H-ey*v.F/w*H;const d=Math.hypot(px-X,py-Y);if(d<9){const q=w+d*.02;if(q<bd){bd=q;best=K3.G3[i*3]}}}
  return best!=null&&best<9?MG[best][0]:null}
/* Karte: g = Sätze je Muskelgruppe, sec = Gruppen, die nur mithelfen */
function k3Card(id,w,title,g,sec,note){const L=MG.filter(([k])=>g[k]).sort((a,b)=>g[b[0]]-g[a[0]]),M=MG.filter(([k])=>!g[k]&&sec.has(k));if(!L.length)return"";queueMicrotask(()=>{try{k3Scan()}catch(e){hgErr("3D-Figur",e)}});
  return`<div class="card k3card" id="${id}"><div class="row between"><div class="label">${title}</div><span class="muted fine">${note}</span></div>
   <div class="k3host" data-w="${w}" data-k3="${[...L.map(([k])=>k+":1"),...M.map(([k])=>k+":.38")].join(" ")}"><span class="k3tag" aria-live="polite"></span></div>
   <div class="k3chips">${L.map(([k,l])=>`<button class="chip" data-k3m="${k}">${l}<b class="num">${g[k]}</b></button>`).join("")}${M.map(([k,l])=>`<button class="chip sec" data-k3m="${k}">${l}<small>hilft mit</small></button>`).join("")}</div>
   <div class="muted fine">Zahl = Sätze. Die Figur macht passende Übungen vor. Dreh sie mit dem Finger oder tippe auf einen Muskel, dann zoomt sie heran.</div></div>`}
const k3Sec=L=>new Set(L.map(x=>mgSecOf(x)).filter(Boolean));
/* vor dem Training: Startseite, direkt unter der nächsten Einheit */
{const _h=renderHome;renderHome=function(){_h();try{const c=$("#nextCard"),I=HERO_IT;if(!c||!I)return;const g={};for(const i of I.items){const m=mgOf(i.ex);if(m)g[m]=(g[m]||0)+(+i.sets||0)}
  c.insertAdjacentHTML("afterend",k3Card("k3Home","vor",I.ss?"Das trainierst du gerade":"Diese Muskeln sind dran",g,k3Sec(I.items.map(i=>i.ex)),"Training "+I.key))}catch(e){hgErr("3D-Figur: Startseite",e)}};RENDER.home=renderHome}
/* Blatt geschlossen: Figur darunter weiterzeichnen */
{const _c=closeSheet;closeSheet=function(...a){const r=_c(...a);if(K3.cv)k3Kick(true);return r}}
