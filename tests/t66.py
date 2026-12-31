#!/usr/bin/env python3
# 3.37: Bildschirm bleibt nur im Training an (@ Joschy)
# 1) Java: kein festes Anlassen beim Start, Bridge.keepOn setzt und löscht  2) Menü: aus  3) Kraft: Aufwärmen, Satz, Pause, minimiert an, Fertig und Unterbrechen aus
# 4) Yoga, Kampf, Hängen, freier Timer (auch angehalten)  5) Neuladen im Training  6) nur Wechsel werden gemeldet; ohne neue Brücke kein Fehler
import asyncio,os,subprocess,sys,time
from playwright.async_api import async_playwright
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');OUT=os.environ.get('HOMEGYM_OUT') or os.path.join(R,'out');PORT=9285;F=0
def chk(c,t):
    global F
    print(('ok   ' if c else 'FAIL ')+t)
    if not c:F+=1
BASE="()=>{S.profile={name:'Test',gear:[...JOSCHYGEAR],preset:'joschy'};sanitize3(S);prog();save();$('#onb').hidden=true}"
AND="window.__k=[];window.Android={keepOn:b=>__k.push(b),trainingState:()=>{},isVisible:()=>true,wasPlayed:()=>false,restEnd:()=>'0',vibrate:()=>{}}"
async def main():
    rd=lambda *a:open(os.path.join(R,*a),encoding='utf-8').read();M=rd('java','de','joschy','homegym','MainActivity.java');B=rd('java','de','joschy','homegym','Bridge.java')
    chk('0x80' not in M and 'KEEP_SCREEN' not in M and 'void keepOn(final boolean' in B and 'addFlags(0x80)' in B and 'clearFlags(0x80)' in B and 'runOnUiThread' in B,'1: Java: nur noch auf Meldung der App')
    srv=subprocess.Popen([sys.executable,'-m','http.server',str(PORT),'--bind','127.0.0.1','-d',OUT],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1);err=[]
    try:
        async with async_playwright() as p:
            b=await p.chromium.launch()
            async def page(a):
                c=await b.new_context(viewport={'width':360,'height':780});q=await c.new_page();q.on('pageerror',lambda e:err.append(str(e)));await q.add_init_script(a);await q.goto(f'http://127.0.0.1:{PORT}/index.html?nosplash=1');await q.evaluate(BASE);await q.wait_for_timeout(100);return q
            q=await page(AND)
            async def st(js=None):
                if js:await q.evaluate(js)
                await q.wait_for_timeout(120);return await q.evaluate("[__k.length?__k[__k.length-1]:null,WAKE,wakeWant()]")
            async def z(js,on,t):
                r=await st(js);chk(r==[on]*3,f'{t}: {"an" if on else "aus"} {r}')
            await z(None,False,'2: Startseite')
            for t in ('hist','lib','set','tips','home'):await z(f"go('{t}')",False,f'2: Menü {t}')
            await z("openSheet('<p>x</p>')",False,'2: normales Blatt');await z("closeSheet()",False,'2: Blatt zu')
            await z("startSession('A')",True,'3: Aufwärmen');await z("$('#wSkipAll').click()",True,'3: Satz')
            n=await q.evaluate("__k.length");await z("()=>{WU_LOCK.at=0;S.session.wu&&(S.session.wu.skip=true);renderTrain();$('#doneSet').click()}",True,'3: Pause');chk(await q.evaluate("!$('#rest').hidden")and await q.evaluate("__k.length")==n,'6: Pause offen, nur Wechsel werden gemeldet')
            await z("miniGo()",True,'3: minimiert');await z("go('set')",True,'3: minimiert im Menü');await z("miniBack()",True,'3: zurück')
            await z("endRest()",True,'3: nach der Pause');await z("closeTrain()",False,'3: unterbrochen');await z("openTrain()",True,'3: fortgesetzt')
            await q.evaluate("save()");await q.reload();await z("$('#onb').hidden=true",False,'5: neu geladen, Startseite');await z("openTrain()",True,'5: weiter trainiert')
            await z("()=>{const ss=S.session;for(const l of ss.log)for(const s of l.sets){s.done=true;s.at=Date.now()}ss.ei=ss.items.length-1;nextExercise()}",False,'3: Fertig-Ansicht');await z("$('#backS').click()",True,'3: zurück zur Übung')
            await z("()=>{const s=S.session.log[S.session.ei].sets;for(const x of s)x.done=true;nextExercise();$('#saveS').click()}",False,'3: gespeichert')
            await z("kfStart({})",True,'4: Kampf');await z("kfPause()",True,'4: Kampf angehalten');await z("kfFinish()",False,'4: Kampf geschafft');await z("()=>{S.frun=null;kfClose()}",False,'4: Kampf zu')
            await z("()=>{const k=Object.keys(YP)[0];S.yrun={kind:'x',i:0,ph:'hold',steps:[{k,sec:30}]};$('#yoga').hidden=false}",True,'4: Yoga');await z("()=>{S.yrun.ph='done';nativeState(true)}",False,'4: Yoga geschafft');await z("()=>{S.yrun=null;$('#yoga').hidden=true}",False,'4: Yoga zu')
            await z("hgRun('test')",True,'4: Hang-Test');await z("()=>{HGR=null;closeSheet()}",False,'4: Hang-Test zu')
            await z("()=>{hgRun('test');HGR.ph='run';HGR.t0=Date.now();hgRunRender()}",True,'4: Hängen');await z("()=>{HGR.ph='result';HGR.res=20;hgRunRender()}",False,'4: Hang-Ergebnis');await z("()=>{HGR.ph='done';hgRunRender()}",False,'4: Hang-Pause geschafft');await z("()=>{HGR=null;closeSheet()}",False,'4: Hängen zu')
            await z("ftStart(60)",True,'4: freier Timer');await z("ftToggle()",False,'4: Timer angehalten');await z("ftToggle()",True,'4: Timer weiter');await z("()=>{S.timer.run.end=Date.now()-1;ftTick()}",False,'4: Timer abgelaufen')
            q=await page("window.Android={trainingState:()=>{},isVisible:()=>true}");await q.evaluate("startSession('A')");await q.wait_for_timeout(200);chk(await q.evaluate("WAKE"),'6: ohne keepOn kein Fehler')
            chk(not err,f'keine JS-Fehler {err[:3]}');await b.close()
    finally:srv.terminate()
    print('FAILS:',F);sys.exit(1 if F else 0)
asyncio.run(main())
