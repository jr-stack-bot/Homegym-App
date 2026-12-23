# Homegym 3.34 @ Joschy – t62: Daten überleben Abschuss, kaputte Stände, volle Speicher, späte Tipper
# 0) Java: KeepFile (Spiegeldatei) und LinkLogic mit java, Quelltext (noBackup, onPause, WebView-Absturz, keine neue Berechtigung)
# 1) Spiegeldatei: neu, gleich, älter, kaputt, gelöscht, eingespielt, Brücke fehlt, Brücke wirft Fehler, localStorage weg/unlesbar/voll, nie im Backup, ein Aufruf je Tipp
# 2) unlesbarer Stand (klein und groß) bleibt als Kopie, Hinweis, Rohdaten sichern; Einspielen löscht nie zuerst
# 3) kaputte Einträge halten den Start nicht auf, heile Stände bleiben unverändert; Notbildschirm
# 4) 1000 Tage Checks/Häkchen bleiben  5) spät gespeichert, Uhr zurück, Stopp doppelt  6) Name des Backups
# 7) zwei Stände, die sich widersprechen: nie gewinnt der leere oder deutlich ärmere, außer mit Absicht; Lesefehler, Kopien
import os as _os
_REPO=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_OUTDIR=_os.environ.get('HOMEGYM_OUT',_os.path.join(_REPO,'out'))
_SHOTS=_os.environ.get('HOMEGYM_SHOTS','/tmp/homegym-shots-t62/');_os.makedirs(_SHOTS,exist_ok=True)
import asyncio,datetime,subprocess,time,sys,json,re,tempfile
from playwright.async_api import async_playwright
srv=subprocess.Popen([sys.executable,'-m','http.server','9162','-d',_OUTDIR],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
U='http://127.0.0.1:9162/index.html?nosplash=1'
DATA=open(_os.path.join(_REPO,'tests','t52_data.js'),encoding='utf-8').read()
rd=lambda *p:open(_os.path.join(_REPO,*p),encoding='utf-8').read()
fails=[]
def chk(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg,flush=True);(None if c else fails.append(msg))
# Attrappe: die „Datei“ liegt in sessionStorage (überlebt Neuladen, unabhängig von localStorage). __keepBad = Prüfsumme falsch, __keepErr = jede Funktion wirft
BASE="""window.__log=[];window.Android={trainingState:()=>{},isVisible:()=>true,restEnd:()=>'0',wasPlayed:()=>false,setVolKey:()=>{},setSystemBars:()=>{},exit:()=>{},
 saveBackup:(t,n)=>{__log.push(['bk',n,t])},saveFile:(t,n)=>{__log.push(['file',n,t]);setTimeout(()=>hgBackupSaved(true,'Downloads/'+n),5)},openBackup:()=>{__log.push(['open'])}};"""
# __lsErr = so viele Lesefehler von localStorage beim Start (das kleine Skript für das Design liest zuerst)
LSERR="""(()=>{const g=Storage.prototype.getItem,s=sessionStorage;let n=+(g.call(s,'__lsErr')||0);Storage.prototype.getItem=function(k){if(this===localStorage&&k==='homegym.v1'&&n>0){n--;throw new DOMException('weg','UnknownError')}return g.call(this,k)};window.__lsOk=()=>{n=0}})();"""
KEEP="""(()=>{const F='__keep',s=sessionStorage,e=()=>{if(s.getItem('__keepErr'))throw new Error('klemmt');if(s.getItem('__keepErr1')){s.removeItem('__keepErr1');throw new Error('klemmt einmal')}};Object.assign(window.Android,{
 keep:(t,n)=>{e();__log.push(['keep',+n]);s.setItem(F,JSON.stringify({t,n:+n}))},keepNr:()=>{e();const f=JSON.parse(s.getItem(F)||'null');return String(f?f.n:-1)},
 keepText:()=>{e();const f=JSON.parse(s.getItem(F)||'null');return f&&!s.getItem('__keepBad')?f.t:''},keepFlush:()=>{e();__log.push(['flush']);return true},keepDrop:()=>{e();__log.push(['drop']);s.removeItem(F);return true}})})();"""
def java():
    env=dict(_os.environ);env.pop('JAVA_TOOL_OPTIONS',None);d=tempfile.mkdtemp(prefix='hg-t62-');J='java/de/joschy/homegym/'
    for a,n in(('KeepFile',17),('LinkLogic',49)):
        r=subprocess.run(['javac','-encoding','UTF-8','-d',d,_os.path.join(_REPO,J+a+'.java'),_os.path.join(_REPO,'tests/java/'+a+'Test.java')],capture_output=True,text=True,env=env)
        if r.returncode:chk(False,f'{a}: kompiliert {r.stderr[-300:]}');continue
        r=subprocess.run(['java','-Dstdout.encoding=UTF-8','-cp',d,'de.joschy.homegym.'+a+'Test'],capture_output=True,text=True,env=env);L=r.stdout.splitlines()
        for l in L:
            if l.startswith('FAIL '):chk(False,'Java: '+l[5:])
        chk(r.returncode==0 and sum(l.startswith('ok') for l in L)>=n,f'Java {a}: {sum(l.startswith("ok") for l in L)} Prüfungen grün')
    M,B,P=(rd('java','de','joschy','homegym',f+'.java') for f in('MainActivity','Bridge','Photos'));mf=rd('android','AndroidManifest.xml')
    chk('getNoBackupFilesDir()' in M and M.count('stand(this).flush(0)')==2 and B.count('MainActivity.stand(a)')==5,'Nativ: Datei im noBackup-Ordner, beim Verlassen sofort geschrieben')
    chk('onRenderProcessGone' in M and 'reviveOk' in M and 'recreate()' in M,'Nativ: WebView-Absturz lädt neu statt abzustürzen')
    chk('renameTo(f)' in P and 'passt nicht mehr in den Speicher' in P and 'shownName(' in M,'Nativ: Foto erst fertig, dann umbenannt; echter Dateiname beim Backup')
    chk(mf.count('<uses-permission')==12 and 'INTERNET' not in mf,'keine neue Berechtigung')
async def main():
  java()
  async with async_playwright() as p:
    b=await p.chromium.launch();er=[]
    async def page(init=BASE+KEEP,now=None):
        c=await b.new_context(viewport={'width':360,'height':780},locale='de-DE',timezone_id='Europe/Berlin');
        if init:await c.add_init_script(init)
        q=await c.new_page();q.on('pageerror',lambda e:er.append(str(e)))
        if now:await q.clock.install(time=now)
        await q.goto(U);await q.wait_for_timeout(200);return q
    async def re_(q):
        await q.reload();await q.wait_for_timeout(300)
    async def put(q,ls,keep=None,nr=None,**f):
        """localStorage und „Datei“ setzen, neu starten"""
        await q.evaluate("""([ls,k,n,f])=>{window.__hgLock=true;if(window.KP!==undefined||typeof kpDrop==='function')try{clearTimeout(KP.q);KP.t=null}catch(e){}localStorage.clear();sessionStorage.clear();if(ls!=null)localStorage.setItem('homegym.v1',ls);if(k!=null)sessionStorage.setItem('__keep',JSON.stringify({t:k,n}));for(const x in f)sessionStorage.setItem(x,String(f[x]))}""",[ls,keep,nr,f]);await re_(q)
    N="()=>({n:S.history.length,sv:S.sv,ls:(JSON.parse(localStorage.getItem('homegym.v1')||'{}').history||[]).length,k:(()=>{try{const f=JSON.parse(sessionStorage.getItem('__keep')||'null');return f?[f.n,JSON.parse(f.t).history.length]:null}catch(e){return null}})(),onb:!$('#onb').hidden})"
    q=await page();st=await q.evaluate(DATA,{'days':40});J=lambda s:json.dumps(s,ensure_ascii=False,separators=(',',':'))
    def mk(n,sv=None):
        s=json.loads(json.dumps(st));s['history']=s['history'][:n]
        if sv is not None:s['sv']=sv
        return J(s)
    old=json.loads(mk(3));bk=J({'app':'homegym','kind':'backup','v':5,'appVer':'3.29','created':'2026-01-01T10:00:00Z','state':old})
    # ---------- 1) Spiegeldatei ----------
    async def teil1():
        q=await page()
        await put(q,mk(5));r=await q.evaluate(N);chk(r['n']==5 and r['ls']==5 and r['k'] and r['k'][1]==5 and r['k'][0]==r['sv']>=1,f'erster Start nach dem Update: Datei wird angelegt {r}')
        await put(q,mk(5,10),mk(8,25),25);r=await q.evaluate(N);chk(r['n']==8 and r['ls']==8 and r['sv']>=25,f'Datei neuer (App wurde abgeschossen): nichts verloren {r}')
        await put(q,mk(5,10),mk(8,10),10);r=await q.evaluate(N);chk(r['n']==5,f'gleiche Nummer: localStorage gilt {r}')
        await put(q,mk(8,30),mk(5,12),12);r=await q.evaluate(N);chk(r['n']==8 and r['k'] and r['k'][1]==8 and r['k'][0]>=30,f'Datei älter: nie zurück, Datei wird nachgezogen {r}')
        await put(q,mk(8,30),mk(5,99),99,__keepBad=1);r=await q.evaluate(N);await q.evaluate("save()");await q.wait_for_timeout(30);r2=await q.evaluate(N)
        chk(r['n']==8 and (r2['sv'] or 0)>99,f'Datei kaputt: localStorage gilt, nächste Nummer liegt darüber {r2}')
        await put(q,None,mk(8,40),40);r=await q.evaluate(N);chk(r['n']==8 and not r['onb'],f'localStorage leer: Stand aus der Datei, keine Einrichtung {r}')
        await put(q,mk(8,40)[:-30],mk(8,40),40);r=await q.evaluate(N);chk(r['n']==8 and not r['onb'],f'localStorage unlesbar: Stand aus der Datei {r}')
        await put(q,mk(5,10),'{"x":[1,2',50);r=await q.evaluate(N);chk(r['n']==5,'Datei mit halbem Text: localStorage gilt')
        await put(q,mk(6,10),mk(8,50),50,__keepErr=1);r=await q.evaluate(N);await q.evaluate("S.body.push({d:'2020-01-01',kg:70});save()");await q.wait_for_timeout(30)
        chk(r['n']==6 and await q.evaluate("JSON.parse(localStorage.getItem(KEY)).body.some(x=>x.d==='2020-01-01')&&!$('#saveErr')"),'Brücke wirft Fehler: App läuft und speichert wie bisher')
        await put(q,mk(8,10));r=await q.evaluate("async()=>{startSession('A');S.session.phase='work';S.session.wu=null;save();renderTrain();await new Promise(r=>setTimeout(r,30));__log.length=0;$('#doneSet').click();const a=__log.filter(x=>x[0]==='keep').length;await new Promise(r=>setTimeout(r,30));return[a,__log.filter(x=>x[0]==='keep').length]}")
        chk(r==[0,1],f'„Satz erledigt“: Übergabe erst nach dem Tipp und nur einmal {r}')
        await q.evaluate("$('#rs').click()");r=await q.evaluate("()=>{const f=JSON.parse(sessionStorage.getItem('__keep')||'null');return f&&JSON.parse(f.t).session.log[0].sets[0].done}");chk(r is True,'der erledigte Satz steht in der Datei')
        # Backup
        await put(q,mk(8,70),mk(8,70),70);r=await q.evaluate("()=>{const o=JSON.parse(backupText());return['sv' in o.state,o.state.history.length,/foto|base64/i.test(JSON.stringify(o).slice(0,5e4))]}");chk(r[0] is False and r[1]==8 and not r[2],'Backup ohne Nummer und ohne Fotos')
        async with q.expect_navigation():await q.evaluate("t=>applyBackup(parseBackup(t).st)",bk)
        await q.wait_for_timeout(300);r=await q.evaluate(N);chk(r['n']==3 and r['ls']==3 and r['k'] and r['k'][1]==3 and (r['sv'] or 0)>70,f'eingespieltes altes Backup gewinnt gegen beide {r}')
        # localStorage auf der Platte war noch alt → die Datei mit dem Backup gewinnt weiter
        k=await q.evaluate("sessionStorage.getItem('__keep')");k=json.loads(k) if k else {'t':None,'n':None};await put(q,mk(8,70),k['t'],k['n']);r=await q.evaluate(N);chk(r['n']==3,'auch wenn die App direkt nach dem Einspielen abgeschossen wird')
        # alles löschen
        await put(q,mk(8,80),mk(8,80),80);await q.evaluate("()=>{go('set');$('#reset').click();$('#cOk').click()}");await q.wait_for_timeout(50);L=await q.evaluate("__log.map(x=>x[0])");r=await q.evaluate(N)
        chk('drop' in L and 'flush' in L[L.index('drop'):] and r['n']==0 and r['k'] and r['k'][1]==0 and r['onb'] and r['k'][0]>80,f'„Alle Daten löschen“ leert beide {r}')
        k=await q.evaluate("sessionStorage.getItem('__keep')");k=json.loads(k) if k else {'t':None,'n':None};await put(q,mk(8,80),k['t'],k['n']);r=await q.evaluate(N);chk(r['n']==0 and r['onb'],'gelöschte Daten kommen auch nach einem Abschuss nicht wieder')
        # Speicher voll: Datei führt weiter
        await put(q,mk(8,90));r=await q.evaluate("async()=>{const o=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(this===localStorage)throw new DOMException('voll','QuotaExceededError');return o.call(this,k,v)};S.body.push({d:'2021-02-03',kg:71});save();await new Promise(r=>setTimeout(r,30));const e=!!$('#saveErr');Storage.prototype.setItem=o;window.__hgLock=true;return e}")
        await re_(q);chk(r and await q.evaluate("S.body.some(x=>x.d==='2021-02-03')"),'localStorage voll: Hinweis wie bisher, nach dem Neustart ist der Eintrag trotzdem da')
        # ohne Brücke
        for init,nm in((BASE,'ältere APK'),(None,'Browser')):
            z=await page(init);await put(z,mk(5));r=await z.evaluate("()=>{save();return[S.history.length,'sv' in S,JSON.parse(localStorage.getItem(KEY)).history.length]}");chk(r==[5,False,5],f'ohne Spiegel-Brücke ({nm}): wie bisher, kein neues Feld {r}');await z.context.close()
    # ---------- 2) unlesbar, einspielen ----------
    async def teil2():
        z=await page(BASE)
        await put(z,mk(5)[:-40]);r=await z.evaluate("[(localStorage.getItem(KEY+'.defekt')||'').length,!!$('#badSave'),$('#onb').innerText]");chk(r[0]>1000 and r[1] and 'nicht lesbar' in r[2].lower(),'unlesbarer Stand: Kopie und Hinweis in der Einrichtung')
        await z.screenshot(path=_SHOTS+'t62_unlesbar.png',full_page=True)
        r=await z.evaluate("async()=>{const b=$('#badSave');if(!b)return null;b.click();await new Promise(r=>setTimeout(r,40));const f=__log.find(x=>x[0]==='file');return[f&&f[1],f&&f[2].length,!!S.bkLast]}");chk(r and r[0].startswith('homegym-rohdaten-') and r[1]>1000 and not r[2],f'Rohdaten sichern: Datei, zählt nicht als Backup {r}')
        big=json.loads(mk(5));big['pad']='x'*3000000;T=J(big)[:-40]
        await put(z,T);r=await z.evaluate("()=>{save();return[(localStorage.getItem(KEY+'.defekt')||'').length,!!$('#badSave')]}");chk(r==[len(T),True],f'unlesbarer Stand mit 3 Mio. Zeichen: Kopie vollständig, auch nach dem Speichern {r}')
        async with z.expect_navigation():await z.evaluate("t=>applyBackup(parseBackup(t).st)",bk)
        await z.wait_for_timeout(300);r=await z.evaluate("[S.history.length,badRaw?badRaw().length:0]") if await z.evaluate("typeof badRaw==='function'") else [0,0];chk(r==[3,len(T)],'Backup daneben einspielen: Kopie bleibt, solange Platz ist')
        await z.evaluate("openBackup()");r=await z.evaluate("[!!$('#badDel'),$('#sheet').innerText]");chk(r[0] and 'homegym-auto' in r[1],'Blatt „Backup“: Kopie löschen möglich, Auto-Dateien genannt');await z.screenshot(path=_SHOTS+'t62_backup.png')
        await put(z,mk(7));big['pad']='x'*5300000
        r=await z.evaluate("s=>{applyBackup(s);return[JSON.parse(localStorage.getItem('homegym.v1')||'{\"history\":[]}').history.length,$('#toast').innerText,!!window.__hgLock]}",big);chk(r[0]==7 and not r[2],f'zu großes Backup: der alte Stand bleibt {r}')
    # ---------- 3) kaputte Einträge, Notbildschirm ----------
    async def teil3():
        z=await page(BASE)
        def br(f):
            s=json.loads(mk(9));f(s);return J(s)
        er.clear();bad=[]
        for nm,f,n in(('null',lambda s:s['history'].insert(2,None),9),('ohne log',lambda s:s['history'][2].pop('log'),8),('ohne sets',lambda s:s['history'][2]['log'][0].pop('sets'),9),('Übung unbekannt',lambda s:s['history'][2]['log'][0].update(ex='weg'),9),('Satz null',lambda s:s['history'][2]['log'][0]['sets'].append(None),9),
            ('Gewicht null',lambda s:s['body'].insert(0,None),9),('Verlauf kein Feld',lambda s:s.update(history={}),0),('Training unbekannt',lambda s:s.update(session={'phase':'work','plan':'A','week':1,'ei':0,'si':0,'start':1,'items':[{'ex':'weg','sets':3,'lo':5,'hi':8}],'log':[{'ex':'weg','sets':[{'w':1,'r':1}]}],'warm':[]}),9)):
            await put(z,br(f));r=await z.evaluate("()=>[S.history.length,$('#v-home').children.length>0,!!$('#startBtn'),(localStorage.getItem(KEY+'.teile')||'').length>1,!!window.__hgUp]")
            if r!=[n,True,True,True,True]:bad.append((nm,r))
        chk(not bad and not er,f'8 Arten kaputter Einträge: App startet, Rest bleibt, Teile aufgehoben {bad} {er[:2]}')
        await put(z,mk(9));a=await z.evaluate("JSON.stringify(S.history)");chk(a==J(json.loads(mk(9))['history']) and await z.evaluate("localStorage.getItem(KEY+'.teile')") is None,'heiler Verlauf: Zeichen für Zeichen unverändert')
        w=await page(BASE+"""if(sessionStorage.getItem('__boom')){const t=Date.prototype.toLocaleDateString;Date.prototype.toLocaleDateString=function(){throw new Error('Testfehler')}}""")
        await put(w,mk(6),None,None,__boom=1);r=await w.evaluate("()=>{const n=document.getElementById('hgNot');return[!!n,n&&n.innerText,JSON.parse(localStorage.getItem('homegym.v1')).history.length]}")
        chk(r[0] and 'Neu versuchen' in r[1] and 'Rohdaten sichern' in r[1] and 'Backup wiederherstellen' in r[1] and '@ Joschy' in r[1] and r[2]==6,f'Start bricht ab: Notbildschirm mit drei Wegen, Daten unberührt {str(r[1])[:60]}')
        if r[0]:
            await w.screenshot(path=_SHOTS+'t62_not.png');m=await w.evaluate("()=>[...document.querySelectorAll('#hgNot button')].every(b=>b.getBoundingClientRect().height>=44)&&[...document.querySelectorAll('#hgNot *')].every(e=>parseFloat(getComputedStyle(e).fontSize)>=12)&&document.getElementById('hgNot').scrollWidth<=innerWidth");chk(m,'Notbildschirm: Tippflächen und Schrift groß genug')
            r=await w.evaluate("()=>{document.getElementById('hgNotRaw').click();const f=__log.find(x=>x[0]==='file');document.getElementById('hgNotBk').click();const o=__log.some(x=>x[0]==='open');hgBackupLoaded('quatsch');const s=document.getElementById('hgNotSay').textContent;return[JSON.parse(f[2]).history.length,o,s]}");chk(r[0]==6 and r[1] and 'kein lesbares' in r[2],f'Rohdaten vollständig, falsche Datei wird abgelehnt {r}')
            await w.evaluate("t=>{sessionStorage.removeItem('__boom');hgBackupLoaded(t)}",bk)
            async with w.expect_navigation():await w.evaluate("document.getElementById('hgNotOk').click()")
            await w.wait_for_timeout(300);chk(await w.evaluate("[S.history.length,!!window.__hgUp,!document.getElementById('hgNot')]")==[3,True,True],'Backup aus dem Notbildschirm: App startet wieder')
    # ---------- 4) viele Tage ----------
    async def teil4():
        z=await page(BASE)
        s=json.loads(mk(9));dk=await z.evaluate("()=>Array.from({length:1000},(_,i)=>dkShift(todayKey(),-i))");s['daily']['days']={k:{'sl':7,'en':3,'mk':2} for k in dk};s['hk']={'v':1,'on':True,'list':[{'id':'h1','n':'Beispiel','a':'','p':'d','wd':7,'s':'2000-01-01'}],'days':{k:['h1'] for k in dk},'rem':False,'remT':'20:00'};s['yoga']={'start':None,'done':{},'log':[{'date':k+'T10:00:00.000Z','kind':'quick','dur':300,'n':5} for k in dk[:900]]}
        await put(z,J(s));chk(await z.evaluate("[Object.keys(S.daily.days).length,Object.keys(S.hk.days).length]")==[1000,1000],'1000 Tage Morgen-Checks und Häkchen bleiben')
        await z.evaluate("()=>{yStart('quick');yFinish()}");chk(await z.evaluate("S.yoga.log.length")==901,'901 Yoga-Einheiten bleiben');await z.context.close()
    # ---------- 5) späte Tipper, Uhr, Stopp ----------
    async def teil5():
        q=await page(BASE,'2026-12-22T18:35:00+01:00');GO="startSession('A');S.session.phase='work';S.session.wu=null;save();renderTrain()"
        await put(q,mk(9));await q.evaluate(GO);await q.clock.fast_forward(30*60000);await q.evaluate("$('#doneSet').click();$('#rs').click();S.session.phase='done';save();renderTrain()")
        await q.clock.fast_forward(12*3600000);await q.evaluate("$('#saveS').click()");r=await q.evaluate("()=>{const h=S.history.at(-1);return[dkey(h.date),h.dur,$('#toast').innerText]}");chk(r[0]=='2026-12-22' and 2000<=r[1]<=2200 and '22' in r[2],f'am nächsten Morgen gespeichert: Tag und Dauer vom letzten Satz {r}')
        await q.evaluate(GO);await q.evaluate("$('#doneSet').click();$('#rs').click();S.session.phase='done';save();renderTrain()");await q.clock.fast_forward(2*3600000);await q.evaluate("$('#saveS').click()");r=await q.evaluate("[S.history.at(-1).dur,Date.now()-new Date(S.history.at(-1).date)<5000]");chk(r[0]>=7200 and r[1],f'unter 3 Stunden: wie bisher {r}')
        await q.evaluate(GO);await q.evaluate("$('#doneSet').click()");now=await q.evaluate("Date.now()");await q.clock.set_system_time(datetime.datetime.fromtimestamp(now/1000-7200,datetime.timezone.utc));await q.clock.run_for(600);r=await q.evaluate("$('#rt').textContent");chk(re.match(r'[1-5]:\d\d$',r),f'Uhr 2 h zurück: Pause bleibt kurz ({r})')
        await q.evaluate("$('#rs').click();S.session.phase='done';save();renderTrain();$('#saveS').click()");chk(await q.evaluate("S.history.at(-1).dur")>=0,'Uhr zurück: keine Minus-Dauer')
        er.clear();await q.evaluate(GO);await q.evaluate("()=>{startHold(30,false);const h=$('#hStop');h.click();h.click()}");chk(not er,f'Halten: zweimal Stopp ohne Fehler {er[:1]}')
    # ---------- 6) Backup-Name ----------
    async def teil6():
        q=await page(BASE)
        await q.evaluate("exportBackup()");r=await q.evaluate("__log.filter(x=>x[0]==='bk').at(-1)[1]");chk(re.fullmatch(r'homegym-backup-\d{4}-\d\d-\d\d_\d{4}\.json',r),f'Backup von Hand mit Tag und Uhrzeit: {r}')
    # ---------- 7) Zwei Stände, die sich widersprechen (Abnahme M1–M4) ----------
    async def teil7():
        q=await page(BASE+KEEP+LSERR);ALT="[1,2,3].map(i=>localStorage.getItem('homegym.v1.alt'+(i>1?i:''))).filter(Boolean).map(t=>JSON.parse(t).history.length)"
        leer=lambda sv,**k:J({'settings':{},'history':[],'next':0,'session':None,'body':[],'sv':sv,**k})
        await put(q,mk(5),None,None,__lsErr=99);r=await q.evaluate("()=>{const n=document.getElementById('hgNot'),t=n&&n.innerText;__lsOk();return[!!n,t,JSON.parse(localStorage.getItem('homegym.v1')).history.length,sessionStorage.getItem('__keep'),__log.filter(x=>x[0]==='keep').length]}")
        chk(r[0] and 'Neu versuchen' in r[1] and 'nicht lesbar' in r[1] and r[2:]==[5,None,0],f'localStorage nicht lesbar: Notbildschirm, kein leerer Stand gespeichert oder gespiegelt {r[2:]}')
        await q.evaluate("sessionStorage.removeItem('__lsErr')")
        async with q.expect_navigation():await q.evaluate("document.getElementById('hgNotTry')?document.getElementById('hgNotTry').click():location.reload()")
        await q.wait_for_timeout(300);r=await q.evaluate(N);chk(r['n']==5 and r['k'] and r['k'][1]==5,f'„Neu versuchen“: alle Daten da {r}')
        await put(q,mk(5),None,None,__lsErr=3);await q.evaluate("__lsOk()");r=await q.evaluate(N);chk(r['n']==5 and r['ls']==5,f'kurzer Lesefehler: zweiter Versuch klappt {r}')
        await put(q,mk(5),leer(7),7);r=await q.evaluate(N);chk(r['n']==5 and r['ls']==5 and r['k'][1]==5 and r['sv']>7,f'M1: leere Datei verdrängt keine Daten von 3.33 {r}')
        await put(q,mk(10),mk(5,20),20);r=await q.evaluate(N);chk(r['n']==10 and await q.evaluate(ALT)==[5],f'Stand ohne Nummer mit mehr Einheiten gewinnt, der andere bleibt als Kopie {r}')
        await put(q,mk(5),mk(8,20),20);r=await q.evaluate(N);chk(r['n']==8,'Stand ohne Nummer mit weniger Einheiten: Datei gilt')
        await put(q,mk(9,30),leer(40),40);r=await q.evaluate(N);chk(r['n']==9 and r['k'][1]==9 and r['sv']>40,f'leere Datei mit höherer Nummer verliert {r}')
        await put(q,leer(40),mk(9,30),30);r=await q.evaluate(N);chk(r['n']==9 and r['ls']==9 and r['sv']>40,f'leeres localStorage mit höherer Nummer verliert {r}')
        await put(q,mk(9,30),mk(3,40),40);r=await q.evaluate(N);r2=await q.evaluate(ALT);await re_(q);chk(r['n']==9 and r2==[3] and await q.evaluate(ALT)==[3],f'deutlich ärmer (3 statt 9) verliert, bleibt genau einmal als Kopie {r} {r2}')
        bad=[]
        for nm,f in(('Morgen-Checks',lambda s:s['daily']['days'].clear()),('Körpergewicht',lambda s:s.update(body=[])),('Yoga',lambda s:s.update(yoga={'log':[]})),('Kampf',lambda s:s.update(fight={'v':1,'log':[]}))):
            v=json.loads(mk(9,30));v['yoga']={'start':None,'done':{},'log':[{'date':f'2026-0{i}-01T10:00:00.000Z','kind':'quick','dur':300,'n':5} for i in range(1,7)]};v['fight']={'v':1,'high':False,'day':5,'log':[{'date':f'2026-0{i}-02T10:00:00.000Z','dur':900,'focus':'mix','stage':1,'quick':True,'partner':False,'rounds':3,'n':5,'of':5} for i in range(1,7)]}
            a=J(v);f(v);v['sv']=40;c="[Object.keys(S.daily.days).length,S.body.length,S.yoga.log.length,S.fight.log.length]"
            await put(q,a,J(v),40);x=await q.evaluate(c);
            if min(x)<4:bad.append((nm,x))
        chk(not bad,f'auch fehlende Morgen-Checks, Gewichte, Yoga oder Kampf-Einheiten zählen als ärmer {bad}')
        await put(q,mk(9,10),mk(8,12),12);r=await q.evaluate(N);chk(r['n']==8 and await q.evaluate(ALT)==[],f'einzelne gelöschte Einheit: neuerer Stand gilt, keine Kopie {r}')
        # Absicht: löschen und kleineres Backup, jeweils gleich danach abgeschossen, auch wenn localStorage noch von 3.33 ist
        for alt in(mk(9,30),mk(9)):
            await put(q,alt);await q.evaluate("()=>{go('set');$('#reset').click();$('#cOk').click()}");await q.wait_for_timeout(40);k=json.loads(await q.evaluate("sessionStorage.getItem('__keep')") or '{"t":null,"n":null}');await put(q,alt,k['t'],k['n']);r=await q.evaluate(N);chk(r['n']==0 and r['onb'] and await q.evaluate("badKeys().length")==0,f'„Alles löschen“ und Abschuss: bleibt gelöscht, auch keine Kopie {r}')
            await put(q,alt)
            async with q.expect_navigation():await q.evaluate("t=>applyBackup(parseBackup(t).st)",bk)
            await q.wait_for_timeout(250);k=json.loads(await q.evaluate("sessionStorage.getItem('__keep')") or '{"t":null,"n":null}');await put(q,alt,k['t'],k['n']);r=await q.evaluate(N);chk(r['n']==3 and await q.evaluate(ALT)==[9],f'kleineres Backup eingespielt und Abschuss: Backup gilt, alter Stand als Kopie {r}')
        # M6: in der laufenden App viel weggeräumt (auch in Schritten), danach weiter gearbeitet und abgeschossen, localStorage noch alt
        for nm,js in(('Einheiten',"S.history=S.history.slice(0,2);save()"),('Einheiten einzeln',"while(S.history.length>2){S.history.pop();save()}"),('Morgen-Checks',"S.daily.days={};save()"),('Körpergewicht',"S.body=[];save()")):
            alt=mk(9,30);await put(q,alt);c="[S.history.length,Object.keys(S.daily.days).length,S.body.length]";v0=await q.evaluate(c);await q.evaluate("()=>{"+js+";S.settings.goal=4;save()}");v1=await q.evaluate(c);await q.wait_for_timeout(40);k=json.loads(await q.evaluate("sessionStorage.getItem('__keep')"));await put(q,alt,k['t'],k['n'])
            r=await q.evaluate(c);g=await q.evaluate("S.settings.goal");chk(v0!=v1 and r==v1 and g==4,f'M6: {nm} selbst weggeräumt und Abschuss: bleibt weg {v0} → {r}, erwartet {v1}');z=await q.evaluate("JSON.parse(JSON.stringify(S))");await put(q,leer(z['sv']+60),J(z),z['sv']);chk(await q.evaluate(c)==v1,f'M6: {nm}: ein leerer Stand gewinnt danach trotzdem nicht')
        await put(q,mk(9,30));r=await q.evaluate("()=>{const s=JSON.parse(backupText()).state;return Object.keys(s).filter(k=>/^sv/.test(k))}");chk(r==[],'Nummern stehen nie im Backup')
        # Datei klemmt nur beim Start
        await put(q,None,mk(9,30),30,__keepErr1=1);r=await q.evaluate(N);await q.evaluate("save()");await q.wait_for_timeout(30);r2=await q.evaluate(N);await re_(q);r3=await q.evaluate(N);chk(r2['k']==[30,9] and r3['n']==9,f'Datei klemmt beim Start, localStorage leer: Datei wird nicht überschrieben, nächster Start hat alles {r3}')
        await put(q,mk(9,30),mk(8,25),25,__keepErr1=1);await q.evaluate("S.body.push({d:'2020-01-01',kg:70});save()");await re_(q);r=await q.evaluate(N);chk(r['n']==9 and await q.evaluate("S.body.some(x=>x.d==='2020-01-01')") and r['k'][1]==9,'Datei klemmt beim Start: Arbeit dieser Sitzung bleibt, danach wieder gespiegelt')
        # M2
        v=json.loads(mk(5));v['history']+=[{'date':'2026-01-01T10:00:00.000Z','x':'k'*600} for _ in range(1200)];await put(q,J(v))
        r=await q.evaluate("()=>{const t=localStorage.getItem('homegym.v1.teile');let n=-1;try{n=JSON.parse(t).history.length}catch(e){}return[S.history.length,n]}");chk(r==[5,1205],f'M2: vor dem Entfernen bleibt der ganze Stand als Kopie {r}')
        r=await q.evaluate("async()=>{const a=localStorage.getItem('homegym.v1.teile');S.history.push(null);localStorage.setItem(KEY,JSON.stringify(S));return a.length}");await q.evaluate("window.__hgLock=true;sessionStorage.removeItem('__keep')");await re_(q);r2=await q.evaluate("[localStorage.getItem('homegym.v1.teile').length,!!localStorage.getItem('homegym.v1.teile2')]");chk(r2==[r,True],f'M2: zweite Kopie überschreibt die erste nicht {r2}')
        r=await q.evaluate("async()=>{openBackup();__log.length=0;const b=S.bkLast;$('#badSave').click();await new Promise(r=>setTimeout(r,60));return[__log.filter(x=>x[0]==='file').length,S.bkLast===b]}");chk(r==[2,True],f'Rohdaten sichern: jede Kopie eine Datei, zählt nicht als Backup {r}')
        # M3
        T=mk(5)[:-40];await put(q,T);v=json.loads(mk(7));v['pad']='x'*5300000;r=await q.evaluate("s=>{applyBackup(s);return[localStorage.getItem('homegym.v1.defekt'),$('#toast').innerText.length>0]}",v);chk(r[0]==T,'M3: Einspielen scheitert am Platz, die Kopie unlesbarer Daten ist noch da')
        # M4
        z=await page(BASE,'2026-12-22T23:20:00+01:00');await put(z,mk(9));await z.evaluate("startSession('A');S.session.phase='work';S.session.wu=null;save();renderTrain()");await z.clock.fast_forward(37*60000);await z.evaluate("$('#doneSet').click();$('#rs').click();S.session.phase='done';save();renderTrain()");await z.clock.fast_forward(8*3600000);await z.evaluate("$('#saveS').click()")
        r=await z.evaluate("()=>{const h=S.history.at(-1);return[dkey(h.date),h.dur,$('#toast').innerText]}");chk(r[0]=='2026-12-22' and 2500<=r[1]<=2560 and '22' in r[2],f'M4: letzter Satz 23:57 zählt zu diesem Tag, Dauer mit 5 min Zuschlag {r}')
    for f in(teil1,teil2,teil3,teil4,teil5,teil6,teil7):
        try:await f()
        except Exception as e:chk(False,f'{f.__name__} abgebrochen: {str(e)[:160]}')
    await b.close()
  print('ALL OK' if not fails else f'FAILS: {len(fails)}')
try:asyncio.run(main())
finally:srv.terminate()
sys.exit(1 if fails else 0)
