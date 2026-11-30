# Homegym 3.15 @ Joschy – t42: Freier Timer in allen aktiven Trainings-Ansichten
# 1) Werte 0:30 bis 5:00 (10 Stück, 30-s-Schritte) als Tipp-Felder; Start sofort, Pille mit Restzeit und Ring
# 2) Pause/Weiter, Abbruch (×), Neustart (Symbol und lang drücken), „Nochmal“ mit zuletzt gewählter Zeit
# 3) fest unten rechts in einer Timer-Leiste (Ansichten enden darüber, nichts scrollt darunter); sichtbar in Kraft-Einheit (Aufwärmen, Satz, Pause), Yoga, Dehnen, Hang, Kampf-Einheit, Übungsblatt (Kraft, Aufwärmen, Kämpfen),
#    auch nach dem Scrollen; überlagert keine Bedienelemente (oben und unten gescrollt, 360 px); nicht auf dem Startbildschirm ohne Lauf
# 4) Ende: Gong (beep) + Vibration + Blinken, 3-2-1-Piepser; während JAI spricht wird gewartet
# 5) Restzeit nach simuliertem Hintergrund (Zeitstempel) und nach Neuladen; unabhängig vom Pausen-Timer der Kraft-Einheit
# 6) Speicherung S.timer (idempotente Migration), Backup v5, alte Backups lesbar; Lesbarkeit in allen Designs (Kontrast >= 4.5)
# Aufruf: python3 -I tests/t42.py  (HOMEGYM_OUT = Ordner mit index.html, Standard out/)
import os as _os
_REPO=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_OUTDIR=_os.environ.get('HOMEGYM_OUT',_os.path.join(_REPO,'out'))
_SHOTS=_os.environ.get('HOMEGYM_SHOTS','/tmp/homegym-shots/')
import asyncio,subprocess,time,sys,json
from playwright.async_api import async_playwright
srv=subprocess.Popen([sys.executable,'-m','http.server','8891','-d',_OUTDIR],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
U='http://127.0.0.1:8891/index.html?nosplash=1'
fails=[]
def chk(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg,flush=True);(None if c else fails.append(msg))
PROFILE="()=>{S.profile={name:'Joschy',gear:[...JOSCHYGEAR],preset:'joschy',gearV:3};S.settings.voiceMode='off';save();location.reload()}"
# Timer sichtbar und im Bild? Überdeckt er sichtbare Bedienelemente (Knöpfe, Eingaben, Chips) des aktiven Bereichs?
# Timer fest unten rechts? Überdeckt er sichtbare Inhalte (Knöpfe, Eingaben, Chips, Überschriften, Zahlen, Texte) des aktiven Bereichs?
# Sichtbar = Schnitt des Elements mit dem Scroll-Bereich (Overlay bzw. Blatt) und dem Fenster.
VIS="""([sel,clip])=>{const t=document.querySelector('#ftimer');if(!t||t.hidden)return{vis:false};const R=t.getBoundingClientRect();
  const inView=R.top>=0&&R.left>=0&&R.bottom<=innerHeight+.5&&R.right<=innerWidth+.5&&R.width>0;const br=Math.abs(R.bottom-innerHeight)<1&&Math.abs(R.right-innerWidth)<1;
  const btn=t.querySelector('#ftBtn,.ftpill');const B=btn?btn.getBoundingClientRect():R;const right=innerWidth-B.right<=40&&innerHeight-B.bottom<=40;
  const root=document.querySelector(sel);const C=(document.querySelector(clip)||root).getBoundingClientRect();const hit=[];
  if(root)for(const e of root.querySelectorAll('button,input,select,a,.chip,[role=button],h1,h2,.num,.label,p,.tag')){if(t.contains(e))continue;const st=getComputedStyle(e);if(st.visibility==='hidden'||st.display==='none')continue;
    const r=e.getBoundingClientRect();if(!r.width||!r.height)continue;const x0=Math.max(r.left,C.left,0),x1=Math.min(r.right,C.right,innerWidth),y0=Math.max(r.top,C.top,0),y1=Math.min(r.bottom,C.bottom,innerHeight);if(x1-x0<=1||y1-y0<=1)continue;
    const ox=Math.min(x1,R.right)-Math.max(x0,R.left),oy=Math.min(y1,R.bottom)-Math.max(y0,R.top);if(ox>1&&oy>1)hit.push((e.id||e.textContent||e.className).trim().slice(0,24))}
  return{vis:true,inView,br,right,hit}}"""
async def ctxcheck(pg,name,sel,scroller,shots=None,clip=None):
    clip=clip or scroller;out=[];bad=[]
    h=await pg.evaluate("(s)=>{const e=document.querySelector(s);return e?Math.max(0,e.scrollHeight-e.clientHeight):0}",scroller)
    steps=list(range(0,int(h)+60,60)) or [0]
    for y in steps:
        await pg.evaluate("([s,y])=>{const e=document.querySelector(s);if(e)e.scrollTop=y}",[scroller,y]);await pg.wait_for_timeout(60)
        r=await pg.evaluate(VIS,[sel,clip]);out.append(r)
        if not(r['vis'] and r['inView'] and r['br'] and r['right'] and not r['hit']):bad.append((y,r.get('br'),r.get('hit')))
    if shots:await pg.screenshot(path=shots)
    chk(not bad,f'{name}: Timer fest unten rechts und sichtbar beim Scrollen ({len(steps)} Positionen in 60-px-Schritten), verdeckt keine Inhalte {bad[:3]}')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();ctx=await b.new_context(viewport={'width':360,'height':740},has_touch=True);pg=await ctx.new_page()
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append(m.text) if m.type=='error' and 'jai/' not in m.text and 'Failed to load' not in m.text else None)
        await pg.goto(U);await pg.wait_for_timeout(400);await pg.evaluate(PROFILE);await pg.wait_for_timeout(800)
        r=await pg.evaluate("()=>[FT_VALS,ftS(),!$('#ftimer')||$('#ftimer').hidden]")
        chk(r[0]==[30,60,90,120,150,180,210,240,270,300] and r[1]=={'v':1,'last':None,'run':None} and r[2],f'Werte 0:30–5:00 in 30-s-Schritten, Startzustand leer, Startbildschirm ohne Timer {r}')
        # 1) Auswahl und Start
        await pg.evaluate("()=>{startSession('A');openTrain()}");await pg.wait_for_timeout(600)
        await pg.click('#ftBtn');await pg.wait_for_timeout(200)
        lab=await pg.evaluate("[...document.querySelectorAll('#ftimer .ftgrid [data-ft]')].map(b=>b.textContent)")
        sz=await pg.evaluate("[...document.querySelectorAll('#ftimer .ftgrid [data-ft]')].map(b=>{const r=b.getBoundingClientRect();return Math.min(r.width,r.height)})")
        chk(lab==['0:30','1:00','1:30','2:00','2:30','3:00','3:30','4:00','4:30','5:00'] and min(sz)>=40,f'Auswahl als große Tipp-Felder {lab} (min. {min(sz):.0f} px)')
        res=[]
        for v in [30,60,90,120,150,180,210,240,270,300]:
            r=await pg.evaluate("(v)=>{ftStart(v);const r=ftS().run;const o=[r.dur,Math.round(ftLeft()),document.querySelector('#ftT').textContent,ftS().last];ftCancel();return o}",v)
            res.append(r)
        chk(all(x[0]==v and abs(x[1]-v)<=1 and x[3]==v for x,v in zip(res,[30,60,90,120,150,180,210,240,270,300])) and res[9][2]=='5:00' and res[0][2]=='0:30',f'alle 10 Werte starten sofort mit richtiger Restzeit {[x[2] for x in res]}')
        await pg.click('#ftBtn');await pg.wait_for_timeout(150);await pg.click('[data-ft="90"]');await pg.wait_for_timeout(1300)
        r=await pg.evaluate("()=>({t:document.querySelector('#ftT').textContent,ring:!!document.querySelector('#ftRing'),pill:!!document.querySelector('.ftpill'),run:ftS().run.dur})")
        chk(r['ring'] and r['pill'] and r['run']==90 and r['t'] in ('1:29','1:28'),f'Pille mit Restzeit und Fortschrittsring {r}')
        # 2) Pause, Weiter, Abbruch, Neustart, lang drücken, Nochmal
        await pg.click('#ftMain');await pg.wait_for_timeout(1200);a=await pg.evaluate("[ftS().run.paused,ftLeft()]");await pg.wait_for_timeout(800);a2=await pg.evaluate("ftLeft()")
        await pg.click('#ftMain');await pg.wait_for_timeout(1100);c=await pg.evaluate("[ftS().run.paused,ftLeft()]")
        chk(a[0] and abs(a[1]-a2)<.01 and not c[0] and c[1]<a[1]-.5,f'Tippen pausiert (Zeit steht) und setzt fort {a} {a2} {c}')
        await pg.evaluate("()=>{ftS().run.end-=40000;save()}");await pg.click('#ftRe');await pg.wait_for_timeout(200);r=await pg.evaluate("Math.round(ftLeft())")
        chk(r in (89,90),f'Neustart-Symbol startet den gleichen Wert neu ({r})')
        await pg.evaluate("()=>{ftS().run.end-=40000;save();ftRender()}")
        box=await pg.evaluate("(()=>{const r=document.querySelector('#ftMain').getBoundingClientRect();return[r.x+r.width/2,r.y+r.height/2]})()")
        await pg.mouse.move(*box);await pg.mouse.down();await pg.wait_for_timeout(900);await pg.mouse.up();await pg.wait_for_timeout(200)
        r=await pg.evaluate("[Math.round(ftLeft()),ftS().run.paused]");chk(r[0] in (88,89,90) and r[1] is False,f'lang drücken startet neu, ohne zu pausieren {r}')
        await pg.click('#ftX');await pg.wait_for_timeout(200);await pg.click('#ftBtn');await pg.wait_for_timeout(150)
        r=await pg.evaluate("[ftS().run,ftS().last,document.querySelector('#ftAgain')&&document.querySelector('#ftAgain').textContent]")
        chk(r[0] is None and r[1]==90 and r[2]=='Nochmal 1:30',f'× bricht ab, zuletzt gewählte Zeit als „Nochmal“ {r}')
        await pg.click('#ftAgain');await pg.wait_for_timeout(200);r=await pg.evaluate("ftS().run&&ftS().run.dur");chk(r==90,'„Nochmal“ startet 1:30')
        # 5b) unabhängig vom Pausen-Timer der Kraft-Einheit
        r=await pg.evaluate("()=>{S.session.phase='work';save();renderTrain();startRest(120,false);const e0=S.session.restEnd;ftCancel();ftStart(60);ftToggle();ftToggle();ftCancel();const o=[e0===S.session.restEnd,!$('#rest').hidden];endRest&&endRest();return o}")
        chk(r==[True,True],f'freier Timer stört den Pausen-Timer nicht {r}')
        # 3) Ansichten
        await pg.evaluate("()=>{ftStart(240);S.session.phase='warm';S.session.wi=1;save();renderTrain()}");await pg.wait_for_timeout(500)
        await ctxcheck(pg,'Kraft · Aufwärmen','#train','#train')
        await pg.evaluate("()=>{S.session.phase='work';save();renderTrain()}");await pg.wait_for_timeout(500)
        await ctxcheck(pg,'Kraft · Satz','#train','#train',_SHOTS.rstrip('/')+'_t42_kraft.png')
        await pg.evaluate("()=>{startRest(90,false)}");await pg.wait_for_timeout(500)
        await ctxcheck(pg,'Kraft · Pause','#rest','#rest')
        await pg.evaluate("()=>{endRest();closeTrain();S.session=null;save();go('home')}");await pg.wait_for_timeout(400)
        r=await pg.evaluate("()=>[$('#ftimer').hidden,!!ftS().run,Math.round(ftLeft())]")
        chk(r[0] and r[1] and r[2]>200,f'Startbildschirm: Timer läuft unsichtbar weiter {r}')
        await pg.evaluate("()=>{yStart('quick')}");await pg.wait_for_timeout(600);await ctxcheck(pg,'Yoga / Schnell-Dehnen','#yoga','#yoga')
        await pg.evaluate("()=>{S.yrun=null;save();yClose();yStart('post',{day:'A'})}");await pg.wait_for_timeout(600);await ctxcheck(pg,'Dehnen nach dem Training','#yoga','#yoga')
        await pg.evaluate("()=>{S.yrun=null;save();yClose();hgRun('pause')}");await pg.wait_for_timeout(600);await ctxcheck(pg,'Hang','#sheet','#sheet',clip='#sheet')
        await pg.evaluate("()=>{closeSheet();kfStart({})}");await pg.wait_for_timeout(600);await ctxcheck(pg,'Kampf-Einheit','#fight','#fight')
        await pg.evaluate("()=>{S.frun=null;save();kfClose();openExSheet('bench')}");await pg.wait_for_timeout(600);await ctxcheck(pg,'Übungsblatt Kraft','#sheet','#sheet')
        await pg.evaluate("()=>{closeSheet();openWarmSheet('weltbeste')}");await pg.wait_for_timeout(500);await ctxcheck(pg,'Übungsblatt Aufwärmen','#sheet','#sheet')
        await pg.evaluate("()=>{closeSheet();openFightSheet('jab')}");await pg.wait_for_timeout(500);await ctxcheck(pg,'Übungsblatt Kämpfen','#sheet','#sheet')
        await pg.evaluate("()=>{closeSheet();ftCancel()}");await pg.wait_for_timeout(300)
        r=await pg.evaluate("[$('#ftimer').hidden,(()=>{openExSheet('bench');const v=!$('#ftimer').hidden;closeSheet();return v})()]")
        await pg.wait_for_timeout(400);r2=await pg.evaluate("$('#ftimer').hidden")
        chk(r[0] and r2,f'ohne Lauf nur in Trainings-Ansichten, nicht auf dem Startbildschirm {r} {r2}')
        # Drehen: Querformat
        await pg.evaluate("()=>{startSession('B');openTrain();S.session.phase='work';save();renderTrain();ftStart(120)}");await pg.set_viewport_size({'width':740,'height':360});await pg.wait_for_timeout(900)
        r=await pg.evaluate(VIS,['#train','#train']);l=await pg.evaluate("Math.round(ftLeft())");await pg.set_viewport_size({'width':360,'height':740});await pg.wait_for_timeout(300)
        chk(r['vis'] and r['inView'] and r['br'] and not r['hit'] and l>=117 and await pg.evaluate("!!ftS().run"),f'Bildschirm drehen: Timer läuft weiter und bleibt im Bild {r} {l}')
        # 5) Hintergrund und Neuladen
        r=await pg.evaluate("()=>{const D=Date.now;const off=50000;Date.now=()=>D()+off;try{ftTick();return[Math.round(ftLeft()),document.querySelector('#ftT').textContent]}finally{Date.now=D}}")
        chk(r[0] in (69,70) and r[1] in ('1:10','1:09'),f'nach simuliertem Hintergrund (50 s) stimmt die Restzeit {r}')
        await pg.reload();await pg.wait_for_timeout(700);r=await pg.evaluate("(()=>{openTrain();return[!!ftS().run,Math.round(ftLeft()),$('#ftimer').hidden]})()");await pg.wait_for_timeout(300)
        chk(r[0] and 110<=r[1]<=120,f'nach Neuladen läuft der Timer mit der echten Restzeit weiter {r}')
        # 5c) Android: läuft ein Training, meldet sich der freie Timer trotzdem an die Benachrichtigung (früheres Ende gewinnt)
        r=await pg.evaluate("""()=>{const L=[];window.Android={trainingState:j=>L.push(JSON.parse(j)),isVisible:()=>true};try{ftCancel();startSession('C');openTrain();S.session.phase='work';save();renderTrain();
            ftStart(60);nativeState(true);const a=L[L.length-1];startRest(30,false);nativeState(true);const b=L[L.length-1];endRest();ftCancel();nativeState(true);const c=L[L.length-1];
            yStart('quick');ftStart(300);nativeState(true);const d=L[L.length-1];ftCancel();S.yrun=null;save();yClose();closeTrain();S.session=null;save();
            return{a:[a.endTime===null?null:a.alert,a.ftimer],b:[b.alert,!!b.ftimer],c:[!!c.ftimer,c.phase],d:[!!d.ftimer]}}finally{delete window.Android}}""")
        chk(r['a']==['Timer abgelaufen',True] and r['b'][1] is False and r['c'][0] is False and r['d']==[False],f'Android: freies Timer-Ende geht auch während eines Trainings an die Benachrichtigung, das frühere Ende gewinnt {r}')
        # 4) Ende: Töne, Vibration, Blinken, JAI
        r=await pg.evaluate("""async()=>{const B=[],Vb=[];const kb=beep,kv=vib;beep=(f)=>B.push(Math.round(f));vib=(m)=>Vb.push(m);window.__ftLog=[];
          try{if(!S.session)startSession('A');openTrain();ftCancel();ftStart(30);ftS().run.end=Date.now()+3300;await new Promise(r=>setTimeout(r,3900));const cd=B.slice();await new Promise(r=>setTimeout(r,900));
            return{cd,all:B.slice(),vib:Vb.slice(),blink:document.querySelector('#ftimer').classList.contains('ftBlink'),fired:ftS().run&&ftS().run.fired,log:window.__ftLog.length,toast:$('#toast').textContent}}finally{beep=kb;vib=kv}}""")
        chk(r['cd'].count(740)>=2 and 988 in r['cd'] and 523 in r['all'] and r['vib'] and r['blink'] and r['fired'] and r['log']==1 and 'Timer' in r['toast'],f"Ende: 3-2-1-Piepser, Gong, Vibration, Blinken {r}")
        r=await pg.evaluate("""async()=>{const B=[];const kb=beep;beep=(f)=>B.push(Math.round(f));try{ftCancel();JAI.speaking=true;ftStart(30);ftS().run.end=Date.now()+2500;await new Promise(r=>setTimeout(r,3300));const during=B.slice();JAI.speaking=false;await new Promise(r=>setTimeout(r,800));return{during,after:B.slice()}}finally{beep=kb;JAI.speaking=false;ftCancel()}}""")
        chk(not r['during'] and 523 in r['after'],f"während einer JAI-Ansage kein Piepser/Gong, danach der Gong {r}")
        # 6) Speicherung, Backup, Migration
        r=await pg.evaluate("""()=>{ftStart(150);const t=backupText();const d=JSON.parse(t);const p=parseBackup(t);const old=JSON.parse(t);delete old.state.timer;const po=parseBackup(JSON.stringify(old));
          const bad=JSON.parse(t);bad.state.timer={last:77,run:{dur:'x'}};const pb=parseBackup(JSON.stringify(bad));const n1=ftNorm({last:150}),n2=ftNorm(ftNorm({last:150}));ftCancel();
          return{v:d.v,tm:d.state.timer.last,p:p.st.timer.last,po:po.st.timer,pb:pb.st.timer,idem:JSON.stringify(n1)===JSON.stringify(n2)}}""")
        chk(r['v']==5 and r['tm']==150 and r['p']==150 and r['po']=={'v':1,'last':None,'run':None} and r['pb']=={'v':1,'last':None,'run':None} and r['idem'],f"S.timer im Backup v5, alte Backups ohne Feld lesbar, kaputte Werte tolerant, Migration idempotent {r}")
        # Lesbarkeit in allen Designs
        r=await pg.evaluate("""()=>{const P=s=>{const m=String(s).match(/rgba?\\(([^)]+)\\)/);if(!m)return null;const v=m[1].split(/[ ,\\/]+/).filter(Boolean).map(Number);return[v[0],v[1],v[2],v.length>3?v[3]:1]};
          const over=(f,b)=>[0,1,2].map(i=>f[i]*f[3]+b[i]*(1-f[3])).concat(1);const L=c=>{const a=c.slice(0,3).map(v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)});return .2126*a[0]+.7152*a[1]+.0722*a[2]};
          const CR=(a,b)=>{const x=L(a),y=L(b);return(Math.max(x,y)+.05)/(Math.min(x,y)+.05)};const o={};const keep=S.settings.theme;ftStart(60);
          for(const th of THEME_KEYS){applyTheme(th);ftRender();const pill=document.querySelector('.ftpill'),t=document.querySelector('#ftT');const bg=P(getComputedStyle(document.body).backgroundColor)||[0,0,0,1];
            const pb=over(P(getComputedStyle(pill).backgroundColor),over(bg,[255,255,255,1]));o[th]=+CR(over(P(getComputedStyle(t).color),pb),pb).toFixed(2)}
          applyTheme(keep);ftCancel();return o}""")
        chk(min(r.values())>=4.5,f'Timer in allen Designs gut lesbar (Kontrast >= 4.5) {r}')
        src=open(_os.path.join(_REPO,'src','fight.js'),encoding='utf-8').read()
        chk('FREIER TIMER (@ Joschy)' in src,'Kennzeichnung „@ Joschy“ im Quellkommentar')
        chk(not errs,f'keine JS-Fehler {errs[:3]}')
        await b.close()
try:asyncio.run(main())
finally:srv.kill()
print('\nFAILS:',len(fails));[print(' -',f) for f in fails]
sys.exit(1 if fails else 0)
