# Homegym 3.32 @ Joschy – t59: Fehlerbehebungen 3.32
# 3.34: die Einstellungen sind in Gruppen eingeklappt – der Test klappt sie vorher auf (setOpenAll, wie „Alle aufklappen“); geprüft wird dasselbe wie vorher.
# 1) Version 3.33 / versionCode 48
# 2) Figuren: Rudern im Rack & Co. (Arme unten gestreckt, Zug zur Brust, Ellbogen hinter dem Griff), Drag Curls, Hände auf der Matte, Ball über dem Boden
# 3) Ganze Langhantel bei 27 Übungen, keine Scheibe im Boden
# 4) Texte und Lesbarkeit: Technikbruch im Design Tag, Tempo-Beschriftung, Körpergewicht, Achse der Kraftziele, Sätze, Pulsmesser-Hinweis
# 5) Maximalkraft-Kurve ohne leichte Einheiten (Werte gleich), „nur die Stange“, Frontheben nur mit vorhandenen Scheiben
# 6) Steigerung vergleicht nur mit den damals geplanten Sätzen: neue und alte Einträge, Abbruch, Kurz-Training, Zeit-Übungen, Coach, Speichern, Backup
# 7) 3.33: damals geplante Sätze gelten auch, wenn heute weniger geplant sind; krumme Scheibengewichte beim Halten abrunden. Vergleich mit 3.32 über viele Verläufe: nie schwerer
# Aufruf: python3 -I tests/t59.py  (HOMEGYM_OUT = Ordner mit index.html, Standard out/)
import os as _os
_REPO=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_OUTDIR=_os.environ.get('HOMEGYM_OUT',_os.path.join(_REPO,'out'))
import asyncio,subprocess,time,sys,re,zipfile,tempfile
from playwright.async_api import async_playwright
_V=tempfile.mkdtemp(prefix='hg-t59-');_os.makedirs(_os.path.join(_V,'alt'))
with zipfile.ZipFile(_os.path.join(_REPO,'releases','Homegym-3.31.apk')) as z:open(_os.path.join(_V,'alt','index.html'),'wb').write(z.read('assets/index.html'))
_os.makedirs(_os.path.join(_V,'v332'))
with zipfile.ZipFile(_os.path.join(_REPO,'releases','Homegym-3.32.apk')) as z:open(_os.path.join(_V,'v332','index.html'),'wb').write(z.read('assets/index.html'))
_os.symlink(_os.path.abspath(_OUTDIR),_os.path.join(_V,'neu'))
srv=subprocess.Popen([sys.executable,'-m','http.server','9241','--bind','127.0.0.1','-d',_V],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
rd=lambda *a:open(_os.path.join(_REPO,*a),encoding='utf-8').read()
DATA=rd('tests','t52_data.js');MOCK=re.search(r'MOCK="""(.*?)"""',rd('tests','t54.py'),re.S).group(1)
fails=[]
def chk(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg,flush=True);(None if c else fails.append(msg))
BAR="squat,pausesquat,boxsquat,goodmorning,bbcalf,deadlift,sumodl,deficitdl,rackpull,rdlbb,row,pendlay,yatesrow,ohp,bbpushpress,bbseatpress,bbcurl,revcurl,dragcurl,bbshrug,bbhighpull,hangclean,frontsquat,ohsquat,hackensq,bbfloor,zercher".split(',')
GEO="""(ks)=>{const D=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);const W=o=>{const u=D(o.sh,o.elbow),v=D(o.elbow,o.hand),w=D(o.sh,o.hand);return Math.round(Math.acos(Math.max(-1,Math.min(1,(u*u+v*v-w*w)/(2*u*v))))*57.3)};
 return ks.map(k=>{const d=AN[k];const a=animPose(d,0,'m').o,b=animPose(d,d.tempo[0]+d.tempo[1]*.5,'m').o;return{k,unten:W(a),brust:Math.round(D(b.hand,b.sh)),ell:Math.round(b.elbow[1]-b.hand[1]),kopf:Math.round(D(b.hand,b.head))}})}"""
PL="""(ks)=>ks.map(k=>{const d=AN[k],e=d.eq.find(e=>e.t==='plate');if(!e||!e.ax)return[k,null];const fl=floorOf(d)||0,T=cycT(d);let y=1e9;for(const g of['m','f'])for(let i=0;i<40;i++){const o=animPose(d,i/40*T,g).o;y=Math.min(y,o[e.at][1]+barAx(e.ax,e)[1])}const r=(e.r||21)*.84;return[k,+(y-r*Math.hypot(axV(e)[0],.55*axV(e)[1])-fl).toFixed(1)]})"""
SG="""(L)=>L.map(c=>{S.prog.block=c.block||1;S.settings.deload=false;const alt=S.history,co=S.coach&&S.coach.act;S.history=(c.hist||[c]).map((h,i,a)=>({date:new Date(Date.now()-(3+7*(a.length-1-i))*864e5).toISOString(),plan:h.plan||'C',week:h.week||1,dur:3600,unit:true,...(h.flag||{}),log:(h.vor||[]).map(x=>({ex:x,sets:[{w:20,r:10,done:true}],z:[8,12]})).concat([{ex:c.ex,sets:h.r.map(r=>({w:h.w||0,r,done:true})),...(h.z===null?{}:{z:h.z||[c.lo,c.hi]}),...(h.eff?{eff:h.eff}:{}),...(h.n?{n:h.n}:{})}])}));
 if(c.setp){S.coach.act={[coG(c.ex)]:{m:'setp',at:new Date(Date.now()-9*864e5).toISOString(),ref:1}}}const s=suggest({ex:c.ex,sets:c.sets,lo:c.lo,hi:c.hi,slot:2});S.history=alt;if(c.setp)S.coach.act=co||{};return[s.w,s.mode,(s.why||'').replace(/<[^>]+>/g,'')]})"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();errs=[]
        async def page(v='neu',w=412,h=915,st=None,mock=False):
            c=await b.new_context(viewport={'width':w,'height':h},locale='de-DE',timezone_id='Europe/Berlin')
            if mock:await c.add_init_script(MOCK)
            q=await c.new_page();q.set_default_timeout(8000);q.on('pageerror',lambda e:errs.append(str(e)));await q.clock.install(time='2026-12-24T17:30:00+01:00')
            await q.goto(f'http://127.0.0.1:9241/{v}/index.html?nosplash=1');await q.wait_for_timeout(300)
            if st:await q.evaluate("st=>{window.__hgLock=true;localStorage.setItem(KEY,JSON.stringify(st))}",st);await q.reload();await q.wait_for_timeout(400)
            return q
        async def step(name,f):
            try:await f()
            except Exception as e:chk(False,f'{name}: Abbruch {str(e)[:200]}')
        q0=await page();ST=await q0.evaluate(DATA,{'days':56,'today':{'sl':7.5,'en':4,'mk':1,'wa':4}});q=await page(st=ST)
        async def s1():
            v=await q.evaluate("[APP_VER,BK_VER]");y=rd('android','apktool.yml');chk(v==['3.33',5] and "versionCode: '48'" in y and "versionName: '3.33'" in y,f'Version 3.33, versionCode 48, Backup-Format 5 {v}')
        async def s2():
            r=await q.evaluate(GEO,['invrow','invrowhold','ringrow','invrowfeet']);chk(all(x['unten']>=160 and x['brust']<=24 and x['ell']<-8 and x['kopf']>=20 for x in r),f'Rudern im Rack, mit Halt, Ringe, Füße erhöht: unten gestreckt, Griff an der Brust, Ellbogen darunter {r}')
            r=await q.evaluate("()=>['dragcurl','towelpost','doorrowuni','rowint'].map(k=>{const d=AN[k];const o=animPose(d,d.tempo[0]+d.tempo[1]*.5,'m').o;return[k,Math.round(o.elbow[0]-o.sh[0]),Math.round(o.hand[0]-o.sh[0])]})")
            chk(r[0][1]<-10 and all(x[1]<x[2] for x in r[:1]) and all((x[2]-x[1])>0 for x in r[1:]),f'Drag Curls und Rudern: Ellbogen gehen hinter den Griff {r}')
            r=await q.evaluate("()=>{const d=AN.f_handvf,b=AN.balljack,T=cycT(b);let m=1e9;for(let i=0;i<40;i++){const o=animPose(b,i/40*T,'m').o;m=Math.min(m,o.ankle[1]-30-28)}return[...[0,.5,1].map(k=>+poseAt(d,k).hand[1].toFixed(1)),+(m-floorOf(b)).toFixed(1)]}")
            chk(max(r[:3])<=2 and r[3]>-4,f'Unterarm-Dehnung: Hände auf der Matte; Ball-Klappmesser: Ball nicht im Boden {r}')
            r=await q.evaluate("()=>{const d=AN.w_ausfallarme;return[.25,.5,.75].map(t=>{const o=animPose(d,d.tempo[0]*t,'m').o;return Math.round(o.hand[0]-o.sh[0])})}");chk(r[1]>30,f'Ausfallschritt mit Armen: Arme gehen vorn hoch {r}')
        async def s3():
            r=await q.evaluate(PL,BAR);chk(len(r)==27 and all(x[1] is not None and x[1]>=-1.5 for x in r),f'27 Langhantel-Übungen mit Stange und zwei Scheiben, keine im Boden {[x for x in r if x[1] is None or x[1]<3]}')
            r=await q.evaluate("()=>['hipthrust','bbbridge','svend','platefront'].map(k=>!!AN[k].eq.find(e=>e.t==='plate').ax)");chk(not any(r),f'Hip Thrust, Glute Bridge und Scheiben-Übungen wie bisher {r}')
        async def s4():
            r=await q.evaluate("()=>['row','deadlift','bench','squat','pullup'].map(k=>{openExSheet(k);const t=document.querySelector('#sheet .readout').textContent;closeSheet();return t})");chk(r[0].startswith('TEMPO · ZIEH') and 'RUNTER · HOCH' not in r[1] and r[3]=='TEMPO · RUNTER · HOCH',f'Tempo-Beschriftung folgt dem Ablauf {r}')
            for w in(412,360):
                x=await page(w=w,st=ST);d=await x.evaluate("""()=>{go('hist');HSUB='koerper';renderHist();const v=$('#bwVal');return['72,4','100,5'].map(t=>{v.textContent=t;const R=document.createRange();R.selectNodeContents(v);const g=R.getBoundingClientRect();const B=[...v.parentElement.querySelectorAll('button')].map(e=>e.getBoundingClientRect());return[Math.round(g.left-B[0].right),Math.round(B[1].left-g.right)]})}""")
                chk(all(min(e)>=0 for e in d) and min(d[0])>=2,f'Körpergewicht {w} px: Zahl berührt die Knöpfe nicht {d}');await x.close()
            r=await q.evaluate("""()=>{S.plus=S.plus||{};plus().goals={bench:100};let m=1e9;const P=CanvasRenderingContext2D.prototype,o=P.fillText;P.fillText=function(t,x,y){if(this.textAlign==='right')m=Math.min(m,x-this.measureText(t).width);return o.apply(this,arguments)};for(let k=84;k<106;k+=.7){const c=document.createElement('canvas');c.style.cssText='width:340px;height:180px';document.body.append(c);const h=S.history;S.history=[0,1,2,3].map(i=>({date:new Date(Date.now()-(30-7*i)*864e5).toISOString(),plan:'A',week:1,dur:3600,unit:true,log:[{ex:'bench',sets:[{w:k/1.2+i,r:6,done:true}],z:[5,8]}]}));goalChart(c,'bench');S.history=h;c.remove()}P.fillText=o;return+m.toFixed(1)}""");chk(r>=0,f'Kraftziele: Achse nicht abgeschnitten (kleinster linker Rand {r} px)')
            t=await q.evaluate("()=>{plus().goals={bench:100,ohp:30};go('set');setOpenAll&&setOpenAll();return $('#goalSetTxt').textContent}");chk('kg. Verlauf' in t,f'Kraftziele: zwei getrennte Sätze „{t[:90]}“')
            t=await q.evaluate("()=>{go('tips');return $('#v-tips')?$('#v-tips').textContent:document.body.textContent}");chk('Meine Ausstattung' not in t,'Tipps nennen den richtigen Menüpunkt')
            t=await q.evaluate("EX.dbrow.cues.join(' ')");chk('Knie auf der Bank' not in t and 'Freie Hand' in t,'Einarmiges Rudern: Text passt zur Figur')
            x=await page(st=ST,mock=True);await x.evaluate("go('set');setOpenAll()");await x.wait_for_timeout(200);t=await x.evaluate("()=>{const c=$('#hrCard');return c?c.textContent:''}");chk('Manche Bänder senden ihren Puls nicht' in t and 'Schlaf & Puls vom Band' in t,'Pulsmesser: Hinweis für Bänder ohne Bluetooth-Puls');await x.close()
            s2=dict(ST);s2['settings']={**ST['settings'],'theme':'day'};x=await page(st=s2)
            c=await x.evaluate("""()=>{S.session=null;startSession('C');const s=S.session;s.phase='work';if(s.wu)s.wu.skip=true;s.ei=0;s.si=0;renderTrain();const e=$('#techHint');if(!e)return null;const P=c=>c.match(/[\\d.]+/g).map(Number);const L=c=>{const f=v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4};return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])};const bg=P(getComputedStyle(e).backgroundColor),a=bg[3]==null?1:bg[3],B=[0,1,2].map(i=>bg[i]*a+240*(1-a));const k=f=>{const x=L(P(f)),y=L(B);return+((Math.max(x,y)+.05)/(Math.min(x,y)+.05)).toFixed(1)};return[k(getComputedStyle(e).color),k(getComputedStyle(e.querySelector('b')).color)]}""")
            chk(c and min(c)>=4.5,f'Design Tag: Technikbruch-Hinweis lesbar, Kontrast {c}');await x.close()
        async def s5():
            r=await q.evaluate("""()=>{const h=S.history;const m=(d,w,o)=>({date:new Date(Date.now()-d*864e5).toISOString(),plan:'A',week:o?4:1,dur:3600,unit:true,...(o||{}),log:[{ex:'bench',sets:[{w,r:6,done:true}],z:[5,8]}]});S.history=[m(40,90),m(33,92.5),m(26,55,{deload:true}),m(19,95),m(5,57.5,{deload:true})];const I=rmInfo('bench'),c=rmCurve(I);const o=[I.pts.length,c.length,Math.min(...c.map(p=>p.v))>100,I.last.v<80,I.best.v>110];S.history=[m(5,57.5,{deload:true})];o.push(rmCurve(rmInfo('bench')).length);S.history=h;return o}""")
            chk(r==[5,3,True,True,True,1],f'Maximalkraft: Kurve ohne leichte Einheiten, Zuletzt und Bestwert wie bisher {r}')
            r=await q.evaluate(SG,[{'ex':'squat','sets':4,'lo':8,'hi':10,'block':4,'week':3,'w':w,'r':[8,8,8,8]} for w in(25,30,60)])
            chk('nur die Stange' in r[0][2] and r[0][0]==20 and 'nur die Stange' in r[1][2] and 'etwa 60 %' in r[2][2] and r[2][0]==35,f'Leichte Woche: „nur die Stange“, wenn es nicht leichter geht {[x[:1]+[x[2][:60]] for x in r]}')
            r=await q.evaluate("()=>[wList('platefront'),wList('svend'),startW('platefront',null)]");P=await q.evaluate("Object.keys(S.settings.plates).filter(k=>S.settings.plates[k]>0).map(Number).sort((a,b)=>a-b)");chk(r[0]==P==r[1] and r[2] in P,f'Frontheben/Svend Press: nur vorhandene Scheiben {r}')
            r=await q.evaluate(SG,[{'ex':'platefront','sets':3,'lo':10,'hi':15,'w':w,'r':[x]*3,'plan':'A','n':3} for w,x in((10,15),(10,17),(8,15),(15,10))]);chk([x[0] for x in r]==[10,15,10,15] and 'großer Sprung' in r[0][2],f'Scheiben: erst mehr Wiederholungen, dann die nächste Scheibe {[x[:2] for x in r]}')
        async def s6():
            N={'ex':'calf','lo':12,'hi':15,'w':22.5,'eff':'ok'}
            r=await q.evaluate(SG,[{**N,'sets':4,'n':2,'r':[15,15]},{**N,'sets':4,'n':3,'r':[15,15]},{**N,'sets':2,'n':4,'r':[15,15]},{**N,'sets':4,'n':2,'r':[15,11]}])
            chk(r[0][:2]==[25,'up'] and r[1][0]==22.5 and 'verfehlt' in r[1][2] and 'verfehlt' in r[3][2],f'2 geplant und geschafft → Steigerung, auch wenn heute 4 im Plan stehen; ausgelassener Satz bleibt verfehlt {[x[:2] for x in r]}')
            r=await q.evaluate(SG,[{'ex':'run','sets':3,'lo':30,'hi':45,'n':2,'r':[45,45],'eff':'ok'},{'ex':'run','sets':3,'lo':30,'hi':45,'n':3,'r':[45,45],'eff':'ok'},{'ex':'bench','sets':4,'lo':5,'hi':8,'w':80,'n':3,'r':[8,8,8],'plan':'A','flag':{'quick':True}},{'ex':'pullup','sets':4,'lo':5,'hi':8,'n':3,'r':[8,8,8],'plan':'B'}])
            chk('+5 s' in r[0][2] and 'verfehlt' in r[1][2] and r[2][0]==82.5 and r[3][1]=='top',f'Zeit-Übung, Kurz-Training und Körpergewicht nach derselben Regel {[x[:2] for x in r]}')
            # alte Einträge ohne n: Block 3 C plant calf 3×12–15 (ab 3.27), Block 1 C 4×
            r=await q.evaluate(SG,[{**N,'sets':4,'week':3,'r':[15,15,15]},{**N,'sets':4,'week':3,'r':[15,15]},{**N,'sets':4,'week':1,'r':[15,15,15]},{**N,'sets':4,'week':3,'plan':'B','r':[15,15,15]},{**N,'sets':4,'week':3,'z':[10,14],'r':[15,15,15],'lo':12},{**N,'sets':4,'week':3,'r':[15,15,15],'vor':['birddog']}])
            chk(r[0][:2]==[25,'up'] and all('verfehlt' in x[2] for i,x in enumerate(r) if i in(1,2,3,5)) and r[4][0]!=25,f'alter Eintrag: Satzzahl aus dem damaligen Plan, sonst (Abbruch, anderer Tag, anderes Ziel, getauscht) wie bisher {[x[:2] for x in r]}')
            r=await q.evaluate("""()=>{const h=(ex,o,l)=>{const L={ex,sets:[{w:20,r:12,done:true},{w:20,r:12,done:true}],...l};return planN({date:'2026-10-01T10:00:00Z',plan:'A',week:1,log:[L],...o},L)};return[PLAN326.length,PLAN326[0][0].length,h('ohext',{},{}),h('ohext',{},{z:[10,12]}),h('lateral',{},{}),h('lateral',{week:2},{z:[12,15]}),h('curl',{plan:'B'},{z:[10,12]}),h('bench',{week:9},{}),h('bench',{},{n:3})]}""")
            chk(r[:2]==[4,7] and r[2]==2 and r[3]==2 and r[4]==3 and r[6] is None and r[7] is None and r[8]==3,f'Planwechsel 3.27: alter Plan ohne Ziel, bei zwei Möglichkeiten (Curls 3 oder 4 Sätze) nichts raten {r}')
            r=await q.evaluate(SG,[{'ex':'bench','sets':4,'lo':5,'hi':8,'w':80,'plan':'A','week':1,'r':[8,8,8,8],'setp':1}]);x=await q.evaluate("""()=>{const L={ex:'bench',sets:[1,2,3,4].map(()=>({w:80,r:8,done:true})),z:[5,8]};S.coach=S.coach||{};const c=S.coach,a=c.act;c.act={[coG('bench')]:{m:'setp',at:'2026-12-01T10:00:00Z',ref:1}};const h={date:'2026-12-20T10:00:00Z',plan:'A',week:1,log:[L]};const o=[planN(h,L)];c.act=a||{};o.push(planN(h,L));return o}""");chk(x==[None,4],f'Coach-Zusatzsatz: ohne gespeicherte Satzzahl wird nichts abgeleitet {x}')
            # Speichern im echten Ablauf, Backup hin und zurück
            r=await q.evaluate("""()=>{S.session=null;S.settings.quick=false;startSession('A');const s=S.session;const pl=s.items.map(i=>i.sets);s.log.forEach((l,i)=>l.sets.forEach((x,j)=>{x.w=x.w||20;x.r=10;x.done=!(i===0&&j===l.sets.length-1)}));s.phase='done';renderTrain();$('#saveS').click();const h=S.history[S.history.length-1];return[pl,h.log.map(l=>l.n),h.log[0].sets.length]}""")
            chk(r[0]==r[1] and r[2]==r[0][0]-1,f'gespeichert wird die geplante Satzzahl, auch bei einem ausgelassenen Satz {r}')
            t=await q.evaluate("backupText()");r=await q.evaluate("""t=>{const f=u=>{const s=parseBackup(u).st;return s.history[s.history.length-1].log.map(l=>l.n)};const d=JSON.parse(t);const L=d.state.history[d.state.history.length-1].log;L[0].n='4';L[1].n=-1;return[f(t),f(JSON.stringify(d)).slice(0,2)]}""",t)
            chk(all(isinstance(n,int) for n in r[0]) and r[1]==[None,None],f'Backup behält das Feld, unsinnige Werte fallen weg {r}')
            o=await page('alt',st=ST);r=await o.evaluate("t=>{const x=parseBackup(t);return[APP_VER,x.n,x.st.history[x.n-1].log.length]}",t);ot=await o.evaluate("backupText()");m=await q.evaluate("t=>parseBackup(t).n",ot);chk(r[0]=='3.31' and r[1]>5 and m>5,f'3.31 liest das 3.32-Backup und umgekehrt {r} {m}');await o.close()
        async def s7():
            a=await page('v332',st=ST);B={'ex':'squat','lo':5,'hi':8,'w':80,'eff':'ok'};C=[{**B,'sets':3,'n':4,'r':[8,8,8]},{**B,'sets':3,'n':4,'r':[8,8,8,8]},{**B,'sets':4,'n':3,'r':[8,8,8]},{**B,'sets':3,'n':None,'plan':'B','r':[8,8,8]},{**B,'sets':3,'week':1,'r':[8,8,8]},
              {'ex':'calf','lo':12,'hi':15,'w':22.5,'eff':'ok','sets':3,'week':1,'r':[15,15,15],'vor':['squat','revlunge']},{**B,'sets':2,'n':4,'eff':'hard','r':[8,8]},{'ex':'pullup','sets':3,'lo':5,'hi':8,'n':4,'r':[8,8,8],'plan':'B'},{'ex':'run','sets':2,'lo':30,'hi':45,'n':3,'r':[45,45],'eff':'ok'}]
            x=await a.evaluate(SG,C);y=await q.evaluate(SG,C);f=lambda L:[v[:2] for v in L];print('3.32',f(x),'3.33',f(y))
            chk(x[0][0]>80 and y[0][0]==80 and 'verfehlt' in y[0][2],f'Kniebeuge 4 geplant, 3 × 8 gemacht, heute 3: 3.32 steigert ({x[0][0]:g} kg), 3.33 hält 80 kg');chk(y[1][:2]==x[1][:2] and y[1][0]>80 and y[2][0]>80,'alles Geplante geschafft: Steigerung, egal ob heute mehr oder weniger Sätze')
            chk(y[3]==x[3],'damalige Zahl unbekannt: wie bisher');chk(x[4][0]>80 and y[4][0]==80 and y[5]==x[5],'alter Eintrag: Hauptübung sicher aus dem Plan, Nebenübung (Zeitgrenze konnte kürzen) wie bisher')
            chk(y[6][0]==80 and y[7][1]=='hold' and 'verfehlt' in y[8][2] and x[7][1]=='top' and '+5 s' in x[8][2],f'hart, Körpergewicht und Zeit-Übung nach derselben Regel {f(y[6:])}')
            P={'ex':'platefront','sets':3,'lo':10,'hi':12,'n':3};K=[{**P,'w':w,'r':[r_]*3,**({'eff':e} if e else {})} for w,r_,e in((8,7,'hard'),(8,11,''),(13,8,''),(23,9,''),(9.25,7,'hard'),(8,11,'easy'),(8,12,''),(5,11,''),(10,14,''),(1,8,''))]+[{**P,'ex':'svend','w':8,'r':[7]*3,'eff':'hard'}];x=await a.evaluate(SG,K);y=await q.evaluate(SG,K);print('3.32',f(x),'3.33',f(y))
            L=await q.evaluate("plateList()");fl=lambda w:max([v for v in L if v<=w] or [L[0]]);chk([v[0] for v in y[:6]]==[fl(8),fl(8),fl(13),fl(23),fl(9.25),fl(8)] and y[10][0]==fl(8) and x[0][0]>8 and x[2][0]>13,f'Scheibe gibt es nicht: beim Halten abrunden {[v[0] for v in y]}, 3.32 rundete auf {[v[0] for v in x]}');chk([v[:2] for v in y[6:10]]==[v[:2] for v in x[6:10]] and y[6][0]>8,'echtes Steigern und vorhandene Scheiben wie in 3.32')
            GEN="""([seed,strip])=>{let s=seed*7919+1;const rnd=()=>{s=(s*9301+49297)%233280;return s/233280};const sv=JSON.stringify(S);S.history=[];S.coach=undefined;S.settings.deload=false;const t0=Date.now();let cyc=1,b=1+seed%4,di=0;const N=24;
              for(let u=0;u<N;u++){S.prog={v:1,block:b,done:DAYS.slice(0,di),cycle:cyc,units:u,dlLeft:0,dlAt:0};const p=DAYS[di],lite=rnd()<.08?'y':null;let it=planItems(p,false,b);if(lite)it=liteItems(it,lite);if(rnd()<.35)it=it.map((x,i)=>i&&!x.fin&&x.sets>2&&rnd()<.6?{...x,sets:x.sets-1}:x);const log=[];
                for(const x of it){const e=EX[x.ex];const q=rnd();const n=q<.2?Math.max(1,x.sets-1):q<.25?1:x.sets;const sg=suggest(x);let w=sg.w!=null?sg.w:e.type==='bar'?20+Math.floor(rnd()*8)*2.5:e.type==='db'?wNear(x.ex,5+rnd()*15):0;if(PLATE_EX.has(x.ex)&&rnd()<.5)w=Math.round((3+rnd()*20)*4)/4;const g=rnd();const f=rnd();
                  log.push({ex:x.ex,z:[x.lo,x.hi],...(strip?{}:{n:x.sets}),...(f<.75?{eff:f<.2?'easy':f<.45?'ok':'hard'}:{}),sets:Array.from({length:n},()=>({w,r:g<.6?x.hi:Math.max(1,x.lo-2+Math.floor(rnd()*(x.hi-x.lo+3))),done:true}))})}
                S.history.push({date:new Date(t0-(N-u)*2.3*864e5).toISOString(),plan:p,day:p,week:b,dur:3600,unit:true,cyc,log,...(lite?{lite}:{}),...(dlOn(b)?{deload:true}:{})});di++;if(di>2){di=0;b++;if(b>4){b=1;cyc++}}}
              S.prog={v:1,block:b,done:DAYS.slice(0,di),cycle:cyc,units:N,dlLeft:0,dlAt:0};const o=JSON.parse(JSON.stringify(S));S=JSON.parse(sv);return o}"""
            Q="""(st)=>{const sv=S;S=JSON.parse(JSON.stringify(st));CO_MEMO.k='';const o=[];for(let w=1;w<=4;w++){S.prog.block=w;for(const p of DAYS)for(const full of planItems(p,false,w))for(const x of [full,...(full.sets>2?[{...full,sets:2}]:[])]){const l=occForP(x.ex,1)[0];const s=suggest(x);o.push({k:p+w+x.ex+x.sets,p:PLATE_EX.has(x.ex),w:s.w||0,dr:s.dr||0,m:s.mode||'',n:l&&l.l.n||null,d:l?l.l.sets.length:0,s:x.sets,l:l?Math.max(...l.l.sets.map(y=>y.w)):0})}}S=sv;return o}"""
            tot=ch=0;bad=[];up=[]
            for seed in range(1,41):
                for strip in(0,1):
                    st=await q.evaluate(GEN,[seed,strip]);X=await a.evaluate(Q,st);Y=await q.evaluate(Q,st)
                    for o,n in zip(X,Y):
                        tot+=1
                        if (o['w'],o['dr'],o['m'])!=(n['w'],n['dr'],n['m']):ch+=1
                        if n['w']>o['w']+1e-9 or n['dr']>o['dr']:bad.append((seed,strip,o,n))
                        if not strip and n['n'] and n['d']<n['n'] and (n['w']>n['l']+1e-9 and n['l']>0 and n['m'] in('up','up2','early') or n['dr']>0):up.append((seed,n))
            chk(tot>8000 and ch>50 and not bad,f'{tot} Vorschläge aus 80 Verläufen gegen 3.32: {ch} anders, keiner schwerer {bad[:2]}');chk(not up,f'nie eine Steigerung nach einem ausgelassenen geplanten Satz {up[:2]}')
            r=await q.evaluate("""()=>{const mk=(n,d)=>({t:0,z:[5,8],eff:'hard',ex:'bench',w:80,l:{ex:'bench',n,sets:Array.from({length:d},()=>({w:80,r:8,done:true}))}});const F=L=>coFacts('bench',{L,P:[]},Date.now()).hard;return[F([mk(4,3),mk(4,3),mk(4,4)]),F([mk(4,4),mk(4,4),mk(4,4)])]}""");chk(r==[2,0],f'Coach zählt einen ausgelassenen geplanten Satz als nicht geschafft {r}');await a.close()
        for n,f in(('Version',s1),('Figuren',s2),('Langhantel',s3),('Texte',s4),('Kraft',s5),('Steigerung',s6),('Steigerung 3.33',s7)):await step(n,f)
        chk(not errs,f'keine Fehler im Code {errs[:3]}');await b.close()
try:asyncio.run(main())
finally:srv.terminate()
print('FAILS:',len(fails));sys.exit(1 if fails else 0)
