# Homegym @ Joschy – t55: Coach (Sonntags-Rückblick, Plateau-Hilfe, Hänge-Ziel)
# 3.34: die Einstellungen sind in Gruppen eingeklappt – der Test klappt sie vorher auf (setOpenAll, wie „Alle aufklappen“); geprüft wird dasselbe wie vorher.
# 0) Rahmen: @ Joschy, kein Netzwerk, keine neue Berechtigung, mindestens 25 Regeln
# 1) Ohne Annahme: Plan, Sätze, Dauer und Gewichtsvorschlag in 240 Einheiten exakt wie 3.29
# 2) Rückblick: Zeitfenster So 17 Uhr – Di, höchstens 6 Zeilen, genau 1 Tipp, keine Wiederholung in Folge, Nachkontrolle, speichern, frühere Wochen
# 3) Krankheit, Urlaub, leichte Woche, wenig Daten
# 4) Plateau: Erkennung, was nicht zählt, Varianten vergleichbar, jede Maßnahme mit Wirkung, Frist, Auswertung, Zurücknehmen, Zeitgrenzen
# 5) Hänge-Ziel: Einstieg aus dem Bestwert, Stufen, Rückschritt, Pause, Zeitgrenzen
# 6) Oberfläche: 360×640, 360×780, 412×915 – höchstens eine Hinweis-Karte, Start-Knopf sichtbar, Schrift ≥ 12 px, Tippflächen ≥ 44 px
# 7) Daten: tolerant, idempotent, Backups 3.29 ↔ neu, Coach aus = wie 3.29, Tempo
# Aufruf: python3 -I tests/t55.py  (HOMEGYM_OUT = Ordner mit index.html, Standard out/)
import os as _os
_REPO=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_OUTDIR=_os.environ.get('HOMEGYM_OUT',_os.path.join(_REPO,'out'))
_SHOTS=_os.environ.get('HOMEGYM_SHOTS','/tmp/homegym-shots-t55/');_os.makedirs(_SHOTS,exist_ok=True)
import asyncio,subprocess,time,sys,json,re,zipfile,tempfile
from playwright.async_api import async_playwright
_V=tempfile.mkdtemp(prefix='hg-t55-')
with zipfile.ZipFile(_os.path.join(_REPO,'releases','Homegym-3.29.apk')) as z:open(_os.path.join(_V,'index.html'),'wb').write(z.read('assets/index.html'))
srv=subprocess.Popen([sys.executable,'-m','http.server','9211','-d',_OUTDIR],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
srv2=subprocess.Popen([sys.executable,'-m','http.server','9212','-d',_V],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
U='http://127.0.0.1:9211/index.html?nosplash=1';O='http://127.0.0.1:9212/index.html?nosplash=1'
DATA=open(_os.path.join(_REPO,'tests','t52_data.js'),encoding='utf-8').read()
fails=[]
def chk(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg);(None if c else fails.append(msg))
SA='2026-12-19T18:00:00+01:00';SO0='2026-12-20T16:58:00+01:00';SO='2026-12-20T17:05:00+01:00';DI='2026-12-22T17:35:00+01:00';MI='2026-12-23T07:00:00+01:00'
CHECK={'sl':6.5,'en':4,'mk':2,'wa':4}
AUD="""(sel)=>{const small=[],tap=[],over=[];const R=document.querySelector(sel);if(!R)return{small:['fehlt '+sel],tap:[],over:[]};for(const e of R.querySelectorAll('*')){const r=e.getBoundingClientRect();if(!r.width||!r.height)continue;
 if([...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())&&parseFloat(getComputedStyle(e).fontSize)<12)small.push(e.textContent.trim().slice(0,20));
 if(e.matches('button,summary,select,input')&&(r.height<43.5||r.width<43.5))tap.push((e.textContent||e.id).trim().slice(0,20)+' '+Math.round(r.width)+'x'+Math.round(r.height));
 if(r.right>innerWidth+1&&!e.closest('svg'))over.push(e.id||e.className||e.tagName)}return{small,tap,over}}"""
# Verlauf für Plateau-Prüfungen: n Einheiten der Hauptübung ex; v = geschätztes 1RM je Einheit; o = Zusätze je Einheit
PL="""(a)=>{const now=Date.now();S.history=[];S.coach=undefined;S.session=null;S.daily=dlyNorm(a.daily||{});const n=a.v.length;const st=a.step||7;for(let i=0;i<n;i++){const ex=(a.ex||[])[i]||a.g||'bench';const x=(a.o||{})[i]||{};const z=(a.z||{})[i]||[5,8];const f=(a.f||{})[i]||1;const w=a.w?a.w[i]:null;let W,r;if(w!=null){W=w;r=a.v[i]}else{r=6;W=a.v[i]*f/(1+r/30)}
  S.history.push({date:new Date(now-((n-1-i)*st+(a.ago||2)+(x.shift||0))*864e5).toISOString(),plan:a.plan||'A',week:x.week||1,dur:4000,unit:true,cyc:1,log:[{ex,z,eff:x.eff||'ok',sets:[1,2,3,4].map(()=>({w:W,r,done:true}))}],...x.h})}
 S.prog={v:1,block:a.block||1,done:a.done||[],cycle:2,units:n,dlLeft:0,dlAt:0};save();return!!coFlat(a.g||'bench',Date.now())}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();errs=[]
        async def page(url,w=360,h=780,now=DI):
            ctx=await b.new_context(viewport={'width':w,'height':h},locale='de-DE',timezone_id='Europe/Berlin')
            q=await ctx.new_page();q.on('pageerror',lambda e:errs.append(str(e)));await q.clock.install(time=now);await q.goto(url);await q.wait_for_timeout(450);return q
        async def put(pg,st):
            async with pg.expect_navigation():await pg.evaluate("(st)=>{window.__hgLock=true;localStorage.setItem(KEY,JSON.stringify(st));location.reload()}",st)
            await pg.wait_for_timeout(500)
            await pg.wait_for_function("typeof CO_JOB==='undefined'||!CO_JOB.t")  # 3.31: Rückblick wird nach dem Zeichnen in Häppchen gerechnet
        async def seed(pg,o):st=await pg.evaluate(DATA,o);await put(pg,st);return st
        # ---------- 0) Rahmen ----------
        rd=lambda *a:open(_os.path.join(_REPO,*a),encoding='utf-8').read();src=rd('src','coach.js');mf=rd('android','AndroidManifest.xml')
        chk('@ Joschy' in src[:300],'Vermerk @ Joschy im Modul');chk(not re.search(r'fetch\(|XMLHttp|WebSocket|https?://|elevenlabs',src,re.I),'kein Netzwerk im Modul');chk(mf.count('<uses-permission')==12 and 'INTERNET' not in mf,'keine neue Berechtigung')
        pg=await page(U);r=await pg.evaluate("[CO_GOOD.length,CO_STUCK.length,CO_TIPS.length,new Set([...CO_GOOD,...CO_STUCK].map(x=>x[0]).concat(CO_TIPS.map(x=>x.id))).size,CO_TIPS.every(t=>!t.m||CO_MET[t.m])]")
        chk(sum(r[:3])>=25 and r[3]==sum(r[:3]) and r[4],f'Regeln: {r[0]} gut, {r[1]} stockt, {r[2]} Tipps, alle eindeutig');chk(await pg.evaluate("S.coach===undefined||Object.keys(S.coach.act).length===0"),'frischer Start: nichts aktiv')
        chk(not re.search(r'shake|protein ?pulver|eiwei(ß|ss)pulver',src,re.I),'keine Shakes empfohlen')
        # ---------- 1) exakt wie 3.29 ----------
        PLN="""(gs)=>{const o=[];const g0=S.profile.gear;for(const g of gs){S.profile.gear=g||g0;for(const c of[1,2]){S.prog.cycle=c;for(let w=1;w<=4;w++)for(const d of['A','B','C'])for(const q of[false,true]){const i=planItems(d,q,w);o.push([i,Math.round(estSecs(i,q)),estMin(d,q,w),fhLimit(d),i.map(x=>{const s=suggest(x);return[s.w,s.mode,s.why,s.dr]})])}}}S.profile.gear=g0;return JSON.stringify(o)}"""
        gs=[None,[],['db','bench','band'],['barbell','rack','bench','pullbar'],['barbell','rack','bench','pullbar','db','kb','band']];o29=await page(O)
        for days in (56,150):
            st=await pg.evaluate(DATA,{'block':2,'today':CHECK,'days':days});await put(o29,st);await put(pg,st);A=await pg.evaluate(PLN,gs);B=await o29.evaluate(PLN,gs);chk(A==B and len(json.loads(A))==240,f'{days} Tage Verlauf: Übungen, Sätze, Wdh., Dauer, Gewicht, Begründung in 240 Einheiten exakt wie 3.29')
        # ---------- 2) Rückblick ----------
        q=await page(U,now=SO);st=await q.evaluate(DATA,{'today':CHECK,'days':120});await q.context.close()
        for now,want in ((SA,None),(SO0,None),(SO,'2026-12-14'),(DI,'2026-12-14'),(MI,None)):
            q=await page(U,now=now);await put(q,st);r=await q.evaluate("[coDue(),(coHome()||{}).k==='week',!!$('[data-co=week]'),Object.keys(co().w)]");chk(r==[want,bool(want),bool(want),[want] if want else []],f'{now[:16]}: Rückblick {"da" if want else "nicht"} {r}');await q.context.close()
        q=await page(U,now=SO);await put(q,st)
        R=await q.evaluate("""()=>{const T=[];const RD=Date;let ws=coFirst();const o=[];let past=[];while(ws<='2026-12-14'){const e=coBuild(ws,dT(dkShift(ws,6))+20*36e5,past);past.unshift(e);o.push([ws,e.L,e.tip,e.sk]);ws=dkShift(ws,7)}return o}""")
        chk(len(R)>=15 and all(1<len(x[1])<=6 for x in R),f'{len(R)} Wochen: 2–6 Zeilen');chk(all(sum(l[0]=='tip' for l in x[1])==1 for x in R),'genau ein Tipp je Woche');chk(all(a[2]!=c[2] for a,c in zip(R,R[1:])),'nie zweimal derselbe Tipp in Folge')
        chk(all(re.search(r'\d',l[1]) for x in R for l in x[1] if l[0]=='good' and 'Leichte Woche' not in l[1] and 'Weiter leicht' not in l[1]),'„Lief gut“ immer mit konkreter Zahl');chk(all(len(l[1])<=190 for x in R for l in x[1]),'kurze Zeilen');chk(sum(l[0]=='check' for x in R for l in x[1])>=len(R)*.4,'Nachkontrolle des letzten Tipps')
        chk(not any(re.search('undefined|NaN|null',l[1]) for x in R for l in x[1]),'keine Platzhalter')
        ch=await q.evaluate("""()=>{const t=(v,w)=>coCheckLine({off:null,light:false,n:2,nSl:6,sl:v},{tip:'t_handy',m:{k:'sl',v:w}});return[t(7,6),t(6.1,6),t(5.4,6),coCheckLine({off:'krank',nSl:6,sl:7},{tip:'t_handy',m:{k:'sl',v:6}}),coCheckLine({off:null,n:2,nSl:1,sl:7},{tip:'t_handy',m:{k:'sl',v:6}})]}""")
        chk('besser geworden' in ch[0] and 'kaum Veränderung' in ch[1] and 'noch nicht besser' in ch[2] and ch[3]=='' and 'fehlen' in ch[4],f'Nachkontrolle: besser / kaum / nicht / krank still / zu wenig Daten')
        c0=await q.evaluate("(()=>{const t=coDec(co().w['2026-12-14']).L.find(l=>l[0]==='tip')[1];return[$('#coCard').textContent.includes(t),t]})()");T3=[await q.evaluate("(()=>{renderHome();return coDec(co().w['2026-12-14']).L.find(l=>l[0]==='tip')[1]})()") for _ in range(3)]
        async with q.expect_navigation():await q.evaluate("location.reload()")
        await q.wait_for_timeout(400);T3.append(await q.evaluate("(()=>{S.history.push({...S.history.slice(-1)[0],date:new Date(Date.now()-6e4).toISOString()});CO_MEMO.k='';renderHome();const t=coDec(co().w['2026-12-14']).L.find(l=>l[0]==='tip')[1];S.history.pop();renderHome();return t})()"));chk(c0[0] and all(x==c0[1] for x in T3),'Tipp auf der Karte = Tipp im Rückblick, bleibt nach Neustart und weiterem Training gleich')
        await q.click('#coOpen');await q.wait_for_timeout(300);chk(await q.is_visible('#coSheet') and await q.evaluate("co().w['2026-12-14'].r===true"),'Karte öffnet den ganzen Rückblick, gilt dann als gelesen');chk(await q.is_disabled('[data-cow="1"]'),'keine Zukunft')
        await q.click('[data-cow="-1"]');await q.wait_for_timeout(150);t=await q.text_content('#coSheet .mname');chk('7. Dez' in t,f'frühere Woche abrufbar: {t}');await q.evaluate("closeSheet()");await q.evaluate("go('home')");chk(await q.evaluate("!$('[data-co=week]')"),'nach dem Lesen keine Karte mehr')
        n0=await q.evaluate("JSON.stringify(coDec(co().w['2026-12-14']).L)");await q.clock.set_system_time('2026-12-24T08:00:00+01:00');chk(await q.evaluate("(n)=>{S.daily.days['2026-12-16']={sl:9,en:5,mk:1};return JSON.stringify(coWeek('2026-12-14').L)===n}",n0),'nach Dienstag bleibt der gespeicherte Text fest');await q.context.close()
        # ---------- 3) krank, Urlaub, leicht, wenig Daten ----------
        q=await page(U,now=SO);await put(q,st)
        # 3.31: Schlaf vom Band von Hand korrigiert (slb ohne p) → im Coach gewinnt überall die Eingabe; übernommen (p) → genauer Bandwert
        SH="""(p)=>{const s=JSON.stringify(S);const D=dly().days,B=m=>({m,...(p?{p:1}:{})});for(let i=0;i<60;i++){const g=i%2;D[dkShift(todayKey(),-i)]={sl:g?8:5,en:g?4+i%4/2-.5|0:1+i%4/2|0,mk:2,wa:6,slb:B(g?300:480)}}
          const l=coLinks({at:Date.now(),H:S.history}).find(x=>x[0]==='l_schlaf');const ws='2026-12-14';for(let i=0;i<7;i++)D[dkShift(ws,i)]={sl:8,en:3,mk:2,slb:B(300)};for(let i=7;i<21;i++)D[dkShift(todayKey(),-i)]={sl:8,en:3,mk:2,slb:B(300)};CO_MEMO.k='';
          const c=coCtx(ws,Date.now()),e=coBuild(ws,Date.now(),[]),f=coFacts('bench',{L:[1,2,3].map(()=>({ex:'bench',l:{sets:[]},t:1})),P:[]},Date.now());const o=[c.sl,c.sLow,c.sMin,Math.round(f.sl),/8 h Schlaf/.test(e.L[0][1]),['t_schlafvor','t_handy'].includes(e.tip)||e.L.some(x=>x[0]==='stuck'&&/Schlaf/.test(x[1])),l?+/bei Ø ([\\d,]+), darunter bei ([\\d,]+)/.exec(l[1]).slice(1).map(x=>+x.replace(',','.')).reduce((a,b)=>a>b):null];S=JSON.parse(s);CO_MEMO.k='';return o}"""
        r=await q.evaluate(SH,False);chk(r==[8,0,8,8,True,False,1],f'Schlaf von Hand korrigiert (8 h statt 5 h vom Band): Rückblick, Ursache, Tipp und Zusammenhang rechnen mit der Eingabe {r}')
        r=await q.evaluate(SH,True);chk(r[:3]==[5,7,5] and r[4] is False and r[6]==0,f'Bandwert übernommen: der genaue Bandwert zählt {r}')
        CT="(f)=>{const s=JSON.stringify(S);const F=new Function(f);F();const e=coBuild('2026-12-14',Date.now(),[]);const o=[e.L,e.tip,e.oa||null];S=JSON.parse(s);CO_MEMO.k='';return o}"
        wk="const inW=h=>nightDay(h.date)>='2026-12-14';"
        r=await q.evaluate(CT,wk+"S.history=S.history.filter(h=>!inW(h));S.daily.days['2026-12-15']={...S.daily.days['2026-12-15'],note:'bin erkältet'}");chk(r[2]=='krank' and [l[0] for l in r[0]]==['info','tip'] and 'nicht bewertet' in r[0][0][1] and r[1]=='t_gesund',f'krank: keine Bewertung {r}')
        r=await q.evaluate(CT,wk+"S.history=S.history.filter(h=>!inW(h));S.daily.days['2026-12-15']={note:'Urlaub in Holland'}");chk(r[2]=='urlaub' and [l[0] for l in r[0]]==['info','tip'],'Urlaub: keine Bewertung')
        r=await q.evaluate(CT,wk+"S.history=S.history.filter(h=>!inW(h));S.daily.days['2026-12-15']={note:'nicht mehr krank'}");chk(r[2] is None,'„nicht mehr krank“ zählt nicht als krank')
        r=await q.evaluate(CT,wk+"S.history.filter(inW).forEach(h=>{h.deload=true})");chk(any(l[0]=='good' and 'leicht' in l[1].lower() for l in r[0]) and not any(l[0]=='stuck' and re.search('Fortschritt|unter dem Ziel|Einheit',l[1]) for l in r[0]),f'leichte Woche ist kein Misserfolg {r[0]}')
        r=await q.evaluate(CT,"S.history=S.history.slice(-1);S.daily.days={};S.body=[]");chk(any('kein Morgen-Check' in l[1] for l in r[0]) and not any(l[0]=='link' for l in r[0]),f'wenig Daten: ehrlich, kein Zusammenhang {r[0]}')
        r=await q.evaluate("()=>{const D=Object.keys(S.daily.days);let i=0,k=0;const rnd=(()=>{let s=5;return()=>(s=(s*9301+49297)%233280)/233280})();let hit=0;for(let j=0;j<60;j++){for(const d of D){const e=S.daily.days[d];if(e.sl!=null)S.daily.days[d]={...e,sl:5+Math.round(rnd()*5)/2,en:1+Math.floor(rnd()*5),mk:1+Math.floor(rnd()*4),wa:4+Math.floor(rnd()*8),bt:rnd()<.5}}hit+=coLinks({at:Date.now(),H:S.history}).length?1:0}return hit}");chk(r<=6,f'Zufallsdaten: Zusammenhang in {r} von 60 Fällen');await q.context.close()
        # ---------- 4) Plateau ----------
        await seed(pg,{'today':CHECK});F=lambda **a:pg.evaluate(PL,a)
        up=[90,91,92,93,94,95,96];fl=[90,92,94,94,93.8,94.1,94,93.9,94,93.9]
        chk(not await F(v=up) and await F(v=fl),'Fortschritt: kein Plateau; Stillstand: Plateau');chk(not await F(v=[94,94,94]),'3 Einheiten allein reichen nicht (kein Vergleich davor)')
        chk(not await F(v=[90,92,94,94,94.1,94,94,94,94,96]),'neuer Bestwert in den letzten 3: kein Plateau')
        for k,h in (('leichte Woche',{'deload':True}),('Ampel',{'lite':'y'}),('Wiedereinstieg',{'reentry':True}),('Kurz-Training',{'quick':True})):
            chk(not await F(v=[90,92,94,96,60,60,60],o={'4':{'h':h},'5':{'h':h},'6':{'h':h}}),f'{k} zählt nicht');
        chk(not await F(v=[94,94,94,94,94,93,92],o={str(i):{'shift':20} for i in range(5)}),'nach langer Pause beginnt der Vergleich neu')
        chk(not await F(v=up,ex=['bench','benchpause']*3+['bench'],f={'1':.875,'3':.875,'5':.875}),'Variante mit weniger Gewicht ist kein Rückschritt')
        chk(not await F(v=[6,6.5,7,7.5,10,10.5],w=[80,80,80,80,75,75],z={'4':[8,10],'5':[8,10]}),'anderer Wiederholungsbereich wird umgerechnet')
        pr=lambda **a:pg.evaluate("(a)=>{("+PL+")(a);const p=coPropose(a.g||'bench');return p&&{m:p.m,why:p.why,what:p.what,rr:p.rr,to:p.to}}",a)
        dk=[f'2026-12-{d:02d}' for d in range(2,23)]
        r=await pr(v=fl,daily={'days':{k:{'sl':5.5,'en':3,'mk':2} for k in dk}});chk(r and r['m']=='sleep' and '5,5 h' in r['why'],f'wenig Schlaf → erst Schlaf {r}')
        r=await pr(v=fl,daily={'days':{k:{'sl':7.5,'en':4,'mk':4} for k in dk}},step=4);chk(r and r['m'] in('setm',),f'viel Muskelkater → ein Satz weniger {r}')
        r=await pr(v=fl,o={'7':{'eff':'hard'},'9':{'eff':'hard'}},z={'7':[7,8],'9':[7,8]});chk(r and r['m']=='back',f'zweimal hart unter dem Ziel → 10 % zurück {r}')
        Z={str(i):[6,8] for i in range(8)};r=await pr(g='squat',plan='C',v=[7,7,7,7,7,4,4,4],w=[80,80,80,80,80,85,85,85],z=Z);r2=await pr(v=[7,7,7,7,7,5,5,5],w=[80,80,80,80,80,82.5,82.5,82.5],z=Z);chk(r and r['m']=='step' and r2 and r2['m']=='back',f'nach dem Steigern fehlen Wiederholungen → kleinerer Schritt, sonst 10 % zurück {r} {r2}')
        # jede Maßnahme: annehmen → Wirkung → Frist → zurück; Zeitgrenzen über alle Einheiten
        await seed(pg,{'today':CHECK,'days':100,'block':1,'done':[]})
        r=await pg.evaluate("""()=>{const o={};const L=()=>{let m={A:0,B:0,C:0};for(let w=1;w<=4;w++)for(const d of DAYS)m[d]=Math.max(m[d],estSecs(planItems(d,false,w),false)/60);return m};const P=()=>JSON.stringify(DAYS.flatMap(d=>[1,2,3,4].map(w=>planItems(d,false,w))));const base=P();o.lim0=L();
          for(const g of['bench','squat','deadlift'])for(const m of['range','setp','setm']){S.coach=coNorm({act:{[g]:{m,at:new Date().toISOString(),ref:90,rr:m==='range'?(g==='deadlift'?[8,10]:[10,12]):undefined}}});const d=g==='bench'?'A':g==='squat'?'C':'B';const it=planItems(d,false,1).find(x=>coG(x.ex)===g),b0=planItems0(d,false,1).find(x=>coG(x.ex)===g);o[g+'_'+m]=[it.lo,it.hi,it.sets-b0.sets,JSON.stringify(planItems(d,false,4))===JSON.stringify(planItems0(d,false,4)),L()];
            coUndo(g);o[g+'_'+m].push(P()===base)}
          return o}""")
        L0=r.pop('lim0');chk(L0['A']<=59.01 and L0['C']<=59.01 and L0['B']<=62.01,f'Ausgangslage {L0}')
        for k,x in r.items():
            lim=x[4];ok=lim['A']<=59.01 and lim['C']<=59.01 and lim['B']<=62.01;eff={'range':x[0]>=8,'setp':x[2] in(0,1),'setm':x[2]==-1}[k.split('_')[1]];chk(ok and eff and x[3] and x[5],f'{k}: wirkt ({x[0]}–{x[1]}, Sätze {x[2]:+d}), Zeitgrenzen ok, leichte Woche unberührt, zurückgenommen = alter Plan')
        chk(any(x[2]==1 for k,x in r.items() if k.endswith('setp')),'ein Satz mehr passt bei mindestens einer Hauptübung')
        r=await pg.evaluate("""()=>{S.coach=undefined;const it=planItems('A',false,1)[0];const s0=suggest(it);const o={w0:s0.w,l:Math.max(...s0.last.map(s=>s.w))};S.coach=coNorm({act:{bench:{m:'back',at:new Date().toISOString(),ref:90}}});const s=suggest(it);o.w=s.w;o.why=s.why;coUndo('bench');o.w2=suggest(it).w;return o}""")
        chk(.84*r['l']<=r['w']<=.905*max(r['l'],r['w0']) and r['w2']==r['w0'] and '10 % zurück' in r['why'],f"10 % zurück: {r['l']} → {r['w']} kg, zurückgenommen wieder {r['w2']}")
        r=await pg.evaluate("""(PLs)=>{const PLf=eval(PLs);PLf({v:[94,94,94,94,94,94,94,94]});const at=new Date(Date.now()-1).toISOString();const o={};for(const[k,d]of[['ja',1.03],['nein',1]]){PLf({v:[94,94,94,94,94,94,94,94]});S.coach=coNorm({act:{bench:{m:'range',rr:[10,12],at,ref:94}}});const RD=Date.now;const res=[];for(let i=1;i<=3;i++){S.history.push({date:new Date(Date.now()+i*4*864e5).toISOString(),plan:'A',week:1,dur:4000,unit:true,log:[{ex:'bench',z:[10,12],eff:'ok',sets:[1,2,3].map(()=>({w:94*d/(1+11/30),r:11,done:true}))}]});res.push(!!coAct('bench'));coSync()}o[k]=[res,Object.keys(co().act).length,co().log.map(l=>[l.res,l.dv]),coResText(co().log[0])]}return o}""",'('+PL+')')
        chk(r['ja'][0]==[True,True,False] and r['ja'][1]==0 and r['ja'][2][0][0]=='ja' and r['nein'][2][0][0]=='nein','endet nach 3 Einheiten, Ergebnis geprüft: '+r['ja'][3]);chk('normale Plan' in r['nein'][3],r['nein'][3])
        r=await pg.evaluate("(a)=>{("+PL+")(a);const p=coPropose('bench');coDecline(p);const o=[!!p,!!coPropose('bench'),Object.keys(co().act).length];co().no.bench.d=dkShift(todayKey(),-30);const q=coPropose('bench');o.push(q&&q.m!==p.m);return o}",{'v':fl});chk(r==[True,False,0,True],f'Ablehnen: 4 Wochen Ruhe, danach eine andere Maßnahme {r}')
        r=await pg.evaluate("(a)=>{("+PL+")(a);prog().block=4;const x=coPropose('bench');prog().block=1;setDeload(true);const y=coPropose('bench');setDeload(false);return[x,y,plateauOf('bench')]}",{'v':fl});chk(r==[None]*3,'in der leichten Woche kein Vorschlag; nur eine Plateau-Quelle')
        # ---------- 5) Hänge-Ziel ----------
        await seed(pg,{'today':CHECK,'block':1,'done':['A']})
        r=await pg.evaluate("[0,8,9.9,10,14,20,30,60].map(b=>HGO[hgoEntry(b)])");chk(r[0]==r[1]==r[2]==['hangsupp',3,15] and r[3][0]=='scaphang' and all(x[2]<=.6*b+.01 for x,b in zip(r[3:],[10,14,20,30,60])),f'Einstieg aus dem Bestwert, unter 10 s mit Fußstütze {r}')
        r=await pg.evaluate("HGO.every((s,i)=>!i||s[2]>=HGO[i-1][2]||s[0]!==HGO[i-1][0])&&HGO.every(s=>s[1]*s[2]<=170)");chk(r,'Stufen steigen, Hängezeit pro Block begrenzt')
        H="""(a)=>{S.hang={v:1,tests:a.tests||[{d:dkShift(todayKey(),-60),s:8}],pauses:[]};S.history=[];S.coach=undefined;const at=Date.now()-(a.days||60)*864e5;S.coach=coNorm({hang:{on:new Date(at).toISOString(),goal:a.goal||60,b0:8,i0:a.i0||0,ev:(a.ev||[]).map(([d,k])=>({d:new Date(at+d*864e5).toISOString(),k}))}});
          for(const[d,ex,secs,eff,h]of a.H||[])S.history.push({date:new Date(at+d*864e5).toISOString(),plan:'B',week:1,dur:4000,unit:true,...(h||{}),log:[{ex,sets:secs.map(r=>({w:0,r,done:true})),eff,z:[15,15]}]});const s=hgoState();return{i:s.i,ev:s.ev,paused:!!s.paused,ex:s.ex,sec:s.sec,done:s.done,best:s.best}}"""
        h=lambda **a:pg.evaluate(H,a)
        r=await h(H=[[1,'hangsupp',[15,15,15],'ok'],[8,'hangsupp',[20,20,20],'ok']]);chk(r['i']==2,f'geschafft → je eine Stufe {r}')
        r=await h(H=[[1,'hangsupp',[15,15,15],'ok'],[3,'hangsupp',[20,20,20],'ok']]);chk(r['i']==1 and r['ev']=='ruhig','höchstens eine Stufe pro Woche')
        r=await h(i0=3,H=[[1,'hangsupp',[20,20,18],'ok'],[8,'hangsupp',[22,20,18],'ok']]);chk(r['i']==2 and r['ev']=='minus','zweimal nicht geschafft → eine zurück')
        r=await h(H=[[1,'hangsupp',[15,15,15],'ok',{'deload':True}]]);chk(r['i']==0,'leichte Woche zählt nicht')
        r=await h(i0=5,ev=[[3,'pause']]);chk(r['paused'] and r['i']==5,'Schmerzen → pausiert');r2=await pg.evaluate("planItems('B',false,1).some(x=>x.blk==='hang')");chk(not r2,'pausiert: kein Hängen im Plan')
        r=await h(i0=5,ev=[[3,'pause'],[20,'go']]);chk(not r['paused'] and r['i']==3,'Wiedereinstieg zwei Stufen tiefer')
        r=await pg.evaluate("""()=>{const o={B:0,max:0,sets:[]};for(const goal of[60,120])for(let i=0;i<HGO.length;i++){S.coach=coNorm({hang:{on:new Date().toISOString(),goal,b0:8,i0:i,ev:[]}});for(let w=1;w<=4;w++){const L=planItems('B',false,w);o.max=Math.max(o.max,estSecs(L,false)/60);const x=L.find(x=>x.blk==='hang');if(!x||x.ex!==HGO[i][0]||x.lo!==HGO[i][2])o.sets.push([i,w,x&&x.ex,x&&x.lo])}}return o}""");chk(r['max']<=62.01 and not r['sets'],f"alle {24} Stufen × 4 Wochen: B-Tag höchstens {r['max']:.1f} min, Stufe steht im Plan {r['sets'][:3]}")
        # ---------- 6) Oberfläche ----------
        big=await pg.evaluate(DATA,{'today':CHECK,'days':120,'block':1,'done':['A']})
        async def shot(q,n):await q.screenshot(path=f'{_SHOTS}/{n}.png')
        for w,hh in ((360,640),(360,780),(412,915)):
            q=await page(U,w,hh);await put(q,big);T=f'{w}×{hh}'
            async def aud(sel,what):
                a=await q.evaluate(AUD,sel);chk(not a['small'] and not a['tap'] and not a['over'],f'{T} {what}: Schrift, Tippflächen, Rand {a if any(a.values()) else ""}')
            n=await q.evaluate("[document.querySelectorAll('#v-home #coCard').length,document.querySelectorAll('#v-home .btn.primary').length,$('#startBtn').getBoundingClientRect().bottom,document.querySelector('nav').getBoundingClientRect().top,$('#coCard').getBoundingClientRect().top>$('#startBtn').getBoundingClientRect().top,!!$('#bkNow'),!!$('#d2Card')]");chk(n[0]==1 and n[4] and not n[5] and not n[6] and (n[2]<=n[3] or hh==640),f'{T}: genau eine Hinweis-Karte unter dem Start-Knopf, Start sichtbar {n}')
            await aud('#coCard','Karte Rückblick');await shot(q,f'{w}x{hh}_1_start');await q.evaluate("$('#coCard').scrollIntoView({block:'center'})");await shot(q,f'{w}x{hh}_2_karte')
            await q.click('#coOpen');await q.wait_for_timeout(350);await aud('#coSheet','Rückblick');await shot(q,f'{w}x{hh}_3_rueckblick');await q.evaluate("closeSheet()")
            await q.evaluate("()=>{go('hist')}");await q.click('.subtabs button:has-text("Bericht")');await q.wait_for_timeout(200);chk(await q.is_visible('#coRep'),f'{T}: Rückblick im Verlauf → Bericht');await aud('#coRep','Bericht');await shot(q,f'{w}x{hh}_4_bericht')
            # Plateau: Startseite, annehmen, laufend, zurücknehmen
            await q.evaluate("(a)=>{const D=S.daily;("+PL+")(a);S.daily=D;coStore();for(const k in co().w)co().w[k].r=true;save();go('home')}",{'v':fl,'ago':3});await q.wait_for_timeout(150)
            chk(await q.is_visible('[data-co=plat]') and await q.evaluate("document.querySelectorAll('#coCard').length===1"),f'{T}: Plateau-Vorschlag als einzige Karte');await aud('#coCard','Karte Plateau');await q.evaluate("$('#coCard').scrollIntoView({block:'center'})");await shot(q,f'{w}x{hh}_5_plateau')
            chk(await q.evaluate("()=>{const l=S.bkLast;delete S.bkLast;renderHome();const r=!$('#coCard')&&!!$('#bkHint');S.bkLast=l;renderHome();return r&&!!$('[data-co=plat]')&&!$('#bkHint')}"),f'{T}: fälliges Backup geht vor, nie zwei Karten')
            await q.click('[data-coyes]');await q.wait_for_timeout(200);chk(await q.evaluate("!!co().act.bench&&!$('#coCard')"),f'{T}: angenommen, Karte weg')
            await q.evaluate("()=>{go('hist')}");await q.click('.subtabs button:has-text("Bericht")');await q.wait_for_timeout(200);await aud('#coActs','laufende Maßnahme');await q.evaluate("$('#coActs').scrollIntoView({block:'center'})");await shot(q,f'{w}x{hh}_6_massnahme');await q.click('[data-coundo]');chk(await q.evaluate("!co().act.bench"),f'{T}: zurückgenommen')
            # Training: Vorschlag vor dem ersten Satz
            await q.evaluate("(a)=>{("+PL+")(a);S.daily=dlyNorm({});go('home')}",{'v':fl,'ago':3});await q.evaluate("()=>{startSession('A',false);for(const w of S.session.warm||[])w.done=true;S.session.phase='work';S.session.ei=0;S.session.si=0;if(S.session.wu)S.session.wu.skip=true;save();renderTrain()}");await q.wait_for_timeout(300)
            chk(await q.evaluate("document.querySelectorAll('#platCard').length")==1,f'{T}: im Training ein Vorschlag');await aud('#platCard','Karte im Training');await q.evaluate("$('#platCard').scrollIntoView({block:'center'})");await shot(q,f'{w}x{hh}_7_training')
            b4=await q.evaluate("S.session.items.length");await q.click('#platCard [data-coyes]');await q.wait_for_timeout(200);chk(await q.evaluate("(n)=>S.session.items.length===n&&!$('#platCard')&&!!co().act.bench",b4),f'{T}: im Training angenommen, Einheit läuft weiter')
            # Hänge-Ziel
            await put(q,big);await q.evaluate("()=>{S.session=null;S.history=[];S.coach=undefined;S.hang={v:1,tests:[{d:dkShift(todayKey(),-10),s:8}],pauses:[]};save();go('home');hgPlanSheet()}");await q.wait_for_timeout(300);chk(await q.is_visible('#hgoBox'),f'{T}: Hänge-Ziel im Plan');await aud('#hgoBox','Hänge-Ziel Start');await q.click('[data-hgo="60"]');await q.wait_for_timeout(300);await aud('#hgoBox','Hänge-Ziel läuft');await shot(q,f'{w}x{hh}_8_haengen')
            chk(await q.evaluate("hgo().goal===60&&hgoState().ex==='hangsupp'"),f'{T}: Ziel 60 s, Start mit Fußstütze');await q.click('[data-hgo="pause"]');await q.wait_for_timeout(250);await aud('#hgoBox','pausiert');await shot(q,f'{w}x{hh}_9_pause');chk(await q.evaluate("!!hgoState().paused"),f'{T}: pausiert per Tipp');await q.evaluate("closeSheet()")
            await q.evaluate("()=>{hgoEv('go');go('hist')}");await q.click('.subtabs button:has-text("Kraft")');await q.wait_for_timeout(200);chk(await q.is_visible('#hgoRow'),f'{T}: Fortschritt bei den Kraftzielen');await q.evaluate("$('#hgoRow').scrollIntoView({block:'center'})");await shot(q,f'{w}x{hh}_10_kraftziele')
            await q.evaluate("go('set');setOpenAll()");await q.wait_for_timeout(150);await aud('#coSetCard','Einstellung');await q.context.close()
        # ---------- 7) Daten ----------
        r=await pg.evaluate("""()=>{const bad=[null,1,'x',[],{w:[]},{w:{'2026-12-14':5,'2026-12-15':{L:[['tip','x']]},kaputt:{}},act:{bench:{m:'nix'},nope:{m:'back',at:'2026-01-01'},squat:{m:'range',at:'2026-01-01'}},log:[1,{g:'bench'}],no:{bench:3},hang:{on:'nie',i0:3}},{hang:{on:'2026-01-01',i0:999}}];return bad.every(x=>{const a=coNorm(x),b=coNorm(JSON.parse(JSON.stringify(a)));return JSON.stringify(a)===JSON.stringify(b)&&!Object.keys(a.act).length&&!a.hang&&!a.log.length&&!Object.keys(a.w).length})}""");chk(r,'kaputte Daten werden verworfen, Norm idempotent')
        await put(pg,big);await pg.evaluate("()=>{coAccept({g:'bench',m:'back',ref:90});hgoStart(120);save();go('home')}")
        async with pg.expect_navigation():await pg.evaluate("location.reload()")
        await pg.wait_for_timeout(400);raw=await pg.evaluate("localStorage.getItem(KEY)")
        async with pg.expect_navigation():await pg.evaluate("location.reload()")
        await pg.wait_for_timeout(400);r2=json.loads(await pg.evaluate("localStorage.getItem(KEY)"));r1=json.loads(raw);chk(r1==r2,'zweiter Start ändert nichts '+str([(k,str(r1.get(k))[:300],str(r2.get(k))[:300]) for k in {*r1,*r2} if r1.get(k)!=r2.get(k)]))
        RB="(t)=>{try{const r=parseBackup(t);return{ok:!!r.st,st:r.st}}catch(e){return{ok:false,e:String(e)}}}";bk=await pg.evaluate("backupText()");r=await pg.evaluate(RB,bk);chk(r['ok'] and r['st']['coach']['act']['bench']['m']=='back' and r['st']['coach']['hang']['goal']==120 and await pg.evaluate("BK_VER")==5,'Backup v5 enthält Coach-Daten')
        r=await o29.evaluate(RB,bk);chk(r['ok'],'3.29 liest das neue Backup');n0=len(errs);await put(o29,r['st']);chk(await o29.evaluate("()=>{for(const t of['hist','set','home'])go(t);return!!$('#startBtn')}") and len(errs)==n0,'3.29 läuft damit')
        await put(o29,big);t=await o29.evaluate("backupText()");r=await pg.evaluate(RB,t);await put(pg,r['st']);chk(await pg.evaluate("!Object.keys(co().act).length&&!co().hang&&!!$('#startBtn')"),'3.29-Backup importierbar, nichts aktiv')
        await pg.evaluate("()=>{co().off=true;save();go('home')}");r=await pg.evaluate("(a)=>{const z=[!$('#coCard'),coReportHtml(),coSetHtml().includes('aria-pressed')];("+PL+")(a);S.coach={...coNorm({}),off:true};z.push(!!plateauOf('bench'),coPropose('bench'));return z}",{'v':[90,94,94,94,94]});chk(r==[True,'',True,True,None],f'Coach aus: keine Karte, alte Plateau-Karte wie 3.29 {r}')
        yr=await pg.evaluate(DATA,{'today':CHECK,'days':360});await put(pg,yr);ms=await pg.evaluate("()=>{const t=performance.now();for(let i=0;i<5;i++)renderHome();return(performance.now()-t)/5}");r=await pg.evaluate("S.history.length");chk(ms<150,f'Startseite mit {r} Trainings: {ms:.0f} ms')
        chk(not errs,f'keine JavaScript-Fehler {errs[:3]}');await b.close()
try:asyncio.run(main())
finally:srv.terminate();srv2.terminate()
print('FAILS:',len(fails));[print(' -',f) for f in fails];sys.exit(1 if fails else 0)
