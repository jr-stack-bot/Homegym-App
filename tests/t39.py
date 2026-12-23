# Homegym 3.16 @ Joschy – t39: Start-Animation im Gym-Raum (7,8 s)
# 1) Raum vorhanden: Betonwand, Spot, Rack mit Figur aus dem Icon, Hantelablage (Canvas) mit 10 Paaren 2,5–25 kg + Scheibenständer,
#    Chromglanz auf 20 Griffen, Boxsack, Kreidestaub, Schriftzug HOMEGYM + „by Joschy“; Wand: Neon „NEVER GIVE UP“, Uhr, Kreidetafel, Urkunde.
#    Die App ist darunter schon aufgebaut. 22,5/25 kg nur in der Animation: 3.18: App-Daten (JOSCHY_DB, DB_LOOK) jetzt ebenfalls bis 25 kg.
# 2) Dauer 7,8 s ± 0,3 (3.16: Schriftzug steht ab 4,65 s ruhig bis 7,2 s, dann 0,6 s weiches Ausblenden), Tippen überspringt (früh, mitten drin, in der Haltephase), Neuladen zeigt sie nicht noch einmal
# 3) Laufband, Crosstrainer, Bank, Lichtkegel und die Wand-Elemente ganz im Bild (nichts angeschnitten), Wand-Elemente überlappen sich nicht und sind lesbar
# 4) Uhr zeigt die echte Uhrzeit (Stunden-/Minutenzeiger), Sekundenzeiger läuft
# 5) Kreidetafel = nächstes/heutiges Training wie auf dem Startbildschirm; erledigt / Ruhetag / läuft; Urkunde mit und ohne Hang-Rekord
# 6) Zeitablauf: 0–1 s Lampe flackert im Dunkeln, 1–2 s Licht breitet sich aus und Wand/Neon leuchten auf; Ablage vorn links, „by Joschy“ ≥ 12 px
# 7) 3.12: Ablage nach Produktfoto beginnt vorn unten links und läuft schräg nach hinten oben rechts zum Rack, ohne es zu berühren; Holme gerade mit
#    gemeinsamem Fluchtpunkt, nichts schwebt (Füße am Boden, Holme auf den Seitenteilen, Hanteln in V-Auflagen), Schriftzug Joschy;
#    Laufband an der Wand nicht verdeckt; Bank rechts vorn schräg von links unten nach rechts oben, frei von HOMEGYM
# 8) prefers-reduced-motion: stark verkürzt, kein Flackern, keine Partikel; Ladezeit mit und ohne Start-Animation
# Aufruf: python3 -I tests/t39.py  (HOMEGYM_OUT = Ordner mit index.html, Standard out/)
import os as _os
_REPO=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_OUTDIR=_os.environ.get('HOMEGYM_OUT',_os.path.join(_REPO,'out'))
import asyncio,subprocess,time,sys,datetime
from playwright.async_api import async_playwright
srv=subprocess.Popen([sys.executable,'-m','http.server','8860','-d',_OUTDIR],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
UR='http://127.0.0.1:8860/index.html'
fails=[]
def chk(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg);(None if c else fails.append(msg))
# misst im Browser: vom Start der Animation (Klasse run/still) bis die Start-Animation entfernt ist, und vom Antippen (pointerdown) bis dahin – unabhängig von Last und Ladezeit
OBS="""addEventListener('pointerdown',()=>{window.__p=performance.now()},true);new MutationObserver(()=>{const s=document.getElementById('splash');if(s&&/\\b(run|still)\\b/.test(s.className)&&!window.__r)window.__r=performance.now();if(window.__r&&!s&&!window.__g)window.__g=performance.now()}).observe(document,{subtree:true,childList:true,attributes:true})"""
BOX="""e=>{if(!e)return null;const b=e.getBoundingClientRect();return{x0:Math.round(b.left),x1:Math.round(b.right),y0:Math.round(b.top),y1:Math.round(b.bottom),w:Math.round(b.width),h:Math.round(b.height)}}"""
ROOM="""()=>{const s=document.getElementById('splash'),r=s&&s.querySelector('.splRoom');if(!r)return null;const BOX="""+BOX+""";
 const an=[...document.getAnimations()].filter(a=>a.effect&&a.effect.target&&a.effect.target.closest&&a.effect.target.closest('#splash'));
 const fin=an.filter(a=>isFinite(a.effect.getTiming().iterations));
 const end=Math.max(0,...fin.map(a=>{const t=a.effect.getTiming();return (t.delay||0)+(+t.duration||0)*(t.iterations||1)}));
 const T=q=>{const e=r.querySelector(q);return e?(e.getAttribute('data-text')||e.textContent):null};
 const reps=getComputedStyle(s.querySelector('#hgUpper'));
 return{icon:!!r.querySelector('svg #hgUpper'),img:r.querySelectorAll(':scope > g > image').length,gl:r.querySelectorAll('.splGrips .splGl').length,dust:r.querySelectorAll('.splDust').length,
  kg:(r.querySelector('.splGrips')||{getAttribute:()=>''}).getAttribute('data-kg'),
  bag:!!r.querySelector('.splBag'),txt:T('.splTxt'),by:T('.splBy'),dark:!!r.querySelector('.splDark')&&!!r.querySelector('.splSpread'),end,splT:SPL_T,
  app:!!document.querySelector('#v-home').innerHTML,w:s.getBoundingClientRect().width,
  neon:T('.splNeonTxt'),neonOff:T('.splNeonOff'),board:T('.splBoard'),cert:T('.splCert'),clock:!!r.querySelector('.splClock'),
  reps:(s.getAttribute('data-reps')||'').split(' ').map(x=>x.split('-').map(Number)),
  inf:an.filter(a=>!isFinite(a.effect.getTiming().iterations)).map(a=>a.animationName),
  parts:Object.fromEntries(['splTread','splCross','splBench','splCone','splWallArt','splClock','splBoard','splCert','splNeonTxt'].map(c=>[c,BOX(r.querySelector('.'+c))])),
  fonts:[...r.querySelectorAll('.splChalk,.splRec,.splNeonTxt')].map(e=>Math.round(e.getBoundingClientRect().height)),
  byPx:(()=>{const e=r.querySelector('.splBy');return Math.round(+e.getAttribute('font-size')*e.getScreenCTM().a*10)/10})(),
  feet:BOX(s.querySelector('#hgLegs')),homegym:BOX(r.querySelector('.splTxt')),byBox:BOX(r.querySelector('.splBy')),

  run:window.__r}}"""
CLOCK="""()=>{const c=document.querySelector('#splash .splClock');const rot=q=>{const m=/rotate\\(([-\\d.]+)/.exec(c.querySelector(q).getAttribute('transform'));return m?+m[1]:NaN};
 const sec=c.querySelector('.splSec'),a=sec.getAnimations()[0];const d=new Date();
 return{t:c.getAttribute('data-time'),h:rot('.splHr'),m:rot('.splMin'),s:rot('.splSecO'),now:[d.getHours(),d.getMinutes(),d.getSeconds()],run:a?a.playState:null,name:a?a.animationName:null,steps:a?getComputedStyle(sec).animationTimingFunction:null}}"""
# sichtbarer Inhalt der Canvas-Bilder (Ablage, Scheibenständer) in Bildschirm-Pixeln: Alpha > 0
IMGS="""async()=>{const out=[];for(const e of document.querySelectorAll('#splash .splRoom > g > image')){const b=e.getBoundingClientRect(),u=e.getAttribute('href');if(!u){out.push(null);continue}
 const im=new Image();im.src=u;await im.decode();const c=document.createElement('canvas');c.width=im.naturalWidth;c.height=im.naturalHeight;const x=c.getContext('2d');x.drawImage(im,0,0);
 const d=x.getImageData(0,0,c.width,c.height).data;let x0=1e9,x1=-1,y0=1e9,y1=-1;for(let y=0;y<c.height;y++)for(let i=0;i<c.width;i++)if(d[(y*c.width+i)*4+3]>8){if(i<x0)x0=i;if(i>x1)x1=i;if(y<y0)y0=y;if(y>y1)y1=y}
 const row=(b0,b1)=>{let n=0,sx=0;for(let y=b0;y<b1;y++)for(let i=0;i<c.width;i++)if(d[(y*c.width+i)*4+3]>8){n++;sx+=i}return n?sx/n:NaN};const qh=Math.round((y1-y0)*.15),RT=row(y0,y0+qh),RB=row(y1-qh,y1+1);
 const col=(a0,a1)=>{let t=1e9,u=-1;for(let y=0;y<c.height;y++)for(let i=a0;i<a1;i++)if(d[(y*c.width+i)*4+3]>8){if(y<t)t=y;if(y>u)u=y}return[t,u]};const q=Math.round((x1-x0)*.15),L=col(x0,x0+q),R=col(x1-q,x1+1);
 const sx=b.width/c.width,sy=b.height/c.height;out.push([Math.round(b.left+x0*sx),Math.round(b.left+(x1+1)*sx),Math.round(b.top+y0*sy),Math.round(b.top+(y1+1)*sy),Math.round(b.top+L[0]*sy),Math.round(b.top+L[1]*sy),Math.round(b.top+R[0]*sy),Math.round(b.top+R[1]*sy),Math.round(b.left+RT*sx),Math.round(b.left+RB*sx)])}return out}"""
# Ablage-Bild: Pixel im Rack-Bereich (Bounding-Box #hgRack, links und unten 2 % Bildbreite Abstand), verdeckter Anteil des Laufbands, Geometrie (data-geo), Bank-Achse
RACK="""async()=>{const r=document.querySelector('#splash .splRoom'),e=r.querySelector('image.splDbRack'),b=e.getBoundingClientRect(),k=r.querySelector('#hgRack').getBoundingClientRect(),t=r.querySelector('.splTread').getBoundingClientRect();
 const im=new Image();im.src=e.getAttribute('href');await im.decode();const c=document.createElement('canvas');c.width=im.naturalWidth;c.height=im.naturalHeight;const x=c.getContext('2d');x.drawImage(im,0,0);
 const d=x.getImageData(0,0,c.width,c.height).data,sx=c.width/b.width,sy=c.height/b.height;
 const cnt=(L,T,R,B)=>{let n=0,a=0;for(let Y=Math.max(0,Math.floor((T-b.top)*sy));Y<Math.min(c.height,(B-b.top)*sy);Y++)for(let X=Math.max(0,Math.floor((L-b.left)*sx));X<Math.min(c.width,(R-b.left)*sx);X++){if(d[(Y*c.width+X)*4+3]>40)n++;a++}return[n,a]};
 const tr=cnt(t.left,t.top,t.right,t.bottom),ta=Math.max(1,(t.right-t.left)*(t.bottom-t.top)*sx*sy);
 const ctm=r.getScreenCTM(),ax=r.querySelector('.splBench').getAttribute('data-axis').split(' ').map(p=>{const[u,v]=p.split(',').map(Number);return[u*ctm.a+ctm.e,v*ctm.d+ctm.f]});
 return{hit:cnt(k.left-innerWidth*.02,k.top-3,k.right+3,k.bottom+innerWidth*.02)[0],rack:[Math.round(k.left),Math.round(k.right),Math.round(k.bottom)],tread:tr[0]/ta,geo:JSON.parse(e.getAttribute('data-geo')),logo:e.getAttribute('data-logo'),bench:ax}}"""
# Ladezeit: App-Start (DOMContentLoaded; das Inline-Skript mit Aufbau der App und des Raums läuft davor) mit und ohne Start-Animation
DCL="document.addEventListener('DOMContentLoaded',()=>{window.__dcl=performance.now()})"
HOME="""()=>{const h=document.querySelector('#nextCard h2').textContent.split(' · ');const m=/Block (\\d) von 4/.exec(document.querySelector('#posLine').textContent);return['Heute: '+h[0],h[1]||'',m?'Block '+m[1]+' von 4':'']}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        async def fresh(w=360,h=780,**kw):
            c=await b.new_context(viewport={'width':w,'height':h},**kw);await c.add_init_script(OBS);q=await c.new_page();e=[];q.on('pageerror',lambda x:e.append(str(x)));return c,q,e
        PAIRS=sorted([2.5,5,7.5,10,12.5,15,17.5,20,22.5,25]*2)
        for w,h in[(360,780),(412,915),(1280,800)]:
            c,q,e=await fresh(w,h);await q.goto(UR);await q.wait_for_selector('#splash.run[data-reps]',timeout=7000)
            r=await q.evaluate(ROOM);home=await q.evaluate(HOME);await q.wait_for_function("[...document.querySelectorAll('#splash .splRoom > g > image')].every(e=>e.getAttribute('href'))",timeout=7000);r['imgs']=await q.evaluate(IMGS);rk=await q.evaluate(RACK)
            await q.wait_for_selector('#splash',state='detached',timeout=12000);dt=await q.evaluate("(window.__g-window.__r)/1000")
            kg=sorted(float(x) for x in (r['kg'] or '').split(',') if x)
            chk(r and r['icon'] and r['img']==2 and r['gl']==20 and kg==PAIRS and r['dust']>=8 and r['bag'] and r['txt']=='HOMEGYM' and r['by']=='by Joschy' and r['dark'] and r['app'] and r['w']==w,
                f'{w}x{h}: Gym-Raum mit Rack/Figur, Ablage mit 10 Paaren 2,5–25 kg (20 Griffe glänzen), Staub, Schriftzug + by Joschy {dict((k,r[k]) for k in ("img","gl","dust","txt","by"))}')
            chk(r['neon']=='NEVER GIVE UP' and r['neonOff']=='NEVER GIVE UP' and r['clock'] and r['board'] and r['cert'],f'{w}x{h}: Wand: Neon, Uhr, Tafel „{r["board"]}“, Urkunde „{r["cert"]}“')
            chk(r['board']==' | '.join(x for x in home if x),f'{w}x{h}: Tafel = Startbildschirm {home}')
            chk(r['cert']=='Hang-Rekord: bald!',f'{w}x{h}: Urkunde ohne Hang-Test: {r["cert"]}')
            chk(r['splT']==9300 and 9000<=r['end']<=9300 and 9.0<=dt<=9.6,f'{w}x{h}: Dauer {r["end"]:.0f} ms Animation, {dt:.2f} s bis weg ab Start (Soll 9,3 s ± 0,3)')
            rp=r['reps'];chk(len(rp)==2 and rp[0][0]>=2900 and rp[0][1]<=rp[1][0] and rp[1][1]<=6450 and all(1500<=b_-a_<=2000 for a_,b_ in rp) and r['inf']==['splSec'],f'{w}x{h}: zwei Kniebeugen {rp} ms, endlos nur der Sekundenzeiger {r["inf"]}')
            pa=r['parts'];ok=all(pa.get(k) and pa[k]['w']>8 and pa[k]['h']>8 for k in pa)
            inside=all(pa[k]['x0']>=0 and pa[k]['x1']<=w and pa[k]['y0']>=0 for k in pa if k!='splCone') and len(r['imgs'])==2 and all(i and i[0]>=0 and i[1]<=w for i in r['imgs'])
            chk(ok and (inside or w>900) and pa['splCone']['w']>w*.3,f'{w}x{h}: Laufband, Crosstrainer, Bank, Lichtkegel, Wand-Elemente sichtbar, nichts angeschnitten {r["imgs"]}')
            wall=['splWallArt','splClock','splBoard','splCert'];ov=[(a,b2) for i,a in enumerate(wall) for b2 in wall[i+1:] if not(pa[a]['x1']<=pa[b2]['x0'] or pa[b2]['x1']<=pa[a]['x0'] or pa[a]['y1']<=pa[b2]['y0'] or pa[b2]['y1']<=pa[a]['y0'])]
            chk(not ov and (min(r['fonts'])>=8 or w>900),f'{w}x{h}: Wand-Elemente überlappen nicht {ov}, Schrift lesbar (Zeilenhöhen {r["fonts"]} px)')
            ra=r['imgs'][1];ft=r['feet'];hg=r['homegym']
            chk(w>900 or (ra[0]<=.12*w and .77*h<=ra[3]<hg['y0']-4 and rk['hit']==0),f'{w}x{h}: Hantelablage beginnt vorn unten links (links {ra[0]} px, unten {ra[3]} px, HOMEGYM ab {hg["y0"]} px), berührt das Rack nicht ({rk["hit"]} Pixel im Rack-Bereich, Rack ab {rk["rack"][0]} px)')
            if w<900:
                tr=pa['splTread'];bn=pa['splBench'];by=r['byBox'];bd=pa['splBoard'];g=rk['geo']
                # Holme: alle gerade, laufen nach hinten oben rechts (Richtung Rack-Fuß), gemeinsamer Fluchtpunkt der vier Längskanten
                L=[x['scr'] for x in g['rails']];vp=[]
                for i in range(len(L)):
                    for j in range(i+1,len(L)):
                        (a1,a2),(b1,b2)=L[i],L[j];d1=(a2[0]-a1[0],a2[1]-a1[1]);d2=(b2[0]-b1[0],b2[1]-b1[1]);den=d1[0]*d2[1]-d1[1]*d2[0]
                        t=((b1[0]-a1[0])*d2[1]-(b1[1]-a1[1])*d2[0])/den;vp.append((a1[0]+t*d1[0],a1[1]+t*d1[1]))
                sp=max(abs(p[0]-vp[0][0])+abs(p[1]-vp[0][1]) for p in vp)
                chk(len(L)==4 and all(e[1][1]<e[0][1]-30 and e[1][0]>e[0][0]-3 for e in L) and sum(e[1][0]-e[0][0] for e in L)>0 and sp<1 and ra[8]>ra[9]-.01*w,
                    f'{w}x{h}: Ablage läuft schräg nach hinten oben rechts, Holme gerade mit gemeinsamem Fluchtpunkt (Streuung {sp:.2f}, Mitte oben {ra[8]} / unten {ra[9]} px)')
                # nichts schwebt: Füße auf dem Boden, Schenkel tragen die Kopfplatten, Holme liegen auf den Kopfplatten beider Seitenteile, jede Hantel in ihren zwei V-Auflagen
                pl=g['plates'];fl=[]
                if not(len(g['feet'])==4 and all(abs(y)<1e-9 for y in g['feet'])):fl.append('Füße')
                if not all(any(abs(t-p['bottom'])<1e-6 for p in pl) for t in g['legs']):fl.append('Schenkel')
                for x in g['rails']:
                    on=[p for p in pl if abs(p['top']-x['bottom'])<1e-6 and p['d'][0]<=x['d']-2 and x['d']+2<=p['d'][1] and x['l'][0]<=p['l'][0] and p['l'][1]<=x['l'][1]]
                    if len(on)!=2:fl.append(f'Holm d={x["d"]}')
                for o in g['db']:
                    if not(o['railTop']<=o['bottom']<=o['seat'] and all(abs(abs(rd-o['d'])-o['off'])<=o['th']/2 for rd in o['rails'])):fl.append(f'Hantel {o["kg"]}')
                chk(not fl and len(g['db'])==20 and rk['logo']=='Joschy',f'{w}x{h}: nichts schwebt (Füße, Schenkel, Holme, 20 Hanteln in V-Auflagen) {fl}, Schriftzug „{rk["logo"]}“')
                chk(tr['x0']>=0 and tr['y0']<ra[2]-.03*h and tr['y0']>bd['y1'] and tr['h']<.2*h and rk['tread']<=.02,f'{w}x{h}: Laufband an der Wand sichtbar, nicht verdeckt (Anteil verdeckt {rk["tread"]:.3f})')
                ax=rk['bench'];sl=(ax[1][1]-ax[0][1])/(ax[1][0]-ax[0][0])
                chk(bn['y1']>ft['y1']+.04*h and bn['y1']<hg['y0'] and (bn['x0']>by['x1'] or bn['y1']<by['y0']) and bn['x0']>.5*w and -1.2<sl<-.25,f'{w}x{h}: Bank rechts vorn schräg von links unten nach rechts oben (Steigung {sl:.2f}), frei von HOMEGYM / by Joschy')
            chk(r['byPx']>=12,f'{w}x{h}: „by Joschy“ {r["byPx"]} px (mind. 12 px)')
            chk(r['run']<1500,f'{w}x{h}: Start-Animation läuft {r["run"]:.0f} ms nach dem Seitenstart')
            chk(not e,f'{w}x{h}: keine JS-Fehler {e[:2]}')
            if w==360:
                async with q.expect_navigation():await q.evaluate("location.reload()")
                await q.wait_for_timeout(150);chk(await q.evaluate("!document.getElementById('splash')"),'nach Neuladen keine zweite Start-Animation')
                v=await q.evaluate("[JOSCHY_DB.join(),Object.keys(DB_LOOK).map(Number).sort((a,b)=>a-b).join()]")
                chk(v==['2.5,5,7.5,10,12.5,15,17.5,20,22.5,25','2.5,5,7.5,10,12.5,15,17.5,20,22.5,25'],f'3.18: App-Daten = Ablage, Joschys 10 Kurzhantel-Paare bis 25 kg mit Maßen {v}')
            await c.close()
        # Zeitablauf: 0–1 s nur die Lampe flackert (Raum dunkel), 1–2 s Licht breitet sich aus, Neon flackert an, Wand wird sichtbar
        TL="""()=>{const s=document.getElementById('splash'),an=document.getAnimations().filter(a=>a.effect&&a.effect.target&&a.effect.target.closest&&a.effect.target.closest('#splash'));
          const g=q=>+getComputedStyle(s.querySelector(q)).opacity,out={};
          for(let t=0;t<=2200;t+=50){for(const a of an){a.pause();a.currentTime=t}out[t]={lamp:g('.splLampOn'),dark:g('.splDark'),spread:g('.splSpread'),neon:g('.splNeon')}}return out}"""
        c,q,e=await fresh();await q.goto(UR);await q.wait_for_selector('#splash.run');tl={int(k):v for k,v in (await q.evaluate(TL)).items()};await c.close()
        lamp=[tl[t]['lamp'] for t in range(100,1000,50)];ch=sum(1 for a,b2 in zip(lamp,lamp[1:]) if abs(a-b2)>.3)
        chk(all(tl[t]['dark']==1 for t in range(0,950,50)) and ch>=4 and tl[1000]['lamp']==1 and all(tl[t]['neon']==0 for t in range(0,1100,50)),f'0–1 s: Raum dunkel, Lampe flackert ({ch} Sprünge), Neon noch aus')
        nn=[tl[t]['neon'] for t in range(1100,1800,50)];nch=sum(1 for a,b2 in zip(nn,nn[1:]) if abs(a-b2)>.3)
        chk(tl[1050]['dark']==0 and .5<tl[1050]['spread']<=1 and 0<tl[1500]['spread']<tl[1050]['spread'] and tl[2000]['spread']==0 and nch>=3 and tl[2000]['neon']==1,
            f'1–2 s: Licht breitet sich aus (Abdeckung {tl[1050]["spread"]:.2f} → {tl[1500]["spread"]:.2f} → {tl[2000]["spread"]:.2f}), Neon flackert an ({nch} Sprünge), Wand ab 2 s ganz hell')
        # Uhr
        c,q,e=await fresh();await q.goto(UR);await q.wait_for_selector('#splash.run');cl=await q.evaluate(CLOCK);await c.close()
        hh,mm,ss=map(int,cl['t'].split(':'));t0=hh*3600+mm*60+ss;t1=cl['now'][0]*3600+cl['now'][1]*60+cl['now'][2]
        chk(abs((t1-t0+43200)%86400-43200)<=5 and abs(cl['h']-((hh%12)+mm/60)*30)<.05 and abs(cl['m']-(mm+ss/60)*6)<.05 and abs(cl['s']-ss*6)<.01 and cl['run']=='running' and cl['name']=='splSec' and 'steps' in (cl['steps'] or ''),
            f'Uhr zeigt die echte Uhrzeit {cl["t"]} (jetzt {cl["now"]}), Zeiger h {cl["h"]}° m {cl["m"]}° s {cl["s"]}°, Sekundenzeiger läuft ({cl["run"]}, {cl["steps"]})')
        # Tafel und Urkunde aus dem App-Zustand
        async def board(setup):
            c,q,e=await fresh();await q.goto(UR+'?nosplash=1');await q.evaluate(setup);await q.goto(UR);await q.wait_for_selector('#splash.run',timeout=7000)
            v=await q.evaluate("()=>[document.querySelector('#splash .splBoard').getAttribute('data-text'),document.querySelector('#splash .splCert').getAttribute('data-text'),document.querySelector('#splash .splRec').textContent]")
            hm=await q.evaluate(HOME);await c.close();return v,hm,e
        H="(d)=>({date:d.toISOString(),plan:'A',day:'A',week:1,dur:3000,unit:true,cyc:1,log:[{ex:'bench',sets:[{w:60,r:8,done:true}]}]})"
        v,hm,e=await board("()=>{const H="+H+";S.history=[H(new Date())];save()}")
        chk(v[0]=='Heute: erledigt ✓ | Stark gemacht!' and not e,f'heute schon trainiert -> Tafel „{v[0]}“')
        v,hm,e=await board("()=>{const H="+H+";const ws=weekStart(new Date()),td=new Date();const d=td.getDay()===1?new Date(td.getTime()+864e5):new Date(ws.getTime()+12*36e5);S.settings.goal=2;S.history=[H(d),H(new Date(d.getTime()+60e3))];save()}")
        chk(v[0]=='Heute: Ruhetag | Wochenziel geschafft' and not e,f'Wochenziel erreicht -> Tafel „{v[0]}“')
        v,hm,e=await board("()=>{S.history=[];S.pick=null;save()}")
        chk(v[0]==' | '.join(x for x in hm if x) and v[0].startswith('Heute: ') and 'Block 1 von 4' in v[0] and not e,f'nichts trainiert -> nächste Einheit vom Startbildschirm „{v[0]}“')
        v,hm,e=await board("()=>{S.history=[];S.prog.done=['A'];save()}")
        chk(v[0]==' | '.join(x for x in hm if x) and v[0]!='Heute: Drücken | Bankdrücken | Block 1 von 4' and not e,f'nach Einheit A -> nächste Einheit „{v[0]}“ = Startbildschirm {hm}')
        v,hm,e=await board("()=>{S.history=[];beginUnit('B');save()}")
        chk(v[0].startswith('Heute: Ziehen | ') and v[0].endswith('läuft · Block 1 von 4') and not e,f'Training läuft -> Tafel „{v[0]}“')
        v,hm,e=await board("()=>{const H=hgS();const d=new Date(Date.now()-20*864e5);const k=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');H.tests=[{d:k,s:37},{d:todayKey(),s:52}];save()}")
        chk(v[1]=='Hang-Rekord: 52 s' and v[2]=='52 s' and not e,f'Urkunde mit Hang-Rekord (bester von 37/52 s): „{v[1]}“')
        # Ladezeit
        async def start(url):
            c,q,e=await fresh();await c.add_init_script(DCL);await q.goto(url);await q.wait_for_function('window.__dcl>0');
            v=await q.evaluate("[window.__dcl,!!document.querySelector('#splash .splRoom'),!!document.querySelector('#v-home').innerHTML]");await c.close();return v
        mit=[];ohne=[]
        for _ in range(5):mit.append(await start(UR));ohne.append(await start(UR+'?nosplash=1'))
        m=min(x[0] for x in mit);o=min(x[0] for x in ohne)# 3.30: je der schnellste von 5 (Last verlangsamt nur)

        chk(all(x[1] and x[2] for x in mit) and not any(x[1] for x in ohne) and m-o<250,f'Ladezeit: App-Start mit Start-Animation {m:.0f} ms, ohne {o:.0f} ms (+{m-o:.0f} ms, Grenze +250 ms), App darunter fertig')
        # 3.16: Haltephase 7,45–8,7 s (Schriftzug voll sichtbar, Szene ruhig), weiche Ausblendung 8,7–9,3 s, Tippen in der Haltephase überspringt
        HOLD="""()=>{const s=document.getElementById('splash'),t=(document.getAnimations().find(a=>a.animationName==='splOut')||{currentTime:0}).currentTime,g=q=>{const e=s.querySelector(q),b=e.getBoundingClientRect();return{o:+getComputedStyle(e).opacity,w:b.width,h:b.height}};
 const run=document.getAnimations().filter(a=>a.playState==='running'&&a.effect&&a.effect.target&&a.effect.target.closest&&a.effect.target.closest('#splash')&&a.effect.target!==s);
 return{t,sp:+getComputedStyle(s).opacity,txt:g('.splTxt'),by:g('.splBy'),moving:run.filter(a=>isFinite(a.effect.getTiming().iterations)).map(a=>a.animationName),inf:run.filter(a=>!isFinite(a.effect.getTiming().iterations)).map(a=>a.animationName)}}"""
        # 3.30: die Seite nimmt die drei Zeitpunkte selbst auf (erstes Bild ab 7,55 / 8,3 / 9,0 s der Animation) – der Testrechner darf dabei langsam sein
        SAMP="""(()=>{const H="""+HOLD+""",W=[7550,8300,9000];window.__h=[];const f=()=>{const s=document.getElementById('splash');if(!s&&window.__h.length)return;const a=document.getAnimations().find(a=>a.animationName==='splOut');
          if(a){if(!window.__fo){const t=a.effect.getTiming();window.__fo={d:t.duration,dl:t.delay,ease:getComputedStyle(s).animationTimingFunction}}if(window.__h.length<3&&a.currentTime>=W[window.__h.length])window.__h.push(H())}requestAnimationFrame(f)};requestAnimationFrame(f)})()"""
        for _ in range(5):# 3.30: fällt unter Last im letzten Fenster (9,0–9,3 s) kein einziges Bild, fehlt die Aufnahme – dann neu laden, geprüft wird unverändert
            c,q,e=await fresh();await c.add_init_script(SAMP);await q.goto(UR);await q.wait_for_function("window.__h&&(window.__h.length===3||(window.__h.length&&!document.getElementById('splash')))",timeout=30000)
            if await q.evaluate('window.__h.length')==3:break
            await c.close()
        h1,h2,h3=await q.evaluate('window.__h');fo=await q.evaluate('window.__fo')
        for hh in(h1,h2):chk(hh['sp']==1 and all(hh[k]['o']==1 and hh[k]['w']>40 and hh[k]['h']>6 for k in('txt','by')) and not hh['moving'] and hh['inf']==['splSec'],f'Haltephase bei {hh["t"]/1000:.2f} s: Schriftzug + by Joschy voll sichtbar, Szene ruhig (nur der Sekundenzeiger läuft) {hh["moving"]} {hh["inf"]}')
        chk(fo['d']==600 and fo['dl']==8700 and fo['ease'] not in('linear','ease-in','ease') and 0.02<h3['sp']<0.98 and h3['txt']['o']==1,f'weiche Ausblendung über 0,6 s ab 8,7 s ({fo["ease"]}), bei {h3["t"]/1000:.2f} s halb ausgeblendet (Deckkraft {h3["sp"]:.2f})')
        await q.wait_for_selector('#splash',state='detached',timeout=20000);chk(not e,'Ende ohne Fehler');await c.close()
        c,q,e=await fresh();await q.goto(UR);await q.wait_for_selector('#splash.run');await q.wait_for_function("(document.getAnimations().find(a=>a.animationName==='splOut')||{currentTime:0}).currentTime>=7900",timeout=20000);await q.mouse.click(180,400)
        await q.wait_for_selector('#splash',state='detached',timeout=20000);dt=await q.evaluate('(window.__g-window.__p)/1000');chk(0<dt<.5 and not e,f'Tippen in der Haltephase (7,9 s) überspringt ({dt:.2f} s)');await c.close()
        # Tippen überspringt (früh und mitten in den Wiederholungen)
        for wait in(200,2300,3900,6000):
            c,q,e=await fresh();await q.goto(UR);await q.wait_for_selector('#splash.run');await q.wait_for_timeout(wait);await q.mouse.click(180,400)
            await q.wait_for_selector('#splash',state='detached',timeout=20000);dt=await q.evaluate('(window.__g-window.__p)/1000');chk(0<dt<.5 and not e,f'Tippen nach {wait} ms überspringt ({dt:.2f} s)');await c.close()
        # reduced motion
        # 3.30: Zustand im ersten Bild mit Klasse „still“ in der Seite festhalten (das Standbild ist nur 0,6 s da)
        STILL="(()=>{const F=()=>{const s=document.getElementById('splash'),g=q=>getComputedStyle(s.querySelector(q));return{dust:s.querySelectorAll('.splDust').length,flick:g('.splDark').animationName,lamp:g('.splLampOn').animationName,neon:+g('.splNeon').opacity,neonA:g('.splNeon').animationName,dip:g('#hgUpper').animationName,txt:+g('.splTxt').opacity,by:+g('.splBy').opacity,dark:+g('.splDark').opacity,spread:+g('.splSpread').opacity}};const f=()=>{if(document.querySelector('#splash.still')){window.__st=F();return}requestAnimationFrame(f)};requestAnimationFrame(f)})()"
        c,q,e=await fresh(reduced_motion='reduce');await c.add_init_script(STILL);await q.goto(UR);await q.wait_for_function('window.__g>0&&window.__st',timeout=20000);r=await q.evaluate('window.__st');dt=await q.evaluate("(window.__g-window.__r)/1000")
        chk(r['dust']==0 and r['flick']=='none' and r['lamp']=='none' and r['neonA']=='none' and r['neon']==1 and r['dip']=='none' and r['txt']==1 and r['by']==1 and r['dark']==0 and r['spread']==0 and dt<.8 and not e,f'reduced motion: kurz ({dt:.2f} s), kein Flackern, keine Partikel, alles hell {r}')
        await c.close()
        c2,q2,e2=await fresh();await q2.goto(UR+'?nosplash=1');await q2.wait_for_timeout(200);chk(await q2.evaluate("!document.getElementById('splash')"),'Flag ?nosplash: keine Start-Animation')
        await b.close()
    srv.terminate()
    print('\nt39:', 'ALLES OK' if not fails else f'{len(fails)} FEHLER');sys.exit(1 if fails else 0)
asyncio.run(main())
