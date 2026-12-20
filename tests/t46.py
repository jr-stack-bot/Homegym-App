# Homegym 3.22 (Riege) @ Joschy – t46: eigene Kämpfer-Charaktere in den Extras (hinter derselben Freischaltung wie die Kostüme):
# 3.27: eigene Ports 8863/8864 (vorher 8871/8872 wie t40 – kollidierte im Parallellauf, Hinweis Abnahme 3.26)
# 3.25 (A9): Einstellungen haben einklappbare Bereiche – der Test öffnet sie vorher mit setOpenAll() (App-Funktion hinter „Alle aufklappen“).
# 10 Charaktere (5 Mann, 5 Frau), Auswahl je Mann/Frau mit „Zufällig pro Training“, Sperre ohne Kennwort, Speicherung in S.riege
# (tolerante, idempotente Migration), Backup mit Feld / alte Backups ohne Feld = kein Charakter, Kombination mit Kostümen,
# alle Animationen zeichnen fehlerfrei mit jedem Charakter, „Kein Charakter“ pixelgleich.
# Aufruf: HOMEGYM_EXTRAS_PW=… python3 -I tests/t46.py  (HOMEGYM_OUT = Ordner mit index.html, Standard out/)
import os as _os
_REPO=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_OUTDIR=_os.environ.get('HOMEGYM_OUT',_os.path.join(_REPO,'out'))
_V32=_os.environ.get('HOMEGYM_V32',_os.path.join(_REPO,'tests','fixtures','v32'))
if not _os.path.isfile(_os.path.join(_V32,'index.html')):raise SystemExit('FEHLT: 3.2-Vergleichsstand '+_V32+'/index.html')
import asyncio,subprocess,time,json,sys
from playwright.async_api import async_playwright
srv=subprocess.Popen([sys.executable,'-m','http.server','8863','-d',_OUTDIR],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
old=subprocess.Popen([sys.executable,'-m','http.server','8864','-d',_V32],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
U='http://127.0.0.1:8863/index.html?nosplash=1';UO='http://127.0.0.1:8864/index.html?nosplash=1'
PW=_os.environ.get('HOMEGYM_EXTRAS_PW','')
if not PW:raise SystemExit('FEHLT: Umgebungsvariable HOMEGYM_EXTRAS_PW (Extras-Kennwort)')
fails=[]
def chk(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg,flush=True);(None if c else fails.append(msg))
PROFILE="()=>{localStorage.clear();S=JSON.parse(JSON.stringify(DEF));S.profile={name:'Joschy',gear:[...JOSCHYGEAR],gearV:2,preset:'joschy'};S.settings.voiceMode='off';save();location.reload()}"
async def page(b,url=U,fresh=True):
    ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True);pg=await ctx.new_page()
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append(m.text) if m.type=='error' and 'jai/' not in m.text and 'Failed to load' not in m.text else None)
    await pg.goto(url);await pg.wait_for_timeout(300)
    if fresh:
        async with pg.expect_navigation():await pg.evaluate(PROFILE)
        await pg.wait_for_timeout(400)
    return ctx,pg,errs
async def reload(pg):
    await pg.reload();await pg.wait_for_timeout(400)
RAW="()=>JSON.parse(localStorage.getItem(KEY)).riege"
# Bild einer Animation mit Kostüm a/b und Charakter ca/cb, Anzahl verschiedener Pixel
DIFF="""([k,g,ca,cb,oa,ob])=>{const c=document.createElement('canvas');c.style.cssText='width:200px;height:220px';document.body.appendChild(c);
  const img=(ch,co)=>{attachAnim(c,k,{g});RUN.delete(c);c._t0=0;if(ch!=='@')c._chr={[g]:ch};else delete c._chr;if(co!=='@')c._cos={[g]:co};else delete c._cos;c._done=false;renderCanvas(c,700);return c.getContext('2d').getImageData(0,0,c.width,c.height).data};
  const A=img(ca,oa),B=img(cb,ob);let n=0;for(let i=3;i<A.length;i+=4)if(Math.abs(A[i]-B[i])>40||Math.abs(A[i-1]-B[i-1])>40||Math.abs(A[i-3]-B[i-3])>40)n++;c.remove();return n}"""
ALL="""(g)=>{const ids=RGL.filter(r=>r[2]===g).map(r=>r[0]);const c=document.createElement('canvas');c.style.cssText='width:160px;height:200px';document.body.appendChild(c);let n=0,err=[],empty=[];
  for(const k of Object.keys(AN)){const id=ids[n%ids.length];try{attachAnim(c,k,{g});RUN.delete(c);c._t0=0;c._chr={[g]:id};c._cos={[g]:n%7===3?COS_IDS[n%COS_IDS.length]:null};const T=cycT(AN[k]);
    for(const f of[.3,.7]){renderCanvas(c,f*T*1000)}const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let px=0;for(let i=3;i<d.length;i+=16)if(d[i]>100)px++;if(px<150)empty.push(k+':'+px)}catch(e){err.push(k+':'+id+':'+e.message)}n++}
  c.remove();return{n,err:err.slice(0,5),ne:err.length,empty:empty.slice(0,5)}}"""
async def main():
  html=open(_os.path.join(_OUTDIR,'index.html'),encoding='utf-8').read()
  chk(PW.lower() not in html.lower(),'Kennwort steht nicht im Klartext in index.html')
  async with async_playwright() as p:
    b=await p.chromium.launch()
    ctx,po,_=await page(b,UO)
    bk32=await po.evaluate("()=>{S.history=[{date:new Date(Date.now()-5*864e5).toISOString(),plan:'A',day:'A',week:1,dur:3000,unit:true,cyc:1,log:[{ex:'bench',sets:[{w:60,r:8,done:true}]}]}];save();return backupText()}")
    await ctx.close()
    ctx,pg,errs=await page(b)
    r=await pg.evaluate("()=>({rg:JSON.parse(localStorage.getItem(KEY)).riege,pick:[rgPick(null,'m'),rgPick(null,'f')],list:RGL.map(r=>[r[0],r[1],r[2],r[3]]),hs:RGL.map(r=>RGD[r[0]].hs)})")
    chk(r['rg']=={'m':'none','f':'none'} and r['pick']==[None,None],f"Neuer Stand: kein Charakter {r['rg']}")
    L=r['list'];names=[x[1] for x in L]
    chk(len(L)==10 and sum(x[2]=='m' for x in L)==5 and sum(x[2]=='f' for x in L)==5 and len(set(names))==10,f"10 Charaktere, 5 Mann / 5 Frau: {', '.join(names)}")
    chk(all(x[3].endswith('.') and x[3].count('. ')==0 and 40<len(x[3])<200 for x in L),'Jeder Charakter hat eine Beschreibung in einem Satz')
    chk(len(set(r['hs']))==10,f"Jede Figur hat eine eigene Frisur {r['hs']}")
    # gesperrt
    await pg.evaluate("()=>{S.riege={m:'arvid',f:'hanne'};save()}")
    chk(await pg.evaluate("()=>[rgPick(null,'m'),rgPick(null,'f')]")==[None,None],'Ohne Freischaltung wirkt eine gespeicherte Wahl nicht')
    await pg.evaluate("()=>{S.riege={m:'none',f:'none'};save()}")
    await pg.click('[data-tab=set]');await pg.evaluate("setOpenAll()");await pg.wait_for_timeout(200)
    chk(await pg.locator('#rgSelm').count()==0 and await pg.locator('#exCard #exPw').count()==1,'Einstellungen: keine Charakterwahl vor der Freischaltung')
    await pg.fill('#exPw',PW+'x');await pg.click('#exGo');await pg.wait_for_timeout(150)
    chk(await pg.locator('#rgSelm').count()==0,'Falsches Kennwort: Charakterwahl bleibt gesperrt')
    await pg.fill('#exPw',PW);await pg.click('#exGo');await pg.wait_for_timeout(300)
    om=await pg.locator('#rgSelm option').all_inner_texts();of=await pg.locator('#rgSelf option').all_inner_texts()
    chk(len(om)==7 and len(of)==7 and om[:2]==['Kein Charakter','Zufällig pro Training'] and set(om[2:])=={x[1] for x in L if x[2]=='m'} and set(of[2:])=={x[1] for x in L if x[2]=='f'},f"Nach Freischaltung: Charakter-Liste je Mann/Frau {om} / {of}")
    await pg.select_option('#rgSelm','kasimir');await pg.select_option('#rgSelf','ilka');await pg.wait_for_timeout(500)
    rg=await pg.evaluate(RAW);pk=await pg.evaluate("()=>[rgPick(null,'m'),rgPick(null,'f'),$('#exCvm')._chr.m,$('#exCvf')._chr.f,$('#rgNowm').textContent]")
    chk(rg=={'m':'kasimir','f':'ilka'} and pk[:4]==['kasimir','ilka','kasimir','ilka'] and pk[4].startswith('Kasimir'),f"Wahl gespeichert, Vorschau zeigt den Charakter {rg} {pk[4][:30]}…")
    await reload(pg);chk(await pg.evaluate(RAW)=={'m':'kasimir','f':'ilka'},'Wahl bleibt nach Neustart erhalten')
    d1=await pg.evaluate(DIFF,['squat','m','none','arvid',None,None]);d2=await pg.evaluate(DIFF,['squat','f','@','none',None,None])
    chk(d1>3000,f"Charakter verändert die Figur sichtbar ({d1} px)")
    await pg.evaluate("()=>{S.extras.u=0}");d3=await pg.evaluate(DIFF,['deadlift','m','none','@',None,'@']);await pg.evaluate("()=>{S.extras.u=1}")
    chk(d3==0 and d2>0,f"„Kein Charakter“ zeichnet exakt wie ohne Wahl (none vs. ohne Freischaltung: {d3} px; Gegenprobe gespeicherte Wahl vs. none: {d2} px)")
    # Kombination mit Kostümen
    d4=await pg.evaluate(DIFF,['squat','m','tamo','tamo',None,'karate']);d5=await pg.evaluate(DIFF,['squat','m',None,'tamo','karate','karate'])
    mx=await pg.evaluate("()=>{const a=rgMerge('ilka','fecht','f'),b=rgMerge('kasimir','kendo','m'),c=rgMerge('noor','karate','f'),d=rgMerge('selin',null,'f');return[!!a.rh,!!a.noTail,b.rh===RG_HAIR.bald,c.rh===RG_HAIR.bun,!!c.noTail,c.top===COSD.karate.f.top,!!d.noTail]}")
    chk(d4>1500 and d5>1500 and mx==[False,True,True,True,True,True,False],f"Kostüm + Charakter: Kostüm ersetzt das Outfit, Haut/Haare bleiben, unter Helm/Maske anliegende Frisur ({d4}/{d5} px, {mx})")
    # Migration
    r=await pg.evaluate("()=>{const a=rgNorm({m:'hanne',f:'noor',x:1});const b=rgNorm(a);return[a,b,rgNorm(null),rgNorm([1]),rgNorm({m:'rand',f:'kaputt'}),rgNorm({m:'jorin'})]}")
    chk(r[0]=={'m':'none','f':'noor'} and r[1]==r[0] and r[2]=={'m':'none','f':'none'} and r[3]==r[2] and r[4]=={'m':'rand','f':'none'} and r[5]=={'m':'jorin','f':'none'},f"rgNorm tolerant (auch falsches Geschlecht) und idempotent {r}")
    await pg.evaluate("()=>{const st=JSON.parse(localStorage.getItem(KEY));st.riege={m:'ilka',f:'greta'};localStorage.setItem(KEY,JSON.stringify(st))}")
    await reload(pg);a=await pg.evaluate("()=>localStorage.getItem(KEY)");await reload(pg);b2=await pg.evaluate("()=>localStorage.getItem(KEY)")
    chk(json.loads(a)['riege']=={'m':'none','f':'greta'} and a==b2,'Migration beim Start: kaputter Wert repariert, zweiter Start ändert nichts')
    await pg.evaluate("()=>{const st=JSON.parse(localStorage.getItem(KEY));delete st.riege;localStorage.setItem(KEY,JSON.stringify(st))}")
    await reload(pg);chk(await pg.evaluate(RAW)=={'m':'none','f':'none'},'Stand ohne Feld: kein Charakter')
    # Backup
    r=await pg.evaluate("""()=>{S.riege={m:'levent',f:'selin'};save();const t=backupText();const d=JSON.parse(t);const p=parseBackup(t);const no=JSON.parse(t);delete no.state.riege;const p2=parseBackup(JSON.stringify(no));
      const bad=JSON.parse(t);bad.state.riege='x';const p3=parseBackup(JSON.stringify(bad));return{v:d.v,rg:d.state.riege,rt:p.st.riege,none:p2.st.riege,bad:p3.st.riege,ex:p.st.extras}}""")
    chk(r['rg']=={'m':'levent','f':'selin'} and r['rt']==r['rg'] and r['ex']['u']==1,f"Backup v{r['v']} enthält riege, Roundtrip unverändert {r['rt']}")
    chk(r['none']=={'m':'none','f':'none'} and r['bad']==r['none'],'Backup ohne/mit kaputtem Feld: lesbar, kein Charakter')
    t=await pg.evaluate("()=>backupText()")
    await pg.evaluate("()=>{S.riege={m:'none',f:'none'};save()}")
    async with pg.expect_navigation():await pg.evaluate("t=>applyBackup(parseBackup(t).st)",t)
    await pg.wait_for_timeout(500);chk(await pg.evaluate(RAW)=={'m':'levent','f':'selin'},'Wiederherstellen: Charakter-Wahl kommt zurück')
    async with pg.expect_navigation():await pg.evaluate("t=>applyBackup(parseBackup(t).st)",bk32)
    await pg.wait_for_timeout(500);r=await pg.evaluate("()=>({rg:JSON.parse(localStorage.getItem(KEY)).riege,h:S.history.length,p:rgPick(null,'m')})")
    chk(r['rg']=={'m':'none','f':'none'} and r['h']==1 and r['p'] is None,f"Altes 3.2-Backup (ohne Feld): Verlauf da, kein Charakter {r}")
    # Zufällig pro Training
    await pg.evaluate("()=>{S.extras={u:1,m:'none',f:'none'};S.riege={m:'rand',f:'rand'};S.session=null;S.yrun=null;save()}");await reload(pg)
    r=await pg.evaluate("()=>{startSession('A');const a=[rgPick(null,'m'),rgPick(null,'f')];const same=[...Array(30)].every(()=>rgPick(null,'m')===a[0]&&rgPick(null,'f')===a[1]);return{a,same,ok:RGD[a[0]].g==='m'&&RGD[a[1]].g==='f'}}")
    await reload(pg);r2=await pg.evaluate("()=>[rgPick(null,'m'),rgPick(null,'f')]")
    chk(r['same'] and r['ok'] and r2==r['a'],f"Zufällig: in der Einheit fest (auch nach Neustart), passendes Geschlecht {r['a']}")
    r=await pg.evaluate("()=>{const s=new Set(),t=new Set();for(let i=0;i<30;i++){S.session.start=1700000000000+i*86400000+i*7;s.add(rgPick(null,'m'));t.add(rgPick(null,'f'))}return[s.size,t.size]}")
    chk(r[0]>=4 and r[1]>=4,f"Zufällig: neue Einheiten bekommen wechselnde Charaktere ({r} verschiedene bei 30 Einheiten)")
    # 3.22: JAI-Name beim Trainingsstart (nur mit Charakter/Zufällig), Clips vorhanden
    r=await pg.evaluate("""()=>{const ids=RGL.map(r=>'riege_'+r[0]);const has=ids.every(i=>JAI_IDS.has(i));S.extras.u=1;
      S.riege={m:'none',f:'none'};const a=rgJai();S.riege={m:'jorin',f:'none'};S.settings.fig='mix';const b=rgJai();S.settings.fig='f';const c=rgJai();
      S.riege={m:'jorin',f:'greta'};S.settings.fig='mix';const d=rgJai();S.extras.u=0;const e=rgJai();S.extras.u=1;S.riege={m:'none',f:'none'};S.settings.fig='mix';save();return{has,a,b,c,d,e}}""")
    chk(r['has'] and r['a']==[] and r['b']==['riege_jorin'] and r['c']==[] and r['d']==['riege_jorin','riege_greta'] and r['e']==[],f"JAI: Charaktername nur mit aktivem Charakter, passend zur gezeigten Figur {r}")
    miss=[i for i in ['arvid','tamo','kasimir','jorin','levent','hanne','selin','ilka','greta','noor'] if not _os.path.isfile(_os.path.join(_OUTDIR,'jai','riege_'+i+'.mp3'))]
    chk(not miss,f"JAI-Clips der 10 Namen liegen bei der App {miss}")
    src=open(_os.path.join(_REPO,'src','app.html'),encoding='utf-8').read()
    chk(src.count('...rgJai(),"warm_start"')==2,'Einleitung des Trainings: Name vor „Aufwärmen“ (ohne Charakter leer, Ablauf unverändert)')
    # alle Animationen mit jedem Charakter
    for g in ['m','f']:
      r=await pg.evaluate(ALL,g)
      chk(r['ne']==0 and not r['empty'],f"{g}: alle {r['n']} Animationen zeichnen mit den Charakteren (teils mit Kostüm) fehlerfrei {r['err']} {r['empty']}")
    chk(not errs,f"keine JS-Fehler {errs[:3]}")
    await b.close()
  print('RESULT','ALL OK' if not fails else 'FAILS: '+'; '.join(fails))
try:asyncio.run(main())
finally:srv.kill();old.kill()
sys.exit(1 if fails else 0)
