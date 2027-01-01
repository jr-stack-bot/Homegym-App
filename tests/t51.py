# Homegym 3.28 @ Joschy – t51: Widget-Datenaustausch (Bridge-Mock), leichte Woche bei Bedarf, Kraftziele, Monatsbericht als Bild,
# 3.34: die Einstellungen sind in Gruppen eingeklappt – der Test klappt sie vorher auf (setOpenAll, wie „Alle aufklappen“); geprüft wird dasselbe wie vorher.
# Fortschrittsfotos privat, Abend-Hinweis (späte Trainings ↔ Schlaf), Kalender-Export (ICS), Technikbruch-Zeile, Migration/Backup.
# 0) Version 3.38 / versionCode 53, Backup-Format 5
# 1) D1 Widget: Stand an Android (Datum, Gläser, Ziel, Ampel, nächste Einheit, ack), Tipps aus dem Widget genau einmal übernommen
#    (zweimal holen, Neustart, Kennung neu, anderer Tag, Obergrenze 30), offene Entwürfe (Startseite, Blatt) zählen nicht doppelt,
#    wg gehört zum Gerät (nicht in der Backup-Datei, bleibt beim Einspielen), Push nach Änderungen; nativ: Whitelist, nicht exportierter Tipp-Empfänger
# 2) D2 Vorschlag leichte Woche (3 rote Tage / 2× hart & Ziel verfehlt), annehmen/ablehnen, nicht in Block 3/4 und nicht direkt nach leichten Einheiten
# 3) D3 Kraftziele: setzen (Blatt), Verlauf je Woche (Epley), Prognose, Karte in Kraft/Bericht/Einstellungen, tolerant
# 4) D4 Monatsbericht als PNG (1080 px, „@ Joschy“, Teilen über die Brücke)
# 5) D5 Fotos: verkleinert (1600 px), Vergleich, Löschen, nie in Backup/Export/S, nativer Weg über die Brücke, Hinweis sichtbar; nativ ohne CAMERA-Berechtigung
# 6) D6 späte Trainings ↔ Schlaf mit n und „noch unsicher“ (Alltag + Zusammenhänge + Export)
# 7) D7 ICS: gültig (CRLF, ≤ 75 Oktette je Zeile, VTIMEZONE Europe/Berlin, eindeutige UIDs), Rotation, Dauer 60/62 min, Einstellungen, Teilen
# 8) Abnahme 3.27: Technikbruch-Text, Zeile verdeckt die Figur höchstens 20 % (360×640, 360×780, 412×800), Schrift ≥ 12 px
# 9) Migration idempotent, 3.26-/3.27-Backups lesbar, 3.27 liest ein 3.28-Backup ohne Absturz; neue Karten ohne Schrift < 12 px bei 3 Größen
# Aufruf: python3 -I tests/t51.py  (HOMEGYM_OUT = Ordner mit index.html, Standard out/)
import os as _os
_REPO=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_OUTDIR=_os.environ.get('HOMEGYM_OUT',_os.path.join(_REPO,'out'))
_SHOTS=_os.environ.get('HOMEGYM_SHOTS','/tmp/homegym-shots-t51/');_os.makedirs(_SHOTS,exist_ok=True)
import asyncio,subprocess,time,sys,json,re,zipfile,tempfile,base64,struct
from playwright.async_api import async_playwright
_V=tempfile.mkdtemp(prefix='hg-t51-')
for v in ['3.26','3.27']:
    d=_os.path.join(_V,v);_os.makedirs(d)
    with zipfile.ZipFile(_os.path.join(_REPO,'releases',f'Homegym-{v}.apk')) as z:open(_os.path.join(d,'index.html'),'wb').write(z.read('assets/index.html'))
srv=subprocess.Popen([sys.executable,'-m','http.server','8941','-d',_OUTDIR],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
srv2=subprocess.Popen([sys.executable,'-m','http.server','8942','-d',_V],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
U='http://127.0.0.1:8941/index.html?nosplash=1';U26='http://127.0.0.1:8942/3.26/index.html?nosplash=1';U27='http://127.0.0.1:8942/3.27/index.html?nosplash=1'
DATA=open(_os.path.join(_REPO,'tests','t51_data.js'),encoding='utf-8').read()
fails=[]
def chk(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg);(None if c else fails.append(msg))
# Android-Brücke als Attrappe: Widget-Warteliste, Teilen, Fotos (nur Aufrufe protokolliert)
MOCK="""(()=>{const W={e:'ab12cd',ev:[],push:[],share:[],ph:[],take:[]};window.__wg=W;
 window.Android={widgetPull:()=>JSON.stringify({e:W.e,ev:W.ev}),widgetPush:(j)=>{W.push.push(JSON.parse(j))},
  shareFile:(t,n,m)=>{W.share.push({t,n,m});return true},shareFileB64:(b,n,m)=>{W.share.push({b:b.length,n,m,head:b.slice(0,12)});return true},saveFile:()=>{},
  photoTake:(s)=>{W.take.push(s)},photoList:()=>JSON.stringify(W.ph),photoGet:(id,max)=>W.ph.some(p=>p.id===id)?'data:image/gif;base64,R0lGODlhAQABAAAAACw=':'',photoDelete:(id)=>{const n=W.ph.length;W.ph=W.ph.filter(p=>p.id!==id);return W.ph.length<n},
  setReminder:()=>'{}',reminderStatus:()=>'{}',trainingState:()=>{},isVisible:()=>true,setVolKey:()=>{},setSystemBars:()=>{},vibrate:()=>{},speak:()=>{}}})()"""
async def put(pg,st):
    async with pg.expect_navigation():await pg.evaluate("(st)=>{window.__hgLock=true;localStorage.setItem(KEY,JSON.stringify(st));location.reload()}",st)
    await pg.wait_for_timeout(550)
SMALL="""(sel)=>{const bad=[];for(const root of document.querySelectorAll(sel))for(const e of root.querySelectorAll('*')){if(!e.childNodes.length)continue;const own=[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim());if(!own)continue;
  const r=e.getBoundingClientRect();if(!r.width)continue;const fs=parseFloat(getComputedStyle(e).fontSize);if(fs<12)bad.push((e.id||e.className||e.tagName)+':'+fs)}return bad}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();ctx=await b.new_context(viewport={'width':360,'height':780},locale='de-DE',timezone_id='Europe/Berlin');await ctx.add_init_script(MOCK);pg=await ctx.new_page()
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        await pg.goto(U);await pg.wait_for_timeout(500)
        # ---------- 0) Version ----------
        v=await pg.evaluate("[APP_VER,typeof APP_VER,BK_VER]");yml=open(_os.path.join(_REPO,'android','apktool.yml'),encoding='utf-8').read()
        chk(v==['3.38','string',5] and "versionCode: '53'" in yml and "versionName: '3.38'" in yml,f'Version 3.38 (Text), versionCode 53, Backup-Format 5 {v}')
        # ---------- 9a) Migration ----------
        st=await pg.evaluate(DATA,{})
        await put(pg,st)
        r=await pg.evaluate("JSON.parse(localStorage.getItem(KEY)).plus")
        chk(r=={'v':1,'goals':{},'d2':{},'cal':{'days':None,'t':'17:30','wk':4},'wg':{'e':'ab12cd','s':0}},f'alter Stand ohne Feld: S.plus mit Standardwerten, Widget-Kennung übernommen {r}')
        raw1=await pg.evaluate("localStorage.getItem(KEY)")
        async with pg.expect_navigation():await pg.evaluate("location.reload()")
        await pg.wait_for_timeout(500);raw2=await pg.evaluate("localStorage.getItem(KEY)")
        chk(json.loads(raw1)==json.loads(raw2),'Migration idempotent (zweiter Start ändert nichts)')
        r=await pg.evaluate("""()=>plusNorm({v:9,goals:{bench:90.3,squat:'x',ohp:10,deadlift:600,foo:3},d2:{no:'2026-02-30',yes:'2026-12-01'},cal:{days:[5,1,1,9,'3'],t:'25:00',wk:7},wg:{e:'XYZ',s:-1}})""")
        chk(r=={'v':1,'goals':{'bench':90.5},'d2':{'yes':'2026-12-01'},'cal':{'days':[1,5],'t':'17:30','wk':4}},f'plusNorm: kaputte Werte fallen weg bzw. Standard {r}')
        # ---------- 1) D1 Widget ----------
        await pg.evaluate("()=>{window.__wg.push=[];go('home');hgWidgetSync()}");await pg.wait_for_timeout(200)
        r=await pg.evaluate("()=>{const w=window.__wg.push;return w[w.length-1]}")
        chk(r and r['d']==await pg.evaluate("todayKey()") and r['amp']=='n' and r['goal']==10 and r['goal0']==10 and r['next'].startswith('Nächste: A · Pause-Bankdrücken') and 'Block 2 von 4' in r['sub'] and r['e']=='ab12cd' and r['ack']==0,f'Push an das Widget: Datum, Gläser, Ziel, Ampel, nächste Einheit, Kennung/ack {r}')
        await pg.evaluate("()=>{const t=todayKey();window.__wg.ev=[{s:1,d:t,n:1},{s:2,d:t,n:1}];window.__wg.push=[]}")
        n=await pg.evaluate("hgWidgetSync()")
        r=await pg.evaluate("()=>({wa:(S.daily.days[todayKey()]||{}).wa,wg:S.plus.wg,ack:window.__wg.push[window.__wg.push.length-1].ack,pwa:window.__wg.push[window.__wg.push.length-1].wa,saved:JSON.parse(localStorage.getItem(KEY)).plus.wg})")
        chk(n==2 and r['wa']==2 and r['wg']=={'e':'ab12cd','s':2} and r['ack']==2 and r['pwa']==2 and r['saved']==r['wg'],f'2 Tipps aus dem Widget übernommen, gespeichert, bestätigt (ack 2) {r}')
        n2=await pg.evaluate("hgWidgetSync()")
        chk(n2==0 and await pg.evaluate("S.daily.days[todayKey()].wa")==2,'noch nicht gelöschte Tipps (gleiche Nummern) zählen nicht doppelt')
        async with pg.expect_navigation():await pg.evaluate("location.reload()")
        await pg.wait_for_timeout(600)
        chk(await pg.evaluate("S.daily.days[todayKey()].wa")==2,'Neustart (App holt beim Start die Warteliste) – kein doppeltes Zählen')
        await pg.evaluate("()=>{const y=dkShift(todayKey(),-1);window.__wg.ev.push({s:3,d:y,n:1})}")
        r=await pg.evaluate("()=>{const y=dkShift(todayKey(),-1);const a=S.daily.days[y].wa;const n=hgWidgetSync();return[n,S.daily.days[y].wa-a,S.daily.days[todayKey()].wa,S.plus.wg.s]}")
        chk(r==[1,1,2,3],f'Tipp kurz vor Mitternacht zählt für seinen Tag (gestern), nicht für heute {r}')
        r=await pg.evaluate("()=>{window.__wg.e='ffee01';window.__wg.ev=[{s:1,d:todayKey(),n:1}];const n=hgWidgetSync();return[n,S.daily.days[todayKey()].wa,S.plus.wg]}")
        chk(r==[1,3,{'e':'ffee01','s':1}],f'neue Warteliste (Kennung neu, z. B. nach Datenlöschung im Widget): Nummer 1 wird wieder übernommen {r}')
        r=await pg.evaluate("()=>{const t=todayKey();S.daily.days[t].wa=29;window.__wg.ev=[{s:2,d:t,n:1},{s:3,d:t,n:1},{s:4,d:'kaputt',n:1},{s:5,d:t,n:99}];const n=hgWidgetSync();return[n,S.daily.days[t].wa,S.plus.wg.s]}")
        chk(r==[1,30,3],f'Obergrenze 30 Gläser, kaputte Einträge werden ignoriert {r}')
        # Entwurf Startseite: Check noch offen, Gläser im Formular, dann Tipp im Widget
        await pg.evaluate("()=>{const t=todayKey();delete S.daily.days[t];window.__wg.ev=[];save();DLY_DRAFT=null;go('home')}");await pg.wait_for_timeout(200)
        await pg.click('#dMore summary');await pg.click('[data-dwa="3"]');await pg.wait_for_timeout(80)
        await pg.evaluate("()=>{window.__wg.ev=[{s:4,d:todayKey(),n:1}];hgWidgetSync()}");await pg.wait_for_timeout(150)
        r=await pg.evaluate("()=>[DLY_DRAFT.wa,(S.daily.days[todayKey()]||{}).wa,$('#dWaTxt').textContent]")
        await pg.click('[data-den="4"]');await pg.click('[data-dmk="2"]');await pg.click('#dSave');await pg.wait_for_timeout(150)
        r2=await pg.evaluate("S.daily.days[todayKey()].wa")
        chk(r[0]==4 and r[1]==1 and '4 / ' in r[2] and r2==4,f'offener Morgen-Check: Glas aus dem Widget kommt im Formular an, Speichern zählt nicht doppelt {r} → {r2}')
        r=await pg.evaluate("()=>{openCheck(todayKey());window.__wg.ev=[{s:5,d:todayKey(),n:2}];hgWidgetSync();return $('#dlySheet #dWaTxt').textContent}")
        await pg.click('#dlySheet #dSave');await pg.wait_for_timeout(150)
        r2=await pg.evaluate("[S.daily.days[todayKey()].wa,$('#sheetBg').hidden]")
        chk('6 / ' in r and r2==[6,True],f'Check-Blatt offen: Blatt zeigt die neuen Gläser, Speichern übernimmt sie genau einmal {r} {r2}')
        # Glas in der App → Push (verzögert) mit neuem Stand
        await pg.evaluate("()=>{window.__wg.push=[];go('home')}");await pg.wait_for_timeout(500);await pg.evaluate("window.__wg.push=[]")
        await pg.click('[data-hwa="7"]');await pg.wait_for_timeout(700)
        r=await pg.evaluate("()=>window.__wg.push.map(x=>x.wa)")
        chk(r and r[-1]==7,f'Glas in der App abgehakt → Widget bekommt den neuen Stand {r}')
        # Backup: wg gehört zum Gerät
        r=await pg.evaluate("()=>{const t=backupText();const d=JSON.parse(t);const pb=parseBackup(t);return{inFile:'wg' in (d.state.plus||{}),parsed:'wg' in pb.st.plus}}")
        chk(r=={'inFile':False,'parsed':False},f'Backup-Datei ohne Widget-Nummer {r}')
        bk=await pg.evaluate("backupText()")
        await pg.evaluate("()=>{S.plus.wg={e:'ab12cd',s:9};save()}")  # Attrappe: nach dem Neuladen ist die Kennung wieder ab12cd
        async with pg.expect_navigation():await pg.evaluate("(t)=>applyBackup(parseBackup(t).st)",bk)
        await pg.wait_for_timeout(700)
        chk(await pg.evaluate("S.plus.wg")=={'e':'ab12cd','s':9},'Backup einspielen: Widget-Nummer des Geräts bleibt (kein doppeltes Zählen)')
        J=lambda f:open(_os.path.join(_REPO,'java','de','joschy','homegym',f),encoding='utf-8').read()
        wp,wa_,br,bd,ma,ep,ph=J('WidgetProvider.java'),J('WidgetAction.java'),J('BootReceiver.java'),J('Bridge.java'),J('MainActivity.java'),J('ExportProvider.java'),J('Photos.java')
        man=open(_os.path.join(_REPO,'android','AndroidManifest.xml'),encoding='utf-8').read()
        lay=open(_os.path.join(_REPO,'android','res','layout','widget.xml'),encoding='utf-8').read();strs=open(_os.path.join(_REPO,'android','res','values','strings.xml'),encoding='utf-8').read()
        info=open(_os.path.join(_REPO,'android','res','xml','widget_info.xml'),encoding='utf-8').read()
        chk(re.search(r'WidgetAction" android:exported="false"',man) and re.search(r'WidgetProvider" android:exported="true"',man) and man.count('APPWIDGET_UPDATE')==1 and man.count('uses-permission')==12 and 'INTERNET' not in man and 'CAMERA' not in man,
            'Manifest: Widget-Empfänger nur mit APPWIDGET_UPDATE, Tipp-Empfänger nicht exportiert, keine neue Berechtigung (auch keine Kamera), kein Netzwerk')
        noext=all(x not in s for s in (wp,wa_) for x in ('getExtras','getStringExtra','getIntExtra','getIntArrayExtra','super.onReceive'))
        chk('allowed(i.getAction())' in wp and 'allowed(i.getAction())' in wa_ and 'default:' in wp and noext and wp.count('FLAG_IMMUTABLE')>=3 and 'scheduleMidnight' in br and 'refreshAll' in br and '@ Joschy' in wp and '@ Joschy' in wa_,
            'Nativ: Whitelist der Aktionen (wie C6), keine Extras, PendingIntents unveränderlich, Mitternacht und Neustart zeichnen neu, „@ Joschy“')
        chk('e.optLong("s", 0) > ack' in wp and 'commit()' in wp and 'synchronized (LOCK)' in wp and 'widgetPull' in bd and 'widgetPush' in bd and 'hgWidgetSync' in wa_,'Nativ: Warteliste mit Nummern, synchron geschrieben, erst nach Bestätigung gelöscht, App offen → sofort übernehmen')
        chk('+1 Glas' in lay and 'wg_prog' in lay and '@ Joschy' in strs and 'android:description="@string/wg_desc"' in info and 'updatePeriodMillis="0"' in info and _os.path.isfile(_os.path.join(_REPO,'android','res','drawable-nodpi','wg_preview.png')),'Widget-Layout (+1 Glas, Fortschritt), Beschreibung mit „@ Joschy“, Vorschaubild')
        # ---------- 2) D2 ----------
        st=await pg.evaluate(DATA,{'red':3});await put(pg,st)
        r=await pg.evaluate("()=>{const I=d2Info();return{show:I.show,red:I.red.length,hard:I.hard.length,card:!!$('#d2Card'),after:$('#d2Card')&&$('#d2Card').previousElementSibling.id,txt:$('#d2Card')?$('#d2Card').innerText:''}}")
        chk(r['show'] and r['red']==3 and r['card'] and r['after']=='nextCard' and '3 rote Ampel-Tage' in r['txt'] and 'Du entscheidest'.upper() in r['txt'].upper(),f'3 rote Tage in 7 Tagen: Vorschlag direkt unter der nächsten Einheit, Joschy entscheidet {r}')
        await pg.screenshot(path=_SHOTS+'t51_d2.png')
        await pg.click('#d2Yes');await pg.wait_for_timeout(150)
        r=await pg.evaluate("()=>[S.settings.deload,S.prog.dlLeft,S.plus.d2.yes===todayKey(),!!$('#d2Card'),d2Info().block]")
        chk(r==[True,3,True,False,'Entlastung läuft schon'],f'Annehmen: Entlastung für 3 Einheiten (60 %), Vorschlag verschwindet {r}')
        await put(pg,st);await pg.click('#d2No');await pg.wait_for_timeout(150)
        r=await pg.evaluate("()=>[S.settings.deload,S.plus.d2.no===todayKey(),!!$('#d2Card'),d2Info(Date.now()+6*864e5).block,d2Info(Date.now()+7*864e5).block]")
        chk(r[:3]==[False,True,False] and r[3]=='abgelehnt' and r[4]!='abgelehnt',f'Ablehnen: normal weiter, Vorschlag ruht 7 Tage {r}')
        st2=await pg.evaluate(DATA,{'hard':2});await put(pg,st2)
        r=await pg.evaluate("()=>{const I=d2Info();return[I.show,I.red.length,I.hard.length,I.why]}")
        chk(r[0] and r[2]>=2 and 'hart & Ziel verfehlt' in r[3][0],f'2 Einheiten hart & Ziel verfehlt: Vorschlag {r}')
        r=await pg.evaluate("""()=>{const o={};S.prog.block=3;o.b3=d2Info().block;S.prog.block=4;o.b4=d2Info().block;S.prog.block=2;
          S.history.push({date:new Date(Date.now()-2*864e5).toISOString(),plan:'A',day:'A',week:4,dur:3000,unit:true,deload:true,log:[{ex:'bench',sets:[{w:50,r:8,done:true}]}]});o.after=d2Info().block;S.history.pop();
          S.settings.autoDeload=false;S.prog.block=3;o.off=d2Info().show;S.settings.autoDeload=true;S.prog.block=2;
          const h=S.history.find(x=>x.log[0].eff==='hard');const z=h.log[0].z;h.log[0].z=[3,4];o.metZ=d2Info().hard.length;h.log[0].z=z;return o}""")
        chk(r['b3']=='Block 4 (leicht) kommt als Nächstes' and r['b4']=='Block 4 ist schon leicht' and r['after']=='gerade erst leicht trainiert' and r['off'] is True and r['metZ']==1,f'nicht direkt vor/nach Block 4 und nicht nach leichten Einheiten; hart mit erreichtem Ziel zählt nicht {r}')
        # ---------- 3) D3 ----------
        st=await pg.evaluate(DATA,{});await put(pg,st)
        await pg.evaluate("()=>{go('hist');HSUB='kraft';renderHist()}");await pg.wait_for_timeout(300)
        chk(await pg.evaluate("!!$('#goalCard')&&[...$('#hsub').children].indexOf($('#goalCard'))<=[...$('#hsub').children].indexOf($('#rmCard'))+2"),'Kraft: Karte „Kraftziele“ unter der Maximalkraft (nach dem Griffkraft-Block, t32)')
        await pg.click('#goalBtn');await pg.wait_for_timeout(150);await pg.click('[data-gon="bench"]');await pg.wait_for_timeout(80)
        sug=await pg.evaluate("S.plus.goals.bench===undefined&&+document.querySelector('#gv_bench').textContent.replace(',','.').replace(/[^0-9.]/g,'')")
        await pg.click('[data-gs="bench"][data-d="1"]');await pg.click('[data-gon="squat"]');await pg.click('#goalSave');await pg.wait_for_timeout(300)
        r=await pg.evaluate("()=>{const I=goalInfo('bench');return{g:S.plus.goals,cur:I.cur,slope:I.slope,eta:I.eta,n:I.pts.length,card:$('#goalCard').innerText,chart:!!$('#goalChart')&&$('#goalChart').width>0,saved:JSON.parse(localStorage.getItem(KEY)).plus.goals}}")
        chk(r['g']['bench']==sug+2.5 and r['g']['squat']>0 and r['saved']==r['g'] and r['n']>=7,f'Ziele setzen im Blatt (Vorschlag ≈ +10 %, Schritte 2,5 kg), gespeichert {r["g"]} Vorschlag {sug}')
        chk(r['cur']>0 and r['slope']>0.1 and r['eta'] and 'Prognose: etwa' in r['card'] and 'Kraftziele'.upper() in r['card'].upper() and r['chart'],f'Verlauf je Woche (Epley), Prognose mit Datum, Diagramm mit Ziel {r["cur"]} {r["slope"]}')
        r=await pg.evaluate("""()=>{const o={};const H=S.history;S.history=H.filter(h=>h.plan!=='A').concat([{date:new Date(Date.now()-3*864e5).toISOString(),plan:'A',day:'A',week:1,dur:3000,log:[{ex:'bench',sets:[{w:80,r:5,done:true}]}]}]);
          o.few=goalInfo('bench').why;S.history=H;S.plus.goals.bench=50;o.done=goalInfo('bench').why;S.plus.goals.bench=90;
          S.history.push({date:new Date().toISOString(),plan:'A',day:'A',week:4,dur:3000,deload:true,log:[{ex:'bench',sets:[{w:200,r:5,done:true}]}]});o.dl=goalInfo('bench').cur<200;S.history.pop();return o}""")
        chk('ab 3 Trainingswochen' in r['few'] and r['done']=='Ziel erreicht.' and r['dl'],f'zu wenig Wochen → keine Prognose, Ziel erreicht, leichte Woche zählt nicht {r}')
        await pg.evaluate("()=>{HSUB='bericht';renderHist();if($('#repEmpty')){const d=new Date();repM=new Date(d.getFullYear(),d.getMonth()-1,1).getTime();renderHist()}}");await pg.wait_for_timeout(300)  # am Monatsanfang: Vormonat
        r=await pg.evaluate("()=>[!!$('#repGoals'),$('#repGoals')?$('#repGoals').innerText:'',!!$('#repShareBtn')]")
        chk(r[0] and 'Bankdrücken' in r[1] and r[2],f'Bericht: Abschnitt Kraftziele und „Als Bild teilen“ {r[1][:80]}')
        await pg.evaluate("go('set');setOpenAll()");await pg.wait_for_timeout(300)
        chk('Bankdrücken' in await pg.evaluate("$('#goalSetTxt').textContent"),'Einstellungen: Karte Kraftziele')
        # ---------- 4) D4 ----------
        await pg.evaluate("()=>{window.__ft=[];const f=CanvasRenderingContext2D.prototype.fillText;CanvasRenderingContext2D.prototype.fillText=function(t,...a){window.__ft.push(String(t));return f.call(this,t,...a)}}")
        r=await pg.evaluate("()=>{const r=repPng(mkey(Date.now()));return{w:r.w,h:r.h,name:r.name,head:r.url.slice(0,22),txt:window.__ft.join('|')}}")
        chk(r['w']==1080 and r['h']>1500 and re.match(r'homegym-bericht-\d{4}-\d{2}\.png',r['name']) and r['head']=='data:image/png;base64,' and '@ Joschy' in r['txt'] and 'Monatsbericht' in r['txt'] and 'SCHLAF & ENERGIE' in r['txt'] and 'SÄTZE JE MUSKELGRUPPE' in r['txt'] and 'NEUE REKORDE' in r['txt'] and 'Körpergewicht'.upper() in r['txt'] and 'Joschy' not in r['txt'].replace('@ Joschy',''),
            f'Monatsbericht PNG 1080 px mit Schlaf, Energie, Gewicht, Rekorden, Sätzen je Muskel, „@ Joschy“, ohne Namen ({r["w"]}×{r["h"]})')
        await pg.evaluate("()=>{go('hist');HSUB='bericht';renderHist()}");await pg.wait_for_timeout(300);await pg.click('#repShareBtn');await pg.wait_for_timeout(300)
        await pg.screenshot(path=_SHOTS+'t51_bericht_bild.png')
        await pg.click('#repDoShare');await pg.wait_for_timeout(150)
        r=await pg.evaluate("window.__wg.share[window.__wg.share.length-1]")
        chk(r and r['m']=='image/png' and r['n'].endswith('.png') and r['head'].startswith('iVBORw0KGgo') and r['b']>10000,f'Teilen über die Brücke (shareFileB64, image/png) {r}')
        # ---------- 5) D5 Fotos (Browser-Weg mit IndexedDB) ----------
        await pg.evaluate("()=>{go('hist');HSUB='koerper';renderHist()}");await pg.wait_for_timeout(400)
        r=await pg.evaluate("()=>$('#phNote').innerText")
        chk('nicht im Backup' in r and 'nicht im Export' in r and 'Nur auf diesem Gerät' in r,f'klarer Hinweis: nur auf dem Gerät, nicht im Backup/Export {r[:60]}')
        # nativer Weg: Brücke wird gerufen, Ergebnis-Rückruf zeichnet neu
        await pg.click('#phCam');await pg.wait_for_timeout(100)
        await pg.evaluate("()=>{const id=String(Date.now()-86400000*30);window.__wg.ph.push({id,d:dkey(+id),w:1200,h:1600,size:250000});window.hgPhotoAdded(JSON.stringify(window.__wg.ph[0]),null)}");await pg.wait_for_timeout(300)
        r=await pg.evaluate("()=>[window.__wg.take,document.querySelectorAll('[data-ph]').length]")
        chk(r==[['camera'],1],f'Android: Kamera über die Brücke (photoTake), danach Liste aus dem App-Speicher {r}')
        await pg.evaluate("()=>{delete window.Android.photoTake;PH.list=null;PH.thumb={};renderHsub()}");await pg.wait_for_timeout(300)
        r=await pg.evaluate("""async()=>{const mk=(w,h,c)=>new Promise(ok=>{const cv=document.createElement('canvas');cv.width=w;cv.height=h;const x=cv.getContext('2d');x.fillStyle=c;x.fillRect(0,0,w,h);cv.toBlob(b=>ok(new File([b],'a.png',{type:'image/png'})),'image/png')});
          const a=await phAddFile(await mk(3000,2000,'#3a6'));await new Promise(r=>setTimeout(r,5));const b=await phAddFile(await mk(800,1200,'#a63'));const L=await phList();return{a:[a.w,a.h,a.url.slice(0,23)],b:[b.w,b.h],n:L.length,fields:Object.keys(L[0]).sort()}}""")
        chk(r['a']==[1600,1067,'data:image/jpeg;base64,'] and r['b']==[800,1200] and r['n']==2 and r['fields']==['d','h','id','size','w'],f'Browser: verkleinert auf 1600 px lange Seite als JPEG, kleine Bilder bleiben, Liste ohne Bilddaten {r}')
        await pg.evaluate("()=>{PH.list=null;renderHsub()}");await pg.wait_for_timeout(500)
        cells=await pg.evaluate("[...document.querySelectorAll('[data-ph]')].map(e=>e.dataset.ph)")
        await pg.click(f'[data-ph="{cells[0]}"]');await pg.click(f'[data-ph="{cells[1]}"]');await pg.wait_for_timeout(100)
        chk(await pg.evaluate("!$('#phCmp').disabled"),'zwei Fotos gewählt → Vergleichen möglich')
        await pg.screenshot(path=_SHOTS+'t51_fotos.png',full_page=True)
        await pg.click('#phCmp');await pg.wait_for_timeout(400)
        r=await pg.evaluate("()=>({n:document.querySelectorAll('#phCmpView img').length,cap:[...document.querySelectorAll('#phCmpView figcaption')].map(e=>e.textContent),txt:$('#phCmpTxt').textContent})")
        chk(r['n']==2 and len(r['cap'])==2 and all(re.search(r'\d{4}',c) for c in r['cap']) and 'dazwischen' in r['txt'],f'Vergleich nebeneinander mit Datum {r}')
        await pg.screenshot(path=_SHOTS+'t51_vergleich.png')
        r=await pg.evaluate("()=>{const t=backupText();const e=expFile('all','json').text;return[t.includes('data:image'),e.includes('data:image'),JSON.stringify(S).includes('data:image'),e.includes('nie im Export')]}")
        chk(r==[False,False,False,True],f'Fotos nie im Backup, Export oder im gespeicherten Stand {r}')
        await pg.evaluate("closeSheet()");await pg.click('#phDel');await pg.wait_for_timeout(150);await pg.click('#sheet .btn.primary');await pg.wait_for_timeout(500)
        chk(await pg.evaluate("(async()=>(await phList()).length)()")==0,'Löschen (mit Rückfrage) entfernt die gewählten Fotos')
        chk('noBackupFilesDir' in ph.replace('getNoBackupFilesDir','noBackupFilesDir') and 'LONG = 1600' in ph and 'Q = 80' in ph and 'ACTION_IMAGE_CAPTURE' in ma and 'ACTION_GET_CONTENT' in ma and 'FLAG_GRANT_WRITE_URI_PERMISSION' in ma and 'CAP_NAME' in ep and 'shareFileB64' in bd,
            'Nativ: Fotos im noBackup-Speicher, 1600 px / JPEG 80 %, Kamera-Intent mit befristeter Schreib-Freigabe, Galerie ohne Berechtigung')
        # ---------- 6) D6 ----------
        st=await pg.evaluate(DATA,{});await put(pg,st)
        r=await pg.evaluate("()=>{const I=lateInfo();const D=dlyInsights();const it=D.items.find(x=>x.k==='late');return{l:I.late.length,e:I.early.length,aL:I.aL,aE:I.aE,shaky:I.shaky,it}}")
        chk(r['l']>=2 and r['e']>=3 and r['aL']==6 and r['aE']>6.5 and r['it'] and 'Ende ab 20:30' in r['it']['t'] and f"n = {r['l']} zu {r['e']}" in r['it']['t'] and r['it']['shaky']==(r['l']<5 or r['e']<8),f'Zusammenhänge: späte Trainings ↔ Schlaf mit n und „noch unsicher“ {r}')
        await pg.evaluate("()=>{go('hist');HSUB='alltag';renderHist()}");await pg.wait_for_timeout(300)
        r=await pg.evaluate("()=>({card:!!$('#lateCard'),before:$('#lateCard')&&$('#lateCard').nextElementSibling.id,t:$('#lateCard').innerText})")
        chk(r['card'] and r['before']=='dInsCard' and 'NOCH UNSICHER' in r['t'].upper() and 'Ende' in r['t'],f'Alltag: Karte Abend-Hinweis mit Liste {r["t"][:90]}')
        await pg.screenshot(path=_SHOTS+'t51_alltag.png',full_page=True)
        r=await pg.evaluate("()=>{const h=S.history;S.history=[];const a=lateText(lateInfo());S.history=h;return a}")
        chk('n = 0' in r,f'ohne späte Trainings: ehrlich n = 0 {r}')
        r=await pg.evaluate("()=>{const d=expData('12w');return[d.auswertung.spaeteTrainings,d.ziele.kraft1RMkg,d.auswertung.leichteWocheBeiBedarf.roteTage7]}")
        chk(r[0]['spaet']>=2 and r[0]['unsicher'] in (True,False) and r[1]=={} and r[2]==0,f'Export: späte Trainings, Kraftziele, Bedarf an leichter Woche {r}')
        # ---------- 7) D7 ICS ----------
        r=await pg.evaluate("()=>{const r=icsBuild();return{t:r.text,ev:r.ev.map(e=>({day:e.day,w:e.w,title:e.title,start:e.start,end:e.end,uid:e.uid,dur:e.dur})),name:r.name}}")
        t=r['text'] if 'text' in r else r['t'];lines=t.split('\r\n')
        okLen=all(len(l.encode('utf-8'))<=75 for l in lines);bareLF='\n' in t.replace('\r\n','')
        uids=[e['uid'] for e in r['ev']];days=[e['day'] for e in r['ev']]
        chk(lines[0]=='BEGIN:VCALENDAR' and lines[-2]=='END:VCALENDAR' and lines[-1]=='' and 'VERSION:2.0' in lines and okLen and not bareLF and 'TZID:Europe/Berlin' in lines and 'BEGIN:VTIMEZONE' in lines and t.count('BEGIN:VEVENT')==len(r['ev'])==t.count('END:VEVENT'),f'ICS gültig: CRLF, Zeilen ≤ 75 Oktette, VTIMEZONE Europe/Berlin, {len(r["ev"])} Termine')
        chk(len(set(uids))==len(uids) and all(re.match(r'homegym-\d{8}@joschy\.homegym$',u) for u in uids) and all(e['start'].endswith('T173000') for e in r['ev']) and all(f"DTSTART;TZID=Europe/Berlin:{e['start']}" in t for e in r['ev']),f'eindeutige UIDs, Start 17:30 mit TZID {uids[:2]}')
        chk(days[:6]==['A','B','C','A','B','C'] and r['ev'][0]['title']=='Homegym – A: Pause-Bankdrücken' and all(65<=e['dur']<=75 and int(e['end'][-6:-4])*60+int(e['end'][-4:-2])==17*60+30+e['dur'] for e in r['ev']) and len(r['ev']) in (11,12,13),f'Rotation ab nächster Einheit, Titel, Dauer mit 2 min Pause (3.36) 65 bis 75 min, 4 Wochen × 3 Tage {[e["title"] for e in r["ev"][:3]]}')
        await pg.evaluate("go('set');setOpenAll()");await pg.wait_for_timeout(300)
        await pg.click('[data-cald="1"]');await pg.click('[data-cald="2"]');await pg.click('[data-calw="12"]');await pg.wait_for_timeout(100)
        await pg.fill('#calT','18:15');await pg.dispatch_event('#calT','change');await pg.wait_for_timeout(150)
        r=await pg.evaluate("()=>({c:S.plus.cal,n:icsBuild().ev.length,s:icsBuild().ev[0].start,info:$('#calInfo').textContent,block4:icsBuild().ev.filter(e=>e.w===4).every(e=>e.title.endsWith('(leicht)'))})")
        chk(r['c']=={'days':[2,3,5],'t':'18:15','wk':12} and 35<=r['n']<=37 and r['s'].endswith('T181500') and r['block4'] and 'Termine' in r['info'],f'Einstellungen: Wochentage, Uhrzeit, 12 Wochen; Block 4 als „leicht“ markiert {r}')
        await pg.screenshot(path=_SHOTS+'t51_kalender.png',full_page=True)
        await pg.click('#calShare');await pg.wait_for_timeout(150)
        r=await pg.evaluate("window.__wg.share[window.__wg.share.length-1]")
        chk(r and r['m']=='text/calendar' and r['n'].endswith('.ics') and r['t'].startswith('BEGIN:VCALENDAR'),'Teilen über das Teilen-Menü (text/calendar)')
        chk('text/calendar' in ep and 'image/png' in ep,'Nativ: ExportProvider liefert .ics als text/calendar, .png als image/png')
        # ---------- 8) Technikbruch ----------
        r=await pg.evaluate("[techShort('squat'),techShort('deadlift'),techTiny('squat')]")
        chk('mit Sicherungsablagen bis zum Versagen' in r[0] and 'doch' not in r[0] and 'nicht bis zum Muskelversagen' in r[1],f'Technikbruch-Text geändert {r}')
        GEO="""()=>{const t=document.querySelector('#techHint');const c=document.querySelector('#cv');if(!t)return null;const a=t.getBoundingClientRect(),b=c.getBoundingClientRect();
          return{pct:Math.round((a.bottom-Math.max(a.top,b.top))/(b.bottom-b.top)*100),fs:parseFloat(getComputedStyle(t).fontSize),over:t.scrollWidth>t.clientWidth+1,vis:a.top>=0&&a.bottom<=innerHeight}}"""
        res=[]
        for W,H in [(360,640),(360,780),(412,800)]:
            await pg.set_viewport_size({'width':W,'height':H})
            for d,done in [('B','["A"]'),('C','["A","B"]')]:
                await put(pg,st)
                await pg.evaluate(f"()=>{{S.prog.block=1;S.prog.done={done};S.daily.days[todayKey()]={{sl:7.5,en:4,mk:2,t:Date.now()}};save();startSession('{d}');const ss=S.session;ss.phase='work';if(ss.wu)ss.wu.skip=true;save();openTrain()}}");await pg.wait_for_timeout(300)
                g1=await pg.evaluate(GEO)
                await pg.evaluate("()=>{const ss=S.session;const lg=ss.log[0];lg.sets.forEach((s,i)=>{if(i<lg.sets.length-1)s.done=true});ss.si=lg.sets.length-1;save();renderTrain()}");await pg.wait_for_timeout(250)
                g2=await pg.evaluate(GEO);res.append((W,H,d,g1,g2))
                if W==360 and H==640 and d=='C':await pg.screenshot(path=_SHOTS+'t51_technik_360x640.png')
                await pg.evaluate("()=>{S.session=null;save();closeTrain()}")
        chk(all(g and g['pct']<=20 and g['fs']>=12 and not g['over'] and g['vis'] for _,_,_,a,c in res for g in (a,c)),f'Technikbruch-Zeile: höchstens 20 % der Figur verdeckt, einzeilig, sichtbar, ≥ 12 px {[(w,h,d,a and a["pct"],c and c["pct"]) for w,h,d,a,c in res]}')
        # ---------- 9) Schrift ≥ 12 px in den neuen Karten, 3 Größen ----------
        st=await pg.evaluate(DATA,{'red':3,'goals':{'bench':95,'deadlift':170}})
        small=[]
        for W,H in [(360,640),(360,780),(412,800)]:
            await pg.set_viewport_size({'width':W,'height':H});await put(pg,st)
            small+=[(W,'home',x) for x in await pg.evaluate(SMALL,'#d2Card')]
            for h,sel in [('kraft','#goalCard'),('bericht','#repGoals'),('alltag','#lateCard'),('koerper','#photoCard')]:
                await pg.evaluate(f"()=>{{go('hist');HSUB='{h}';renderHist()}}");await pg.wait_for_timeout(300);small+=[(W,h,x) for x in await pg.evaluate(SMALL,sel)]
                await pg.screenshot(path=_SHOTS+f't51_{W}x{H}_{h}.png',full_page=True)
            await pg.evaluate("go('set');setOpenAll()");await pg.wait_for_timeout(250);small+=[(W,'set',x) for x in await pg.evaluate(SMALL,'#calCard,#goalSetCard')]
            await pg.screenshot(path=_SHOTS+f't51_{W}x{H}_set.png',full_page=True)
            await pg.evaluate("go('home')");await pg.wait_for_timeout(250);await pg.screenshot(path=_SHOTS+f't51_{W}x{H}_home.png',full_page=True)
        chk(not small,f'neue Karten ohne Schrift unter 12 px (360×640, 360×780, 412×800) {small[:4]}')
        await pg.set_viewport_size({'width':360,'height':780})
        # ---------- 9b) Backups zwischen den Versionen ----------
        for ver,url in [('3.26',U26),('3.27',U27)]:
            q=await ctx.new_page();e2=[];q.on('pageerror',lambda e:e2.append(str(e)));await q.goto(url);await q.wait_for_timeout(500)
            bk=await q.evaluate("(st)=>{delete st.plus;localStorage.setItem(KEY,JSON.stringify(st));load();return backupText()}",st);await q.close()
            r=await pg.evaluate("(t)=>{const r=parseBackup(t);return{v:JSON.parse(t).appVer,n:r.n,plus:r.st.plus,d:Object.keys(r.st.daily.days).length}}",bk)
            chk(r['v']==ver and r['n']==len(st['history']) and r['plus']=={'v':1,'goals':{},'d2':{},'cal':{'days':None,'t':'17:30','wk':4}} and r['d']>40 and not e2,f'{ver}-Backup lesbar, S.plus mit Standardwerten {r["v"]} {r["n"]}')
        await put(pg,st);bk=await pg.evaluate("backupText()")
        q=await ctx.new_page();e2=[];q.on('pageerror',lambda e:e2.append(str(e)));await q.goto(U27);await q.wait_for_timeout(500)
        o=await q.evaluate("(t)=>{try{const r=parseBackup(t);localStorage.setItem(KEY,JSON.stringify(r.st));return{ok:1,n:r.n,ver:APP_VER}}catch(e){return{err:String(e)}}}",bk)
        async with q.expect_navigation():await q.evaluate("location.reload()")
        await q.wait_for_timeout(700);o2=await q.evaluate("({home:document.querySelector('#nextCard')?1:0,goals:S.plus&&S.plus.goals})")
        chk(o.get('ok') and o.get('ver')=='3.27' and o2['home']==1 and not e2,f'3.27 liest ein 3.32-Backup ohne Absturz {o} {o2} {e2[:2]}');await q.close()
        chk(not errs,f'keine JS-Fehler {errs[:3]}')
        await b.close()
try:asyncio.run(main())
finally:srv.kill();srv2.kill()
print('\nFAILS:',len(fails));[print(' -',f) for f in fails]
sys.exit(1 if fails else 0)
