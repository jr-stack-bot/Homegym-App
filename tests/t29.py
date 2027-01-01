# Homegym 3.1 @ Joschy – Figuren: kein "Bart" bei der Frau, weiblicheres Gesicht/Pferdeschwanz, Frau/Mann-Proportionen.
# Vergleich gegen die eingefrorene 3.0 (tests/fixtures/v30/index.html = assets/index.html aus releases/Homegym-3.0.apk; anderer Ordner per HOMEGYM_V30): Gelenke + Griffpunkte identisch, Torso-Breiten verändert, 3.20: zusätzlich gegen den eingefrorenen 3.20-Stand (tests/fixtures/v320, HOMEGYM_V320).
# Kinnbereich der Frau ohne dunkle Kontur (8 Designs, Seite + Front, stehend/liegend/Stütz), alle Übungen/Posen rendern, Tempo unverändert.
import os as _os
_REPO=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_OUTDIR=_os.environ.get('HOMEGYM_OUT',_os.path.join(_REPO,'out'))
_SHOTS=_os.environ.get('HOMEGYM_SHOTS','/tmp/homegym-shots/');_os.makedirs(_SHOTS,exist_ok=True)
_V30=_os.environ.get('HOMEGYM_V30',_os.path.join(_REPO,'tests','fixtures','v30'))
if not _os.path.isfile(_os.path.join(_V30,'index.html')):raise SystemExit('FEHLT: 3.0-Vergleichsstand '+_V30+'/index.html (siehe tests/fixtures/README.txt)')
# 3.20 (@ Joschy): eingefrorener Referenzstand nach dem Feinschliff 3.20 (tests/fixtures/v320/index.html = assets/index.html aus
# releases/Homegym-3.20.apk; anderer Ordner per HOMEGYM_V320): alle Gelenke und Griffpunkte aller Animationen (auch Kopf/Hals und die
# seit 3.0 bewusst geänderten Bewegungen) müssen exakt so bleiben. Ersetzt die breite Ausnahme über die Marke _m319.
# 3.21 (@ Joschy): neu eingefroren nach 3.21 (alle 503 alten Animationen vorher gegen v320 ohne Abweichung bestätigt), enthält auch die 121 neuen;
# tests/fixtures/v321/index.html = Build von src (Branch v321), anderer Ordner per HOMEGYM_V321
_V320=_os.environ.get('HOMEGYM_V321',_os.path.join(_REPO,'tests','fixtures','v321'))
if not _os.path.isfile(_os.path.join(_V320,'index.html')):raise SystemExit('FEHLT: 3.21-Referenzstand '+_V320+'/index.html (siehe tests/fixtures/README.txt)')
# 3.32 (@ Joschy): neu eingefroren (tests/fixtures/v332) nach den berichtigten Bewegungen; gegen v321 muss genau die Liste NEU332 (und BANK aus 3.30) abweichen
_V332=_os.environ.get('HOMEGYM_V332',_os.path.join(_REPO,'tests','fixtures','v332'))
if not _os.path.isfile(_os.path.join(_V332,'index.html')):raise SystemExit('FEHLT: 3.32-Referenzstand '+_V332+'/index.html (siehe tests/fixtures/README.txt)')
# 3.34 (@ Joschy): neu eingefroren (tests/fixtures/v334): Bodendrücken höher auf der Matte, Holzhacker mit beiden Händen am Band (NEU334), dazu fünf eigene Bewegungen mit richtigem Gerät
_V334=_os.environ.get('HOMEGYM_V334',_os.path.join(_REPO,'tests','fixtures','v334'))
if not _os.path.isfile(_os.path.join(_V334,'index.html')):raise SystemExit('FEHLT: 3.34-Referenzstand '+_V334+'/index.html (siehe tests/fixtures/README.txt)')
# 3.37 (@ Joschy): neu eingefroren (tests/fixtures/v337) nach moves337(): Beine nicht mehr durch die Bank, Ellbogen in natürlicher Richtung; gegen v334 weichen genau die Bewegungen aus NEU337 ab
_V337=_os.environ.get('HOMEGYM_V337',_os.path.join(_REPO,'tests','fixtures','v337'))
if not _os.path.isfile(_os.path.join(_V337,'index.html')):raise SystemExit('FEHLT: 3.37-Referenzstand '+_V337+'/index.html (siehe tests/fixtures/README.txt)')
import asyncio,subprocess,time,json,sys,os
from playwright.async_api import async_playwright
NEW,OLD,REF,R332,R334,R337=8801,8802,8803,8804,8805,8806
srvs=[subprocess.Popen([sys.executable,'-m','http.server',str(p),'-d',d],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) for p,d in[(NEW,_OUTDIR),(OLD,_V30),(REF,_V320),(R332,_V332),(R334,_V334),(R337,_V337)]];time.sleep(1)
THEMES=['arc','ironman','toxic','cyber','sunset','ice','stealth','day']
FAIL=[]
def chk(c,m):
    print(('ok   ' if c else 'FAIL ')+m)
    if not c:FAIL.append(m)
# render one frame into a fresh canvas, capture pose/transform (no RAF)
HELP=r"""window.__r=(key,g,f,W,H,still)=>{let host=document.getElementById('__h');if(!host){host=document.createElement('div');host.id='__h';host.style.cssText='position:fixed;left:0;top:0;z-index:99999';document.body.appendChild(host)}
  /* 3.2: one canvas per size is reused (thousands of fresh canvases made headless Chromium stall in the PERF step) */
  let c=host.firstChild;if(!c||c.dataset.wh!==W+'x'+H){host.innerHTML='';c=document.createElement('canvas');c.dataset.wh=W+'x'+H;c.style.cssText=`width:${W}px;height:${H}px;display:block`;host.appendChild(c)}
  attachAnim(c,key,still?{g,still:1}:{g});RUN.delete(c);c._t0=0;const T=c._loop?c._loop.T:cycT(c._def);let cap=null;const od=drawFig;drawFig=function(ctx,def,o,tr){cap={o,tr,def};return od.apply(this,arguments)};
  try{renderCanvas(c,f*T*1000)}finally{drawFig=od}return{c,cap,T}};
window.__pts=o=>{const m={};for(const q in o){const v=o[q];if(Array.isArray(v)&&v.length===2&&typeof v[0]==='number')m[q]=[+v[0].toFixed(6),+v[1].toFixed(6)];else if(q==='L'&&v)for(const k in v)m['L.'+k]=[+v[k][0].toFixed(6),+v[k][1].toFixed(6)]}return m};"""
GEO=r"""()=>{const out={};/* 3.20: all animations (strength, yoga, warm-up w_*, fight f_*, hang) */const keys=[...new Set([...new Set(Object.keys(EX).map(animOf))].concat(YKEYS.map(k=>'y_'+k),Object.keys(AN)))];
  for(const k of keys)for(const g of['m','f'])for(const f of[0,.21,.47,.73,.94]){try{const{cap}=__r(k,g,f,180,180,0);out[k+'|'+g+'|'+f]=__pts(cap.o)}catch(e){(window.__geoErr=window.__geoErr||[]).push(k+'|'+g+'|'+f+': '+e)}}return out}"""
DRAWN=r"""()=>{const bad=[];let n=0;const ex=Object.keys(EX),yk=YKEYS;
  for(const[list,pre]of[[ex,''],[yk,'y_']])for(const k0 of list){const k=pre?pre+k0:animOf(k0);for(const g of['m','f'])for(const[W,still,fs]of[[180,0,[0,.35,.7]],[72,1,[0]]])for(const f of fs){const{c}=__r(k,g,f,W,W,still);
    const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let a=0;for(let i=3;i<d.length;i+=8)if(d[i]>40)a++;n++;if(a<(W<110?40:300))bad.push([k0,g,W,f,a])}}
  return{n,bad}}"""
# chin samples: side = head frame (forward f, up v) of the new face outline; front = head-radius units
CHIN=r"""([key,g,f])=>{const{c,cap}=__r(key,g,f,390,420,0);const o=cap.o,tr=cap.tr,def=cap.def;const B=BODY[g];const s=tr.s,dpr=c.width/390;const ctx=c.getContext('2d');
  const px=([X,Y])=>{const d=ctx.getImageData(Math.round(X*dpr),Math.round(Y*dpr),1,1).data;return[d[0],d[1],d[2],d[3]]};const lum=p=>.2126*p[0]+.7152*p[1]+.0722*p[2];
  let S=[],Rf=[];
  if(!o.front){const hA=o._hA!=null?o._hA:o._torso+(def.A.neck||0)+(o._neckOff||0);const hu=[Math.cos(hA*Math.PI/180),Math.sin(hA*Math.PI/180)];let hF=[hu[1],-hu[0]];if(def.flip)hF=[-hF[0],-hF[1]];
    const at=(F,v)=>{const w=[o.head[0]+(hF[0]*F+hu[0]*v)*B.head,o.head[1]+(hF[1]*F+hu[1]*v)*B.head];return[tr.ox+w[0]*s,tr.oy-w[1]*s]};
    for(const F of[.3,.45,.6,.72])for(const v of[-.47,-.56,-.64])S.push(at(F,v));Rf=[at(.35,-.12),at(.2,.05),at(.45,.55)]}
  else{const T=o._T;let hx=o.L.head[0],hy=o.L.head[1];/* local -> world like drawFront (lean about the pelvis); tilt ignored (only for crops without tilt) */
    const ln=T.lean||0,c_=Math.cos(-ln*Math.PI/180),sn=Math.sin(-ln*Math.PI/180);const d=[hx,hy-92];const w=[T.hx+d[0]*c_-d[1]*sn,T.hy+d[0]*sn+d[1]*c_];const H=[tr.ox+w[0]*s,tr.oy-w[1]*s],hr=B.head*s;
    for(const X of[-.22,0,.22])for(const Y of[.72,.8,.88])S.push([H[0]+X*hr,H[1]+Y*hr]);Rf=[[H[0]-.62*hr,H[1]+.15*hr],[H[0]+.62*hr,H[1]+.15*hr]]}
  const ref=Rf.map(px).map(lum).reduce((a,b)=>a+b,0)/Rf.length;const v=S.map(px);const L=v.map(lum);const mn=Math.min(...L);
  return{ref:+ref.toFixed(1),min:+mn.toFixed(1),ratio:+(mn/ref).toFixed(3),opaque:v.every(p=>p[3]>200)}}"""
WIDTH=r"""([key,g,f])=>{const{c,cap}=__r(key,g,f,390,420,0);const tr=cap.tr,o=cap.o;const ox=c._offB.getContext('2d');const dpr=c.width/390;const out={};
  for(const[n,y]of[['chest',o.shY-12],['waist',o.shY-31],['shoulder',o.shY]]){const Y=Math.round((tr.oy-y*tr.s)*dpr);const d=ox.getImageData(0,Y,c.width,1).data;const cx=Math.round((tr.ox+o.L.neck[0]*tr.s)*dpr);
    let l=cx,r=cx;while(l>0&&d[(l-1)*4+3]>128)l--;while(r<c.width-1&&d[(r+1)*4+3]>128)r++;out[n]=+((r-l)/dpr/tr.s).toFixed(2)}
  return out}"""
SIDEW=r"""([key,g,f])=>{const{c,cap}=__r(key,g,f,390,420,0);const tr=cap.tr,o=cap.o;const ox=c._offB.getContext('2d');const dpr=c.width/390;const out={};
  for(const[n,t]of[['bust',.74],['waist',.45],['seat',.12]]){const y=o.hip[1]+(o.sh[1]-o.hip[1])*t,x0=o.hip[0]+(o.sh[0]-o.hip[0])*t;const Y=Math.round((tr.oy-y*tr.s)*dpr);const d=ox.getImageData(0,Y,c.width,1).data;const cx=Math.round((tr.ox+x0*tr.s)*dpr);
    let l=cx,r=cx;while(l>0&&d[(l-1)*4+3]>128)l--;while(r<c.width-1&&d[(r+1)*4+3]>128)r++;out[n]=+((r-l)/dpr/tr.s).toFixed(2)}return out}"""
ARMW=r"""([key,g,f])=>{const{c,cap}=__r(key,g,f,390,420,0);const tr=cap.tr,o=cap.o;const ox=c._offB.getContext('2d');const dpr=c.width/390;
  const m=[(o.shR[0]+o.elbR[0])/2,(o.shR[1]+o.elbR[1])/2];const X=Math.round((tr.ox+m[0]*tr.s)*dpr),Y0=Math.round((tr.oy-m[1]*tr.s)*dpr);const d=ox.getImageData(X,0,1,c.height).data;
  let a=Y0,b=Y0;while(a>0&&d[(a-1)*4+3]>128)a--;while(b<c.height-1&&d[(b+1)*4+3]>128)b++;return+((b-a)/dpr/tr.s).toFixed(2)}"""
PERF=r"""()=>{const ks=['squat','bench','deadlift','pushup','curl','lateral','y_hund','y_krieger2','y_savasana','run'];const t0=performance.now();let n=0;
  for(let rep=0;rep<3;rep++)for(const k of ks)for(const g of['m','f'])for(let i=0;i<8;i++){{const{c}=__r(k,g,i/8,390,420,0);c.getContext('2d').getImageData(0,0,1,1)}/* 3.30: wartet, bis das Bild wirklich fertig gezeichnet ist (vorher nur die JS-Zeit ohne Rastern) */n++}return(performance.now()-t0)/n}"""
async def page(b,port):
    pg=await b.new_page(viewport={'width':390,'height':844},device_scale_factor=2);errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
    await pg.goto(f'http://127.0.0.1:{port}/index.html?nosplash=1');await pg.wait_for_timeout(500)
    await pg.evaluate("()=>{S.profile={name:'Joschy',gear:[...JOSCHYGEAR],preset:'joschy'};S.settings.voiceMode='off';save();location.reload()}");await pg.wait_for_timeout(700)
    await pg.evaluate("()=>{"+HELP+"}");return pg,errs
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pn,en=await page(b,NEW);po,eo=await page(b,OLD)
        v=await pn.evaluate("[APP_VER,BK_VER,typeof BODY.f.fr.shV]");chk(v==['3.38',5,'number'],'version 3.38 / backup format 5 '+str(v))
        await pn.evaluate("go('set')");vl=await pn.text_content('#verLine');chk('Version 3.38 · @ Joschy' in vl,vl)
        # 1) joints + grip points (all strength animations + yoga loops incl. transitions, both figures, 5 moments)
        gn=await pn.evaluate(GEO);go=await po.evaluate(GEO)
        pr,er=await page(b,REF);gr=await pr.evaluate(GEO);await pr.close()
        ge=await pn.evaluate("()=>window.__geoErr||[]");chk(not ge,f'every animation frame draws without error ({len(ge)} errors) {ge[:3]}')
        # 3.20 (@ Joschy): a) gegen den eingefrorenen 3.20-Stand: jedes Gelenk jeder Animation (inkl. Kopf/Hals, inkl. der seit 3.0
        # bewusst geänderten Bewegungen) bleibt exakt (Toleranz 1/1000 Einheit). Neue Animationen kommen nur hinzu.
        def far(a,b_):return a is None or abs(a[0]-b_[0])>1e-3 or abs(a[1]-b_[1])>1e-3
        # 3.30 (@ Joschy): Bank-Übungen bewusst geändert – nur diese Gelenke: zweites Bein versetzt (alle), beim Drücken zusätzlich die Armbahn
        # (Unterarm unten senkrecht; Schulterblatt, Hals und Kopf ziehen minimal nach). Alles andere bleibt auch dort exakt.
        LEG={'knee2','ankle2','toe2'};ARM=LEG|{'hand','hand2','elbow','elbow2','_gH','_gH2','sh','neck','head','back'}
        BANK={k:LEG for k in['skull','ezskull','jmpress','tatepress','dbpullover','inclinecurl','chestrow','chestrowhold','inclineyraise','spidercurl']}|{k:ARM for k in['bench','benchpause','dbbench','dbbenchuni','squeezepress','incline','bbincline']}
        # 3.32: diese Bewegungen sind berichtigt (Rudern im Rack, Ellbogen, Ball, Arme) bzw. haben den Ellbogen unter der Stange (Kniebeugen)
        NEU332=set('invrow invrowhold ringrow invrowfeet dragcurl squat pausesquat boxsquat goodmorning bbcalf balljack toesbar towelpost doorrowuni trxcurl rowint sideplankhip chairdipx starjump w_ausfallarme f_handvf'.split())
        NEU334={'kbfloor','dbfloor','bbfloor','woodchop'}  # 3.34
        NEU337=set('bandrow bbbridge bbtriext boxjump boxstep bridgechair bridgehold bridgemarch bridgewalk bss bsschair chairdip chairdipx chairstep concentration cyclistsq dbrow doorrow doorrowuni dragonflag f_combo3 f_handvf f_hueftkreis f_padcombo f_techstand frogpump glutebridge goblet gobletpause jeffcurl kbgoblet kbrow kickback kneepike legcurl legext lhspu meadows ohpuni plankupdown pronepull reversehyper seatedtuck sglbridge sissy situp stepdown stepup w_beinpendel w_fersepo w_fusspumpe w_pendel wallsit wallsitsgl y_ausfallfuss y_bauchatmung y_beingurt y_bogen y_bogenvoll y_bruecke y_bruecke1 y_drehhalbmond y_drehhocke y_drehhoherausfall y_drehsitz y_drehvorbeuge y_eidechse y_faden y_figur4 y_fisch y_halbsonne y_happybaby y_heldensitz y_kamel y_kamelflow y_katzenkreise y_kind y_kniebrust y_knieschaukel y_koenigstaube y_kreuzvorbeuge y_liegschmetterling y_loewe y_malasana y_marichi3 y_oberschenkel y_rueckgebet y_sonnenvogel y_taenzer y_tiefausfall y_vorbeuge y_welpe y_windloeser y_zehenhocke y_zehensitz y_zehgriff'.split())  # 3.37
        okb=lambda k,q:k.split('|')[0] in NEU332|NEU334|NEU337 or q in BANK.get(k.split('|')[0],())
        n332={k.split('|')[0] for k in gr if k.split('|')[0] in NEU332 for q in gr[k] if far(gn.get(k,{}).get(q),gr[k][q])};chk(n332==NEU332,f'3.32: genau die {len(NEU332)} berichtigten Bewegungen sind geändert {sorted(NEU332-n332)}')
        p3,e3=await page(b,R332);g3=await p3.evaluate(GEO);await p3.close();d3=[(k,q) for k in g3 for q in g3[k] if far(gn.get(k,{}).get(q),g3[k][q])]
        a3={k.split('|')[0] for k,q in d3}
        chk(len(gn)>=len(g3)>=624*2*5 and a3-NEU337==NEU334,f'gegen 3.32: genau {sorted(NEU334)} geändert, sonst alles gleich ({len(g3)} Bilder) {sorted(a3-NEU337^NEU334)[:6]}')
        p4,e4=await page(b,R334);g4=await p4.evaluate(GEO);await p4.close();d4=[(k,q) for k in g4 for q in g4[k] if far(gn.get(k,{}).get(q),g4[k][q])]
        a4={k.split('|')[0] for k,q in d4};chk(len(gn)==len(g4)>len(g3) and a4==NEU337,f'gegen 3.34: genau die {len(NEU337)} berichtigten Bewegungen sind geändert {sorted(a4^NEU337)}')
        p7,e7=await page(b,R337);g7=await p7.evaluate(GEO);await p7.close();d7=[(k,q) for k in g7 for q in g7[k] if far(gn.get(k,{}).get(q),g7[k][q])]
        chk(len(gn)==len(g7)==len(g4) and not d7,f'Gelenke/Griffpunkte wie eingefroren in 3.37: {len(g7)} Bilder, Abweichungen {len(d7)} {d7[:4]}')
        d320=[(k,q) for k in gr for q in gr[k] if not okb(k,q) and far(gn.get(k,{}).get(q),gr[k][q])]
        nb={k.split('|')[0] for k in gr for q in gr[k] if okb(k,q) and far(gn.get(k,{}).get(q),gr[k][q])};chk(nb-NEU332-NEU334-NEU337==set(BANK),f'3.30: genau die {len(BANK)} Bank-Übungen sind bewusst geändert {sorted(set(BANK)-nb)}')
        print('Abweichungen gegen den eingefrorenen Stand (3.21):',sorted({k.split('|')[0] for k,q in d320})[:40])
        chk(len(gn)>=len(gr)>=150*2*5 and not d320,f'joints/grip points identical to frozen 3.21: {len(gr)} frames, diffs {len(d320)} {d320[:4]}')
        # b) gegen 3.0: was im 3.20-Stand noch wie 3.0 ist (ohne Kopf/Hals, die seit 3.19 nachziehen), bleibt wie 3.0
        ch30={k.split('|')[0] for k in go for q in go[k] if q not in('neck','head') and gr.get(k,{}).get(q)!=go[k][q]}
        print('seit 3.0 bewusst geändert (laut 3.20-Stand):',len(ch30))
        diff=[(k,q) for k in go for q in go[k] if k.split('|')[0] not in ch30 and q not in('neck','head') and not okb(k,q) and gn.get(k,{}).get(q)!=go[k][q]]
        miss=[k for k in go if k in gr and set(go[k])-set(gn.get(k,{}))]
        na=len({k.split('|')[0] for k in gn});print('Animationen im Vergleich:',na)
        chk(na>=624,f'all animations compared ({na}, incl. warm-up and fight)')
        chk(not diff and not miss,  # 3.2: new exercises/poses are additions; all 3.0 frames must stay identical
            f'joints/grip points identical to 3.0 where 3.20 kept them: {len(gn)} frames, diffs {len(diff)} {diff[:4]}')
        grip=[q for k in gn for q in gn[k] if q in('_gH','_gH2')];chk(len(grip)>500,f'grip centres compared ({len(grip)} hand-to-device points)')
        # 2) every exercise (111) + yoga pose (56) renders for both figures, big + 72 px preview
        r=await pn.evaluate(DRAWN);chk(r['n']>=(111+56)*2*4 and not r['bad'],f"all exercises/poses render: {r['n']} renders, empty {r['bad'][:5]}")
        # 3) chin region of the woman: no dark contour/shadow colour, every design (side, front, lying, plank), 3.0 shows the problem
        cases=[('curl',.3),('squat',.4),('bench',0),('pushup',.3),('y_kobra',.5),('lateral',.3),('y_berg',.5)]
        worst={};old_bad=0
        for th in THEMES:
            for pg in(pn,po):await pg.evaluate(f"()=>{{S.settings.theme='{th}';applyTheme('{th}')}}")
            for k,f in cases:
                a=await pn.evaluate(CHIN,[k,'f',f]);o=await po.evaluate(CHIN,[k,'f',f])
                worst[th]=min(worst.get(th,9),a['ratio']);old_bad+=o['ratio']<.86
                if not(a['ratio']>=.86 and a['opaque']):chk(False,f'chin {th} {k} {a}')
            chk(worst[th]>=.86,f'chin clean in design {th}: darkest chin pixel >= 86 % of cheek brightness (min {worst[th]})')
        chk(old_bad>=len(THEMES),f'3.0 reference fails the same chin check ({old_bad} of {len(THEMES)*len(cases)} cases dark)')
        for pg in(pn,po):await pg.evaluate("()=>{S.settings.theme='arc';applyTheme('arc')}")
        # 4) torso widths measurably changed (front: shoulder/chest/waist, side: bust/waist/seat)
        for g in['m','f']:
            a=await pn.evaluate(WIDTH,['lateral',g,.3]);o=await po.evaluate(WIDTH,['lateral',g,.3]);print(' front',g,'3.0',o,'3.2',a)
            if g=='m':chk(a['shoulder']>o['shoulder']+4 and a['chest']>o['chest']+6 and a['waist']<o['waist'],'man: broader shoulders + chest, narrower waist (V)')
            else:chk(a['chest']>o['chest']+1.5 and a['waist']<o['waist']-1,'woman: more bust, narrower waist (front)')
            aw=await pn.evaluate(ARMW,['lateral',g,.3]);ow=await po.evaluate(ARMW,['lateral',g,.3]);print(' upper arm',g,ow,'->',aw)
            if g=='m':chk(aw>ow*1.15,f'man: upper arm at least 15 % thicker ({ow} -> {aw})')
            a=await pn.evaluate(SIDEW,['curl',g,0]);o=await po.evaluate(SIDEW,['curl',g,0]);print(' side ',g,'3.0',o,'3.2',a)
            if g=='f':chk(a['seat']>o['seat']+2.5 and a['bust']>o['bust']+1.5 and a['waist']<o['waist'],'woman: more hip/seat + bust, narrower waist (side)')
            else:chk(a['bust']>o['bust']+4 and a['waist']<o['waist'],'man: deeper chest, narrower waist (side)')
        # 5) performance unchanged (render time per frame within 25 % of 3.0)
        # 3.25 (C5): Läufe abwechselnd neu/3.0 im selben Zeitfenster. 3.30: 5 statt 3 Läufe, verglichen wird je der schnellste – Last macht einen Lauf nur langsamer, nie schneller
        TN,TO=[],[]
        for _ in range(5):
            TN.append(await asyncio.wait_for(pn.evaluate(PERF),180));TO.append(await asyncio.wait_for(po.evaluate(PERF),180))  # 3.2: hard timeout
        tn,to=min(TN),min(TO);ratio=tn/to
        chk(ratio<=1.25+.15/max(to,.1),f'render time per frame {tn:.2f} ms (3.0: {to:.2f} ms), Verhältnis {ratio:.2f} aus {[round(x,2) for x in TN]} / {[round(x,2) for x in TO]}')
        chk(not en,'no JS errors 3.1 '+str(en[:3]))
        await b.close()
    print('ALL OK' if not FAIL else 'FAILED: '+str(len(FAIL)))
try: asyncio.run(main())
finally:
    for s in srvs:s.kill()
sys.exit(1 if FAIL else 0)  # 3.8: Exit-Code ungleich 0 bei FAIL
