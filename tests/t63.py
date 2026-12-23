# Homegym 3.34 @ Joschy – t63: Feinschliff Bedienung, Figuren, Verlauf
# 1) laufendes Training mit gewählter Zeit zeigt diese Dauer  2) Meldungen werden nicht abgeschnitten (412 und 360)  3) Häkchen-Namen in 3 Spalten ganz lesbar, alle Designs
# 4) fünf Übungen mit dem richtigen Gerät, Holzhacker mit beiden Händen zusammen  6) Speichern im Morgen-Check sichtbar, danach oben  10) Rekorde je Übung einmal
# 13) Jahreszahl bei Einträgen aus einem anderen Jahr
# Gegen 3.33 (HOMEGYM_OUT = Ordner mit index.html aus releases/Homegym-3.33.apk) müssen diese Punkte rot sein.
# Aufruf: python3 -I tests/t63.py  (HOMEGYM_OUT = Ordner mit index.html, Standard out/)
import os as _os
_REPO=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_OUTDIR=_os.environ.get('HOMEGYM_OUT',_os.path.join(_REPO,'out'))
import asyncio,subprocess,time,sys,json,re,math
from playwright.async_api import async_playwright
srv=subprocess.Popen([sys.executable,'-m','http.server','9281','--bind','127.0.0.1','-d',_OUTDIR],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
U='http://127.0.0.1:9281/index.html?nosplash=1'
rd=lambda *a:open(_os.path.join(_REPO,*a),encoding='utf-8').read()
DATA=rd('tests','t52_data.js');LINK=re.search(r'MOCK="""(.*?)"""',rd('tests','t54.py'),re.S)[1]
fails=[]
def chk(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg,flush=True);(None if c else fails.append(msg))
G={'sl':7.5,'en':4,'mk':2,'wa':4}
# Beispiel-Einträge, erfunden; „Vitamin D + K2“ ist ein Vorschlag aus der App
HK={'v':1,'on':True,'list':[{'id':f'h{i+1}','n':n,'a':'','p':'d','wd':7,'s':'2026-01-01'} for i,n in enumerate(('Muster A','Muster B','Muster C','Vitamin D','Vitamin D + K2'))],'days':{},'rem':False,'remT':'20:00'}
def toasts():
    T=set()
    for f in sorted(_os.listdir(_os.path.join(_REPO,'src'))):
        if not f.endswith(('.js','.html')):continue
        for l in rd('src',f).split('\n'):
            for m in re.finditer(r'(?:toast|miNo)\(((?:[^()]|\([^()]*\))*)\)',l):
                for a,b in re.findall(r'"([^"]{16,})"|`([^`]{16,})`',m[1]):
                    t=re.sub(r'\$\{[^}]*\}','12',a or b)
                    if not re.search(r'[<>#=]',t):T.add(t)
    return sorted(T)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();errs=[]
        async def page(o=None,w=412,h=915,now='2026-12-23T18:05:00+01:00',hk=None,link=False):
            c=await b.new_context(viewport={'width':w,'height':h},locale='de-DE',timezone_id='Europe/Berlin')
            if link:await c.add_init_script(LINK)
            q=await c.new_page();q.set_default_timeout(6000);q.on('pageerror',lambda e:errs.append(str(e)));await q.clock.install(time=now);await q.goto(U);await q.wait_for_timeout(200)
            st=await q.evaluate(DATA,{'days':50,'block':1,'done':['A'],'today':G,**(o or {})})
            if hk:st['hk']=json.loads(json.dumps(hk))
            async with q.expect_navigation():await q.evaluate("(st)=>{window.__hgLock=true;localStorage.setItem(KEY,JSON.stringify(st));location.reload()}",st)
            await q.wait_for_timeout(350);return q
        # 1) Dauer
        q=await page();await q.click('[data-zt="45"]');await q.click('#startBtn');await q.evaluate("miniGo()");await q.wait_for_timeout(100)
        r=await q.evaluate("[$('#estLine').textContent,S.session.te,S.session.items.length]");chk(r[0]==f'45 Min. gewählt · ca. {r[1]} Min.' and r[1]<=45,f'laufendes 45-Minuten-Training: Karte nennt diese Dauer {r}')
        t=await q.evaluate("(()=>{S.session.phase='work';save();renderHome();return $('#nowLine').innerHTML})()");chk('Übung&nbsp;1&nbsp;von&nbsp;' in t,f'„Übung 1 von …“ bricht nicht um {t[-60:]}')
        await q.evaluate("miniBack();S.session=null;save();closeTrain();startSession('B');miniGo()");t=await q.text_content('#estLine');chk('gewählt' not in t and 'Min.' in t,f'ohne Zeitwahl wie bisher: {t}');await q.context.close()
        # 2) Meldungen
        T=toasts();chk(len(T)>40,f'{len(T)} Meldungen aus dem Quelltext')
        for w,h in((412,915),(360,780)):
            q=await page(w=w,h=h);r=await q.evaluate("T=>T.map(t=>{toast(t);const e=$('#toast'),b=e.getBoundingClientRect();return[t,e.scrollWidth>e.clientWidth+1||e.scrollHeight>e.clientHeight+1||b.left<8||b.right>innerWidth-8]}).filter(x=>x[1]).map(x=>x[0])",T);chk(not r,f'{w} px: keine Meldung abgeschnitten ({len(r)} zu lang) {r[:2]}');await q.context.close()
        # 3) Häkchen
        CUT="[...document.querySelectorAll('.hkg [data-hk] b')].filter(e=>e.scrollWidth>e.clientWidth+1||e.scrollHeight>e.clientHeight+2).map(e=>e.textContent)"
        for th in('arc','ironman','toxic','cyber','sunset','ice','stealth','day'):
            q=await page({'today':None,'settings':{'theme':th}},hk=HK);r=await q.evaluate(f"[document.querySelectorAll('.hkg.c3 [data-hk]').length,{CUT}]");chk(r==[5,[]],f'{th}: 5 Häkchen, alle Namen ganz {r}');await q.context.close()
        q=await page({'today':None},360,780,hk=HK);r=await q.evaluate(CUT);chk(not r,f'360 px: alle Namen ganz {r}');await q.context.close()
        # 4) Geräte
        q=await page();r=await q.evaluate("Object.fromEntries(['bandcurl','bandpress','towelcurl','towelrow','doorrow'].map(k=>[k,(AN[animOf(k)].eq||[]).map(e=>e.t)]))")
        chk(r=={'bandcurl':['band'],'bandpress':['band'],'towelcurl':['towelpull'],'towelrow':['table'],'doorrow':['post']},f'Band, Handtuch, Tisch und Türrahmen gezeichnet {r}')
        r=await q.evaluate("Object.keys(EX).filter(k=>EX[k].type==='band'&&(AN[animOf(k)].eq||[]).some(e=>['plate','db','ezbar','kb'].includes(e.t)))");chk(not r,f'keine Band-Übung mit Hantel {r}')
        r=await q.evaluate("['curl','ohp','invrow'].map(k=>AN[k].eq.map(e=>e.t).join())");chk(r==['db,db','plate','rackbar'],f'Ausgangsübungen unverändert {r}')
        r=await q.evaluate("['m','f'].map(g=>{const d=AN.woodchop,T=cycT(d);let m=0;for(let i=0;i<=40;i++){const o=animPose(d,T*i/40,g).o;m=Math.max(m,Math.hypot(o.handR[0]-o.handL[0],o.handR[1]-o.handL[1]))}return m})");chk(max(r)<22,f'Holzhacker: Hände bleiben zusammen (größter Abstand {[round(x,1) for x in r]})')
        r=await q.evaluate("['m','f'].map(g=>{const c=document.createElement('canvas');c.style.cssText='position:fixed;left:0;top:0;width:200px;height:200px;z-index:99';document.body.append(c);attachAnim(c,animOf('towelcurl'),{g});RUN.delete(c);c._t0=0;renderCanvas(c,600);const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let hell=0,rot=0;for(let i=0;i<d.length;i+=4){if(d[i]>205&&d[i+1]>195&&d[i+2]>170&&d[i+3]>200)hell++;if(d[i]>190&&d[i+1]<110&&d[i+2]<90&&d[i+3]>200)rot++}c.remove();return[hell,rot]})");chk(all(x[0]>60 and x[1]<12 for x in r),f'Handtuch hell, nicht rot wie ein Band {r}');await q.context.close()
        # 6) Morgen-Check
        HK4={**HK,'list':HK['list'][:4]}
        for w,h in((360,780),(412,915)):
            q=await page({'today':None},w,h,now='2026-12-23T06:40:00+01:00',hk=HK4);V="(()=>{const s=$('#dSave').getBoundingClientRect(),t=$('.tabs').getBoundingClientRect();const e=document.elementFromPoint(s.left+s.width/2,s.bottom-4);return[Math.round(t.top-s.bottom),!!e&&e.id==='dSave']})()"
            r=await q.evaluate(V);chk(r[0]>=0 and r[1],f'{w} px: „Speichern“ ohne Scrollen sichtbar {r}')
            await q.click('[data-den="3"]');await q.click('[data-dmk="2"]');await q.click('#dMore summary');await q.evaluate("window.scrollTo(0,430)");await q.wait_for_timeout(80);r=await q.evaluate(V);chk(r[0]>=0 and r[1],f'{w} px: auch mit offenem „Mehr“ {r}')
            r=await q.evaluate("[...document.querySelectorAll('#dMore>.field')].map(e=>e.getBoundingClientRect()).map((r,i,a)=>i?Math.round(r.top-a[i-1].bottom):99)");chk(min(r)>=10,f'{w} px: Abstand zwischen den Feldern {r}')
            await q.click('#dSave');await q.wait_for_timeout(120);r=await q.evaluate("[scrollY,S.daily.days[todayKey()].en]");chk(r==[0,3],f'{w} px: nach dem Speichern oben {r}');await q.context.close()
        # 10) Rekorde
        q=await page({'days':90});await q.click('[data-tab=hist]');await q.click('[data-hs=bericht]')
        r=await q.evaluate("(()=>{const R=repData(mkey(thisMonth()));const a=R.prs.map(p=>p.ex),st=stats();const all=st.ses.filter(s=>s.mon===mkey(thisMonth())).flatMap(s=>s.prs);const best=all.every(p=>R.prs.find(x=>x.ex===p.ex).v>=p.v);return[a.length,new Set(a).size,all.length,best,$('[data-r=prs]').textContent,[...document.querySelectorAll('.rlist li')].map(e=>e.textContent)]})()")
        chk(r[0]==r[1]<r[2] and r[3] and r[4]==str(r[0]),f'je Übung ein Rekord, der höchste ({r[0]} von {r[2]})');kg=[x for x in r[5] if ' kg' in x];chk(kg and all('1RM geschätzt' in x for x in kg) and not any('1RM' in x for x in r[5] if ' kg' not in x),f'kg-Werte als geschätztes 1RM gekennzeichnet {kg[:1]}');await q.context.close()
        # 13) Jahreszahl
        q=await page({'days':60},now='2027-01-08T18:05:00+01:00');await q.click('[data-tab=hist]');A=await q.evaluate("(()=>{const el=$('#recFold');if(el)el.open=true;return[...document.querySelectorAll('#recCard .rec small')].map(e=>e.textContent)})()")
        o=[x for x in A if re.search(r'(Nov|Dez)',x)];n=[x for x in A if 'Jan' in x];chk(o and all('2026' in x for x in o) and not any('2027' in x for x in n),f'Bestleistungen: altes Jahr mit Jahreszahl, dieses ohne {o[:1]} {n[:1]}')
        await q.click('[data-hs=koerper]');t=await q.evaluate("$('#hsub').innerText.match(/seit[^\\n]*/i)[0]");chk('2026' in t,f'Körpergewicht: {t}')
        t=await q.evaluate("(()=>{const d=x=>new Date(x).toISOString();return[fDk('2027-01-02T12:00:00'),fDk('2026-12-30T12:00:00'),fDn('2026-12-30T12:00:00'),fDn('2027-01-02T12:00:00')]})()") if await q.evaluate("typeof fDk==='function'") else None;chk(t==['2. Jan.','30. Dez. 2026','30.12.26','2.1.'],f'kurze Datumsform {t}');await q.context.close()
        # Texte
        q=await page();r=await q.evaluate("[THEMES.find(t=>t[0]==='ironman')[1],calView().includes('Kurz-Training'),(()=>{S.history[0].quick=true;return calView().includes('Kurz-Training')})()]");chk(r==['Rot-Gold',False,True],f'Design „Rot-Gold“, Kurz-Training nur wenn vorhanden {r}');await q.context.close()
        # 5) Einstellungen in Gruppen
        for w,h in((412,915),(360,780)):
            q=await page({'goals':True},w,h,hk=HK,link=True);await q.evaluate("Object.assign(__L.hc,{sleep:true,hr:true});S.link={v:1,hc:true};save()");await q.click('[data-tab=set]');await q.wait_for_timeout(150)
            r=await q.evaluate("[document.documentElement.scrollHeight,!$('#bkCard').closest('details')&&$('#bkCard').offsetHeight>0,[...document.querySelectorAll('#v-set>*')].indexOf($('#bkCard')),[...document.querySelectorAll('details.setsec')].filter(d=>d.open).length,[...document.querySelectorAll('#v-set>.card,#v-set>form')].map(e=>e.id)]")
            chk(r[0]<2*h and r[1:]==[True,1,0,['bkCard']],f'{w} px: Datensicherung oben offen, alles andere zugeklappt, {r[0]} px lang {r[1:]}')
            S=await q.evaluate("Object.fromEntries([...document.querySelectorAll('details.setsec')].map(d=>[d.dataset.sec,d.querySelector('.gsum').textContent]))");chk(len(S)==10 and all(S.values()) and S['g_band'].startswith('Schlaf vom Band: an') and '3× pro Woche' in S['g_train'],f'{w} px: jede Gruppe mit kurzer Zeile {S["g_band"]}');
            r=await q.evaluate("[...document.querySelectorAll('details.setsec>summary')].filter(s=>s.scrollWidth>s.clientWidth+1||s.offsetHeight<48).length");chk(r==0,f'{w} px: Kopfzeilen passen')
            await q.click('#sec_g_train summary');await q.click('[data-goal="2"]');await q.click('[data-rf="1.2"]');r=await q.evaluate("[S.settings.goal,S.settings.restF,$('#sec_g_train').open,$('#sec_g_train .gsum').textContent.slice(0,2),document.querySelectorAll('details.setsec[open]').length]");chk(r==[2,1.2,True,'2×',1],f'{w} px: Gruppe bleibt beim Neuzeichnen offen, Zeile zieht nach {r}')
            await q.click('[data-tab=home]');await q.click('[data-tab=set]');chk(await q.evaluate("$('#sec_g_train').open"),'bleibt auch nach einem Reiterwechsel offen')
            await q.click('#setAll');r=await q.evaluate("[document.querySelectorAll('details.setsec:not([open])').length,$('#setAll').textContent]");chk(r==[0,'Alle zuklappen'],f'Alle aufklappen {r}');await q.click('#setAll');chk(await q.evaluate("document.querySelectorAll('details.setsec[open]').length")==0,'Alle zuklappen')
            await q.evaluate("$('#hcOff')?.click()");r=await q.evaluate("$('#sec_g_band .gsum').textContent");chk('Band: aus' in r,f'Band ausgeschaltet: Zeile {r}')
            # Sprünge
            VIS="s=>{const e=document.querySelector(s),r=e.getBoundingClientRect(),d=e.closest('details.setsec');return[TAB,!d||d.open,r.top>=-2&&r.top<innerHeight*.6,$('#sheetBg').hidden]}"
            await q.click('[data-tab=hist]');await q.click('[data-hs=koerper]');await q.click('[data-setgo="#dlySetCard"]');await q.wait_for_timeout(80);r=await q.evaluate(VIS,'#dlySetCard');chk(r==['set',True,True,True],f'Verlauf → Gewichtsziel: Gruppe offen und im Bild {r}')
            for s in('[data-goal]','#gearCard','#hrCard','#themeCard','#abBox'):
                await q.evaluate("setOpenAll(false);go('home')");await q.evaluate("s=>setGo(s)",s);await q.wait_for_timeout(80);r=await q.evaluate(VIS,s);chk(r==['set',True,True,True],f'Sprung {s} {r}')
            r=await q.evaluate("(()=>{const f=coReportHtml;const h=document.createElement('div');S.settings.goal=3;h.innerHTML='('+'Einstellungen)';return /data-setgo/.test(String(f))})()");chk(r,'Coach-Tipp „Wochenziel“ verweist in die Gruppe')
            await q.evaluate("(()=>{setOpenAll(false);go('home');AB.st={set:true,err:'perm'};__L.bk={set:true,name:'X',err:'perm',last:0};CO_X=undefined;renderHome()})()")
            if await q.evaluate("!!$('#abGo')"):await q.click('#abGo');await q.wait_for_timeout(80);r=await q.evaluate(VIS,'#abBox');chk(r==['set',True,True,True],f'Hinweis „Backup pausiert“ → Ansehen {r}')
            else:chk(False,'Hinweis „Backup pausiert“ fehlt')
            await q.evaluate("(()=>{setOpenAll(false);go('home');startSession('B')})()");await q.evaluate("setGo('#gearCard')");await q.wait_for_timeout(80);r=await q.evaluate(VIS,'#gearCard');chk(r==['set',True,True,True] and await q.evaluate("miniOn()&&!!S.session"),f'aus dem Training: minimiert, Gruppe offen {r}');await q.context.close()
        chk(not errs,f'keine Fehler in der Konsole {errs[:2]}');await b.close()
try:asyncio.run(main())
except Exception as e:print('FAIL Abbruch',str(e)[:300]);fails.append('Abbruch')
finally:srv.terminate()
print('FAILS:',len(fails));sys.exit(1 if fails else 0)
