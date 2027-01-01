# Homegym 3.29 @ Joschy – t52: Qualitätsrunde (dein Tempo, Startseite aufgeräumt, Trainingsablauf) und Reste aus der Abnahme 3.28
# 3.34: die Einstellungen sind in Gruppen eingeklappt – der Test klappt sie vorher auf (setOpenAll, wie „Alle aufklappen“); geprüft wird dasselbe wie vorher.
# 3.36: 0,7 s warten nach dem Aufwärmen (neue Sperre gegen den Doppeltipp); eigene Dauer mit 2 min Pause
# 0) Version 3.39 / versionCode 54, Backup-Format 5
# 1) Nativ: Kamera-Abbruch und App-Start löschen cache/capture/capture.jpg; keine neue Berechtigung
# 2) Kalender: angenommene leichte Woche (D2) als „(leicht)“ – genau die nächsten 3 bzw. übrigen Einheiten
# 3) Spät-Statistik: Ende nach Mitternacht zählt zum Vortag (Schlaf aus dem Check am Morgen danach)
# 4) Dein Tempo: Median, Ausreißer, zu wenig/unvollständige Einheiten, Grenzen, Startseite/Widget/Kalender gleich; Plan und estSecs exakt wie 3.28
# 5) Startseite: Start-Knopf ohne Scrollen (360×780, 412×800), eingeklappte Bereiche (merken, auto am Kampftag/Hang-Test), nur ein Vorschlag, „Heute geschafft“, laufendes Training
# 6) Morgen-Check: 3 Pflichtfelder + Speichern ohne Scrollen, Rest unter „Mehr“, Wiegetag sichtbar
# 7) Training: Aufwärmsatz im Dock (auch Lauter-Taste), neue Übung oben, Satz/Ziel nie verdeckt, 112,5 kg passt, Pause mit Gewicht × Ziel, „Weiter“ und „Speichern“ sichtbar
# 8) Tippflächen ≥ 44 px, Schrift ≥ 12 px, nichts ragt über den Rand (3 Größen)
# 9) Migration idempotent, 3.27-/3.28-Backups importierbar, 3.28 liest ein 3.32-Backup; frischer Start
# 10) Abnahme-Hinweise: Sperre gegen Doppeldruck beim Aufwärmen, Start-Knopf bei Grün/Gelb/Rot, Entlastung über dem Start-Knopf, 4-Uhr-Regel für „Heute geschafft“,
#     Ampel-Vorschlag vor einer weiteren Einheit, Wochentage und Aufwärm-Zeilen ≥ 44 px
# Aufruf: python3 -I tests/t52.py  (HOMEGYM_OUT = Ordner mit index.html, Standard out/)
import os as _os
_REPO=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_OUTDIR=_os.environ.get('HOMEGYM_OUT',_os.path.join(_REPO,'out'))
_SHOTS=_os.environ.get('HOMEGYM_SHOTS','/tmp/homegym-shots-t52/');_os.makedirs(_SHOTS,exist_ok=True)
import asyncio,subprocess,time,sys,json,re,zipfile,tempfile,datetime
from playwright.async_api import async_playwright
_V=tempfile.mkdtemp(prefix='hg-t52-')
for v in ['3.27','3.28']:
    d=_os.path.join(_V,v);_os.makedirs(d)
    with zipfile.ZipFile(_os.path.join(_REPO,'releases',f'Homegym-{v}.apk')) as z:open(_os.path.join(d,'index.html'),'wb').write(z.read('assets/index.html'))
srv=subprocess.Popen([sys.executable,'-m','http.server','8951','-d',_OUTDIR],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
srv2=subprocess.Popen([sys.executable,'-m','http.server','8952','-d',_V],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
U='http://127.0.0.1:8951/index.html?nosplash=1';O=lambda v:f'http://127.0.0.1:8952/{v}/index.html?nosplash=1'
DATA=open(_os.path.join(_REPO,'tests','t52_data.js'),encoding='utf-8').read()
fails=[]
def chk(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg);(None if c else fails.append(msg))
DI='2026-12-22T17:35:00+01:00';SA='2026-12-26T16:00:00+01:00';MO='2026-12-21T06:05:00+01:00'
CHECK={'sl':6.5,'en':4,'mk':2,'wa':4}
AUD="""(sel)=>{const small=[],tap=[],over=[];for(const e of document.querySelector(sel).querySelectorAll('*')){const r=e.getBoundingClientRect();if(!r.width||!r.height)continue;
 if([...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())&&parseFloat(getComputedStyle(e).fontSize)<12)small.push(e.textContent.trim().slice(0,20));
 if(e.matches('button,summary,select,input')&&(r.height<43.5||r.width<43.5)&&!e.matches('.gl,.actdel'))tap.push((e.textContent||e.id).trim().slice(0,20)+' '+Math.round(r.width)+'x'+Math.round(r.height));
 if(r.right>innerWidth+1&&!e.closest('svg'))over.push(e.id||e.className||e.tagName)}return{small,tap,over}}"""
# sichtbar = im Fenster und an der Mitte wirklich obenauf (nicht von Dock/Leiste verdeckt)
VIS="""(sel)=>{const e=document.querySelector(sel);if(!e)return false;const r=e.getBoundingClientRect();if(!r.height||r.top<0||r.bottom>innerHeight)return false;for(const y of[r.top+2,r.top+r.height/2,r.bottom-2]){const h=document.elementFromPoint(r.left+Math.min(r.width/2,40),y);if(!h||!(e===h||e.contains(h)||h.contains(e)))return false}return true}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();errs=[]
        async def page(url,w=360,h=780,now=DI,init=None):
            ctx=await b.new_context(viewport={'width':w,'height':h},locale='de-DE',timezone_id='Europe/Berlin')
            if init:await ctx.add_init_script(init)
            q=await ctx.new_page();q.on('pageerror',lambda e:errs.append(str(e)));await q.clock.install(time=now);await q.goto(url);await q.wait_for_timeout(450);return q
        async def put(pg,st):
            async with pg.expect_navigation():await pg.evaluate("(st)=>{window.__hgLock=true;localStorage.setItem(KEY,JSON.stringify(st));location.reload()}",st)
            await pg.wait_for_timeout(500)
        async def seed(pg,o):st=await pg.evaluate(DATA,o);await put(pg,st);return st
        # ---------- 0/1) Version, nativ ----------
        pg=await page(U);v=await pg.evaluate("[APP_VER,typeof APP_VER,BK_VER]");rd=lambda *a:open(_os.path.join(_REPO,*a),encoding='utf-8').read()
        yml=rd('android','apktool.yml');chk(v==['3.39','string',5] and "versionCode: '54'" in yml and "versionName: '3.39'" in yml,f'Version 3.39 (Text), versionCode 54, Backup-Format 5 {v}')
        J=rd('java','de','joschy','homegym','MainActivity.java');pr=J[J.index('private void photoResult('):];canc=pr[pr.index('res != RESULT_OK'):pr.index('new Thread')]
        chk('clearCapture()' in canc and 'REQ_CAM' in canc and canc.index('clearCapture()')<canc.index('return'),'Kamera-Abbruch löscht capture.jpg vor dem Rücksprung')
        oc=J[J.index('void onCreate('):J.index('loadUrl(')];chk('if (b == null) clearCapture();' in oc,'App-Start räumt auf – nicht bei Wiederherstellung, solange das Kamera-Ergebnis noch aussteht')
        cc=J[J.index('private void clearCapture()'):];cc=cc[:cc.index('\n    }\n')];chk('"capture"' in cc and 'ExportProvider.CAP_NAME' in cc and '.delete()' in cc,'clearCapture löscht genau cache/capture/capture.jpg')
        mf=rd('android','AndroidManifest.xml');chk(mf.count('<uses-permission')==12 and 'CAMERA' not in mf and 'INTERNET' not in mf,'keine neue Berechtigung')
        # ---------- 9) frischer Start ----------
        r=await pg.evaluate("()=>({onb:!!$('#onb')&&!$('#onb').hidden,p:paceInfo(),d:doneTodayHtml()})");chk(r=={'onb':True,'p':None,'d':''},f'frischer Start: Einrichtung, kein Tempo, keine „geschafft“-Karte {r}')
        # ---------- 2) Kalender leicht ----------
        await seed(pg,{'block':1,'done':['A'],'today':CHECK})
        T="()=>icsBuild().ev.map(e=>[e.day,e.w,/\\(leicht\\)/.test(e.title),/Leichte Woche/.test(e.desc)])"
        a=await pg.evaluate(T);chk(len(a)>=8 and all(x[2]==(x[1]==4)==x[3] for x in a),f'ohne Entlastung nur Block 4 leicht')
        await pg.evaluate("setDeload(true)");a=await pg.evaluate(T);chk([x[2] for x in a[:5]]==[True]*3+[False]*2 and all(x[2]==x[3] for x in a),f'angenommene leichte Woche: genau 3 Einheiten „(leicht)“ {a[:5]}')
        await pg.evaluate("prog().dlLeft=1");a=await pg.evaluate(T);chk([x[2] for x in a[:3]]==[True,False,False],'noch 1 leichte Einheit übrig: nur die nächste')
        txt=await pg.evaluate("icsBuild().text.replace(/\\r\\n /g,'')");chk('(leicht)' in txt.split('END:VEVENT')[0],'„(leicht)“ steht in der ICS-Datei');await pg.evaluate("setDeload(false)")
        # ---------- 3) nach Mitternacht ----------
        r=await pg.evaluate("""()=>{const H=S.history,D=S.daily;const mk=(d,h,m)=>({date:new Date(2026,11,d,h,m).toISOString(),plan:'A',week:1,dur:4000,log:[{ex:'bench',sets:[{w:70,r:6,done:true}]}]});
          S.daily=dlyNorm({days:{'2026-12-10':{sl:7.5},'2026-12-11':{sl:4.5},'2026-12-12':{sl:8}}});S.history=[mk(11,0,20)];const a=lateInfo();S.history=[mk(10,20,29)];const c=lateInfo();S.history=[mk(11,4,30)];const e=lateInfo();S.history=[mk(10,18,0),mk(11,0,20)];const f=lateInfo();
          S.history=H;S.daily=D;const s=I=>[I.late.map(x=>[x.dk,x.end,x.sl]),I.early.map(x=>[x.dk,x.sl]),I.nLateAll];return[s(a),s(c),s(e),s(f)]}""")
        chk(r[0]==[[['2026-12-10','00:20',4.5]],[],1],f'Ende 00:20 am 11. = spätes Training vom 10., Schlaf vom Check am 11. {r[0]}')
        chk(r[1]==[[],[['2026-12-10',4.5]],0] and r[2]==[[],[['2026-12-11',8]],0],f'20:29 bleibt früh, 04:30 morgens zählt nicht zum Vortag {r[1:3]}')
        chk(r[3][0]==[['2026-12-10','00:20',4.5]] and r[3][1]==[],'je Tag zählt das letzte Training – auch über Mitternacht')
        # ---------- 4) Dein Tempo ----------
        await seed(pg,{'block':1,'done':['A'],'today':CHECK})
        P=await pg.evaluate("paceInfo()");dur=await pg.evaluate("S.history.slice(-6).map(h=>Math.round(h.dur/60))");chk(P and P['n']==6 and 1.05<P['f']<1.3,f'Tempo aus 6 Einheiten ({dur} min): Faktor {P}')
        r=await pg.evaluate("()=>{const e=estDisp('B',false,1);return{m:e.m,own:e.own,line:$('#estLine').textContent,seg:$('[data-zt=\"0\"]').getAttribute('aria-pressed'),wg:wgNext().sub,ev:icsBuild().ev.filter(x=>x.day==='B'&&x.w===1)[0],info:$('#estLine')&&calCardHtml()}}")
        ev=r['ev'];mins=(int(ev['end'][9:11])*60+int(ev['end'][11:13]))-(int(ev['start'][9:11])*60+int(ev['start'][11:13]))
        chk(r['own'] and 75<=r['m']<=90 and abs(r['m']-72*P['f'])<=4 and f"ca. {r['m']} Min. (dein Tempo)" in r['line'] and r['seg']=='true' and f"ca. {r['m']} Min." in r['wg'] and ev['dur']==r['m']==mins and '(dein Tempo)' in ev['desc'] and '(dein Tempo)' in r['info'],f"gleiche Dauer auf Startseite, Widget, Kalender: {r['m']} – {r['line']}")
        r=await pg.evaluate("""()=>{const H=S.history;const cp=()=>JSON.parse(JSON.stringify(H));const run=f=>{const h=cp();const x=f(h)||h;S.history=x;PACE.k=null;return paceInfo()};const L=h=>h.filter(x=>!x.deload);const o={};o.base=run(h=>h);
          o.out=run(h=>{L(h).slice(-1)[0].dur=9*3600});o.two=run(h=>L(h).slice(-2));o.quick=run(h=>{h.forEach(x=>{x.quick=true})});o.lite=run(h=>{h.forEach(x=>{x.lite='y'})});o.part=run(h=>{h.forEach(x=>{x.log=x.log.slice(0,3)})});
          o.slow=run(h=>{h.forEach(x=>{x.dur=Math.round(x.dur*1.35)})});o.fast=run(h=>{h.forEach(x=>{x.dur=Math.round(x.dur*.7)})});o.bad=run(h=>[null,{},{date:'x',log:3},...h]);
          o.save=run(h=>{for(const x of h){const end=new Date(x.date).getTime();const st=end-x.dur*1000;x.log[x.log.length-1].sets.slice(-1)[0].at=end;x.date=new Date(end+20*6e4).toISOString();x.dur+=1200}});
          o.old=run(h=>{const l=L(h);l.slice(0,-6).forEach(x=>{x.dur=5400})});S.history=H;PACE.k=null;return o}""")
        b0=r['base']['f'];chk(abs(r['out']['f']-b0)<.04 and r['out']['n']==6,f"Ausreißer (9 h, unterbrochen) ignoriert {r['out']}")
        chk(r['two'] is None and r['quick'] is None and r['lite'] is None and r['part'] is None,'unter 3 Einheiten, Kurz, leichter, unvollständig: kein eigenes Tempo')
        chk(r['slow']['f']==1.35 and r['fast']['f']==.85 and r['bad']==r['base'],f"Grenzen 0,85–1,35, kaputte Einträge egal {r['slow']} {r['fast']}")
        chk(abs(r['save']['f']-b0)<.01 and r['old']==r['base'],f"spät gespeichert zählt bis zum letzten Satz; nur die letzten 6 zählen {r['save']}")
        # Plan, Kürzung und Schätzung exakt wie 3.28 – mit und ohne Verlauf, mehrere Geräte-Sets
        PL="""(gs)=>{const o=[];const g0=S.profile.gear;for(const g of gs){S.profile.gear=g||g0;for(const c of[1,2]){S.prog.cycle=c;for(let w=1;w<=4;w++)for(const d of['A','B','C'])for(const q of[false,true]){const i=planItems(d,q,w);o.push([i,Math.round(estSecs(i,q)),fhLimit(d),i.map(x=>{const s=suggest(x);return[s.w,s.mode]})])}}}return JSON.stringify(o)}"""
        gs=[None,[],['db','bench','band'],['barbell','rack','bench','pullbar']];st=await pg.evaluate(DATA,{'block':2,'today':CHECK})
        o28=await page(O('3.28'));await put(o28,st);await put(pg,st);A=await pg.evaluate(PL,gs);B=await o28.evaluate(PL,gs);chk(A==B and len(json.loads(A))==192,'Übungen, Sätze, Wdh., Zeitgrenzen, Gewichtsvorschläge in 192 Einheiten exakt wie 3.28 (estMin seit 3.36 mit 2 min Pause)')
        # ---------- 9) Backups ----------
        await seed(pg,{'block':1,'done':['A'],'today':CHECK});await pg.evaluate("uiSet('kf',true)");raw=await pg.evaluate("localStorage.getItem(KEY)")
        async with pg.expect_navigation():await pg.evaluate("location.reload()")
        await pg.wait_for_timeout(400);chk(json.loads(raw)==json.loads(await pg.evaluate("localStorage.getItem(KEY)")),'zweiter Start ändert nichts (idempotent)')
        r=await pg.evaluate("[plusNorm({open:{kf:true,x:true,y:1,ex:false}}).open,plusNorm({open:[1]}).open===undefined,plusNorm({}).open===undefined]");chk(r==[{'kf':True},True,True],f'S.plus.open tolerant {r}')
        bk=await pg.evaluate("backupText()");RB="(t)=>{try{const r=parseBackup(t);const st=r.st;return{ok:!!st&&Array.isArray(st.history),n:st.history&&st.history.length,st}}catch(e){return{ok:false,e:String(e)}}}"
        n=await pg.evaluate("S.history.length");q=await page(O('3.28'));e0=len(errs);r=await q.evaluate(RB,bk);chk(r.get('ok') and r.get('n')==n,f"3.28 liest ein 3.32-Backup ({r.get('n')} Trainings) {r.get('e','')}")
        await put(q,r['st']);r=await q.evaluate("()=>{for(const t of['home','lib','hist','tips','set'])go(t);go('home');return[APP_VER,S.history.length,!!$('#startBtn')]}");chk(r==['3.28',n,True] and len(errs)==e0,f'3.28 läuft damit ohne Fehler {r}')
        for v in ['3.27','3.28']:
            q=await page(O(v));await put(q,st);t=await q.evaluate("backupText()");r=await pg.evaluate(RB,t);chk(r.get('ok') and r.get('n')==len(st['history']),f'{v}-Backup importierbar');await put(pg,r['st']);chk(await pg.evaluate("[S.history.length,!!$('#startBtn'),!!paceInfo()]")==[len(st['history']),True,True],f'{v}-Backup läuft in 3.30');await q.context.close()
        # ---------- 5) Startseite ----------
        await seed(pg,{'block':1,'done':['A'],'today':CHECK})
        r=await pg.evaluate("()=>{const f=k=>[$('#fh_'+k).getAttribute('aria-expanded'),$('#fold_'+k).hidden];return{y:f('y'),hg:f('hg'),kf:f('kf'),ex:$('#exFold').open,n:document.querySelectorAll('#exFold li').length,h:document.documentElement.scrollHeight,prim:[...document.querySelectorAll('#v-home .btn.primary')].filter(b=>b.offsetParent).map(b=>b.id)}}")
        chk(r['y']==r['hg']==r['kf']==['false',True] and not r['ex'] and r['n']>=6 and r['prim']==['startBtn'],f'Zusatz und Übungsliste eingeklappt, ein Haupt-Knopf {r}');h28=await o28.evaluate("(st)=>{S.daily.days[todayKey()]={sl:6.5,en:4,mk:2,wa:4};go('home');return document.documentElement.scrollHeight}",None);hk=await pg.evaluate("['#hkCard','#k3Home'].reduce((s,k)=>{const e=$(k);return s+(e?Math.round(e.getBoundingClientRect().height)+16:0)},0)");chk(r['h']-hk<h28*.72,f"Startseite deutlich kürzer: {h28} → {r['h']} px (davon {hk} px Häkchen-Karte und 3D-Figur, neu in 3.33 und 3.39)")
        await pg.click('#fh_y');chk(await pg.is_visible('#yStartBtn') and await pg.evaluate("uiOpen('y')"),'Yoga aufgeklappt, Starten sichtbar')
        async with pg.expect_navigation():await pg.evaluate("location.reload()")
        await pg.wait_for_timeout(400);chk(await pg.is_visible('#yStartBtn'),'bleibt nach Neustart offen');await pg.click('#fh_y');chk(not await pg.is_visible('#yStartBtn') and await pg.evaluate("S.plus.open===undefined"),'wieder eingeklappt, kein Rest im Speicher')
        await pg.click('#exFold summary');await pg.wait_for_timeout(80);await pg.evaluate("renderHome()");chk(await pg.evaluate("$('#exFold').open"),'Übungsliste bleibt offen, wenn Joschy sie öffnet')
        sa=await page(U,now=SA);await seed(sa,{'block':1,'done':['A'],'today':CHECK});chk(await sa.is_visible('#kfStartBtn') and 'Heute dran' in await sa.inner_text('#fh_kf'),'Kampftag: Karte ist von selbst offen')
        await sa.click('#fh_kf');await sa.evaluate("renderHome()");chk(not await sa.is_visible('#kfStartBtn'),'am Kampftag zugeklappt bleibt zu')
        await sa.evaluate("()=>{hgS().tests=[{d:dkShift(todayKey(),-29),s:14}];renderHome()}");chk(await sa.is_visible('#hgTestBtn'),'Hang-Test fällig: Karte offen')
        await sa.evaluate("()=>{S.bkLast=new Date(Date.now()-40*864e5).toISOString();for(let i=0;i<3;i++)dly().days[dkShift(todayKey(),-i)]={sl:5,en:2,mk:3};renderHome()}");a1=await sa.evaluate("[!!$('#d2Card'),!!$('#bkHint')]");await sa.click('#d2No');a2=await sa.evaluate("[!!$('#d2Card'),!!$('#bkHint')]");chk(a1==[True,False] and a2==[False,True],f'nur ein Vorschlag auf einmal: erst leichte Woche, dann Backup {a1} {a2}')
        await pg.evaluate("()=>{const l=S.history[S.history.length-1];const c=JSON.parse(JSON.stringify(l));c.date=new Date(Date.now()-6e5).toISOString();S.history.push(c);renderHome()}")
        r=await pg.evaluate("()=>[$('#doneToday').innerText,$('#startBtn').textContent,$('#startBtn').classList.contains('primary'),!!$('#ampBox')]");chk('GESCHAFFT' in r[0].upper() and 'Min.' in r[0] and r[1].startswith('Heute noch') and r[2] is False and r[3] is False,f'nach dem Training: Bestätigung zuerst, nächste Einheit zurückhaltend {r}');await pg.evaluate("S.history.pop()")
        # ---------- 6) Morgen-Check ----------
        for w,h in [(360,640),(360,780),(412,800)]:
            q=await page(U,w,h);await seed(q,{'block':1,'done':['A']});vis=[await q.evaluate(VIS,s) for s in ['[data-den="3"]','[data-dmk="3"]']];sv=await q.evaluate("$('#dSave').getBoundingClientRect().bottom<=$('.tabs').getBoundingClientRect().top");mo=await q.evaluate("$('#dMore').open")
            chk(all(vis) and (sv or h==640) and not mo and not await q.is_visible('[data-dwa="1"]'),f'{w}×{h}: Energie, Kater{"" if h==640 else ", Speichern"} ohne Scrollen, Rest eingeklappt')
            await q.click('#dMore summary');await q.click('[data-dwa="3"]');await q.click('[data-den="4"]');await q.click('[data-dmk="2"]');ok=await q.is_visible('[data-dwa="1"]');await q.click('#dSave');r=await q.evaluate("S.daily.days[todayKey()]");chk(ok and r['wa']==3 and r['en']==4,f'{w}×{h}: „Mehr“ bleibt beim Tippen offen, alles gespeichert')
            await q.wait_for_timeout(100);bot=await q.evaluate("[$('#startBtn').getBoundingClientRect().bottom,$('.tabs').getBoundingClientRect().top]")
            if h>640:chk(bot[0]<=bot[1],f'{w}×{h}: „Training starten“ nach dem Check ohne Scrollen {bot}')
            a=await q.evaluate(AUD,'#v-home');chk(a=={'small':[],'tap':[],'over':[]},f'{w}×{h} Startseite: Schrift ≥ 12, Tippflächen ≥ 44, kein Überstand {a}');await q.screenshot(path=_SHOTS+f't52_{w}x{h}_home.png')
            # ---------- 7) Training ----------
            await q.click('#startBtn');await q.evaluate("$('#train').scrollTop=400");await q.click('#wNext');chk(await q.evaluate("$('#train').scrollTop")==0,f'{w}×{h}: nächster Schritt beginnt oben')
            await q.click('#wSkipAll');await q.wait_for_timeout(700);V=[await q.evaluate(VIS,s) for s in ['.exname','.setline','#wuNext','#doneSet','[data-w="1"]','[data-r="1"]']];a=await q.evaluate(AUD,'#trainInner');chk(all(V) and not a['small'] and not a['over'],f'{w}×{h}: Name, Satz/Ziel, Aufwärmsatz und Stepper sichtbar {V} {a}')
            n=await q.evaluate("wuRows(S.session).length");await q.screenshot(path=_SHOTS+f't52_{w}x{h}_aufwaermsatz.png');await q.click('#wuNext');r=await q.evaluate("[wuRows(S.session).filter(x=>x.done).length,S.session.log[0].sets.some(x=>x.done),$('#wuNextS').textContent]");chk(r[0]==1 and not r[1] and 'Pause' in r[2],f'{w}×{h}: Dock-Knopf hakt nur den Aufwärmsatz ab {r}')
            await q.clock.run_for(1100);await q.evaluate("hgVolKey('up')");chk(await q.evaluate("[wuRows(S.session).filter(x=>x.done).length,S.session.log[0].sets.some(x=>x.done)]")==[2,False],f'{w}×{h}: Lauter-Taste hakt beim Aufwärmen den Aufwärmsatz ab')
            for _ in range(n-2):await q.clock.run_for(1100);await q.click('#wuNext')
            await q.clock.run_for(1900)
            chk(await q.evaluate("[!$('#wuNext'),$('#doneSet').textContent,$('#doneSet').classList.contains('primary')]")==[True,'Satz erledigt',True],f'{w}×{h}: danach normaler „Satz erledigt“')
            await q.evaluate("()=>{const l=S.session.log[0];for(const s of l.sets)s.w=112.5;renderTrain()}");r=await q.evaluate("()=>{const v=$('#wVal');const g=document.createRange();g.selectNodeContents(v);const a=g.getBoundingClientRect(),m=$('[data-w=\"-1\"]').getBoundingClientRect(),p=$('[data-w=\"1\"]').getBoundingClientRect();return[Math.round(m.right),Math.round(a.left),Math.round(a.right),Math.round(p.left)]}");chk(r[0]<=r[1] and r[2]<=r[3],f'{w}×{h}: „112,5“ überlappt die Knöpfe nicht {r}')
            await q.click('#doneSet');await q.wait_for_timeout(80);V=[await q.evaluate(VIS,s) for s in ['#restNext','#rs','#rt']];r=await q.evaluate("[$('#restNext').textContent,parseFloat(getComputedStyle($('#restNext')).fontSize)]");chk(all(V) and r[0].startswith('112,5 kg × ') and r[1]>=26,f'{w}×{h}: Pause zeigt groß „{r[0]}“ ({r[1]:.0f} px) {V}');await q.click('#rs')
            seen=0;newex=[];bad=[]
            for g in range(60):
                if await q.evaluate("S.session.phase")!='work':break
                if not await q.evaluate(VIS,'.setline'):bad.append(await q.evaluate("[S.session.ei,S.session.si,curItem().ex]"))
                e=await q.query_selector('[data-effdone="ok"]');await (e or await q.query_selector('#doneSet')).click();await q.wait_for_timeout(25)
                if await q.evaluate("!$('#rest').hidden"):
                    if await q.evaluate("S.session.restNewEx"):newex.append(await q.evaluate(VIS,'#rs') and await q.evaluate(VIS,'#restNext'))
                    await q.click('#rs')
            chk(not bad and len(newex)>=5 and all(newex),f'{w}×{h}: „Satz x von y · Ziel“ nie verdeckt, Pause vor neuer Übung mit sichtbarem „Weiter“ {bad} {newex}')
            await q.wait_for_timeout(50);chk(await q.evaluate(VIS,'#saveS'),f'{w}×{h}: „Speichern & beenden“ ohne Scrollen');a=await q.evaluate(AUD,'#trainInner');chk(a=={'small':[],'tap':[],'over':[]},f'{w}×{h}: Fertig-Bildschirm {a}');await q.click('#saveS');await q.wait_for_timeout(80);chk(await q.is_visible('#doneToday'),f'{w}×{h}: danach „Heute geschafft“')
            for t in ['set','tips']:await q.evaluate("(t)=>go(t)",t);await q.wait_for_timeout(80);a=await q.evaluate(AUD,'#v-'+t);chk(not a['small'] and not a['over'],f'{w}×{h}: {t} Schrift/Überstand {a["small"]} {a["over"]}')
            await q.evaluate("go('hist')");await q.evaluate("HSUB='alltag';renderHist()");await q.wait_for_timeout(80);r=await q.evaluate("(()=>{const d=$('.dtab');return d.scrollWidth-d.clientWidth})()");chk(r<=1,f'{w}×{h}: Wochen-Tabelle nicht abgeschnitten ({r})')
            await q.evaluate("HSUB='kraft';renderHist()");await q.wait_for_timeout(80);r=await q.evaluate("[document.querySelectorAll('#recCard .rec').length,[...document.querySelectorAll('#recCard .rec')].filter(e=>e.getBoundingClientRect().height&&!e.closest('details')).length]");chk(r[1]==8<r[0],f'{w}×{h}: 8 Bestleistungen, Rest ausklappbar {r}');await q.context.close()
        # laufendes Training auf der Startseite
        await seed(pg,{'block':1,'done':['A'],'today':CHECK});await pg.click('#startBtn');await pg.click('#wSkipAll');await pg.wait_for_timeout(700);await pg.evaluate("$('#wuSkip')&&$('#wuSkip').click()");await pg.click('#doneSet');await pg.click('#rs');await pg.click('#tClose');await pg.click('#cOk')
        r=await pg.inner_text('#nowLine');chk('Kreuzheben' in r and 'Satz 2 von 3' in r,f'unterbrochen: „{r}“');await pg.click('#startBtn');chk(await pg.evaluate("[S.session.ei,S.session.si,$('#train').scrollTop]")==[0,1,0],'Fortsetzen am richtigen Satz')
        # Wiegetag: Gewicht direkt sichtbar
        q=await page(U,now=MO);await seed(q,{'block':4,'done':[]});chk(await q.is_visible('[data-dkg="1"]') and not await q.evaluate("$('#dMore').open"),'Wiegetag: Gewicht direkt sichtbar, nicht unter „Mehr“');chk(await q.evaluate("document.querySelectorAll('#dKgBox').length")==1,'Gewicht nur einmal im Formular')
        # ---------- 10) Nachbesserung nach der Abnahme ----------
        # 10a) Start-Knopf nach dem Check bei jeder Ampelfarbe ohne Scrollen, Vorschlag und Wahl davor
        COL={'g':{'sl':7,'en':4,'mk':2,'wa':4},'y':{'sl':5,'en':3,'mk':4,'wa':4},'r':{'sl':5,'en':2,'mk':3,'wa':4}}
        for w,h in [(360,780),(412,800)]:
            q=await page(U,w,h)
            for l,c in COL.items():
                pos=[]
                for z in ['normal','kampf','block4','entlastung','gewogen','alles']:
                    await seed(q,{'block':4 if z=='block4' else 1,'done':['A'],'today':c})
                    r=await q.evaluate("""(z)=>{const D=dly().days;for(const k in D)if(k!==todayKey()&&k>dkShift(todayKey(),-8)){D[k].sl=6;D[k].en=3;delete D[k].act}const a=z==='alles';
                      if(a||z==='kampf')dlyPut(dkShift(todayKey(),-1),{act:[{k:'kampf',min:90,h:4}]});if(a||z==='entlastung')setDeload(true);if(a||z==='gewogen')S.body.push({d:todayKey(),kg:72.6});renderHome();
                      const b=s=>{const e=$(s);return e?Math.round(e.getBoundingClientRect().bottom):null};const lw=$('.lwline');return{l:ampToday().l,s:b('#startBtn'),t:$('.tabs').getBoundingClientRect().top,box:b('#ampBox'),n:document.querySelectorAll('#ampBox [data-amp]').length,d2:!!$('#d2Card'),lw:lw?[Math.round(lw.getBoundingClientRect().bottom),lw.innerText]:null,txt:$('#ampBox').innerText,all:$('#v-home').innerText}}""",z)
                    pos.append(r['s']);ok=r['l']==l and not r['d2'] and r['s']<=r['t'] and r['box']<r['s'] and r['n']==(0 if l=='g' else 2) and (l=='g' or 'Vorschlag:' in r['txt'])
                    if z in('entlastung','alles','block4'):ok=ok and r['lw'] and r['lw'][0]<r['box'] and ('Leichte Woche' if z=='block4' else 'Entlastung aktiv') in r['lw'][1] and 'normal trainieren' not in r['all'].lower() and (l=='g' or 'wie geplant' in r['txt'].lower())
                    if not ok:chk(False,f'{w}×{h} {l} {z}: Start-Knopf {r}')
                chk(max(pos)<=r['t'],f"{w}×{h} Ampel {l}: Start-Knopf-Unterkante {pos} ≤ Leiste {r['t']:.0f}, Vorschlag und Wahl davor, Entlastung/leichte Woche darüber")
            await seed(q,{'block':1,'done':['A'],'today':COL['y']});a1=await q.is_visible('[data-hwa="1"]');await q.click('#hBottle');n1=await q.evaluate("dlyDay(todayKey()).wa");await q.click('#hWaFold');await q.click('[data-hwa="7"]');n2=await q.evaluate("dlyDay(todayKey()).wa");chk(not a1 and n1==6 and n2==7,f'{w}×{h}: bei Gelb Gläser zu, „+ Flasche“ da, ein Tipp klappt sie auf')
            a=await q.evaluate(AUD,'#v-home');chk(a=={'small':[],'tap':[],'over':[]},f'{w}×{h}: Startseite bei Gelb {a}')
            # 10e) Wochentage und Aufwärm-Zeilen
            await q.evaluate("go('set');setOpenAll()");r=await q.evaluate("[...document.querySelectorAll('[data-wday],[data-cald]')].map(e=>{const r=e.getBoundingClientRect();return[r.width,r.height]})");chk(len(r)==14 and all(x>=43.5 and y>=43.5 for x,y in r),f'{w}×{h}: 14 Wochentag-Knöpfe ≥ 44 × 44 ({min(x for x,_ in r):.0f} × {min(y for _,y in r):.0f})');await q.context.close()
        # 10b) Doppeldruck beim Aufwärmen: Lauter-Taste, Dock-Knopf, gemischt – nie Arbeitssatz 1
        ST="()=>[S.session.wu.sets.filter(x=>x.done).length,S.session.log[0].sets.filter(x=>x.done).length]"
        for how in ['taste','knopf','gemischt']:
            q=await page(U);await seed(q,{'block':1,'done':['A'],'today':CHECK});await q.click('#startBtn');await q.click('#wSkipAll');await q.wait_for_timeout(700);hh=await q.evaluate("[...document.querySelectorAll('.wurow')].map(e=>e.getBoundingClientRect().height)")
            if how=='taste':chk(len(hh)==3 and min(hh)>=43.5,f'Aufwärm-Zeilen ≥ 44 px {hh}')
            PR={'taste':"()=>{hgVolKey('up');hgVolKey('up');hgVolKey('up')}",'knopf':"()=>{for(let i=0;i<3;i++)($('#wuNext')||$('#doneSet')).click();$('#doneSet').click()}",'gemischt':"()=>{$('#wuNext').click();hgVolKey('up');$('#doneSet').click()}"}[how];seq=[]
            await q.clock.pause_at(datetime.datetime.fromisoformat('2026-12-22T17:45:00+01:00'))  # 3.31: Uhr steht, nur run_for bewegt sie – Last des Testrechners zählt nicht als Zeit zwischen zwei Drücken
            for i in range(3):
                await q.evaluate(PR);seq.append(await q.evaluate(ST));await q.clock.run_for(600 if i<2 else 1500);await q.evaluate("()=>{hgVolKey('up');$('#doneSet').click()}") if i==2 else None
                if i<2:await q.clock.run_for(500)
            seq.append(await q.evaluate(ST));r=await q.evaluate("hgVolKey('up')");chk(seq==[[1,0],[2,0],[3,0],[3,0]] and r is True,f'{how}: schneller Mehrfachdruck hakt je einen Aufwärmsatz ab, 1,5 s nach dem letzten noch gesperrt {seq}')
            await q.clock.run_for(400);await q.evaluate("$('#doneSet').click()");chk(await q.evaluate(ST)==[3,1],f'{how}: danach speichert „Satz erledigt“ normal');await q.context.close()
        # 10d) „Heute geschafft“ mit 4-Uhr-Regel, Ampel-Vorschlag vor einer weiteren Einheit
        TR="""(o)=>{const l=JSON.parse(JSON.stringify(S.history[S.history.length-1]));l.date=o.d;if(o.q){l.quick=true;l.unit=false}S.history.push(l);renderHome();const r=[!!$('#doneToday'),!!$('#ampBox'),document.querySelectorAll('[data-amp]').length,$('#startBtn').textContent];S.history.pop();return r}"""
        q=await page(U,now='2026-12-22T00:25:00+01:00');await seed(q,{'block':1,'done':['A']});r=await q.evaluate(TR,{'d':'2026-12-22T00:20:00+01:00'});chk(r[0],f'00:25, Ende 00:20: „Heute geschafft“ direkt nach dem Speichern {r}');await q.context.close()
        await seed(pg,{'block':1,'done':['A'],'today':COL['y']});a=await pg.evaluate(TR,{'d':'2026-12-22T00:20:00+01:00'});b1=await pg.evaluate(TR,{'d':'2026-12-22T04:10:00+01:00'});c=await pg.evaluate(TR,{'d':'2026-12-22T12:00:00+01:00','q':1})
        chk(a==[False,True,2,'Training starten'],f'am Tag danach zählt Ende 00:20 zum Vortag {a}');chk(b1[0] and b1[2]==2 and c[0] and c[2]==2,f'Gelb bleibt nach erster Einheit und Kurz-Training vor der nächsten Einheit wählbar {b1} {c}')
        await seed(pg,{'block':1,'done':['A'],'today':CHECK});c=await pg.evaluate(TR,{'d':'2026-12-22T12:00:00+01:00'});chk(c[0] and not c[1],'Grün: nach dem Training kein „normal trainieren“ mehr')
        chk(not errs,f'keine JS-Fehler {errs[:4]}');await b.close()
try:asyncio.run(main())
except Exception as e:
    import traceback;traceback.print_exc();fails.append('Abbruch: '+str(e)[:200]);print('FAIL Abbruch')
finally:srv.kill();srv2.kill()
print('ALL OK' if not fails else 'FAILS: '+str(len(fails)));sys.exit(1 if fails else 0)
