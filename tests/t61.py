# Homegym 3.33 @ Joschy – t61: tägliche Häkchen (src/haken.js)
# 3.34: die Einstellungen sind in Gruppen eingeklappt – der Test klappt sie vorher auf (setOpenAll, wie „Alle aufklappen“); geprüft wird dasselbe wie vorher.
# 1) nichts vorbelegt; Hinweis einmalig und wegtippbar, höchstens einer auf einmal; Einrichten über Beispiele ohne Mengen  2) Abhaken und Rückgängig im Morgen-Check, auf der Startseite, nachträglich
# 3) wöchentlich ab dem Wochentag bis abgehakt  4) Einstellungen: ändern, löschen, hinzufügen, aus  5) Erinnerung nur, wenn etwas offen ist; Java, keine neue Berechtigung
# Alle Einträge in diesem Test sind erfunden (Muster …).
# 6) Alltag, Export, Backup hin und zurück mit 3.31  7) Maße 360×780 und 412×915, alle Designs  8) keine Empfehlungstexte
# Aufruf: python3 -I tests/t61.py  (HOMEGYM_OUT = Ordner mit index.html, Standard out/)
import os as _os
_REPO=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_OUTDIR=_os.environ.get('HOMEGYM_OUT',_os.path.join(_REPO,'out'))
_SHOTS=_os.environ.get('HOMEGYM_SHOTS','/tmp/homegym-shots-t61/');_os.makedirs(_SHOTS,exist_ok=True)
import asyncio,subprocess,time,sys,json,tempfile,zipfile,re
from playwright.async_api import async_playwright
OLD=tempfile.mkdtemp(prefix='hg-t61-');z=zipfile.ZipFile(_os.path.join(_REPO,'releases','Homegym-3.31.apk'));open(_os.path.join(OLD,'index.html'),'wb').write(z.read('assets/index.html'))
srv=subprocess.Popen([sys.executable,'-m','http.server','9251','--bind','127.0.0.1','-d',_OUTDIR],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
srv2=subprocess.Popen([sys.executable,'-m','http.server','9252','--bind','127.0.0.1','-d',OLD],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
U='http://127.0.0.1:9251/index.html?nosplash=1';UO='http://127.0.0.1:9252/index.html?nosplash=1'
rd=lambda *a:open(_os.path.join(_REPO,*a),encoding='utf-8').read()
DATA=rd('tests','t52_data.js')
fails=[]
def chk(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg,flush=True);(None if c else fails.append(msg))
HK={'v':1,'on':True,'list':[{'id':f'h{i+1}','n':n,'a':a,'p':p,'wd':5,'s':'2026-12-23'} for i,(n,a,p) in enumerate((('Muster A','99 Tropfen','d'),('Muster B','','d'),('Muster C','7 Löffel','d'),('Muster Woche','','w')))],'days':{},'rem':False,'remT':'20:00'}
T0='2026-12-23T06:05:00+01:00';G={'sl':7.5,'en':4,'mk':2,'wa':4}  # Mittwoch
NAT="window.__rem=[];window.Android={setReminder:j=>{__rem.push(JSON.parse(j));return JSON.stringify({on:true,notif:true,exact:true,next:1,sdk:34})},vibrate:()=>{},trainingState:()=>{},isVisible:()=>true,setVolKey:()=>{},setSystemBars:()=>{},restEnd:()=>0,wasPlayed:()=>false}"
AUD="""(s)=>{const R=document.querySelector(s);const o=[];for(const e of R.querySelectorAll('*')){const r=e.getBoundingClientRect();if(!r.width||e.closest('svg'))continue;const f=parseFloat(getComputedStyle(e).fontSize);if([...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())&&f<12)o.push('Schrift '+f+' '+e.textContent.trim().slice(0,20));if((e.matches('button,input'))&&!e.matches('.hkc')&&r.height<43.5)o.push('Höhe '+Math.round(r.height)+' '+e.textContent.trim().slice(0,20));if(r.right>innerWidth+.5||r.left<-.5)o.push('Überstand '+e.className);if(e.matches('.hkb b')&&e.scrollWidth>e.clientWidth)o.push('abgeschnitten '+e.textContent)}return o}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();errs=[]
        async def ctx(w=412,h=915,u=U,nat=False,now=T0):
            c=await b.new_context(viewport={'width':w,'height':h},locale='de-DE',timezone_id='Europe/Berlin')
            if nat:await c.add_init_script(NAT)
            q=await c.new_page();q.on('pageerror',lambda e:errs.append(str(e)));q.on('console',lambda m:errs.append(m.text) if m.type in('error','warning') and 'GPU stall due to ReadPixels' not in m.text and '404' not in m.text and 'willReadFrequently' not in m.text else None)
            await q.clock.install(time=now);await q.goto(u);await q.wait_for_timeout(200);return q
        async def put(q,st):
            async with q.expect_navigation():await q.evaluate("(st)=>{window.__hgLock=true;localStorage.setItem(KEY,JSON.stringify(st));location.reload()}",st)
            await q.wait_for_timeout(300)
        async def page(o=None,w=412,h=915,nat=False,now=T0):
            q=await ctx(w,h,nat=nat,now=now);await put(q,{**(await q.evaluate(DATA,{'days':50,'block':1,'done':[],**(o or {})})),'hk':json.loads(json.dumps(HK))});return q
        async def day(q,d,t='06:05'):
            await q.clock.set_fixed_time(f'{d}T{t}:00+01:00');await q.reload();await q.wait_for_timeout(250)
        ROW="()=>[...document.querySelectorAll('#hkRow [data-hk],#hkCard [data-hk]')].map(b=>b.querySelector('b').textContent+(b.getAttribute('aria-pressed')==='true'?'✓':''))"
        # ---------- 1) Einrichten ----------
        for w,h in((360,780),(412,915)):
            q=await ctx(w,h);await put(q,await q.evaluate(DATA,{'days':50,'block':1,'done':[],'today':G}));r=await q.evaluate("[S.hk===undefined,!!$('#hkTip'),!!$('#hkCard'),$('#startBtn').getBoundingClientRect().bottom<=$('.tabs').getBoundingClientRect().top]");chk(r==[True,True,False,True],f'{w}×{h} Update von 3.31: nichts vorbelegt, ein Hinweis zum Einrichten, Start-Knopf frei {r}')
            await q.screenshot(path=f'{_SHOTS}/{w}_hinweis.png',full_page=True);await q.click('#hkTipGo');r=await q.evaluate("[...document.querySelectorAll('[data-hkx]')].map(b=>b.textContent)");chk(r==sorted(r) and len(r)==8 and not any(re.search(r'\d+ ?(g|mg|µg|Kapsel|Tablette)',x) for x in r),f'Beispiele alphabetisch, ohne Mengen {r}')
            chk(await q.evaluate("$('#hkOk').disabled&&$('#sheet').textContent.includes('keine Empfehlung')"),'ohne Auswahl nichts zu speichern, keine Empfehlung');n0=await q.evaluate("window.__n=0,document.addEventListener('click',()=>__n++,true),0")
            await q.click('[data-hkx="Zink"]');await q.click('[data-hkx="Eisen"]');await q.fill('[data-hkr="1"] [data-hkf=a]','99 Tropfen');await q.click('[data-hkr="0"] [data-hkq=w]');await q.click('[data-hkr="0"] [data-hkv="5"]');v=await q.evaluate("document.querySelector('[data-hkr=\"1\"] [data-hkf=a]').value");await q.click('#hkOwn');await q.keyboard.type('Muster Eigen');a=await q.evaluate(AUD,'#sheet');await q.screenshot(path=f'{_SHOTS}/{w}_einrichten.png');await q.click('#hkOk')
            r=await q.evaluate("[S.hk.on,S.hk.rem,S.hk.list.map(x=>[x.id,x.n,x.a,x.p,x.wd]),!!$('#hkTip'),$('#hkCard').innerText.includes('Eisen'),__n]");chk(v=='99 Tropfen' and not a and r[:5]==[True,False,[['h1','Zink','','w',5],['h2','Eisen','99 Tropfen','d',7],['h3','Muster Eigen','','d',7]],False,True] and r[5]<=9,f'{w}×{h}: drei Einträge in {r[5]} Tipps eingerichtet, Erinnerung aus {r} {a}')
            await q.click('[data-tab=set]');await q.evaluate("setOpenAll()");await q.click('#hkAdd');chk(await q.evaluate("document.querySelectorAll('[data-hkx]').length")==6,'Hinzufügen: schon Vorhandenes wird nicht noch einmal angeboten');await q.click('#hkOwn');await q.click('#hkOk');chk(await q.evaluate("!$('#sheetBg').hidden&&S.hk.list.length===3"),'eigener Eintrag ohne Namen wird nicht gespeichert');await q.evaluate("closeSheet()")
            await q.evaluate("()=>{S.hk.list=[];save()}");await q.reload();await q.wait_for_timeout(200);chk(await q.evaluate("[S.hk.list.length,!!$('#hkTip'),!!$('#hkCard')]")==[0,False,False],'alles gelöscht: nichts kommt wieder, kein neuer Hinweis');await q.context.close()
        q=await ctx();await put(q,await q.evaluate(DATA,{'days':50,'block':1,'done':[],'today':G}));await q.click('#hkTipNo');a=await q.evaluate("!!$('#hkTip')");await q.reload();await q.wait_for_timeout(200);t=await q.evaluate("backupText()");r=await q.evaluate("(t)=>[!!$('#hkTip'),S.hk.on,S.hk.tip,parseBackup(t).st.hk.tip]",t);chk(not a and r==[False,False,1,1],f'„Nein danke“: Hinweis kommt nie wieder, auch nicht über ein Backup {r}')
        await q.evaluate("go('set');setOpenAll()");r=await q.evaluate("[!!$('#hkAdd'),$('#hkSet').innerText.includes('Muster')]");await q.click('[data-hkon="1"]');chk(r==[False,False] and await q.evaluate("!!$('#hkEx')"),'in den Einstellungen jederzeit: „An“ öffnet das Einrichten');await q.context.close()
        q=await ctx();await put(q,await q.evaluate(DATA,{'days':50,'block':1,'done':[],'today':G,'bkDays':60}));SEL="['#d2Card','#dlHint','#coCard','#abHint','#bkHint','#hkTip'].filter(s=>$(s))"
        r=[await q.evaluate(SEL)];await q.evaluate("()=>{const b=$('#bkLater');b&&b.click()}");await q.wait_for_timeout(300);r.append(await q.evaluate(SEL));chk(r==[['#bkHint'],['#hkTip']],f'höchstens ein Hinweis, das Backup geht vor {r}');await q.context.close()
        q=await ctx();await q.evaluate("()=>{S.profile={name:'Mia',gear:[...JOSCHYGEAR],gearV:2,preset:'joschy'};save();$('#onb').hidden=true;go('home')}");r=await q.evaluate("[S.hk===undefined,!!$('#hkTip'),hk().on]");chk(r==[True,False,False],f'neue Installation: leer, aus, Hinweis erst nach dem ersten Training {r}');await q.context.close()
        # ---------- 2) Abhaken ----------
        for w,h in((360,780),(412,915)):
            q=await page(w=w,h=h);sv=await q.evaluate("[$('#dSave').getBoundingClientRect().bottom,$('.tabs').getBoundingClientRect().top]");a=await q.evaluate(AUD,'#v-home');chk(sv[0]<=sv[1] and not a,f'{w}×{h}: Morgen-Check mit Häkchen ohne Scrollen bis „Speichern“ {[round(x) for x in sv]} {a}')
            await q.click('[data-den="4"]');await q.click('[data-hk=h1]');await q.click('[data-hk=h2]');await q.click('[data-dmk="2"]');await q.click('[data-hk=h2]');r=await q.evaluate(ROW);await q.screenshot(path=f'{_SHOTS}/{w}_check.png');chk(r==['Muster A✓','Muster B','Muster C'] and await q.evaluate("S.hk.days[todayKey()]")==['h1'],f'{w}×{h}: ein Tipp hakt ab, zweiter Tipp nimmt zurück, andere Eingaben bleiben {r}')
            chk(await q.evaluate("[DLY_DRAFT.en,DLY_DRAFT.mk]")==[4,2],'Energie und Kater unverändert');await q.click('#dSave');chk(await q.evaluate(ROW)==['Muster A✓','Muster B','Muster C'] and await q.evaluate("$('#hkCnt').textContent")=='1 von 3','nach dem Check: Karte auf der Startseite')
            b_=await q.evaluate("[$('#startBtn').getBoundingClientRect().bottom,$('.tabs').getBoundingClientRect().top]");chk(b_[0]<=b_[1],f'{w}×{h}: Start-Knopf bleibt sichtbar {[round(x) for x in b_]}')
            await q.click('#hkCard [data-hk=h2]');await q.click('#hkCard [data-hk=h3]');chk('alles abgehakt' in await q.evaluate("$('#hkCnt').textContent"),'später am Tag fertig abgehakt');await q.click('#hkCard [data-hk=h3]');chk(await q.evaluate("$('#hkCnt').textContent")=='2 von 3','Rückgängig');a=await q.evaluate(AUD,'#hkCard');chk(not a,f'{w}×{h}: Karte {a}')
            await q.reload();await q.wait_for_timeout(250);chk(await q.evaluate(ROW)==['Muster A✓','Muster B✓','Muster C'],'nach Neustart gespeichert');await day(q,'2026-12-24');chk(await q.evaluate(ROW)==['Muster A','Muster B','Muster C'],'am nächsten Tag wieder offen');await q.context.close()
        q=await page();await q.click('[data-hk=h1]');await q.click('#dSkip');chk(await q.evaluate(ROW)==['Muster A✓','Muster B','Muster C'],'Check übersprungen: Häkchen bleiben und gehen weiter')
        await q.evaluate("openCheck(dkShift(todayKey(),-1))");n=await q.evaluate("document.querySelectorAll('#dlySheet [data-hk]').length");await q.evaluate("closeSheet()");chk(n==0,'vor dem ersten Tag der Liste gibt es keine Häkchen')
        # ---------- 3) wöchentlich ----------
        seq=[]
        for d in('2026-12-24','2026-12-25','2026-12-26','2026-12-28'):
            await day(q,d);seq.append('Muster Woche' in await q.evaluate(ROW))
        chk(seq==[False,True,True,True],f'erscheint am Freitag und bleibt bis zum Abhaken {seq}');await q.click('[data-hk=h4]');chk('Muster Woche✓' in await q.evaluate(ROW),'abgehakt, heute noch da (Rückgängig möglich)');seq=[]
        for d in('2026-12-29','2026-12-31','2027-01-01','2027-01-08','2027-01-09'):
            await day(q,d);seq.append('Muster Woche' in await q.evaluate(ROW))
        chk(seq==[False,False,True,True,True],f'danach weg bis zum nächsten Freitag, vergessene Woche stapelt sich nicht {seq}');await day(q,'2026-12-28');await q.click('[data-hk=h4]');await day(q,'2026-12-29');chk('Muster Woche' in await q.evaluate(ROW),'zurückgenommen: wieder offen')
        await q.context.close()
        # ---------- 4) Einstellungen ----------
        q=await page({'today':G},nat=True);await q.click('[data-hk=h2]');await q.click('[data-tab=set]');await q.evaluate("setOpenAll()")
        await q.click('[data-hke=h2]');await q.fill('#hkN','Buch <b>');await q.fill('#hkA','1 Stück');await q.click('#hkSave');r=await q.evaluate("[S.hk.list[1],$('[data-hke=h2]').innerText]");chk(r[0]['n']=='Buch <b>' and r[0]['id']=='h2' and 'Buch <b>' in r[1] and '1 Stück · täglich' in r[1],f'Name und Menge geändert, Häkchen bleiben zugeordnet {r}')
        await q.click('[data-hke=h2]');await q.click('[data-hkp=w]');await q.click('[data-hkwd="4"]');await q.click('#hkSave');r=await q.evaluate("[S.hk.list[1].p,S.hk.list[1].wd,$('[data-hke=h2]').innerText]");chk(r[:2]==['w',4] and 'jeden Donnerstag' in r[2],f'auf wöchentlich umgestellt {r}')
        await q.click('[data-hke=h3]');await q.click('#hkDel');await q.click('#cOk');await q.click('#hkAdd');await q.click('#hkOwn');await q.fill('[data-hkf=n]','Dehnen');await q.click('#hkOk');r=await q.evaluate("[S.hk.list.map(x=>x.id+x.n),S.hk.old.map(x=>x.n)]");chk(r==[['h1Muster A','h2Buch <b>','h4Muster Woche','h5Dehnen'],['Muster C']],f'gelöscht und hinzugefügt {r}')
        for i in range(12):await q.evaluate("()=>{const a=$('#hkAdd');if(a){a.click();$('#hkOwn').click();const i=$('[data-hkf=n]');i.value='E';i.oninput();$('#hkOk').click()}}")
        chk(await q.evaluate("[S.hk.list.length,!!$('#hkAdd')]")==[12,False],'höchstens 12 Einträge');await q.evaluate("()=>{S.hk.list.length=4;save();renderSet()}")
        await q.click('[data-hkon="0"]');await q.click('[data-tab=home]');r=await q.evaluate("[!!$('#hkCard'),S.hk.list.length,alltagView().includes('hkWeek'),Object.keys(S.hk.days).length]");chk(r==[False,4,False,1],f'ausgeschaltet: überall weg, Liste und Häkchen bleiben gespeichert {r}')
        # ---------- 5) Erinnerung ----------
        await q.context.close();q=await page({'today':G},nat=True);LAST="__rem[__rem.length-1].hrem";r=await q.evaluate(LAST);chk(r['on'] is False,f'Vorgabe: Erinnerung aus {r}');await q.click('[data-tab=set]');await q.evaluate("setOpenAll()");n0=await q.evaluate("__rem.length");await q.click('[data-hkrem="1"]');await q.evaluate("()=>{const i=$('#hkT');i.value='19:30';i.onchange()}")
        r=await q.evaluate(LAST);chk(r['on'] and [r['h'],r['m'],r['quiet']]==[19,30,''] and await q.evaluate(f"__rem[{n0}].ask")==True,f'eingeschaltet: 19:30 Uhr, heute offen {r}');await q.click('[data-tab=home]')
        for k in('h1','h2','h3'):await q.click(f'[data-hk={k}]')
        r=await q.evaluate(LAST);chk(r['quiet']=='2026-12-23','alles abgehakt: heute keine Mitteilung '+r['quiet']);await q.click('[data-hk=h3]');chk((await q.evaluate(LAST))['quiet']=='','zurückgenommen: wieder Mitteilung');await q.click('[data-hk=h3]')
        r=await q.evaluate("()=>{const s=JSON.stringify(S.hk);S.hk.list=S.hk.list.filter(x=>x.p==='w');const o=[hkRem().quiet];S.hk.days[todayKey()]=[];S.hk.list[0].s='2026-12-01';o.push(hkRem().quiet);S.hk.days['2026-12-21']=['h4'];o.push(hkRem().quiet);S.hk.list=[];o.push(hkRem().on);S.hk=JSON.parse(s);return o}");chk(r==['2026-12-24','','2026-12-24',False],f'nur Wöchentliches: Ruhe bis zum Tag davor {r}')
        s=await q.evaluate(LAST);chk(not re.search('Muster',json.dumps(s,ensure_ascii=False)),'Mitteilung nennt keine Einträge')
        J=rd('java','de','joschy','homegym','Reminder.java');chk(all(x in J for x in('REMIND_H','NID_H = 4713','openToday(today()','scheduleH(c);','"hremOn", false')) and 'x.optBoolean("on", false)' in rd('java','de','joschy','homegym','Bridge.java'),'Android: eigener Alarm über den vorhandenen Empfänger, ohne Angabe aus')
        M=rd('android','AndroidManifest.xml');chk(M.count('<uses-permission')==12 and 'INTERNET' not in M,'keine neue Berechtigung')
        # ---------- 6) Alltag, Export, Backup ----------
        await q.evaluate("()=>{S.hk.list.forEach(x=>x.s='2026-12-01');for(let i=1;i<20;i++)S.hk.days[dkShift(todayKey(),-i)]=['h1',...(i%2?['h2']:[]),...(i===3?['h4']:[])];save()}")
        VW="()=>[...document.querySelectorAll('#hkWeek .hkwr:not(.hkh)')].map(r=>r.querySelector('.hkn').textContent+' '+r.querySelectorAll('.hkc.on').length+' '+r.querySelector('.hkz').textContent)"
        await q.click('[data-tab=hist]');await q.evaluate("()=>{HSUB='alltag';renderHist()}");r=await q.evaluate(VW);chk(r==['Muster A 3 3/3','Muster B 2 2/3','Muster C 1 1/3','Muster Woche 0 –'],f'Wochenübersicht {r}');await q.click('[data-hkw="1"]');r=await q.evaluate(VW);chk(r==['Muster A 7 7/7','Muster B 4 4/7','Muster C 0 0/7','Muster Woche 1 ✓'],f'letzte Woche {r}')
        await q.click('[data-hkdk="2026-12-15"] >> nth=0');await q.click('#sheet [data-hk=h3]');await q.click('#hkDayOk');chk((await q.evaluate(VW))[2]=='Muster C 1 1/7','Tag antippen trägt nach')
        await q.evaluate("()=>{const d=S.hk.list.find(x=>x.id==='h2');S.hk.list=S.hk.list.filter(x=>x!==d);S.hk.old=[{id:'h2',n:d.n,a:d.a}];save()}")
        r=await q.evaluate("()=>{const d=expData('4w');const t=k=>d.tage.find(x=>x.datum===k).taeglich;const c=expCsv(d);return[t('2026-12-22'),t('2026-11-27'),c.split('\\r\\n')[0].endsWith('Häkchen'),c.includes('Muster A + Muster B')||c.includes('Muster A + Muster C + Muster B')]}");chk(r[0]==[{'name':'Muster A','menge':'99 Tropfen','erledigt':True},{'name':'Muster C','menge':'7 Löffel','erledigt':False},{'name':'Muster B','menge':None,'erledigt':True}] and r[1] is None and r[2] and r[3],f'Export je Tag, auch Gelöschtes {r}')
        t=await q.evaluate("backupText()");r=await q.evaluate("(t)=>{const a=parseBackup(t).st;return[JSON.stringify(a.hk)===JSON.stringify(hkNorm(S.hk))&&Object.keys(a.hk.days).length===Object.keys(S.hk.days).length]}",t);chk(r==[True],'Backup enthält Liste und Häkchen')
        r=await q.evaluate("""(t)=>{const d=JSON.parse(t);d.state.hk={on:'ja',list:[{id:'h1',n:'A'},{id:'h1',n:'B'},{id:'x',n:'C'},{id:'h9',n:''},null,{id:'h3',n:'D'.repeat(99),p:'z',wd:12,s:'morgen'}],days:{'2026-12-01':['h1','h1','weg'],kaputt:['h1'],'2026-12-02':5},remT:'25:99',rem:1};const a=parseBackup(JSON.stringify(d)).st.hk;const c=hkNorm(a);return[a.on,a.list.map(x=>[x.id,x.n.length,x.p,x.wd]),a.days,a.remT,a.rem,JSON.stringify(a)===JSON.stringify(c)]}""",t);chk(r==[False,[['h1',1,'d',7],['h3',28,'d',7]],{'2026-12-01':['h1']},'20:00',False,True],f'kaputte Daten werden bereinigt {r}')
        qo=await ctx(u=UO);r=await qo.evaluate("(t)=>{const a=parseBackup(t).st;return[a.history.length,Object.keys(a.daily.days).length,a.hk.list.length]}",t);n=await q.evaluate("[S.history.length,Object.keys(S.daily.days).length,3]");chk(r==n,f'3.31 liest das Backup und behält das Feld {r}')
        o=await qo.evaluate(DATA,{'days':30,'today':G});await put(qo,o);t31=await qo.evaluate("backupText()");r=await q.evaluate("(t)=>{const a=parseBackup(t).st;return[a.history.length,a.hk===undefined]}",t31);chk(r==[len(o['history']),True],f'Backup aus 3.31 lesbar {r}');await qo.context.close()
        # ---------- 7) Maße, Designs ----------
        await q.context.close()
        for w,h in((360,780),(412,915)):
            q=await page({'today':G},w=w,h=h);await q.evaluate("()=>{S.hk.list.forEach(x=>x.s='2026-12-01');S.hk.rem=true;save();renderHome()}");a=await q.evaluate(AUD,'#hkCard');await q.click('[data-tab=set]');await q.evaluate("setOpenAll()");a+=await q.evaluate(AUD,'#hkSet');await q.click('[data-hke=h4]');a+=await q.evaluate(AUD,'#sheet');await q.evaluate("closeSheet()");await q.evaluate("()=>{go('hist');HSUB='alltag';renderHist()}");a+=await q.evaluate(AUD,'#hkWeek');chk(not a,f'{w}×{h}: Schrift, Tippflächen, Überstand {a}')
            if w==412:
                bad=await q.evaluate("""()=>{const L=c=>{const m=c.match(/[\\d.]+/g).map(Number);const f=v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4};return .2126*f(m[0])+.7152*f(m[1])+.0722*f(m[2])};const o=[];go('home');for(const t of THEME_KEYS){applyTheme(t);S.hk.days[todayKey()]=['h1'];renderHome();const i=$('#hkCard .hkb[aria-pressed=true] i');const a=L(getComputedStyle(i).backgroundColor),b=L(getComputedStyle(i).color);const c=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);if(c<3)o.push(t+' '+c.toFixed(1))}return o}""");chk(not bad,f'Häkchen in allen 8 Designs erkennbar {bad}')
            await q.context.close()
        # ---------- 8) Texte ----------
        H=rd('src','haken.js');X=re.sub(r'/\*.*?\*/','',H,flags=re.S);bad=re.findall(r'gesund|wirkt|hilft|solltest|empfohlen|Dosis|Mangel|vor dem Essen|nach dem Essen|Arzt',X);chk(not bad and 'gibt keine Empfehlungen' in X and '@ Joschy' in H,f'keine Aussagen zu Wirkung, Menge oder Einnahme {bad}')
        chk(not errs,f'keine Fehler in der Konsole {errs[:4]}');await b.close()
try:asyncio.run(main())
except Exception as e:
    import traceback;traceback.print_exc();fails.append('Abbruch');print('FAIL Abbruch '+str(e)[:300])
finally:srv.kill();srv2.kill()
print('ALL OK' if not fails else 'FAILS: '+str(len(fails)));sys.exit(1 if fails else 0)
