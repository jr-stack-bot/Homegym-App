#!/usr/bin/env python3
# 3.36: Pausen mindestens 2 min, Ansage „Seite wechseln“, Fehlerkorrekturen (@ Joschy)
# 1) Pause nach jedem Satz jeder Übung >= 120 s, schwere wie vorher; Übungen und Sätze des Plans unverändert (Kürzung rechnet mit planRest)
# 2) Dauer: Startseite, Kalender und Zeitwahl rechnen mit den echten Pausen; „dein Tempo“ mischt alte und neue Einheiten nicht
# 3) Aufwärmen: Ansage zur Halbzeit genau einmal, nur bei Übungen mit Seiten; Pause und Neustart  4) Halten je Seite, Knopf, Stopp, Minimieren; Richtung
# 5) Kampf: Ansage; Neustart hält an  6) Doppeltipp nach dem Aufwärmen  7) Körpergewicht  8) Aufwärm-Timer nach Unterbrechen  9) zurück zur letzten Übung  10) Dauer ohne Unterbrechung
# 11) Häkchen über Mitternacht  12) Bericht in der App ohne toten Knopf  13) Vibrationsmuster  14) Dauer ohne Lücken  15) Kampf-Technik je Seite, Snatch
import asyncio,json,os,subprocess,sys,time
from playwright.async_api import async_playwright
OUT=os.environ.get('HOMEGYM_OUT') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','out')
PORT=9284;F=0
def chk(c,t):
    global F
    print(('ok   ' if c else 'FAIL ')+t)
    if not c:F+=1
BASE="""()=>{S.profile={name:'Test',gear:[...JOSCHYGEAR],preset:'joschy'};sanitize3(S);prog();S.settings.voice=true;save();window.__say=[];const _a=announce;announce=(t,s,o)=>{__say.push([t,(s||[]).join(' ')]);return _a(t,s,o)};$('#onb').hidden=true}"""
async def main():
    srv=subprocess.Popen([sys.executable,'-m','http.server',str(PORT),'--bind','127.0.0.1','-d',OUT],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
    U=f'http://127.0.0.1:{PORT}/index.html?nosplash=1'
    try:
        async with async_playwright() as p:
            b=await p.chromium.launch();err=[]
            async def page(clock=None,android=None,w=360,h=780):
                c=await b.new_context(viewport={'width':w,'height':h},timezone_id='Europe/Berlin');q=await c.new_page();q.on('pageerror',lambda e:err.append(str(e)))
                if clock:await q.add_init_script("addEventListener('DOMContentLoaded',()=>{U3.off=true})")# 3.40: gestellte Uhr zeichnet sehr viele Bilder, ohne Grafikchip je fast 100 ms; 3D prüft t70
                if android:await q.add_init_script(android)
                if clock:await q.clock.install(time=clock)
                await q.goto(U);await q.evaluate(BASE);return q
            async def teil_plan():
                q=await page()
                # 1
                r=await q.evaluate("""()=>{const bad=[],o={};for(const f of[.8,1,1.2]){S.settings.restF=f;for(const k in EX){const x={ex:k,sets:3,lo:8,hi:10};if(restOf(x)<120||restOf(x)!==Math.max(120,planRest(x)))bad.push(k)}}S.settings.restF=1;
                  const seen=[];const _s=startRest;startRest=(sec,n)=>{seen.push([S.session.log.flatMap(l=>l.sets).filter(s=>s.done).length,sec]);S.session.restEnd=null;renderTrain()};
                  for(const d of DAYS){S.session=null;startSession(d);S.session.phase='work';if(S.session.wu)S.session.wu.skip=true;renderTrain();for(let g=0;g<60&&S.session.phase==='work';g++){WU_LOCK.at=0;const b=$('[data-effdone="ok"]')||$('#doneSet');b.click()}}
                  startRest=_s;S.session=null;save();closeTrain();o.bad=bad;o.n=seen.length;o.min=Math.min(...seen.map(x=>x[1]));o.max=Math.max(...seen.map(x=>x[1]));return o}""")
                chk(not r['bad'] and r['n']>=50 and r['min']==120 and r['max']==180,f'1: jede Pause mindestens 2 min, schwere bis 3 min {r}')
                # 2
                r=await q.evaluate("""()=>{const o=[];for(let w=1;w<=4;w++)for(const d of DAYS){const it=planItems(d,false,w);const real=estReal(it,false)/60,pl=estSecs(it,false)/60;const hand=pl+it.reduce((a,x)=>a+x.sets*Math.max(0,120-planRest(x)),0)/60;o.push([w+d,Math.round(pl),Math.round(real),Math.abs(real-hand)<.01,pl<=fhLimit(d)/60+.01,calDur({d,w})])}return o}""")
                chk(all(x[3] and x[4] and abs(x[5]-x[2])<=3 for x in r) and any(x[2]>=68 for x in r),f'2: Dauer mit echten Pausen, Zeitgrenze des Plans unverändert {r}')
                r=await q.evaluate("""()=>{const mk=(i,rm)=>{const it=planItems('A',false,1);const e=(rm?estReal:estSecs)(it,false)*1.1;return{date:new Date(Date.now()-(i+1)*864e5*2).toISOString(),plan:'A',day:'A',week:1,unit:true,cyc:1,dur:Math.round(e),...(rm?{rm:120}:{}),log:it.map(x=>({ex:x.ex,z:[x.lo,x.hi],n:x.sets,sets:Array.from({length:x.sets},()=>({w:20,r:x.hi,done:true}))}))}};
                  const f=a=>{S.history=a.reverse();PACE.k=null;const P=paceInfo();return P&&Math.round(P.f*100)};const o=[f([0,1,2,3,4,5].map(i=>mk(i,0))),f([0,1,2].map(i=>mk(i,1)).concat([3,4,5].map(i=>mk(i,0)))),f([0,1,2,3].map(i=>mk(i,1)))];
                  const zt=[30,45,60].map(m=>{const z=ztCut(planItems('A',false,1),m);return[m,z.min,z.over,z.items[0].sets]});S.history=[];PACE.k=null;return{o,zt}}""")
                chk(all(108<=x<=112 for x in r['o']),f"2: „dein Tempo“ bei alten, gemischten und neuen Einheiten gleich {r['o']}")
                chk(all((z[1]<=z[0] or z[2]) and z[3]==4 for z in r['zt']),f"2: Zeitwahl hält sich an die gewählte Zeit {r['zt']}")
                # 3
                r=await q.evaluate("""()=>{const S_=[],D=[],N=[];for(const w of WPOOL){const k=warmSide({sec:60,t:w.t,dos:w.dos});(k==='side'?S_:k==='dir'?D:N).push(w.k)}return{S_,D,N}}""")
                must={'bwsvf','pendel','brustwand','beinpendel','beinpendelseit','hamstringpendel','wadenwand','kniegegen','hamsweep','weltbeste','vfkreis','aussenrot','kniewand','f_hydrant','f_tiefaus','f_seitkick','f_schwungwand','f_openbook','f_sprung','f_hueftkreis','f_schultercars'}
                chk(must<=set(r['S_']) and set(r['D'])=={'ellbkreis','f_handkreis'} and not {'armquer','nackenneig','fersepo','latseit','armkreuz','scheibenwischer','diagstreck','f_f90','f_kosak','katzekuh'}&set(r['S_']+r['D']),f"3: Übungen mit Wechsel erkannt: {len(r['S_'])} Seite, {r['D']} Richtung, {len(r['N'])} ohne")
            async def teil_seite():
                q2=await page(clock='2026-12-16T10:00:00+01:00')
                W="""k=>{S.session=null;startSession('A');const w=WPOOL.find(x=>x.k===k);S.session.warm=[{k:w.k,n:w.n,sec:60,anim:w.an,t:w.t,dos:w.dos,j:w.j},{n:'Danach',sec:60,anim:'march',t:'Marschieren'}];S.session.wi=0;S.session.annW=null;save();renderTrain();$('#wStart').click()}"""
                SW="()=>__say.filter(x=>/wechseln$/.test(x[0])).map(x=>x[0])"
                await q2.evaluate(W,'brustwand');await q2.clock.run_for(28000);a=[await q2.evaluate(SW),await q2.evaluate("$('#wSide').textContent")]
                await q2.clock.run_for(3000);b1=[await q2.evaluate(SW),await q2.evaluate("$('#wSide').textContent"),await q2.evaluate("__say.filter(x=>x[0]==='Seite wechseln')[0][1]")]
                await q2.evaluate("$('#wStart').click()");await q2.clock.run_for(5000);await q2.evaluate("$('#wStart').click()");await q2.clock.run_for(28000);c=await q2.evaluate(SW)
                chk(a==[[],'1. Seite'] and b1==[['Seite wechseln'],'2. Seite','y_side'] and c==['Seite wechseln'],f'3: Ansage genau einmal zur Halbzeit, auch nach Pause {a} {b1} {c}')
                await q2.evaluate("__say.length=0");await q2.evaluate(W,'armquer');await q2.clock.run_for(40000);chk(await q2.evaluate(SW)==[] and await q2.evaluate("!$('#wSide')"),'3: „im Wechsel“ ohne Ansage')
                # 4
                H="""k=>{S.session=null;startSession('C');const ss=S.session;ss.phase='work';ss.items[1]={...ss.items[1],ex:k,lo:20,hi:20,sets:2};ss.log[1]={ex:k,sets:[{w:0,r:20,done:false},{w:0,r:20,done:false}]};ss.ei=1;ss.si=0;save();renderTrain();__say.length=0;$('#holdBtn').click()}"""
                L="()=>$('#hLbl')?$('#hLbl').textContent:null"
                await q2.evaluate(H,'suitcase');l1=await q2.evaluate(L);await q2.clock.run_for(20600);l2=await q2.evaluate(L);await q2.clock.run_for(8300);l3=await q2.evaluate(L);await q2.clock.run_for(21000)
                r=await q2.evaluate("()=>({s:__say.map(x=>x[0]),r:S.session.log[1].sets[0].r,open:!$('#sheetBg').hidden})")
                chk([l1,l2,l3]==['Halten · 1. Seite','Seite wechseln','Halten · 2. Seite'] and r['r']==20 and not r['open'] and r['s'].count('Seite wechseln')==1 and r['s'].count('Halten')==2 and r['s'][-1]=='Geschafft',f'4: Halten je Seite mit Ansage {l1,l2,l3} {r}')
                await q2.evaluate(H,'sideplank');await q2.clock.run_for(12000);await q2.evaluate("$('#hSide').click()");await q2.clock.run_for(3000);await q2.evaluate("miniGo()");await q2.clock.run_for(60000);await q2.evaluate("miniBack()");m=await q2.evaluate(L);await q2.evaluate("$('#hGo').click()");await q2.clock.run_for(5600);l=await q2.evaluate(L);await q2.clock.run_for(15000);await q2.evaluate("$('#hStop').click()");r=await q2.evaluate("S.session.log[1].sets[0].r")
                chk(m=='Seite wechseln · angehalten' and l=='Halten · 2. Seite' and r==12,f'4: früher gewechselt, minimiert, gezählt wird die kürzere Seite ({m}, {l}, {r} s)')
                await q2.evaluate(H,'bandwalk');await q2.clock.run_for(9500);a=await q2.evaluate("__say.length");await q2.clock.run_for(1000);r=await q2.evaluate("({hd:HOLD.hd,l:$('#hLbl').textContent})");chk(r=={'hd':1,'l':'Halten'},f'4: Seitwärtsgehen: Signal zur Halbzeit {r}')
                await q2.evaluate("closeSheet()");await q2.evaluate(H,'plank');await q2.clock.run_for(20500);chk(await q2.evaluate("S.session.log[1].sets[0].r===20&&!__say.some(x=>/wechseln/.test(x[0]))"),'4: beidseitiges Halten wie vorher')
                # 5
                r=await q2.evaluate("""()=>{closeSheet();S.session=null;closeTrain();kfStart({});const R=S.frun;const s=kfStep('hydrant',60,'cool',{});R.steps[0]=s;R.i=0;R.ph='work';R.wait=0;R.end=Date.now()+60000;__say.length=0;kfRender();return 1}""")
                await q2.clock.run_for(33000);r=await q2.evaluate("__say.filter(x=>x[0]==='Seite wechseln').length");chk(r==1,f'5: Kampf-Einheit: Seite wechseln einmal zur Halbzeit ({r})')
            async def teil_kampf():
                q3=await page(clock='2026-12-16T10:00:00+01:00');await q3.evaluate("kfStart({})");await q3.clock.run_for(12000);i0=await q3.evaluate("S.frun.i");await q3.evaluate("save()");await q3.clock.set_system_time('2026-12-17T10:00:00+01:00') if hasattr(q3.clock,'set_system_time') else None
                await q3.reload();await q3.clock.run_for(3000);r=await q3.evaluate("()=>({i:S.frun&&S.frun.i,p:S.frun&&S.frun.paused,n:(S.fight&&S.fight.log||[]).length,c:$('#kfClock')&&$('#kfClock').textContent})")
                chk(r['i']==i0 and r['p'] is True and r['n']==0 and len(r['c'])<=5,f'5: beendete App verbucht keine Kampf-Einheit {r}')
            async def teil_doppel():
                # 6
                for sel in ('#wNext','#wSkipAll'):
                    q4=await page();await q4.evaluate("()=>{startSession('A');S.session.wi=S.session.warm.length-1;S.session.annW=S.session.wi;save();renderTrain()}")
                    await q4.locator(sel).scroll_into_view_if_needed();bx=await q4.locator(sel).bounding_box();x,y=bx['x']+bx['width']/2,bx['y']+bx['height']/2;await q4.mouse.click(x,y);await q4.wait_for_timeout(150);await q4.mouse.click(x,y);r=await q4.evaluate("({p:S.session.phase,d:S.session.log.flatMap(l=>l.sets).filter(s=>s.done).length})")
                    chk(r=={'p':'work','d':0},f'6: Doppeltipp auf {sel} speichert keinen Arbeitssatz {r}')
            async def teil_koerper():
                q=await page()
                # 7
                r=await q.evaluate("""()=>{S.body=[{d:dkShift(todayKey(),-3),kg:72.2}];bodyCard();bodyDraft=72.4;const k=/72,4/.test(bodyCard());S.body.push({d:todayKey(),kg:72.5});return[k,/72,5/.test(bodyCard()),bodyDraft]}""");chk(r==[True,True,72.5],f'7: Körpergewicht: neuer Wert statt altem Entwurf {r}')
            async def teil_dauer():
                # 8, 10
                q5=await page(clock='2026-12-16T10:00:00+01:00')
                await q5.evaluate("()=>{startSession('A');$('#wStart').click()}");await q5.clock.run_for(20000);await q5.evaluate("closeTrain()");l=await q5.evaluate("[S.session.wi,S.session.warmEnd,Math.round(S.session._pausedLeft)]");await q5.evaluate("__say.length=0");await q5.clock.run_for(400000)
                r=await q5.evaluate("[S.session.wi,__say.length]");chk(l==[0,None,280] and r==[0,0],f'8: unterbrochen: Aufwärm-Timer steht {l} {r}')
                await q5.evaluate("()=>{const ss=S.session;ss.phase='work';ss.log[0].sets[0].done=true;ss.log[0].sets[0].at=Date.now();closeTrain()}");await q5.clock.fast_forward(86400000);await q5.evaluate("openTrain()");await q5.clock.run_for(60000)
                r=await q5.evaluate("()=>{const c=$('#clock').textContent;const ss=S.session;ss.log[0].sets[1].done=true;ss.log[0].sets[1].at=Date.now();ss.phase='done';renderTrain();$('#saveS').click();const h=S.history[S.history.length-1];return[c,h.dur,h.rm,h.off]}")
                chk(400<=r[1]<=520 and r[2]==120 and r[3] is None and len(r[0])<=5,f'10: Unterbrechung über Nacht zählt nicht zur Dauer {r}')
            async def teil_rest():
                q=await page()
                # 9
                r=await q.evaluate("""()=>{S.session=null;startSession('A');const ss=S.session;for(const l of ss.log)for(const s of l.sets){s.done=true;s.at=Date.now()}const n=ss.log.reduce((a,l)=>a+l.sets.length,0);ss.phase='done';ss.ei=ss.items.length-1;save();renderTrain();$('#backS').click();$('#skipEx').click();const y=[...document.querySelectorAll('#sheet button')].find(b=>/Überspringen/.test(b.textContent));y.click();const m=ss.log.reduce((a,l)=>a+l.sets.filter(s=>s.done).length,0);S.session=null;closeTrain();return[n,m,ss.phase]}""")
                chk(r[0]==r[1] and r[2]=='done',f'9: zurück und überspringen verliert keinen Satz {r}')
                # 11
                q6=await page(clock='2026-12-16T23:58:00+01:00')
                r=await q6.evaluate("""()=>{S.hk=hkNorm({v:1,on:true,list:[{id:'h1',n:'Dehnen',p:'d',s:'2026-12-01'},{id:'h2',n:'Lesen',p:'d',s:'2026-12-01'}],days:{}});S.daily=S.daily||{};return S.hk.list.length}""")
                await q6.evaluate("()=>{const f=dlyDay;dlyDay=dk=>f(dk)||{skip:1};DLY_OPEN=false;go('home')}");has=await q6.evaluate("!!$('#hkCard')");await q6.clock.run_for(240000)
                r=await q6.evaluate("()=>{const b=$('#hkCard [data-hk]');b.click();return[S.hk.days,$('#hkCnt').textContent]}");await q6.clock.run_for(1500);n=await q6.evaluate("$('#hkCard .hkg').dataset.hkd")
                chk(has and list(r[0])==['2026-12-16'] and r[1]=='1 von 2' and n=='2026-12-17',f'11: Häkchen über Mitternacht {r} danach {n}')
                # 14) Dauer: zwei Unterbrechungen, fertig und zurück, minimiert, kaputte Werte
                q9=await page(clock='2026-12-10T10:00:00+01:00')
                SAT="()=>{const ss=S.session;ss.phase='work';if(ss.wu)ss.wu.skip=true;WU_LOCK.at=0;renderTrain();($('[data-effdone=\"ok\"]')||$('#doneSet')).click();endRest&&S.session.restEnd&&endRest()}"
                SAV="()=>{S.session.phase='done';renderTrain();$('#saveS').click();return Math.round(S.history[S.history.length-1].dur/60)}"
                async def vor(m):await q9.clock.fast_forward(int(m*60000))
                await q9.evaluate("startSession('A')");await vor(20);await q9.evaluate(SAT);await q9.evaluate("closeTrain()");await vor(1440);await q9.evaluate("openTrain()");await vor(10);await q9.evaluate(SAT);await q9.evaluate("closeTrain()");await vor(1440);await q9.evaluate("openTrain()");d1=await q9.evaluate(SAV)
                await q9.evaluate("startSession('A')");await vor(60);await q9.evaluate("()=>{const ss=S.session;for(const l of ss.log)for(const s of l.sets){s.done=true;s.at=Date.now()}ss.ei=ss.items.length-1;ss.phase='done';save();renderTrain();closeTrain()}");await vor(1440);await q9.evaluate("()=>{openTrain();$('#backS').click()}");await vor(2);await q9.evaluate(SAT);d2=await q9.evaluate("()=>{$('#saveS').click();return Math.round(S.history[S.history.length-1].dur/60)}")
                await q9.evaluate("startSession('A')");await vor(20);await q9.evaluate(SAT);await q9.evaluate("miniGo()");await vor(170);await q9.evaluate("miniBack()");await vor(10);await q9.evaluate(SAT);d3=await q9.evaluate(SAV)
                await q9.evaluate("startSession('A')");await vor(20);await q9.evaluate(SAT);await vor(170);await q9.evaluate(SAT);d4=await q9.evaluate(SAV)
                d5=await q9.evaluate("()=>{startSession('A');const o=[];for(const v of [5,'x',{},{ms:9e99,at:1},[null,[1],[1,2],['a','b'],[9e15,1]]]){S.session.off=v;S.session.start=Date.now()-6e5;o.push(Math.round(sesSecs(S.session,Date.now())/60));sesGap(S.session)}S.session=null;return o}")
                chk(30<=d1<=36 and 60<=d2<=63 and 30<=d3<=31 and 20<=d4<=21 and d5==[10]*5,f'14: Dauer ohne Lücken: zweimal unterbrochen {d1}, fertig und zurück {d2}, minimiert {d3}, liegen gelassen {d4}, kaputte Werte {d5} min')
                # 15) Kampf-Technik je Seite, Snatch, Text bei 45 s
                r=await q9.evaluate("()=>{const o={};for(const k in KF)o[k]=sideCue((KF[k].dos||'')+' · '+(KF[k].t||''));kfStart({});const R=S.frun;R.steps[0]=kfStep('hydrant',45,'cool',{});R.i=0;R.ph='work';R.wait=0;R.end=Date.now()+45000;kfRender();const t=$('#fight').innerText;S.frun=null;return{side:Object.keys(o).filter(k=>o[k]==='side'),sn:holdMode('dbsnatch'),t:/Nach 30 s/.test(t)}}")
                chk({'teep','lowkick','bodykick','highkick','knee','elbow','hydrant'}<=set(r['side']) and not {'checkblock','clinchknee'}&set(r['side']) and r['sn']=='side' and not r['t'],f'15: Kicks, Knie, Ellbogen und Snatch mit Wechsel {r}')
                # 12, 13
                q7=await page(android="window.__vb=[];window.Android={vibrate:m=>__vb.push([typeof m,m]),shareFileB64:()=>true}")
                r=await q7.evaluate("async()=>{repShare('2026-12');const o=[$('#repDoSave').hidden,!!$('#repDoShare')];closeSheet();__vb.length=0;vib([120,80,120]);await new Promise(r=>setTimeout(r,400));return[...o,__vb]}")
                chk(r==[True,True,[['number',120],['number',120]]],f'12/13: Bericht nur „Teilen“, Vibrationsmuster als einzelne Zahlen {r}')
                q8=await page();chk(await q8.evaluate("()=>{repShare('2026-12');return!$('#repDoSave').hidden}"),'12: im Browser bleibt „Herunterladen“')
            await asyncio.gather(teil_plan(),teil_seite(),teil_kampf(),teil_doppel(),teil_koerper(),teil_dauer(),teil_rest())
            chk(not err,f'keine JS-Fehler {err[:3]}');await b.close()
    finally:srv.terminate()
    print('FAILS:',F);sys.exit(1 if F else 0)
asyncio.run(main())
