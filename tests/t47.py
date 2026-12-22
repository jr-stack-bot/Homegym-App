# Homegym 3.24 @ Joschy – t47: Morgen-Check, Ampel, leichte Woche 4, Erinnerung „Handy weg“, Gewichtsziel, Alltag-Übersicht
# 3.25 (A9): Einstellungen haben einklappbare Bereiche – der Test öffnet sie vorher mit setOpenAll() (App-Funktion hinter „Alle aufklappen“).
# 1) Check speichern/bearbeiten/überspringen, ein Eintrag pro Tag, Schlaf-Vorschlag aus den Schlafzeiten
# 2) Wasser: Gläser abhaken, Ziel 10 / Trainingstag 12, Einstellungen
# 3) Gewicht nur am Wiegetag abgefragt, sonst optional nachtragen
# 4) Ampel-Regeln, Anzeige, Annahme/Ablehnung gespeichert, leichtere Einheit (−1 Satz, Rot ≈ 80 %), ohne Check neutral
# 5) Block 4 = leichte Woche 60 % (gerundet auf Scheiben/Paare), kein Rückschritt für die Steigerung, abschaltbar
# 6) Erinnerung: Android-Brücke bekommt Zeit/Text, an/aus, Browser-Fallback
# 7) Gewichtstrend-Hinweis (> 0,75 kg/Monat), Zielkorridor-Diagramm
# 8) Zusammenhänge: zu wenig Daten / genug Daten
# 9) Migration idempotent, Backup v5 mit und ohne Feld daily
# Aufruf: python3 -I tests/t47.py  (HOMEGYM_OUT = Ordner mit index.html, Standard out/)
import os as _os
_REPO=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_OUTDIR=_os.environ.get('HOMEGYM_OUT',_os.path.join(_REPO,'out'))
import asyncio,subprocess,time,sys,json
from playwright.async_api import async_playwright
srv=subprocess.Popen([sys.executable,'-m','http.server','8897','-d',_OUTDIR],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
U='http://127.0.0.1:8897/index.html?nosplash=1'
fails=[]
def chk(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg);(None if c else fails.append(msg))
BASE="""()=>({settings:{...DEF.settings,voiceMode:'off'},history:[],next:0,session:null,protein:{d:'',g:0,log:[]},body:[{d:'2026-01-05',kg:71}],profile:{name:'Joschy',gear:[...JOSCHYGEAR],gearV:2,preset:'joschy',db37:1,db318:1,weights:{db:[...JOSCHY_DB],kb:[8,12,16],band:[]}}})"""
async def put(pg,js,arg=None):
    st=await pg.evaluate(js,arg) if arg is not None else await pg.evaluate(js)
    async with pg.expect_navigation():await pg.evaluate("(st)=>{window.__hgLock=true;localStorage.setItem(KEY,JSON.stringify(st));location.reload()}",st)
    await pg.wait_for_timeout(450)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();ctx=await b.new_context(viewport={'width':390,'height':844},locale='de-DE',timezone_id='Europe/Berlin');pg=await ctx.new_page()
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        await pg.goto(U);await pg.wait_for_timeout(500)
        v=await pg.evaluate("[APP_VER,typeof APP_VER,BK_VER]");chk(v==['3.29','string',5],f'Version 3.29 (Text), Backup-Format bleibt 5 {v}')
        # ---------- 9a) Migration ----------
        await put(pg,BASE)
        r=await pg.evaluate("()=>{const st=JSON.parse(localStorage.getItem(KEY));return st.daily}")
        chk(r and r['v']==1 and r['days']=={} and r['cfg']['glass']==10 and r['cfg']['glassT']==12 and r['cfg']['wDay']==1 and r['cfg']['bed']=='22:15' and r['cfg']['wake']=='05:45' and r['cfg']['remT']=='21:45' and r['cfg']['rem'] is True and r['cfg']['gLo']==74 and r['cfg']['gHi']==75 and r['cfg']['rate']==.5,f'alter Stand ohne Feld: S.daily mit Standardwerten {r}')
        raw1=await pg.evaluate("localStorage.getItem(KEY)")
        async with pg.expect_navigation():await pg.evaluate("location.reload()")
        await pg.wait_for_timeout(450);raw2=await pg.evaluate("localStorage.getItem(KEY)")
        chk(json.loads(raw1)==json.loads(raw2),'Migration idempotent (zweiter Start ändert nichts)')
        r=await pg.evaluate("""()=>dlyNorm({v:7,cfg:{glass:99,glassT:3,wDay:9,bed:'25:00',wake:'06:00',rem:'ja',remT:'21:30',gLo:80,gHi:70,rate:5},
          days:{'2026-02-30':{sl:7},'2026-03-01':{sl:7.3,en:9,mk:3,wa:-1,td:'x',amp:{l:'r',c:'lite'},foo:1},'2026-03-02':{},'2026-03-03':'kaputt'},rem:'gestern'})""")
        chk(r['cfg']=={'glass':10,'glassT':12,'wDay':1,'bed':'22:15','wake':'06:00','rem':True,'remT':'21:30','gLo':80,'gHi':80,'rate':.5,'ampRef':'own','mrem':True,'mremT':'06:00'} and r['days']=={'2026-03-01':{'sl':7.5,'mk':3,'amp':{'l':'r','c':'lite'}}} and 'rem' not in r,
            f'kaputte Werte fallen weg bzw. Standard, gültige bleiben {r}')
        # ---------- 1) Morgen-Check ----------
        r=await pg.evaluate("()=>({form:!!document.querySelector('#dlyCard.dlyform'),first:document.querySelector('#v-home').children[1].id,sl:$('#dSl').textContent,sug:$('#dSlHint').textContent,cards:[...document.querySelectorAll('#v-home > .card')][0].id})")
        chk(r['form'] and r['first']=='dlyHome' and r['sl'].startswith('7,5') and '22:15–05:45' in r['sug'] and '7,5 h' in r['sug'] and r['cards']=='nextCard',f'erster Start am Tag: Check oben auf der Startseite, Schlaf-Vorschlag 7,5 h aus 22:15–05:45 {r}')
        await pg.click('[data-dsl="-1"]');await pg.click('[data-den="4"]');await pg.click('[data-dmk="2"]');await pg.click('#dMore summary');await pg.click('[data-dwa="3"]')# 3.29: Wasser im Check unter „Mehr“
        chk(await pg.evaluate("$('#dSl').textContent.startsWith('7 ')||$('#dSl').textContent.startsWith('7')&&!$('#dSl').textContent.startsWith('7,5')"),'Schlaf in 0,5-h-Schritten (7,5 → 7)')
        await pg.click('#dSave');await pg.wait_for_timeout(150)
        r=await pg.evaluate("()=>{const e=S.daily.days[todayKey()];return{e:{sl:e.sl,en:e.en,mk:e.mk,wa:e.wa,t:typeof e.t},n:Object.keys(S.daily.days).length,compact:!document.querySelector('#dlyCard.dlyform'),txt:$('#dlyCard').innerText}}")
        chk(r['e']=={'sl':7,'en':4,'mk':2,'wa':3,'t':'number'} and r['n']==1 and r['compact'] and 'CHECK BEARBEITEN' in r['txt'].upper(),f'Check gespeichert, Startseite zeigt kompakte Tageskarte {r}')
        await pg.click('#dEdit');await pg.wait_for_timeout(100)
        chk(await pg.evaluate("$('#dSl').textContent.startsWith('7')&&document.querySelector('[data-den=\"4\"]').getAttribute('aria-pressed')==='true'"),'Bearbeiten zeigt die gespeicherten Werte')
        await pg.click('[data-den="2"]');await pg.click('#dSave');await pg.wait_for_timeout(100)
        r=await pg.evaluate("()=>[S.daily.days[todayKey()].en,Object.keys(S.daily.days).length]");chk(r==[2,1],f'Bearbeiten ändert denselben Eintrag (ein Eintrag pro Tag) {r}')
        # Wasser über den Tag
        await pg.evaluate("document.querySelector('[data-hwa]')||$('#hWaFold').click()")# 3.29: bei Gelb/Rot sind die Gläser zunächst eingeklappt
        await pg.click('[data-hwa="5"]');await pg.wait_for_timeout(80);await pg.click('[data-hwa="5"]');await pg.wait_for_timeout(80);await pg.click('[data-hwa="6"]');await pg.wait_for_timeout(80)
        r=await pg.evaluate("()=>[S.daily.days[todayKey()].wa,$('#hWaTxt').textContent]");chk(r[0]==6 and '6 / 10 Gläser' in r[1] and '1,5 l von 2,5 l' in r[1],f'Gläser über den Tag abhaken (an/ab) {r}')
        # Check im Blatt für einen anderen Tag
        r=await pg.evaluate("()=>{const k=dkShift(todayKey(),-3);openCheck(k);return k}")
        await pg.click('#dlySheet [data-den="5"]');await pg.click('#dlySheet [data-dmk="1"]');await pg.click('#dlySheet #dSave');await pg.wait_for_timeout(100)
        r2=await pg.evaluate("(k)=>[S.daily.days[k],$('#sheetBg').hidden]",r);chk(r2[0]['en']==5 and r2[0]['mk']==1 and r2[0]['sl']==7.5 and r2[1],f'früheren Tag nachtragen (Blatt) {r2}')
        # Überspringen
        await pg.evaluate("()=>{delete S.daily.days[todayKey()];save();renderHome()}")
        await pg.click('#dSkip');await pg.wait_for_timeout(100)
        r=await pg.evaluate("()=>({e:S.daily.days[todayKey()],txt:$('#dlyCard').innerText,amp:$('#ampBox').innerText})")
        chk(r['e'].get('skip') is True and 'CHECK NACHHOLEN' in r['txt'].upper() and 'keine Ampel' in r['amp'],f'Überspringen: später nachholbar, Ampel neutral {r}')
        async with pg.expect_navigation():await pg.evaluate("location.reload()")
        await pg.wait_for_timeout(450);chk(not await pg.evaluate("!!document.querySelector('#dlyCard.dlyform')"),'übersprungen: beim nächsten Start am selben Tag kein Formular mehr')
        await pg.click('#dEdit');await pg.wait_for_timeout(80);chk(await pg.evaluate("!!document.querySelector('#dlyCard.dlyform')"),'„Check nachholen“ öffnet das Formular')
        # ---------- 2) Wasserziel / Schlaf-Vorschlag ----------
        r=await pg.evaluate("""()=>{const k=todayKey();const o={};o.n=glassGoal(k);S.daily.days[k]={...(S.daily.days[k]||{}),td:true};o.td=glassGoal(k);delete S.daily.days[k].td;
          S.history.push({date:new Date().toISOString(),plan:'A',day:'A',week:1,dur:60,log:[{ex:'bench',sets:[{w:60,r:8,done:true}]}]});o.tr=glassGoal(k);S.history.pop();
          S.daily.cfg.glass=8;S.daily.cfg.glassT=11;o.cfg=[glassGoal(k)];S.daily.cfg.glass=10;S.daily.cfg.glassT=12;
          o.s1=sleepSuggest();S.daily.cfg.bed='23:15';o.s2=sleepSuggest();S.daily.cfg.bed='22:15';return o}""")
        chk(r=={'n':10,'td':12,'tr':12,'cfg':[8],'s1':7.5,'s2':6.5},f'Wasserziel 10, Trainingstag (Training gespeichert oder von Hand) 12, konfigurierbar; Schlaf-Vorschlag aus den Schlafzeiten {r}')
        # ---------- 3) Gewicht wöchentlich ----------
        r=await pg.evaluate("""()=>{const k=todayKey();const wd=wdOf(k);delete S.daily.days[k];S.daily.cfg.wDay=wd===1?2:1;save();DLY_DRAFT=null;renderHome();const a=!!$('#dKgOn')&&!$('#dKg');
          S.daily.cfg.wDay=wd;save();DLY_DRAFT=null;renderHome();const b=!!$('#dKg');return{a,b,wd}}""")
        chk(r['a'] and r['b'],f'Gewicht nur am Wiegetag abgefragt, sonst Knopf „nachtragen (optional)“ {r}')
        await pg.click('[data-dkg="1"]');await pg.click('[data-den="3"]');await pg.click('[data-dmk="3"]');await pg.click('#dSave');await pg.wait_for_timeout(100)
        r=await pg.evaluate("()=>S.body.find(b=>b.d===todayKey())");chk(r and abs(r['kg']-71.1)<1e-6,f'Gewicht am Wiegetag gespeichert (S.body) {r}')
        # Abnahme 3.24: der letzte Wert ist nur Hinweis – nur „Speichern“ speichert kein Gewicht, „Gleich geblieben“ übernimmt ihn ausdrücklich
        r=await pg.evaluate("()=>{const k=todayKey();S.body=S.body.filter(b=>b.d!==k);delete S.daily.days[k];save();DLY_DRAFT=null;renderHome();return{v:$('#dKg').textContent,h:$('#dKgLast')&&$('#dKgLast').textContent,same:!!$('#dKgSame')}}")
        chk(r['v'].startswith('–') and r['h'] and '71 kg' in r['h'] and r['same'],f'Wiegetag: kein vorbelegtes Gewicht, Hinweis „Letztes Mal 71 kg“ {r}')
        await pg.click('[data-den="3"]');await pg.click('[data-dmk="3"]');await pg.click('#dSave');await pg.wait_for_timeout(100)
        r=await pg.evaluate("()=>[S.body.filter(b=>b.d===todayKey()).length,S.body.length,!!S.daily.days[todayKey()].en]");chk(r==[0,1,True],f'ohne Eingabe nur „Speichern“: Check gespeichert, aber kein Gewicht {r}')
        await pg.evaluate("()=>{delete S.daily.days[todayKey()];save();DLY_DRAFT=null;renderHome()}")
        await pg.click('#dKgSame');await pg.wait_for_timeout(60)
        chk((await pg.text_content('#dKg')).startswith('71'),'„Gleich geblieben“ übernimmt den letzten Wert')
        await pg.click('[data-den="3"]');await pg.click('[data-dmk="3"]');await pg.click('#dSave');await pg.wait_for_timeout(100)
        r=await pg.evaluate("()=>S.body.find(b=>b.d===todayKey())");chk(r and r['kg']==71,f'„Gleich geblieben“ gespeichert {r}')
        r=await pg.evaluate("()=>{S.daily.cfg.wDay=wdOf(todayKey())===1?2:1;save();renderHome();return!!$('#dKgNow')}");chk(not r,'kein Wiegetag: keine Abfrage auf der Startseite')
        # ---------- 4) Ampel ----------
        r=await pg.evaluate("""()=>{const c=[[7.5,4,2],[5.5,2,2],[5.5,3,2],[6.2,4,2],[8,2,1],[8,4,4],[8,4,5],[5.9,2.9|0,1],[6,2,1],[6.5,3,3],[null,3,3],[7,null,2]];
          return c.map(([sl,en,mk])=>{const a=ampel({sl:sl==null?undefined:sl,en:en==null?undefined:en,mk});return a?a.l:null})}""")
        chk(r==['g','r','y','y','y','y','r','r','y','g',None,None],f'Ampel-Regeln (Rot: Schlaf<6 & Energie<3 oder Kater 5; Gelb: Schlaf<6,5, Energie≤2, Kater 4; sonst Grün; unvollständig: keine) {r}')
        await put(pg,"""()=>{const st=(%s)();const ago=d=>new Date(Date.now()-d*864e5).toISOString();
          st.history=[{date:ago(3),plan:'A',day:'A',week:1,dur:3000,unit:true,log:[{ex:'bench',eff:'ok',sets:[{w:80,r:6,done:true},{w:80,r:6,done:true},{w:80,r:6,done:true},{w:80,r:6,done:true}]},{ex:'ohpdb',eff:'ok',sets:[{w:20,r:9,done:true},{w:20,r:9,done:true},{w:20,r:9,done:true}]}]}];
          st.prog={v:1,block:1,done:['B','C'],cycle:2,units:5,dlLeft:0,dlAt:0};const k=dkey(Date.now());st.daily={v:1,cfg:{},days:{[k]:{sl:5.5,en:2,mk:2,wa:0,t:1}}};return st}"""%BASE)
        r=await pg.evaluate("()=>({amp:$('#ampBox').className,txt:$('#ampBox').innerText,btn:document.querySelectorAll('[data-amp]').length})")
        chk('amp-r' in r['amp'] and 'Ampel: Rot' in r['txt'] and '80 %' in r['txt'] and 'Du entscheidest' in r['txt'] and r['btn']==2,f'Rot auf der Karte mit Vorschlag und zwei Knöpfen {r}')
        normal=await pg.evaluate("()=>{const it=planItems('A',false,1);return it.map(x=>[x.ex,x.sets,suggest(x).w])}")
        await pg.click('#startBtn');await pg.wait_for_timeout(150)
        chk(await pg.evaluate("!$('#sheetBg').hidden&&!!$('#ampYes')"),'Start bei Rot ohne Wahl: Vorschlag erscheint')
        await pg.click('#ampYes');await pg.wait_for_timeout(200)
        r=await pg.evaluate("()=>{const ss=S.session;return{lite:ss.lite,amp:S.daily.days[todayKey()].amp,items:ss.items.map(x=>[x.ex,x.sets,!!x.fin]),w:ss.log.map(l=>l.sets[0].w),bar:barSteps()}}")
        nmap={x[0]:x for x in normal}
        ok_sets=all((it[1]==max(1,nmap[it[0]][1]-1)) if not it[2] else it[1]==nmap[it[0]][1] for it in r['items'] if it[0] in nmap)
        bw=r['w'][0];nw=nmap['bench'][2]
        chk(r['lite']=='r' and r['amp']=={'l':'r','c':'lite'} and ok_sets,f'angenommen: gespeichert, 1 Satz weniger pro Übung, Bonus bleibt {r["items"]}')
        chk(nw and abs(bw-nw*.8)<=2.6 and bw in r['bar'] and bw<nw,f'Rot: Bankdrücken ca. 80 % ({nw} → {bw}), auf Scheiben gerundet')
        dbw=r['w'][1];chk(dbw in [2.5,5,7.5,10,12.5,15,17.5,20,22.5,25] and dbw<nmap['ohpdb'][2],f'Kurzhantel: ca. 80 % auf ein vorhandenes Paar ({nmap["ohpdb"][2]} → {dbw})')
        # speichern: Verlauf markiert, Steigerung ignoriert die leichte Einheit
        r=await pg.evaluate("""()=>{const ss=S.session;for(const l of ss.log)for(const s of l.sets){s.done=true;s.r=6}ss.phase='done';save();renderTrain();return 1}""")
        await pg.click('#saveS');await pg.wait_for_timeout(150)
        r=await pg.evaluate("()=>{const h=S.history[S.history.length-1];return{lite:h.lite,next:suggest({ex:'bench',sets:4,lo:6,hi:8}).w,occ:occForP('bench',1)[0].h.lite||null}}")
        chk(r['lite']=='r' and r['next']==nw and r['occ'] is None,f'Verlauf: lite=r; nächster Vorschlag wie vorher (leichte Einheit ist kein Rückschritt) {r}')
        # Gelb + Ablehnen
        await put(pg,"""()=>{const st=(%s)();st.prog={v:1,block:1,done:[],cycle:1,units:0,dlLeft:0,dlAt:0};st.daily={v:1,cfg:{},days:{[dkey(Date.now())]:{sl:7,en:4,mk:4,t:1}}};return st}"""%BASE)
        r=await pg.evaluate("()=>$('#ampBox').innerText");chk('Ampel: Gelb' in r and 'Muskelkater 4' in r and 'Gewichte wie geplant' in r,f'Gelb: Vorschlag 1 Satz weniger, Gewichte normal {r}')
        await pg.click('[data-amp="normal"]');await pg.wait_for_timeout(100)
        r=await pg.evaluate("()=>[S.daily.days[todayKey()].amp,document.querySelector('[data-amp=\"normal\"]').getAttribute('aria-pressed')]");chk(r==[{'l':'y','c':'normal'},'true'],f'Ablehnen per Tipp gespeichert {r}')
        await pg.click('#startBtn');await pg.wait_for_timeout(200)
        r=await pg.evaluate("()=>[$('#sheetBg').hidden,S.session&&S.session.lite||null,S.session&&S.session.items[0].sets]");chk(r[0] and r[1] is None and r[2]==4,f'Wahl „Normal“: Start ohne Nachfrage, normale Einheit {r}')
        await pg.evaluate("()=>{S.session=null;save();closeTrain();go('home')}")
        await pg.click('[data-amp="lite"]');await pg.wait_for_timeout(80);await pg.click('#startBtn');await pg.wait_for_timeout(200)
        r=await pg.evaluate("()=>{const ss=S.session;return[ss.lite,ss.items[0].sets,ss.log[0].sets[0].w,planItems(ss.plan,false,1)[0].sets]}")
        chk(r[0]=='y' and r[1]==r[3]-1,f'Gelb angenommen: 1 Satz weniger, Gewicht normal {r}')
        await pg.evaluate("()=>{S.session=null;save();closeTrain();go('home')}")
        # Ohne Check: kein Vorschlag
        await pg.evaluate("()=>{delete S.daily.days[todayKey()];save();go('home')}")
        r=await pg.evaluate("()=>$('#ampBox').innerText");chk('keine Ampel' in r and not await pg.evaluate("!!document.querySelector('[data-amp]')"),f'ohne Check heute: neutraler Hinweis {r[:60]}')
        await pg.click('#startBtn');await pg.wait_for_timeout(200);chk(await pg.evaluate("$('#sheetBg').hidden&&!!S.session&&!S.session.lite"),'ohne Check: Start direkt, normale Einheit')
        await pg.evaluate("()=>{S.session=null;save();closeTrain();go('home')}")
        # ---------- 5) leichte Woche 4 ----------
        # 3.27 (B5): Block 4 = Block 3 – geprüft mit Bankdrücken (Hauptübung A, Langhantel) statt engem Bankdrücken (nicht mehr im Plan), Thema „Block 3 wiederholt“
        await put(pg,"""()=>{const st=(%s)();const ago=d=>new Date(Date.now()-d*864e5).toISOString();
          st.history=[{date:ago(4),plan:'A',day:'A',week:3,dur:3000,unit:true,log:[{ex:'bench',eff:'ok',sets:[{w:70,r:10,done:true},{w:70,r:10,done:true},{w:70,r:10,done:true},{w:70,r:10,done:true}]},{ex:'incline',eff:'ok',sets:[{w:20,r:10,done:true},{w:20,r:10,done:true},{w:20,r:10,done:true},{w:20,r:10,done:true}]},{ex:'lateral',eff:'ok',sets:[{w:10,r:15,done:true},{w:10,r:15,done:true},{w:10,r:15,done:true}]}]}];
          st.prog={v:1,block:4,done:[],cycle:1,units:9,dlLeft:0,dlAt:0};st.daily={v:1,cfg:{},days:{[dkey(Date.now())]:{sl:8,en:4,mk:1,t:1}}};return st}"""%BASE)
        r=await pg.evaluate("""()=>{const it=planItems('A',false,4);const inc=it.find(x=>x.ex==='bench'),dbi=it.find(x=>x.ex==='incline'),lat=it.find(x=>x.ex==='lateral');const a=suggest(inc),l=suggest(lat);
          const lw=$('#lwBanner')&&$('#lwBanner').innerText;S.settings.autoDeload=false;const n=suggest(inc).w;S.settings.autoDeload=true;
          return{inc:a.w,db:suggest(dbi).w,mode:a.mode,why:a.why,lat:l.w,lw,n,bars:barSteps(),dl:[dlOn(1),dlOn(2),dlOn(3),dlOn(4)],items:JSON.stringify(it)===JSON.stringify(planItems('A',false,4))}}""")
        print('  Woche 4',r['inc'],r['db'],r['lat'],r['n'])
        chk(r['dl']==[False,False,False,True] and r['mode']=='deload' and 'Leichte Woche (60 %)' in r['why'] and r['lw'] and 'Leichte Woche (60 %)' in r['lw'],f'Block 4 automatisch leicht, Anzeige „Leichte Woche (60 %)“ {r["dl"]}')
        chk(r['inc'] in r['bars'] and abs(r['inc']-42)<=1.3 and r['db']==12.5 and r['lat']==5,f'60 %: Bankdrücken 70 → {r["inc"]} (Scheiben), Schrägbank KH 20 → {r["db"]} und Seitheben 10 → {r["lat"]} (vorhandene Paare)')
        chk(r['n']>70-1e-9,f'„Woche 4 leicht“ aus: normale Steigerung ({r["n"]})')
        await pg.click('#startBtn');await pg.wait_for_timeout(200)
        r=await pg.evaluate("()=>{const ss=S.session;return[ss.deload,ss.week,ss.log.find(l=>l.ex==='bench').sets[0].w]}")
        chk(r[0] is True and r[1]==4 and abs(r[2]-42)<=1.3,f'Einheit in Woche 4: deload markiert, Gewichte 60 % {r}')
        await pg.evaluate("()=>{const ss=S.session;for(const l of ss.log)for(const s of l.sets){s.done=true}ss.phase='done';save();renderTrain()}")
        await pg.click('#saveS');await pg.wait_for_timeout(150)
        r=await pg.evaluate("""()=>{const h=S.history[S.history.length-1];S.prog.block=1;S.prog.done=[];S.prog.cycle=2;const s=suggestRaw({ex:'bench',sets:4,lo:8,hi:10});const b=suggest({ex:'bench',sets:4,lo:8,hi:10});return{deload:h.deload,raw:s.w,next:b.w,plat:plateauOf('bench')}}""")
        chk(r['deload'] is True and r['raw']==70 and r['next']>70,f'nach der leichten Woche: Steigerung baut auf 70 kg auf, nicht auf 60 % {r}')
        r=await pg.evaluate("()=>{openMonth();const t=$('#sheet').innerText;closeSheet();return t}");chk('Block 4 · Block 3 wiederholt · Leichte Woche (60 %)'.upper() in r.upper(),'Zyklusplan zeigt Block 4 als leichte Woche')
        # ---------- 6) Erinnerung ----------
        await pg.evaluate("()=>{window.__rem=[];window.Android={setReminder:j=>{window.__rem.push(JSON.parse(j));return JSON.stringify({on:JSON.parse(j).on,notif:true,exact:true,next:1,sdk:34})},openExactAlarmSettings:()=>{},openNotificationSettings:()=>{}}}")
        await pg.evaluate("()=>{remSync(true);go('set');setOpenAll()}")
        r=await pg.evaluate("()=>({p:window.__rem.slice(-1)[0],stat:$('#remStat').innerText,val:$('#sRem').value,bed:$('#sBed').value,wake:$('#sWake').value})")
        chk(r['p']['on'] is True and r['p']['h']==21 and r['p']['m']==45 and r['p']['title']=='Handy weg' and '22:15' in r['p']['text'] and '05:45' in r['p']['text'] and r['p']['ask'] is True,f'Android-Brücke: täglich 21:45, Text mit Schlafenszeit/Wecker {r["p"]}')
        chk(r['val']=='21:45' and r['bed']=='22:15' and r['wake']=='05:45' and 'auch wenn die App geschlossen ist' in r['stat'],f'Einstellungen zeigen Zeiten und Status {r}')
        await pg.fill('#sRem','22:00');await pg.dispatch_event('#sRem','change');await pg.wait_for_timeout(100)
        r=await pg.evaluate("()=>[window.__rem.slice(-1)[0],S.daily.cfg.remT]");chk(r[0]['h']==22 and r[0]['m']==0 and r[1]=='22:00',f'Uhrzeit änderbar {r}')
        await pg.click('[data-rem="0"]');await pg.wait_for_timeout(100)
        r=await pg.evaluate("()=>[window.__rem.slice(-1)[0].on,S.daily.cfg.rem]");chk(r==[False,False],f'ausschaltbar {r}')
        await pg.evaluate("()=>{window.Android.setReminder=j=>JSON.stringify({on:true,notif:false,exact:false});S.daily.cfg.rem=true;remSync();renderSet()}")
        r=await pg.evaluate("()=>[!!$('#remNotif'),!!$('#remExact'),$('#remStat').innerText]");chk(r[0] and r[1] and 'ausgeschaltet' in r[2],f'fehlende Erlaubnis: Hinweis + Knöpfe {r}')
        await pg.fill('#sBed','23:15');await pg.dispatch_event('#sBed','change');await pg.wait_for_timeout(100)
        chk(await pg.evaluate("S.daily.cfg.bed==='23:15'&&sleepSuggest()===6.5"),'Schlafenszeit änderbar, Schlaf-Vorschlag folgt (6,5 h)')
        await pg.evaluate("()=>{delete window.Android;S.daily.cfg.bed='22:15';S.daily.cfg.rem=true;save();remSync()}")
        chk(await pg.evaluate("REM.t!=null&&remNat()===null"),'Browser ohne Android: Fallback-Hinweis in der offenen App geplant')
        # Gewichtsziel-Einstellungen + Woche-4-Schalter
        await pg.evaluate("go('set')");await pg.evaluate("setOpenAll()");await pg.click('[data-st="sGLo"][data-d="1"]');await pg.click('[data-st="sRate"][data-d="-1"]');await pg.click('[data-adl="0"]')
        r=await pg.evaluate("()=>[S.daily.cfg.gLo,S.daily.cfg.gHi,S.daily.cfg.rate,S.settings.autoDeload]");chk(r==[74.5,75,.25,False],f'Zielwerte/Tempo/Woche-4 in den Einstellungen änderbar {r}')
        await pg.evaluate("()=>{S.daily.cfg.gLo=74;S.daily.cfg.rate=.5;S.settings.autoDeload=true;save()}")
        # ---------- 7) Gewichtstrend ----------
        r=await pg.evaluate("""()=>{const now=Date.now();const mk=(arr)=>arr.map(([d,kg])=>({d:dkey(now-d*864e5),kg}));const o={};
          S.body=mk([[28,71],[21,71.3],[14,71.6],[7,71.9],[0,72.2]]);o.fast=wHint(now);o.slope=wTrend(now).slope;
          S.body=mk([[28,71],[21,71.1],[14,71.2],[7,71.3],[0,71.4]]);o.ok=wHint(now);
          S.body=mk([[28,74.2],[0,74.5]]);o.inn=wHint(now);S.body=mk([[0,72]]);o.few=wHint(now);S.body=mk([[28,75.5],[0,75.8]]);o.above=wHint(now);
          S.body=mk([[28,71],[21,71.3],[14,71.6],[7,71.9],[0,72.2]]);save();return o}""")
        print('  Trend',round(r['slope'],2),r['fast']['t'][:90])
        chk(r['fast']['k']=='fast' and 1.1<r['slope']<1.5 and 'etwas schneller als geplant' in r['fast']['t'] and 'entspannt' in r['fast']['t'],'Trend +1,2 kg/Monat > 0,75: freundlicher Hinweis')
        chk(r['ok']['k']=='ok' and 'Monat' in r['ok']['t'] and r['inn']['k']=='in' and r['few']['k']=='few' and r['above']['k']=='above',f'langsamer Trend: kein Hinweis; Zielbereich, zu wenig Werte, darüber {[r[k]["k"] for k in ("ok","inn","few","above")]}')
        await pg.evaluate("()=>{go('hist');HSUB='koerper';renderHist()}");await pg.wait_for_timeout(200)
        r=await pg.evaluate("()=>{const c=$('#wChart');const x=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=3;i<x.length;i+=4)if(x[i])n++;return{n,h:$('#wHint').innerText,k:$('#wGoalCard').innerText}}")
        chk(r['n']>500 and 'schneller als geplant' in r['h'] and '74–75 KG' in r['k'].upper(),f'Körper: Diagramm mit Zielkorridor 74–75 kg + Hinweis ({r["n"]} Pixel)')
        # ---------- 8) Zusammenhänge ----------
        await pg.evaluate("()=>{HSUB='alltag';renderHist()}");await pg.wait_for_timeout(150)
        r=await pg.evaluate("()=>({few:$('#insFew')&&$('#insFew').innerText,grid:!!$('#dGridCard'),cells:document.querySelectorAll('#dGridCard .dgc')[0].children.length})")
        chk(r['few'] and 'Noch zu wenig Daten' in r['few'] and r['cells']==28,f'wenige Checks: „noch zu wenig Daten“, 4-Wochen-Raster {r}')
        r=await pg.evaluate("""()=>{const D={};const H=[];const now=Date.now();
          for(let i=27;i>=0;i--){const k=dkey(now-i*864e5);const good=i%2===0;D[k]={sl:good?7.5:6,en:good?4:3,mk:(i%7===3)?4:2,wa:good?11:6,t:1};
            if(i%3===0){const p='ABC'[(i/3)%3];H.push({date:new Date(dT(k)).toISOString(),plan:p,day:p,week:1,dur:3000,unit:true,log:[{ex:'bench',eff:'ok',sets:[{w:good?90:70,r:8,done:true},{w:good?90:70,r:8,done:true}]}]})}}
          S.daily.days=D;S.history=H;save();renderHsub();const I=dlyInsights(now);return{I,txt:$('#dInsCard').innerText,wk:document.querySelectorAll('#dWeekCard tbody tr').length,amp:$('#dAmpCard').innerText}}""")
        its={x['k']:x for x in r['I']['items']}
        print('  Zusammenhänge:',[x['t'] for x in r['I']['items']])
        chk(not r['I']['few'] and its['sleepEnergy']['t'].startswith('An Tagen mit ≥ 7 h Schlaf war deine Energie im Schnitt 1 höher'),'Schlaf ≥ 7 h → Energie höher (Klartext)')
        chk('sleepVol' in its and '% mehr Volumen' in its['sleepVol']['t'],f"Schlaf → Volumen in Prozent, verglichen mit derselben Einheit {its['sleepVol']['t'][:80]}")
        chk(its['water']['t'].startswith('Nach Tagen mit geschafftem Wasserziel') and its['soreness']['t'].startswith('Am Tag nach einem Training'),'Wasser → Energie und Muskelkater nach dem Training im Klartext')
        chk('keine medizinische Aussage' in r['txt'] and 'Arzt' not in r['txt'],'kein Medizin-Anspruch')
        chk(r['wk']>=4,f'Wochenwerte: mindestens 4 Wochen in der Tabelle ({r["wk"]})')
        # ---------- 9b) Backup ----------
        r=await pg.evaluate("""()=>{const t=backupText();const d=JSON.parse(t);const rt=parseBackup(t).st;
          const old=JSON.parse(t);delete old.state.daily;old.v=5;const o=parseBackup(JSON.stringify(old)).st;
          const bad=JSON.parse(t);bad.state.daily={cfg:'x',days:{'nix':{sl:3},[todayKey()]:{en:7,wa:2}}};const b2=parseBackup(JSON.stringify(bad)).st;
          return{v:d.v,has:!!d.state.daily,n:Object.keys(rt.daily.days).length,n0:Object.keys(S.daily.days).length,old:o.daily,bad:b2.daily.days}}""")
        chk(r['v']==5 and r['has'] and r['n']==r['n0']==28,f'Backup v5 enthält daily, Rücksicherung vollständig {r["n"]}')
        chk(r['old']['days']=={} and r['old']['cfg']['glass']==10,'altes Backup ohne Feld: funktioniert, Standardwerte')
        chk(list(r['bad'].values())==[{'wa':2}],f'kaputte Einträge im Backup fallen weg {r["bad"]}')
        # echtes 3.23-Backup-Format ohne daily einspielen
        bt=await pg.evaluate("()=>{const t=JSON.parse(backupText());delete t.state.daily;t.appVer='3.23';return JSON.stringify(t)}")
        await pg.evaluate("(t)=>importBackupText(t)",bt);await pg.wait_for_timeout(150)
        async with pg.expect_navigation():await pg.click('#cOk')
        await pg.wait_for_timeout(500)
        r=await pg.evaluate("()=>[S.daily.v,Object.keys(S.daily.days).length,S.history.length]");chk(r[0]==1 and r[1]==0 and r[2]>0,f'Import eines Backups ohne daily: App läuft, Verlauf da {r}')
        # ---------- 10) Verlauf-Export ----------
        await put(pg,BASE)
        await pg.evaluate("""()=>{const now=Date.now();const D={};for(let i=40;i>=0;i--){const k=dkey(now-i*864e5);D[k]={sl:7,en:4,mk:2,wa:10,t:1}}D[dkey(now-2*864e5)].amp={l:'y',c:'lite'};D[dkey(now-2*864e5)].sl=6.2;
          S.daily.days=D;S.extras={v:1,unlocked:true};S.riege={m:'arvid',f:null};S.body=[{d:dkey(now-70*864e5),kg:70},{d:dkey(now-3*864e5),kg:71.5}];
          const T=(d,p,wk,ex,w,r,x)=>({date:new Date(now-d*864e5).toISOString(),plan:p,day:p,week:wk,cyc:1,dur:3300,unit:true,...(x||{}),log:[{ex,eff:'hard',sets:[{w,r,done:true},{w,r:r-1,done:true}]},{ex:'plank',sets:[{w:0,r:40,done:true}]}]});
          S.history=[T(60,'A',1,'bench',70,8),T(10,'B',4,'chestrow',30,10,{deload:true}),T(2,'C',2,'squat',80,6,{lite:'y'})];save();go('hist')}""")
        before=await pg.evaluate("localStorage.getItem(KEY)")
        r=await pg.evaluate("""()=>{const a=expData('4w'),b=expData('12w'),c=expData('all');const j=JSON.stringify(a);const f=expFile('4w','json'),g=expFile('4w','csv');
          return{keys:Object.keys(a),zr:a.zeitraum,n:[a.tage.length,b.tage.length,c.tage.length],tr:[a.trainings.length,b.trainings.length,c.trainings.length],t0:a.trainings[0],last:a.tage[a.tage.length-3],
            prof:a.profil,ziele:a.ziele,zyk:a.zyklus,secret:['extras','riege','unlocked','arvid','COS_HASH','kennwort','"theme"'].filter(x=>j.toLowerCase().includes(x.toLowerCase())),hash:typeof COS_HASH!=='undefined'&&j.includes(String(COS_HASH)),
            nameKey:'name' in a.profil||j.includes('"name":"Joschy"'),fn:[f.name,f.mime,g.name,g.mime],csv:g.text.split(String.fromCharCode(13,10)).filter(Boolean),old:c.trainings[0].datum,ver:a.appVer}}""")
        print('  Export',r['keys'],r['zr'],r['n'],r['tr'])
        chk(r['ver']=='3.29' and r['zr']['tage']==28 and r['n'][0]==28 and r['n'][1]==84 and r['n'][2]>=71 and r['tr']==[2,3,3],f'Zeitraum 4 Wochen / 12 Wochen / alles (Tage, Trainings) {r["n"]} {r["tr"]}')
        t=r['t0'];u=t['uebungen'][0]
        # 3.26 (B2): jeder Satz trägt zusätzlich seine Nummer (nr) – Werte sonst unverändert
        chk(t['einheit']=='B' and t['leichteWoche'] is True and t['block']==4 and t['dauerMin']==55 and u['key']=='chestrow' and [{k:v for k,v in x.items() if k!='nr'} for x in u['saetze']]==[{'kg':30,'wdh':10},{'kg':30,'wdh':9}] and [x['nr'] for x in u['saetze']]==[1,2] and u['volumenKg']==570 and u['anstrengung']=='hart' and t['volumenKg']==570 and t['uebungen'][1]['saetze']==[{'nr':1,'kg':0,'sek':40}],f'Trainings: Übung, Sätze, Wdh., kg, Volumen, Dauer, leichte Woche, Anstrengung {t}')
        L=r['last']
        chk(L['schlafH']==6.2 and L['ampel']=='gelb' and L['leichtereEinheit']=='angenommen' and L['wasserGlaeser']==10 and L['wasserZielGlaeser']==12 and L['trainings']==1,f'Tage: Schlaf, Energie, Kater, Wasser, Ampel, leichte Einheit angenommen {L}')
        chk(r['ziele']['gewichtKg']=={'von':74,'bis':75,'tempoKgProMonat':.5,'hinweisAbKgProMonat':.75} and r['zyk']['leichteWoche4'] is True and 'block' in r['zyk'] and r['prof']['koerpergewichtAktuellKg']==71.5,'Kopf: Ziele, Zyklus, Profil-Basisdaten')
        chk(not r['secret'] and not r['hash'] and not r['nameKey'],f'keine geheimen Felder (Name, Kennwort/Hash, Extras, Riege) {r["secret"]}')
        chk(r['fn'][0].startswith('homegym-verlauf-') and r['fn'][0].endswith('.json') and r['fn'][1]=='application/json' and r['fn'][2].endswith('.csv') and r['fn'][3]=='text/csv','Dateinamen/Typen JSON und CSV')
        chk(len(r['csv'])==29 and r['csv'][0].startswith('\ufeffDatum,Wochentag,Schlaf (h),Energie (1-5)') and r['csv'][-2].count(',')==r['csv'][0].count(','),f'CSV: Kopf mit deutschen Spaltennamen + 28 Tage {r["csv"][-2][:90]}')
        await pg.click('#expBtn');await pg.wait_for_timeout(150)
        r=await pg.evaluate("()=>({t:$('#sheet').innerText,share:!!$('#expShare')})");chk('Verlauf exportieren'.upper() in r['t'].upper() and '28 Tage' in r['t'] and not r['share'],f'Knopf „Export“ im Verlauf öffnet den Dialog (Browser: Herunterladen) {r["t"][:80]}')
        await pg.click('[data-exr="12w"]');await pg.wait_for_timeout(80);chk('84 Tage' in await pg.inner_text('#expInfo'),'Zeitraum umschaltbar')
        await pg.evaluate("()=>{window.__sh=[];window.Android={shareFile:(t,n,m)=>{window.__sh.push([n,m,t.length,JSON.parse(t).zeitraum.tage]);return true},saveFile:(t,n,m)=>window.__sh.push(['save',n,m])}}")
        await pg.evaluate("()=>openExport()");await pg.click('#expShare');await pg.wait_for_timeout(100)
        await pg.evaluate("()=>{EXP.fmt='csv';openExport()}");await pg.click('#expSave');await pg.wait_for_timeout(100)
        r=await pg.evaluate("window.__sh");chk(r[0][0].endswith('.json') and r[0][1]=='application/json' and r[0][3]==84 and r[1][0]=='save' and r[1][2]=='text/csv',f'Teilen über Android (Share-Intent) bzw. Speichern in Downloads {r}')
        await pg.evaluate("()=>{delete window.Android;EXP.fmt='json';EXP.range='4w';closeSheet()}")
        after=await pg.evaluate("localStorage.getItem(KEY)");chk(before==after,'Export ändert nichts am gespeicherten Zustand')
        chk(not errs,'keine JS-Fehler '+str(errs[:3]))
        await b.close()
    srv.terminate()
    print('FAILS:',len(fails))
    if fails:
        for f in fails:print('  -',f)
        sys.exit(1)
    print('ALL OK')
asyncio.run(main())
