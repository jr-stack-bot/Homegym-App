# Homegym @ Joschy – t54: Verbindungen (src/link.js, LinkBridge/AutoBackup/Health/HeartRate.java) mit Attrappe der Brücke „AndroidLink“
# 3.34: die Einstellungen sind in Gruppen eingeklappt – der Test klappt sie vorher auf (setOpenAll, wie „Alle aufklappen“); geprüft wird dasselbe wie vorher.
# 0) reine Java-Logik (tests/java/LinkLogicTest.java) mit java: Pulspaket 8/16 Bit + Kontaktbit, Zusammenfassung, Schlaf, Rotation, Fehlerarten
# 1) Manifest/Quelltext: nur die vier neuen Rechte, kein INTERNET, Datenschutz-Aktivität, Haken in MainActivity, „@ Joschy“
# 2) ohne Brücke (Browser/ältere APK) und ohne Pulsmesser: nichts Neues zu sehen, nichts gefragt, keine neuen Felder
# 3) Auto-Backup: nach Training, 1× täglich nach dem Morgen-Check, Status, Fehler sichtbar, 28-Tage-Erinnerung, leere App sichert nicht
# 4) Schlaf vom Band: Vorschlag, gerundet, änderbar, genauer Wert, nachträglich, nie über Joschys eigenen Wert
# 5) Puls aus Health Connect nach dem Training, auch nachträglich; Fehler; Live-Puls geht vor
# 6) Live-Puls: Suche, Berechtigung, Zustände, Anzeige klein/groß mit Zonen, Trennen, Speichern, Details, Kampf, Export
# 7) Migration idempotent, Backup v5 hin und zurück, kaputte Felder, 3.29 liest ein neues Backup
# 8) Schrift ≥ 12 px, Tippflächen ≥ 44 px, kein Überlauf, Start-/Erledigt-Knopf erreichbar bei 360×640, 360×780, 412×915
import os as _os
_REPO=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_OUTDIR=_os.environ.get('HOMEGYM_OUT',_os.path.join(_REPO,'out'))
_SHOTS=_os.environ.get('HOMEGYM_SHOTS','/tmp/homegym-shots-t54/');_os.makedirs(_SHOTS,exist_ok=True)
import asyncio,subprocess,time,sys,json,re,zipfile,tempfile
from playwright.async_api import async_playwright
_T=tempfile.mkdtemp(prefix='hg-t54-')
with zipfile.ZipFile(_os.path.join(_REPO,'releases','Homegym-3.29.apk')) as z:open(_os.path.join(_T,'index.html'),'wb').write(z.read('assets/index.html'))
srv=[subprocess.Popen([sys.executable,'-m','http.server',p,'-d',d],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) for p,d in(('9101',_OUTDIR),('9102',_T))];time.sleep(1)
U='http://127.0.0.1:9101/index.html?nosplash=1';U29='http://127.0.0.1:9102/index.html?nosplash=1'
DATA=open(_os.path.join(_REPO,'tests','t52_data.js'),encoding='utf-8').read()
fails=[]
def chk(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg,flush=True);(None if c else fails.append(msg))
rd=lambda *p:open(_os.path.join(_REPO,*p),encoding='utf-8').read()
# Attrappe: Zustand in window.__L (überlebt das Neuladen über sessionStorage), Antworten kommen verzögert wie auf Android
# 3.40: hier geht es um Sicherung, Schlaf und Puls; ohne Grafikchip rechnet ein 3D-Bild fast 100 ms und hält Zeitgeber auf, deshalb Standardfigur (ändert keine Daten, 3D prüft t70)
MOCK="""(()=>{addEventListener('DOMContentLoaded',()=>{U3.off=true});const def={log:[],bk:{set:false,name:'',last:0,check:''},bkFail:null,files:[],hc:{av:true,sleep:false,hr:false},grant:{sleep:true,hr:true},sl:{},pu:{},hr:{av:true,perm:false,bt:true,name:'',paired:false,st:'off',bpm:0,age:-1,nc:false,scan:false,err:''},ble:true,fin:null};
 let L;try{L=JSON.parse(sessionStorage.getItem('__L'))}catch(e){}L=Object.assign(def,L||{});window.__L=L;const keep=()=>sessionStorage.setItem('__L',JSON.stringify(L));addEventListener('pagehide',keep);
 const em=(t,o)=>setTimeout(()=>window.hgLink&&window.hgLink(t,o),20);const lg=(...a)=>L.log.push(a);const J=JSON.stringify;const day=()=>{const d=new Date();return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')};
 window.AndroidLink={bkStatus:()=>J(L.bk),bkChoose:()=>{lg('bkChoose');L.bk={...L.bk,set:true,name:'Homegym-Sicherung'};delete L.bk.err;em('bkFolder',L.bk)},bkForget:()=>{lg('bkForget');L.bk={set:false,name:'',last:L.bk.last,check:L.bk.check}},
  bkWrite:(j,r)=>{lg('bkWrite',r);if(L.bkFail)L.bk.err=L.bkFail;else{delete L.bk.err;L.bk.last=Date.now();if(r==='check')L.bk.check=day();L.files.push(j)}em('bk',L.bk)},
  hcStatus:()=>J(L.hc),hcAsk:()=>{lg('hcAsk');Object.assign(L.hc,L.grant);em('hc',L.hc)},hcOpen:()=>lg('hcOpen'),hcSleep:d=>{lg('hcSleep',d);if(L.sl[d])em('sleep',{...L.sl[d],d})},hcPulse:(id,f,t,mx)=>{lg('hcPulse',id,f,t,mx);const p=L.puAll;if(p)em('pulse',{...p,id})},
  hrStatus:()=>J(L.hr),hrAsk:()=>{lg('hrAsk');L.hr.perm=L.ble;em('ble',L.hr)},hrEnable:()=>{lg('hrEnable');L.hr.bt=true;em('bt',L.hr)},hrScan:on=>{lg('hrScan',on);if(on){L.hr.st='off';L.hr.bpm=0}/* wie HeartRate.uiScan: die Suche trennt */L.hr.scan=on&&L.hr.bt;L.hr.err=on&&!L.hr.bt?'bt':'';L.hr.found=on&&L.hr.bt?[{i:0,n:'Xiaomi Smart Band 10 Pro',r:-50},{i:1,n:'<b>H10</b>',r:-70}]:[]},
  hrPair:i=>{lg('hrPair',i);L.hr.paired=true;L.hr.name=L.hr.found[i].n;return true},hrForget:()=>{lg('hrForget');L.hr.paired=false},hrStart:k=>{lg('hrStart',k);L.hr.st='on';L.hr.bpm=132;L.hr.age=500},hrStop:()=>{lg('hrStop');L.hr.st='off';L.hr.bpm=0},hrFinish:(...a)=>{lg('hrFinish',...a);return L.fin?J(L.fin):''},hrClear:()=>lg('hrClear')}})()"""
FIN={'a':128,'m':164,'n':3000,'s':3000,'x':178,'z':[600,900,900,500,100],'p':[v for i in range(120) for v in(i*30,110+(i%40))]}
async def put(pg,st):
    async with pg.expect_navigation():await pg.evaluate("(st)=>{window.__hgLock=true;localStorage.setItem(KEY,JSON.stringify(st));location.reload()}",st)
    await pg.wait_for_timeout(600)
async def reload(pg):
    async with pg.expect_navigation():await pg.evaluate("location.reload()")
    await pg.wait_for_timeout(600)
MEAS="""(sel)=>{const bad=[];for(const root of document.querySelectorAll(sel)){for(const e of [root,...root.querySelectorAll('*')]){const r=e.getBoundingClientRect();if(!r.width||e.closest('svg'))continue;const own=[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim());
  if(own&&parseFloat(getComputedStyle(e).fontSize)<12)bad.push('Schrift '+(e.id||e.className||e.tagName));if(e.tagName==='BUTTON'&&(r.height<43.5||r.width<43.5))bad.push('Tippfläche '+(e.id||e.textContent)+' '+r.width+'x'+r.height);if(r.right>innerWidth+1||r.left<-1)bad.push('Überlauf '+(e.id||e.className))}}return bad}"""
SLEEP="(m,np)=>{const d=new Date();d.setHours(6,12,0,0);const e=d.getTime();return{m,s:e-(m+20)*6e4,e,st:true,q:'com.xiaomi.wearable',np:np||0}}"
def java():
    env=dict(_os.environ);env.pop('JAVA_TOOL_OPTIONS',None);d=_os.path.join(_T,'cls');_os.makedirs(d)
    r=subprocess.run(['javac','-encoding','UTF-8','-d',d,_os.path.join(_REPO,'java/de/joschy/homegym/LinkLogic.java'),_os.path.join(_REPO,'tests/java/LinkLogicTest.java')],capture_output=True,text=True,env=env)
    if r.returncode:chk(False,'Java-Test kompiliert '+r.stderr[-400:]);return
    r=subprocess.run(['java','-Dstdout.encoding=UTF-8','-Dfile.encoding=UTF-8','-cp',d,'de.joschy.homegym.LinkLogicTest'],capture_output=True,text=True,env=env)
    L=r.stdout.splitlines();n=sum(l.startswith('ok') for l in L)
    for l in L:
        if l.startswith('FAIL '):chk(False,'Java: '+l[5:])
    chk(r.returncode==0 and n>=45,f'Java-Logik: {n} Prüfungen grün')
def quell():
    mf=rd('android','AndroidManifest.xml');P=set(re.findall(r'uses-permission android:name="([^"]+)"',mf))
    neu={'android.permission.health.READ_SLEEP','android.permission.health.READ_HEART_RATE','android.permission.BLUETOOTH_SCAN','android.permission.BLUETOOTH_CONNECT'}
    chk(len(P)==12 and neu<=P and not any(x in mf for x in('INTERNET','LOCATION"','CAMERA','WRITE_SLEEP','BODY_SENSORS')),f'Manifest: genau vier neue Rechte, nichts zum Schreiben, kein Internet/Standort ({len(P)})')
    chk('BLUETOOTH_SCAN" android:usesPermissionFlags="neverForLocation"' in mf,'Bluetooth-Suche ohne Standort')
    a=re.search(r'<activity android:name="de.joschy.homegym.HealthInfoActivity".*?</activity>',mf,re.S)
    chk(a and all(x in a[0] for x in('START_VIEW_PERMISSION_USAGE','action.VIEW_PERMISSION_USAGE','category.HEALTH_PERMISSIONS')),'Datenschutz-Erklärung für Health Connect im Manifest')
    J={f:rd('java','de','joschy','homegym',f+'.java') for f in('LinkBridge','AutoBackup','Health','HealthInfoActivity','HeartRate','LinkLogic','MainActivity')}
    chk(all('@ Joschy' in t for t in J.values()) and '@ Joschy' in rd('src','link.js') and 'bleiben auf dem Handy' in J['HealthInfoActivity'],'„@ Joschy“ in allen neuen Dateien, Erklärung „bleiben auf dem Handy“')
    chk(all(f'LINK {i}/4' in J['MainActivity'] for i in(1,2,3,4)),'vier markierte Haken in MainActivity')
    chk('insertRecords' not in J['Health'] and 'SDK_INT < 34' in J['Health'] and 'SDK_INT >= 31' in J['HeartRate'],'Health Connect nur lesend ab Android 14, Bluetooth ab Android 12')
    chk('if (scan == me) { scan = null' in J['HeartRate'] and 'read(k)' in J['HeartRate'][J['HeartRate'].index('static String finish('):],'gescheiterte Suche blockiert das Verbinden nicht; Aufzeichnung übersteht einen App-Neustart vor dem Speichern')
    chk('hrAddr' not in rd('src','link.js') and 'getAddress' not in J['LinkBridge'],'Geräteadresse verlässt die Android-Seite nicht')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();errs=[]
        async def ctx(w=360,h=780,mock=True):
            c=await b.new_context(viewport={'width':w,'height':h},locale='de-DE',timezone_id='Europe/Berlin')
            if mock:await c.add_init_script(MOCK)
            g=await c.new_page();g.on('pageerror',lambda e:errs.append(str(e)));g.on('console',lambda m:errs.append(m.text) if m.type in('error','warning') and 'Homegym' in m.text or m.type=='error' else None)
            await g.goto(U);await g.wait_for_timeout(500);return c,g
        # ---------- 2) ohne Brücke ----------
        c0,pg=await ctx(mock=False);st=await pg.evaluate(DATA,{});await put(pg,st)
        r=await pg.evaluate("()=>{go('set');setOpenAll();const a=['abBox','hcCard','hrCard'].filter(i=>document.getElementById(i));startSession('A');renderTrain();const n=document.querySelectorAll('.hrmini,.hrbig').length;S.session=null;closeTrain();const s=JSON.parse(localStorage.getItem(KEY));return[a,n,'link' in s,JSON.stringify(s).includes('slb')]}")
        chk(r==[[],0,False,False],f'ohne Android-Brücke: keine neuen Karten, keine Anzeige, keine Felder {r}')
        await c0.close()
        cx,pg=await ctx();L=lambda e:pg.evaluate("()=>{const L=window.__L;return "+e+"}")
        await put(pg,st)
        await pg.evaluate("()=>{startSession('A');S.session.phase='work';renderTrain()}")
        r=await pg.evaluate("()=>[document.querySelectorAll('.hrmini,.hrbig').length,__L.log.filter(x=>/^(hr(Start|Ask|Scan)|hcAsk|hcSleep|hcPulse|bk[CWF])/.test(x[0])),'link' in JSON.parse(localStorage.getItem(KEY)),$('#sheetBg').hidden]")
        chk(r==[0,[],False,True],f'mit Brücke, aber nichts eingerichtet: nichts gefragt, nichts verbunden, nichts geschrieben {r}')
        await pg.evaluate("()=>{S.session=null;save();closeTrain()}")
        # ---------- 3) Auto-Backup ----------
        await pg.evaluate("go('set');setOpenAll()");chk(await pg.is_visible('#bkCard #abPick') and await pg.is_visible('#hcCard') and await pg.is_visible('#hrCard'),'Einstellungen: Auto-Backup in der Datensicherung, Karten Band und Pulsmesser')
        await pg.click('#abPick');await pg.wait_for_timeout(150)
        r=await pg.evaluate("()=>[__L.log.filter(x=>x[0].startsWith('bk')).map(x=>x.join()),$('#abTxt').textContent,$('#bkLastTag').textContent,Date.now()-new Date(S.bkLast)<5e3]")
        chk(r[0]==['bkChoose','bkWrite,hand'] and 'Zuletzt gesichert: heute' in r[1] and 'Homegym-Sicherung' in r[1] and r[3],f'Ordner gewählt: sichert sofort einmal, Status und Datum {r}')
        r=await pg.evaluate("()=>{const d=JSON.parse(__L.files[0]);return[d.v,d.kind,__L.files[0].startsWith('{\"app\":\"homegym\"')&&parseBackup(__L.files[0]).n===S.history.length,/bkTree|content:|hrAddr/.test(__L.files[0])]}")
        chk(r==[5,'backup',True,False],f'Datei = Backup-Format 5, lesbar, ohne Ordner/Gerät {r}')
        await pg.evaluate("()=>{__L.log=[];go('home')}");await pg.click('[data-den="4"]');await pg.click('[data-dmk="2"]');await pg.click('#dSave');await pg.wait_for_timeout(100)
        await pg.evaluate("()=>{const d=dlyDraft(todayKey());d.en=3;dlySave(d);dlySave(dlyDraft(dkShift(todayKey(),-1)))}")
        chk(await L("L.log.filter(x=>x[0]==='bkWrite').map(x=>x[1])")==['check'],'Morgen-Check: höchstens 1× am Tag, nicht für andere Tage')
        async def train(day='A'):
            await pg.evaluate("(day)=>{startSession(day);const ss=S.session;ss.start=Date.now()-36e5;ss.phase='done';for(const l of ss.log)for(const s of l.sets){s.done=true;s.at=Date.now()-6e5}save();hrStart('t'+ss.start);renderTrain()}",day);await pg.click('#saveS');await pg.wait_for_timeout(100)
        await pg.evaluate("__L.log=[]");await train()
        r=await pg.evaluate("()=>[__L.log.filter(x=>x[0]==='bkWrite').map(x=>x[1]),JSON.parse(__L.files[__L.files.length-1]).state.history.length===S.history.length,JSON.parse(__L.files[__L.files.length-1]).state.session]")
        chk(r==[['train'],True,None],f'nach dem Training: genau eine Sicherung, das Training ist drin {r}')
        for code,txt in(('perm','entzogen'),('dir','nicht mehr da'),('full','voll'),('io','nicht schreiben')):
            await pg.evaluate("(c)=>{__L.bkFail=c;abSave('train')}",code);await pg.wait_for_timeout(120)
        # 3.31: Von Sonntag 17 Uhr bis Dienstag geht der Coach-Rückblick vor (höchstens eine Karte), deshalb hier als gelesen markiert
            r=await pg.evaluate("()=>{coStore();for(const k in co().w)co().w[k].r=true;go('home');const h=$('#abHint');const t=h?h.textContent:'';go('set');setOpenAll();return[t,$('#abErr')&&$('#abErr').textContent,$('#abPick').textContent]}")
            chk(txt in r[0] and txt in(r[1] or '') and 'neu' in r[2],f'Fehler „{code}“: dezente Karte auf der Startseite und in den Einstellungen')
        # 3.31: leere App – weder „Jetzt sichern“ noch das automatische Backup schreiben, kurze Erklärung; mit einem Eintrag wieder normal
        r=await pg.evaluate("()=>{const s=JSON.stringify(S),n=()=>__L.log.filter(x=>x[0]==='bkWrite').length,a=n(),f=__L.bkFail,bk=JSON.stringify(__L.bk);__L.bkFail=null;S.history=[];S.fight.log=[];S.yoga.log=[];S.daily.days={};S.hang={v:1,tests:[],pauses:[],base:null};S.meas=[];S.body=[{d:todayKey(),kg:70}];go('set');setOpenAll();$('#abNow').click();const o=[n()-a,!!$('#abNone')&&!$('#sheetBg').hidden,abSave('train'),abSave('check'),n()-a];closeSheet();S.daily.days[todayKey()]={sl:7,en:3,mk:2};$('#abNow').click();o.push(n()-a);S=JSON.parse(s);__L.bkFail=f;__L.bk=JSON.parse(bk);return o}")
        chk(r==[0,True,False,False,0,1],f'leere App wird nicht gesichert, sondern erklärt; mit Eintrag schon {r}');await pg.wait_for_timeout(80)
        r=await pg.evaluate("()=>{S.bkLast=new Date(Date.now()-40*864e5).toISOString();__L.bk.last=Date.now()-40*864e5;coStore();for(const k in co().w)co().w[k].r=true;go('home');const a=[!!$('#abHint'),!!$('#abHint #bkNow'),!!$('#bkHint')];$('#abGo').click();return[...a,TAB]}")
        chk(r==[True,True,False,'set'],f'Fehler und letztes Backup > 28 Tage: Backup von Hand direkt anbieten {r}')
        await pg.evaluate("()=>{__L.bkFail=null;$('#abNow').click()}");await pg.wait_for_timeout(120)
        r=await pg.evaluate("()=>{coStore();for(const k in co().w)co().w[k].r=true;go('home');return[!!$('#abHint'),bkDue(),$('#toast').textContent]}");chk(r==[False,False,'Backup gesichert ✓'],f'danach wieder gut: Hinweis weg, keine 28-Tage-Erinnerung {r}')
        await pg.evaluate("()=>{S.bkLast=new Date(Date.now()-40*864e5).toISOString();save();sessionStorage.removeItem('x')}");await reload(pg)
        chk(await pg.evaluate("!bkDue()&&Date.now()-new Date(S.bkLast)<36e5"),'Antwort verpasst (App neu gestartet): Datum wird beim Start nachgeholt')
        # 3.31: Yoga, Hänge-Tests, Gewicht usw. sind eigene Einträge – damit wird gesichert, erst ganz ohne nicht
        r=await pg.evaluate("()=>{const s=JSON.stringify(S),b=JSON.stringify(__L.bk),n=()=>__L.log.filter(x=>x[0]==='bkWrite').length,a=n();S.history=[];S.daily.days={};S.fight.log=[];const y=abSave('train'),c=n()-a;S.yoga.log=[];S.hang={v:1,tests:[],pauses:[],base:null};S.meas=[];S.body=[];const x=abSave('train'),d=n()-a;S=JSON.parse(s);__L.bk=JSON.parse(b);return[y,c,x,d]}");chk(r==[True,1,False,1],f'leere App verdrängt keine alten Stände, nur Yoga/Hängen/Gewicht wird gesichert {r}')
        await pg.evaluate("()=>{go('set');setOpenAll();$('#abOff').click();$('#cOk').click();__L.log=[];abSave('train')}");chk(await L("L.log.length")==0 and await pg.is_visible('#abPick'),'ausgeschaltet: keine Sicherung mehr')
        # ---------- 4) Schlaf ----------
        await pg.evaluate("()=>{__L.grant={sleep:false,hr:false};__L.log=[];go('set');setOpenAll();$('#hcAsk').click()}");await pg.wait_for_timeout(120)
        r=await pg.evaluate("()=>[link().hc,$('#toast').textContent,!!$('#hcAsk')]");chk(r[0] is None and 'Nichts' in r[1] and r[2],f'Freigabe abgelehnt: bleibt aus {r}')
        await pg.evaluate("(f)=>{const mk=eval(f);__L.grant={sleep:true,hr:true};delete S.daily.days[todayKey()];DLY_DRAFT=null;save();__L.sl={};$('#hcAsk').click()}",SLEEP);await pg.wait_for_timeout(150)
        r=await pg.evaluate("()=>{go('home');return[link().hc,$('#dSl').textContent,$('#dSlHint').textContent]}")
        chk(r[0] is True and r[1].startswith('7,5') and 'kommt nach' in r[2] and 'Vorschlag aus' in r[2],f'eingeschaltet, noch keine Daten: bisheriger Vorschlag mit Hinweis {r}')
        await pg.evaluate("(f)=>{__L.sl[todayKey()]=eval(f)(403,25);HC.q={};appResume()}",SLEEP);await pg.wait_for_timeout(150)
        r=await pg.evaluate("()=>[$('#dSl').textContent,$('#dSlHint').textContent,!!$('#dSlHint .lkband')]")
        chk(r[0].startswith('6,5') and '6 h 43 min' in r[1] and '25 min Nickerchen' in r[1] and r[2],f'zurück in der App: 6 h 43 min → 6,5 h, „vom Band“, Nickerchen getrennt {r}')
        await pg.screenshot(path=_SHOTS+'check_band.png')
        await pg.click('[data-dsl="1"]');r=await pg.evaluate("()=>[$('#dSl').textContent,$('#dSlBand').textContent]");chk(r[0].startswith('7') and 'übernehmen' in r[1],f'von Hand geändert: Wert bleibt, Band-Wert als Angebot {r}')
        await pg.evaluate("(f)=>{__L.sl[todayKey()]=eval(f)(300);HC.q={};appResume()}",SLEEP);await pg.wait_for_timeout(150)
        chk((await pg.inner_text('#dSl')).startswith('7'),'spätere Band-Daten überschreiben den eigenen Wert nicht')
        await pg.click('[data-den="4"]');await pg.click('[data-dmk="2"]');await pg.click('#dSave');await pg.wait_for_timeout(80)
        r=await pg.evaluate("()=>{const e=S.daily.days[todayKey()];return[e.sl,e.slb.m,e.slb.p]}");chk(r==[7,300,None],f'gespeichert: eigener Wert und genauer Band-Wert {r}')
        await pg.evaluate("(f)=>{__L.sl[todayKey()]=eval(f)(480);HC.q={};appResume()}",SLEEP);await pg.wait_for_timeout(150);chk(await pg.evaluate("S.daily.days[todayKey()].sl")==7,'auch nach dem Speichern unangetastet')
        # gespeichert mit Vorschlag, Daten kommen später (Ampel wird neu bewertet)
        await pg.evaluate("()=>{delete S.daily.days[todayKey()];__L.sl={};HC.sl={};HC.q={};DLY_DRAFT=null;save();go('home')}");await pg.click('[data-den="2"]');await pg.click('[data-dmk="2"]');await pg.click('#dSave')
        await pg.evaluate("()=>{window.__H=S.history.filter(h=>dkey(h.date)===todayKey());S.history=S.history.filter(h=>dkey(h.date)!==todayKey());save()}")
        r0=await pg.evaluate("()=>{setAmpChoice('normal');const e=S.daily.days[todayKey()];return[e.sl,e.slb,e.amp]}")
        await pg.evaluate("(f)=>{__L.sl[todayKey()]=eval(f)(330);HC.q={};appResume()}",SLEEP);await pg.wait_for_timeout(200)
        r=await pg.evaluate("()=>{const e=S.daily.days[todayKey()];return[e.sl,e.slb.m,e.slb.p,ampToday().l,e.amp||null,$('#dlyCard').textContent.includes('5,5')]}")
        chk(r0==[7.5,{'p':1},{'l':'y','c':'normal'}] and r==[5.5,330,1,'r',None,True],f'Vorschlag gespeichert, Band kommt später: 5,5 h nachgetragen, Ampel neu {r0} → {r}')
        await pg.evaluate("()=>{S.history.push(...window.__H);save();const k=dkShift(todayKey(),-3);openCheck(k)}");await pg.wait_for_timeout(60);chk(await L("L.log.some(x=>x[0]==='hcSleep'&&x[1]===dkShift(todayKey(),-3))"),'älteren Tag öffnen: fragt diese Nacht an')
        await pg.evaluate("closeSheet()")
        await pg.evaluate("(f)=>{const n=JSON.stringify(S.daily);window.hgLink('sleep',{d:todayKey(),err:'perm'});window.hgLink('sleep',{d:'quatsch',m:4});window.hgLink('sleep',{d:todayKey(),np:0});window.hgLink('sleep',null);window.hgLink('xyz',{});window.__same=n===JSON.stringify(S.daily)}",SLEEP);chk(await pg.evaluate("__same"),'Fehler/leere Antworten ändern nichts')
        # offenes Notizfeld behält Text und Cursor
        await pg.evaluate("()=>{delete S.daily.days[todayKey()];DLY_DRAFT=null;HC.sl={};HC.q={};__L.sl={};go('home');$('#dMore').open=true}");await pg.wait_for_timeout(80);await pg.evaluate("()=>{$('#dNoteOn').click();const n=$('#dNote');n.focus();n.value='Schulter';n.oninput();n.setSelectionRange(3,3)}")
        r=await pg.evaluate("(f)=>{window.hgLink('sleep',{...eval(f)(420),d:todayKey()});const n=$('#dNote');return[n.value,document.activeElement===n,n.selectionStart,$('#dSl').textContent.slice(0,1)]}",SLEEP);chk(r==['Schulter',True,3,'7'],f'Tippen in der Notiz wird nicht gestört {r}')
        # ---------- 5) Puls aus Health Connect ----------
        await pg.evaluate("(f)=>{__L.log=[];__L.puAll=null;linkSet('mx',178)}",'');await train('B');await pg.wait_for_timeout(1700)
        r=await pg.evaluate("()=>{const q=__L.log.filter(x=>x[0]==='hcPulse').pop();const h=S.history[S.history.length-1];return[q[1]===h.date,Math.round((q[3]-q[2])/6e4),q[4],h.hr||null]}")
        chk(r==[True,60,178,None],f'nach dem Training: Puls für genau diesen Zeitraum angefragt {r}')
        await pg.evaluate("(p)=>{__L.puAll=p;HC.pq={};appResume()}",{**FIN,'n':20,'s':1000});await pg.wait_for_timeout(120)
        r=await pg.evaluate("()=>{const h=S.history[S.history.length-1].hr;return[h.q,h.a,h.n]}");chk(r==['hc',128,20],f'später übertragen: Puls nachgetragen {r}')
        await pg.evaluate("(p)=>{__L.puAll=p;HC.pq={};appResume()}",{**FIN,'n':60,'s':3500});await pg.wait_for_timeout(120)
        r=await pg.evaluate("()=>{const h=S.history[S.history.length-1].hr;__L.log=[];HC.pq={};appResume();return[h.n,__L.log.filter(x=>x[0]==='hcPulse'&&x[1]===S.history[S.history.length-1].date).length]}");chk(r==[60,0],f'unvollständig → vollständiger ersetzt, danach Ruhe {r}')
        r=await pg.evaluate("()=>{const h=S.history[S.history.length-1];const a=JSON.stringify(h.hr);window.hgLink('pulse',{id:h.date,err:'io'});window.hgLink('pulse',{id:'x',a:1,n:9});window.hgLink('pulse',{id:h.date,n:99,a:'x',m:3});return a===JSON.stringify(h.hr)}");chk(r,'kaputte Antworten ändern nichts')
        # ---------- 6) Live-Puls ----------
        await pg.evaluate("()=>{__L.ble=false;__L.log=[];go('set');setOpenAll();$('#hrNew').click()}");await pg.wait_for_selector('#sheet h2')
        chk('nicht erlaubt' in await pg.text_content('#sheet') and not await L("L.log.some(x=>x[0]==='hrScan')"),'Bluetooth abgelehnt: Erklärung, keine Suche')
        await pg.evaluate("()=>{closeSheet();__L.ble=true;__L.hr.bt=false;$('#hrNew').click()}");await pg.wait_for_timeout(120);chk(await pg.is_visible('#hrBt'),'Bluetooth aus: Knopf zum Einschalten')
        await pg.click('#hrBt');await pg.wait_for_timeout(150);r=await pg.evaluate("()=>[...document.querySelectorAll('[data-hrp]')].map(b=>b.textContent)");chk(r==['Xiaomi Smart Band 10 Pro','<b>H10</b>'],f'eingeschaltet: Suche läuft, Namen als Text {r}')
        r=await pg.evaluate(MEAS,'#sheet');chk(r==[],f'Suche: Schrift/Tippflächen {r}');await pg.screenshot(path=_SHOTS+'suche.png')
        await pg.evaluate("closeSheet()");await pg.wait_for_timeout(700);chk(await L("L.log.filter(x=>x[0]==='hrScan').pop()[1]")is False,'Blatt geschlossen: Suche endet')
        await pg.click('#hrNew');await pg.wait_for_timeout(120);await pg.click('[data-hrp="0"]');await pg.wait_for_timeout(80)
        chk('Smart Band 10 Pro' in await pg.inner_text('#hrTxt') and 'Smart Band' not in await pg.evaluate("localStorage.getItem(KEY)"),'gemerkt (nur auf der Android-Seite, nicht in den Daten)')
        await pg.evaluate("()=>{linkSet('mx');linkSet('age');renderSet()}")
        await pg.click('[data-hrs="age"][data-d="1"]')
        for _ in range(3):await pg.click('[data-hrs="age"][data-d="1"]')
        r=await pg.evaluate("()=>[link().age,$('#hrEst').textContent,link().mx||null,$('#hrCard').textContent.includes('geschätzt')]");await pg.click('#hrEst')
        chk(r==[43,'Schätzwert 178 übernehmen',None,True] and await pg.evaluate("link().mx")==178,f'Maximalpuls: Schätzwert aus dem Alter, erst auf Tipp übernommen {r}')
        await pg.click('#hrTest');await pg.wait_for_timeout(100);r=await pg.evaluate("()=>[$('#hrCard .hrn').textContent,$('#hrCard .hrs').textContent]");chk(r==['132','Zone 3 · mittel'],f'Test in den Einstellungen {r}')
        await pg.evaluate("$('#hrCard').scrollIntoView({block:'center'})");await pg.screenshot(path=_SHOTS+'einst.png')
        await pg.evaluate("()=>{__L.log=[];go('home')}");await pg.wait_for_timeout(1200);chk(await L("L.log.some(x=>x[0]==='hrStop')"),'Einstellungen verlassen: Test trennt')
        await pg.evaluate("()=>{__L.log=[];startSession('A')}");await pg.wait_for_timeout(80)
        r=await pg.evaluate("()=>[__L.log[0][0],__L.log[0][1]==='t'+S.session.start,$('#trainInner .hrbig .hrn').textContent,$('#trainInner .hrz i.on').textContent]");chk(r==['hrStart',True,'132','3'],f'Trainingsstart verbindet, Aufwärmen groß mit Zonen {r}')
        for patch,txt in(("{nc:true}",'kein Hautkontakt'),("{nc:false,age:60000}",'warte auf Puls'),("{st:'wait'}",'verbinde neu …'),("{st:'bt'}",'Bluetooth ist aus'),("{st:'perm'}",'Bluetooth nicht erlaubt')):
            r=await pg.evaluate("(p)=>{Object.assign(__L.hr,eval('('+p+')'));hrTick();return[$('#trainInner .hrn').textContent,$('#trainInner .hrs').textContent]}",patch);chk(r==['–',txt],f'Zustand: {txt}')
        await pg.evaluate("()=>{Object.assign(__L.hr,{st:'on',age:200,bpm:151,nc:false});hrTick();S.session.phase='work';save();renderTrain()}")
        r=await pg.evaluate("()=>[$('#trainInner .hrmini').textContent,!!$('#trainInner .hrbig')]");chk(r==['♥ 151',False],f'Satz-Bildschirm: klein neben der Uhr {r}')
        await pg.evaluate("()=>{const ss=S.session;ss.log[0].sets[0].done=true;ss.si=1;startRest(90,false)}");chk(await pg.inner_text('#restInner .hrmini')=='♥ 151','Pause: klein')
        await pg.evaluate("()=>{endRest();const ss=S.session;const i=ss.items.findIndex(x=>CAT[x.ex]==='cardio');ss.ei=i>=0?i:0;if(i<0)ss.items[0].ex=ss.log[0].ex='run';ss.si=0;renderTrain()}");chk(await pg.is_visible('#trainInner .hrbig'),'Laufband/Ausdauer: groß')
        r=await pg.evaluate("()=>{__L.log=[];closeTrain();const a=__L.log.map(x=>x[0]);const t=HR.t;openTrain();return[a,t,__L.log[__L.log.length-1][0]]}");chk(r[0].count('hrStop')==1 and 'hrClear' not in r[0] and r[1] is None and r[2]=='hrStart',f'unterbrochen: getrennt, Aufzeichnung bleibt; fortsetzen verbindet {r}')
        r=await pg.evaluate("()=>{__L.log=[];S.session=null;save();closeTrain();return __L.log.map(x=>x[0]).filter(x=>x!=='hrStatus')}");chk(r==['hrStop','hrClear'],f'verworfen: Aufzeichnung gelöscht {r}')
        await pg.evaluate("(f)=>{__L.fin=f;__L.log=[]}",FIN);await train('C');await pg.wait_for_timeout(1700)
        r=await pg.evaluate("()=>{const h=S.history[S.history.length-1];const s=JSON.parse(localStorage.getItem(KEY)).history.pop();return[h.hr.q,h.hr.a,h.hr.m,h.hr.z,h.hr.p.length,!!s.hr,__L.log.filter(x=>x[0]==='hcPulse'&&x[1]===h.date).length,__L.log.map(x=>x[0]).includes('hrStop')]}")
        chk(r==['ble',128,164,[600,900,900,500,100],240,True,0,True],f'Live-Puls gespeichert, Health Connect nicht zusätzlich gefragt {r}')
        await pg.evaluate("(f)=>{__L.fin={...f,s:30,n:20};__L.puAll=null}",FIN);await train('A');await pg.wait_for_timeout(1700)
        r=await pg.evaluate("()=>{const h=S.history[S.history.length-1];return[h.hr||null,__L.log.some(x=>x[0]==='hcPulse'&&x[1]===h.date)]}");chk(r==[None,True],f'nur 30 s Live-Werte: Health Connect übernimmt {r}')
        # App auf dem Abschluss-Bildschirm neu gestartet: keine laufende Verbindung, die Aufzeichnung kommt trotzdem dazu
        await pg.evaluate("()=>{startSession('B');const ss=S.session;ss.start=Date.now()-36e5;ss.phase='done';for(const l of ss.log)for(const s of l.sets){s.done=true;s.at=Date.now()-6e5}save()}");await reload(pg)
        await pg.evaluate("(f)=>{__L.fin=f;__L.log=[];openTrain()}",FIN);await pg.click('#saveS');await pg.wait_for_timeout(100)
        r=await pg.evaluate("()=>{const h=S.history.pop();save();__L.fin=null;return[h.hr&&h.hr.q,__L.log.some(x=>x[0]==='hrStart'),__L.log.some(x=>x[0]==='hrFinish')]}");chk(r==['ble',False,True],f'Neustart vor dem Speichern: Live-Puls bleibt erhalten {r}')
        await pg.evaluate("()=>openHist(S.history.length-2)");await pg.wait_for_timeout(80);t=await pg.inner_text('#hHr');chk('128' in t and '164' in t and 'zone 5' in t.lower() and 'keine medizinische' in t and await pg.is_visible('#hHr svg'),'Trainingsdetails: Ø, max, Zonen, Verlauf')
        r=await pg.evaluate(MEAS,'#hHr');chk(r==[],f'Details: Maße {r}');await pg.evaluate("$('#hHr').scrollIntoView()");await pg.screenshot(path=_SHOTS+'details.png');await pg.evaluate("closeSheet()")
        # Kampf
        await pg.evaluate("(f)=>{__L.fin=f;__L.log=[];kfStart({quick:true})}",FIN);await pg.wait_for_timeout(100);r=await pg.evaluate("()=>[!!$('#fightInner .hrbig'),__L.log.find(x=>x[0]==='hrStart')[1]==='k'+S.frun.start]");chk(r==[True,True],f'Kampf: groß, eigene Aufzeichnung {r}')
        await pg.screenshot(path=_SHOTS+'kampf.png')
        r=await pg.evaluate("()=>{S.frun.start-=12e5;S.frun.i=3;kfFinish(true);const l=S.fight.log[S.fight.log.length-1];const x=[l.hr&&l.hr.a,__L.log.some(x=>x[0]==='hrClear'),kfNorm(JSON.parse(JSON.stringify(S.fight))).log.some(l=>l.hr)];S.frun=null;save();kfClose();return[...x,kfHistView().includes('Puls beim Kämpfen')]}");chk(r==[128,True,True,True],f'Kampf gespeichert, übersteht die Prüfung beim Backup {r}')
        # Export
        r=await pg.evaluate("""()=>{const f=expFile('all','json');const d=JSON.parse(f.text);const t=d.trainings.filter(x=>x.puls);const c=expFile('all','csv').text.split('\\r\\n');const n=c.map(l=>(l.replace(/"[^"]*"/g,'').match(/,/g)||[]).length);
          return[t.length,t[t.length-1].puls.quelle,t[t.length-1].puls.sekundenJeZone.length,t[t.length-1].puls.verlauf.length,d.kampf.some(k=>k.puls),d.tage.some(x=>x.schlafBandMin),c[0].endsWith('Puls Ø,Puls max'),new Set(n.slice(0,-1)).size,c.some(l=>l.endsWith(',164'))]}""")
        chk(r[0]>=2 and r[1]=='Pulsmesser live' and r[2]==5 and r[3]==120 and r[4] and r[6] and r[7]==1 and r[8],f'Export JSON und CSV mit Puls, alle Zeilen gleich breit {r}')
        # ---------- 7) Migration/Backup ----------
        await pg.evaluate("(f)=>{const d=dlyDraft(todayKey());d.slB=eval(f)(431);d.sl=7;d.slT=false;d.en=4;d.mk=1;dlySave(d)}",SLEEP);a=await pg.evaluate("localStorage.getItem(KEY)");await reload(pg);bb=await pg.evaluate("localStorage.getItem(KEY)");A,B=json.loads(a),json.loads(bb);chk(A==B,f'zweiter Start ändert nichts {[(k,str(A.get(k))[:200],str(B.get(k))[:200]) for k in {*A,*B} if A.get(k)!=B.get(k)]}')
        r=await pg.evaluate("()=>{const t=backupText();const s=parseBackup(t).st;const q=x=>JSON.stringify(x);return[q(s.link)===q(S.link),q(s.history.map(h=>h.hr))===q(S.history.map(h=>h.hr)),s.daily.days[todayKey()].slb.m,s.fight.log.some(l=>l.hr)]}");chk(r==[True,True,431,True],f'Backup hin und zurück {r}')
        r=await pg.evaluate("""()=>{const d=JSON.parse(backupText());d.state.link={v:7,hc:'ja',mx:900,age:43.5,foo:1};d.state.history[0].hr={a:'x'};d.state.history[1].hr={a:120,m:150,n:5,s:9,z:[1,2],p:[1,2,3],x:180};d.state.daily.days[todayKey()].slb={m:-3,p:2};const s=parseBackup(JSON.stringify(d)).st;return[s.link||null,'hr' in s.history[0],s.history[1].hr,'slb' in s.daily.days[todayKey()]]}""")
        chk(r==[None,False,{'q':'hc','a':120,'m':150,'n':5,'s':9},False],f'kaputte Felder fallen weg {r}')
        bk=await pg.evaluate("backupText()");c9=await b.new_context(viewport={'width':360,'height':780},locale='de-DE',timezone_id='Europe/Berlin');p9=await c9.new_page();e9=[];p9.on('pageerror',lambda e:e9.append(str(e)));await p9.goto(U29);await p9.wait_for_timeout(500)
        n=await pg.evaluate("S.history.length")
        async with p9.expect_navigation():await p9.evaluate("(t)=>applyBackup(parseBackup(t).st)",bk)
        await p9.wait_for_timeout(700);r=await p9.evaluate("()=>{for(const t of['hist','set','home'])go(t);openHist(S.history.length-1);closeSheet();return[APP_VER,S.history.length,S.daily.days[todayKey()].sl]}");chk(r==['3.29',n,7] and not e9,f'3.29 liest das neue Backup ohne Fehler {r} {e9}');await c9.close()
        full=await pg.evaluate("localStorage.getItem(KEY)");await cx.close()
        # ---------- 8) Größen ----------
        for w,h in((360,640),(360,780),(412,915)):
            c,pg=await ctx(w,h);await pg.evaluate("()=>{Object.assign(__L.hr,{paired:true,perm:true,name:'Xiaomi Smart Band 10 Pro'});Object.assign(__L.hc,{sleep:true,hr:true});__L.bk={set:true,name:'Homegym-Sicherung',last:Date.now(),check:'',err:'dir'}}");await put(pg,json.loads(full));T=f'{w}×{h}: '
            await pg.evaluate("()=>{delete S.daily.days[todayKey()];DLY_DRAFT=null;coStore();for(const k in co().w)co().w[k].r=true;go('home');window.hgLink('sleep',{m:403,s:Date.now()-3e7,e:Date.now()-5e6,np:25,d:todayKey()})}");r=await pg.evaluate(MEAS,'#dlyCard,#abHint');chk(r==[],T+f'Morgen-Check und Hinweis {r}')
            await pg.evaluate("go('set');setOpenAll()");r=await pg.evaluate(MEAS,'#abBox,#hcCard,#hrCard');chk(r==[],T+f'Einstellungen {r}')
            await pg.evaluate("startSession('A')");await pg.wait_for_timeout(200);r=await pg.evaluate(MEAS,'#trainInner .hrbig,#trainInner .tbar');v=await pg.evaluate("()=>{const a=$('#trainInner .hrbig').getBoundingClientRect(),n=$('#wNext');n.scrollIntoView({block:'end'});const x=n.getBoundingClientRect();return[Math.round(a.height),x.bottom<=innerHeight+1]}");chk(r==[] and v[0]<=70 and v[1],T+f'Aufwärmen {r} {v}');await pg.screenshot(path=_SHOTS+f'warm_{w}x{h}.png')
            a=await pg.evaluate("()=>{const ss=S.session;ss.phase='work';save();renderTrain();const y=$('#doneSet').getBoundingClientRect(),t=$('#trainInner .tbar').getBoundingClientRect();return[Math.round(y.top),Math.round(t.height)]}");r=await pg.evaluate(MEAS,'#trainInner .tbar');await pg.wait_for_timeout(150);await pg.screenshot(path=_SHOTS+f'satz_{w}x{h}.png')
            o=await pg.evaluate("()=>{const m=$('.hrmini');m.remove();$('#clock').classList.remove('hron');return[Math.round($('#doneSet').getBoundingClientRect().top),Math.round($('#trainInner .tbar').getBoundingClientRect().height)]}");chk(r==[] and a==o,T+f'Satz-Bildschirm verschiebt sich durch den Puls nicht {a} {o} {r}')
            await pg.evaluate("()=>{const ss=S.session;ss.log[0].sets[0].done=true;ss.si=1;startRest(90,false)}");r=await pg.evaluate(MEAS,'#restInner .tbar');await pg.screenshot(path=_SHOTS+f'pause_{w}x{h}.png');chk(r==[],T+f'Pause {r}')
            await pg.evaluate("()=>{endRest();S.session=null;save();closeTrain();kfStart({quick:true});S.frun.ph='work';kfRender()}");await pg.wait_for_timeout(200);r=await pg.evaluate(MEAS,'#fightInner .hrbig');v=await pg.evaluate("()=>{const n=$('#kfN');n.scrollIntoView({block:'end'});return n.getBoundingClientRect().bottom<=innerHeight+1}");chk(r==[] and v,T+f'Kampf {r}');await pg.screenshot(path=_SHOTS+f'kampf_{w}x{h}.png');await c.close()
        chk(not errs,f'keine Fehler in der Konsole {errs[:4]}');await b.close()
try:
    java();quell();asyncio.run(main())
except Exception as e:
    import traceback;traceback.print_exc();fails.append('Abbruch');print('FAIL Abbruch '+str(e)[:300])
finally:
    for s in srv:s.terminate()
print('ALL OK' if not fails else 'FAILS: '+str(len(fails)));sys.exit(1 if fails else 0)
