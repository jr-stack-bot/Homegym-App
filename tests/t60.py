# Homegym 3.33 @ Joschy – t60: „Wie viel Zeit hast du heute?“ (src/zeit.js)
# 1) alle 12 Einheiten × 30/45/60/Alles × Zyklus × Tempo × Ampel × Geräte: Hauptübung mit allen Sätzen bleibt, Reihenfolge beim Weglassen, nie unter 2 Sätze, Dauer passt oder ehrliche Zahl
# 2) „Alles“ ist Satz für Satz die Einheit aus 3.31  3) Startseite: ein Tipp, Vorauswahl, Start-Knopf sichtbar, Text und Ampel passen zusammen
# 4) Verläufe: Einheit zählt im Zyklus, Steigerung, Plateau, Coach, Auswertung, Export  5) Neustart, Minimieren, Backup hin und zurück, alter Schalter „Kurz“
# Aufruf: python3 -I tests/t60.py  (HOMEGYM_OUT = Ordner mit index.html, Standard out/)
import os as _os
_REPO=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_OUTDIR=_os.environ.get('HOMEGYM_OUT',_os.path.join(_REPO,'out'))
_SHOTS=_os.environ.get('HOMEGYM_SHOTS','/tmp/homegym-shots-t60/');_os.makedirs(_SHOTS,exist_ok=True)
import asyncio,subprocess,time,sys,json,tempfile,zipfile
from playwright.async_api import async_playwright
OLD=tempfile.mkdtemp(prefix='hg-t60-');z=zipfile.ZipFile(_os.path.join(_REPO,'releases','Homegym-3.31.apk'));open(_os.path.join(OLD,'index.html'),'wb').write(z.read('assets/index.html'))
srv=subprocess.Popen([sys.executable,'-m','http.server','9261','--bind','127.0.0.1','-d',_OUTDIR],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
srv2=subprocess.Popen([sys.executable,'-m','http.server','9262','--bind','127.0.0.1','-d',OLD],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
U='http://127.0.0.1:9261/index.html?nosplash=1';UO='http://127.0.0.1:9262/index.html?nosplash=1'
DATA=open(_os.path.join(_REPO,'tests','t52_data.js'),encoding='utf-8').read()
fails=[]
def chk(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg,flush=True);(None if c else fails.append(msg))
T0='2026-12-23T17:35:00+01:00';G={'sl':7.5,'en':4,'mk':2,'wa':4};R={'sl':5,'en':2,'mk':2,'wa':4};Y={'sl':7.5,'en':2,'mk':2,'wa':4}
SWEEP="""()=>{const bad=[],over=[];let n=0;const PF=PACE;const sv=JSON.stringify([S.profile,S.prog]);const tot=I=>I.reduce((a,x)=>a+x.sets,0);const add=(k,t)=>{if(bad.length<8)bad.push(k+': '+t)};const _p=paceInfo;let f=1;paceInfo=()=>f===1?null:{f,n:6};
 for(const [gn,gear] of [['joschy',JOSCHYGEAR],['hanteln',['db','bench','band']],['ohne',[]]]){S.profile.gear=[...gear];for(const cyc of [1,2,4]){S.prog.cycle=cyc;for(f of [1,.85,1.19,1.35])for(let w=1;w<=4;w++)for(const d of DAYS)for(const l of [null,'y','r']){
  const full=liteItems(planItems(d,false,w),l);let prev=0;for(const m of [30,45,60]){const k=[gn,cyc,f,w+d,l,m].join('|');const z=ztCut(full,m);n++;const I=z.items;const K=full.map((x,i)=>ztKind(x,i));const st=full.map((x,i)=>{const y=I.find(q=>q.ex===x.ex&&!!q.fin===!!x.fin);return{k:K[i],o:x.sets,s:y?y.sets:0,x,y}});
   if(I[0].ex!==full[0].ex||I[0].sets!==full[0].sets)add(k,'Hauptübung verändert');
   if(st.some(q=>q.x.blk&&q.s&&q.s!==q.o))add(k,'Griffkraft gekürzt');
   if(I.some((x,i)=>x.slot!==i))add(k,'Plätze');
   if(st.some(q=>q.y&&(q.y.lo!==q.x.lo||q.y.hi!==q.x.hi||restOf(q.y)!==restOf(q.x))))add(k,'Ziel oder Pause verändert');
   if(st.some(q=>q.s&&q.s<Math.min(2,q.o)))add(k,'unter 2 Sätze');
   const cut=a=>st.some(q=>a.includes(q.k)&&q.s<q.o),keep=a=>st.some(q=>a.includes(q.k)&&q.s>0);
   if(cut([4])&&keep([1,2,3]))add(k,'Nebenübung gekürzt, obwohl Kleines noch da ist');if(cut([3])&&keep([1,2]))add(k,'Kleines weg, obwohl Bonus/Griff noch da ist');if(cut([2])&&keep([1]))add(k,'Griff weg, Bonus noch da');
   if(st.some(q=>q.k===4&&q.s===0)&&st.some(q=>q.k===4&&q.s>Math.min(2,q.o)&&ztSec(I)>m*60))add(k,'Nebenübung gestrichen vor Sätzen');
   const s=ztSec(I);if(z.over!==(s>m*60)||z.min!==Math.round(s/60))add(k,'Dauer');if(s>m*60){if(I.length>1)add(k,'zu lang, obwohl noch etwas wegfallen kann');over.push(z.min)}
   if(tot(I)<prev)add(k,'mehr Zeit, weniger Sätze');prev=tot(I);if(tot(full)<prev)add(k,'mehr als der Plan');
   if(z.cut.reduce((a,c)=>a+c[1]-c[2],0)!==tot(full)-tot(I))add(k,'Liste der gekürzten Sätze')}}}}
 paceInfo=_p;[S.profile,S.prog]=JSON.parse(sv);return{n,bad,o:over.length,mx:Math.max(0,...over)}}"""
FIN="""(o)=>{const s=S.session;s.log.forEach((l,i)=>{const it=s.items[i];l.sets.forEach((x,j)=>{x.done=!(o.skip&&it.ex===o.skip&&j===l.sets.length-1);x.r=o.r==='lo'?it.lo:it.hi;if(!(x.w>0)&&EX[l.ex].type!=='bw'&&EX[l.ex].type!=='time'&&EX[l.ex].type!=='band')x.w=wNear(l.ex,20)});l.eff='ok'});s.phase='done';s.start=Date.now()-(o.min||45)*6e4;save();renderTrain();document.querySelector('#saveS').click();return JSON.parse(JSON.stringify(S.history[S.history.length-1]))}"""
VIS="()=>{const s=$('#startBtn').getBoundingClientRect(),z=$('#ztSeg').getBoundingClientRect(),t=$('.tabs').getBoundingClientRect().top;return{s:Math.round(s.bottom),z:Math.round(z.bottom),t:Math.round(t),y:scrollY,e:$('#estLine').innerText,n:($('#ztNote')||{}).innerText||'',p:[...document.querySelectorAll('[data-zt]')].map(b=>b.getAttribute('aria-pressed')).join()}}"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();errs=[]
        async def page(st=None,w=412,h=915,u=U,o=None):
            c=await b.new_context(viewport={'width':w,'height':h},locale='de-DE',timezone_id='Europe/Berlin');q=await c.new_page()
            q.on('pageerror',lambda e:errs.append(str(e)));q.on('console',lambda m:errs.append(m.text) if m.type in('error','warning') and 'GPU stall due to ReadPixels' not in m.text and '404' not in m.text and 'willReadFrequently' not in m.text else None)
            await q.clock.install(time=T0);await q.goto(u);await q.wait_for_timeout(200)
            if st is None:st=await q.evaluate(DATA,{'today':G,'days':60,'block':1,'done':[],**(o or {})})
            await put(q,st);return q
        async def put(q,st):
            async with q.expect_navigation():await q.evaluate("(st)=>{window.__hgLock=true;localStorage.setItem(KEY,JSON.stringify(st));location.reload()}",st)
            await q.wait_for_timeout(350)
        # ---------- 1) alle Einheiten ----------
        q=await page();r=await q.evaluate(SWEEP);chk(r['n']==3888 and not r['bad'],f"{r['n']} Kombinationen: Reihenfolge, Hauptübung, Sätze, Dauer {r['bad']}");chk(r['o']>0 and r['mx']<=45,f"passt es nicht, bleibt nur die Hauptübung und die Zahl ist ehrlich ({r['o']}×, höchstens ca. {r['mx']} Min.)")
        r=await q.evaluate("()=>{const o={};for(let w=1;w<5;w++)for(const d of DAYS){const f=planItems(d,false,w);o[w+d]=[30,45,60].map(m=>{const z=ztCut(f,m);return z.min+':'+z.items.map(x=>x.ex+'×'+x.sets).join(' ')})}return o}");print(json.dumps(r,ensure_ascii=False,indent=0)[:5000])
        # ---------- 2) „Alles“ wie 3.31 ----------
        A="""()=>{const o={};const sv=JSON.stringify(S);for(const c of [1,2])for(let w=1;w<5;w++)for(const d of DAYS)for(const l of [null,'y','r']){S=JSON.parse(sv);S.prog.block=w;S.prog.cycle=c;S.settings.voiceMode='off';startSession(d,l?{lite:l}:{});const s=S.session;delete s.start;delete s.annIntro;delete s.annW;o[c+'|'+w+d+l]=JSON.stringify(s);closeTrain();S.session=null}S=JSON.parse(sv);save();return o}"""
        base=await q.evaluate("JSON.parse(JSON.stringify(S))");qo=await page(base,u=UO);a=await q.evaluate(A);o=await qo.evaluate(A);df=[k for k in o if a[k]!=o[k]]
        only=[]
        for k in df:
            x,y=json.loads(a[k]),json.loads(o[k]);only.append(k if x['items']!=y['items'] or x['warm']!=y['warm'] or [len(l['sets']) for l in x['log']]!=[len(l['sets']) for l in y['log']] or set(x)!=set(y) else None)
        chk(len(o)==72 and not [k for k in only if k],f"„Alles“: 72 gestartete Einheiten wie in 3.31 (Übungen, Sätze, Aufwärmen, Felder) {[k for k in only if k][:3]}; Gewichtsvorschlag anders nur durch die Regel aus 3.32: {len(df)}")
        n=await q.evaluate("()=>{const l=estLine('A',false,1);renderHome();return[l===$('#estLine').textContent,!!$('#ztNote'),S.settings.quick]}");chk(n==[True,False,False],f'„Alles“: Zeile mit der Dauer wie bisher, kein Zusatztext {n}')
        # ---------- 3) Startseite ----------
        for w,h in((360,780),(412,915)):
            for nm,o_ in(('Grün',{'today':G}),('Gelb',{'today':Y}),('Rot',{'today':R}),('leichte Woche',{'today':R,'block':4}),('B',{'today':G,'done':['A']}),('C',{'today':G,'done':['A','B']})):
                q2=await page(w=w,h=h,o=o_);res=[await q2.evaluate(VIS)]
                if nm=='Rot':await q2.evaluate("()=>{dlyPut(dkShift(todayKey(),-1),{act:[{k:'kampf',min:90,h:4}]});setDeload(true);renderHome()}")
                for m in(30,45,60):
                    await q2.evaluate("m=>document.querySelector(`[data-zt='${m}']`).click()",m);res.append(await q2.evaluate(VIS))
                ok=all(x['s']<=x['t'] and x['y']==0 for x in res) and res[0]['p']=='false,false,false,true' and [x['p'] for x in res[1:]]==['true,false,false,false','false,true,false,false','false,false,true,false'] and all('ca. ' in x['e'] and x['n'] for x in res[1:])
                chk(ok,f"{w}×{h} {nm}: Start-Knopf {[x['s'] for x in res]} über der Leiste {res[0]['t']}, ein Tipp wählt, Hinweis da");chk(nm!='Grün' or res[0]['z']<=res[0]['t'],f"{w}×{h} {nm}: Auswahl ohne Scrollen {res[0]['z']}")
                if nm in('Gelb','Rot'):
                    await q2.click('[data-zt="45"]');v0=await q2.evaluate("$('#estLine').innerText");await q2.click('[data-amp=lite]');v1=await q2.evaluate("[$('#estLine').innerText,ztPlan('A',curWeek()).min]");await q2.click('#startBtn');s=await q2.evaluate("({te:S.session.te,tb:S.session.tb,lite:S.session.lite,sel:ztSel(),tc:S.session.tc,sets:S.session.items.map(x=>x.sets)})")
                    chk(s['te']==v1[1] and f"ca. {s['te']} Min." in v1[0] and s['tb']==45 and s['lite']==('r' if nm=='Rot' else 'y') and s['sel']==0,f'{w}×{h} {nm}: „Leichter“ und 45 Min. zusammen, Vorschau = Einheit {v0} → {v1} {s["sets"]}')
                if nm=='Grün':
                    await q2.click('[data-zt="45"]');t=await q2.evaluate("$('#ztNote').innerText");await q2.screenshot(path=f'{_SHOTS}/{w}_zeit.png');await q2.click('#startBtn');await q2.wait_for_timeout(150);hh=await q2.evaluate("[$('#ztHint').innerText,S.session.unit,S.session.quick,document.documentElement.scrollWidth]")
                    chk('Heute ohne: Bonus' in t and '45 Minuten gewählt' in hh[0] and 'Bonus' in hh[0] and hh[1:]==[True,False,w],f'{w}×{h}: vorher und im Training steht, was wegfällt');await q2.click('#wNext');chk(await q2.evaluate("!$('#ztHint')"),'Hinweis nur beim ersten Schritt')
                    await q2.evaluate("()=>{S.session=null;save();closeTrain()}");chk((await q2.evaluate(VIS))['p']=='false,false,false,true','nach dem Start steht die Auswahl wieder auf „Alles“')
                    await q2.click('[data-zt="30"]');n30=await q2.evaluate("$('#ztNote').innerText+$('#estLine').innerText");z30=await q2.evaluate("(()=>{const z=ztPlan('A',1);return[z.over,z.min]})()");chk((not z30[0]) or ('reichen heute nicht ganz' in n30 and f'ca. {z30[1]} Min.' in n30),f'30 Min.: ehrliche Zahl {z30}')
                    await q2.reload();await q2.wait_for_timeout(300);chk((await q2.evaluate(VIS))['p']=='false,false,false,true','nach Neustart „Alles“');await q2.click('[data-zt="30"]');await q2.clock.set_fixed_time('2026-12-24T12:00:00+01:00');chk(await q2.evaluate("ztSel()")==0,'am nächsten Tag gilt die Wahl nicht mehr')
                await q2.context.close()
        # Ampel offen: Vorschlag kommt beim Start, Kürzung rechnet danach
        q2=await page(o={'today':R});await q2.click('[data-zt="45"]');await q2.click('#startBtn');await q2.click('#ampYes');r=await q2.evaluate("(()=>{const s=S.session;const z=ztCut(liteItems(planItems('A',false,1),'r'),45);return[s.lite,s.tb,JSON.stringify(s.items)===JSON.stringify(z.items)]})()");chk(r==['r',45,True],f'Ampel erst beim Start angenommen: gleiche Rechnung {r}');await q2.context.close()
        # ---------- 4) Verläufe ----------
        q=await page();t=0
        a=await q.evaluate("[S.prog.units,S.history.length]");seq=[];import random;rnd=random.Random(5);bad=[]
        for i in range(36):
            m=rnd.choice([30,45,60,0]);t+=2;await q.clock.set_fixed_time(1798047300+t*86400)
            r=await q.evaluate("""([m,FIN])=>{const f=eval(FIN);const u0=S.prog.units,d=nextUnit(),w=S.prog.block;const full=planItems(d,false,w);ztSet(m);startSession(d);const s=S.session;const plan=JSON.parse(JSON.stringify(s.items));const h=f({r:'hi',min:m||62});return{m,u:S.prog.units-u0,h,plan,main:full[0].ex===plan[0].ex&&full[0].sets===plan[0].sets,all:JSON.stringify(full)===JSON.stringify(plan),d,next:nextUnit()}}""",[m,FIN]);h=r['h']
            ok=r['u']==1 and h['unit'] is True and not h.get('quick') and r['main'] and (h.get('tb')==(m or None)) and (m or r['all']) and all(l['n']==next(x['sets'] for x in r['plan'] if x['ex']==l['ex']) for l in h['log']);seq.append(r['d']);bad+=[] if ok else [(i,m,r['u'])]
        chk(not bad and ''.join(seq)==('ABC'*12),f'36 Einheiten mit gemischter Zeit: jede zählt einmal im Zyklus, Reihenfolge A B C, geplante Sätze gespeichert {bad[:3]}')
        await q.context.close()
        q=await page();LOW="lateral"
        async def one(m,o,adv=2):
            nonlocal t;t+=adv;await q.clock.set_fixed_time(1798047300+t*86400);return await q.evaluate("([m,o,FIN])=>{S.prog={...S.prog,block:1,done:[]};ztSet(m);startSession('A');return eval(FIN)(o)}",[m,o,FIN])
        sg="(ex)=>{S.prog.block=1;S.prog.done=[];const it=planItems('A',false,1).find(x=>x.ex===ex);const s=suggest(it);return{w:s.w,mode:s.mode,sets:it.sets,why:s.why}}"
        ex=await q.evaluate("(()=>{const z=ztCut(planItems('A',false,1),45);const x=z.items.find(x=>x.tn);return x&&x.ex})()");chk(bool(ex),f'45 Min. am A-Tag kürzt eine Nebenübung: {ex}')
        await q.evaluate("(ex)=>{S.history=S.history.filter(h=>!h.log.some(l=>l.ex===ex))}",ex)
        await one(0,{'r':'hi'});s0=await q.evaluate(sg,ex);h=await one(45,{'r':'hi'});l=next(x for x in h['log'] if x['ex']==ex);s1=await q.evaluate(sg,ex);chk(l['n']<l['tn'] and s0==s1 and (s1['mode'] in('up','top','up2') or s1['why'].startswith('Alle Sätze mit ')),f'gekürzt und alles geschafft: Steigerung wie nach der vollen Einheit {s0["mode"]} = {s1["mode"]} (n {l["n"]} von {l["tn"]})')
        await one(45,{'r':'hi','skip':ex});s2=await q.evaluate(sg,ex);chk(s2['mode']=='hold','geplanten Satz wirklich ausgelassen: Gewicht/Ziel halten '+s2['mode'])
        gone=h['tc'][0][0] if h['tc'] else None;off=[c for c in h['tc'] if c[2]==0 and c[3]==3];g1=off[0][0];b4=await q.evaluate("(ex)=>{const h=S.history.filter(h=>!h.tb);const sv=S.history;S.history=h;const a=suggest(planItems('A',false,1).find(x=>x.ex===ex));S.history=sv;const b=suggest(planItems('A',false,1).find(x=>x.ex===ex));return[a.w,a.mode,b.w,b.mode]}",g1);chk(b4[:2]==b4[2:],f'weggelassene Übung ({g1}): Vorschlag unverändert {b4}')
        # Zeitwahl × Steigerungsregel: jede gekürzte Übung aller 12 Einheiten, alle Sätze der Reihe nach über echte Einheiten
        r=await q.evaluate("""()=>{const sv=JSON.stringify(S);const bad=[];let n=0,kg=0;const _d=Date.now;
          const _p=paceInfo;for(const cyc of [1,2,4])for(const fa of [.9,1,1.1,1.2,1.3])for(let w=1;w<=3;w++)for(const d of DAYS)for(const m of [30,45,60]){paceInfo=()=>({f:fa,n:6});S.prog.cycle=cyc;const full=planItems(d,false,w);const z=ztCut(full,m);for(const x of z.items.filter(x=>x.tn)){n++;const k=[cyc,fa,w+d,m,x.ex].join('|');const it=full.find(y=>y.ex===x.ex&&!!y.fin===!!x.fin);
            const mk=(cnt,o)=>({date:new Date(_d()-(o.ago||3)*864e5).toISOString(),plan:d,week:w,unit:true,cyc:1,dur:2700,...(o.n<it.sets?{tb:m,tc:[[x.ex,it.sets,o.n,4]]}:{}),log:[{ex:x.ex,z:[it.lo,it.hi],n:o.n,...(o.n<it.sets?{tn:it.sets}:{}),eff:o.eff||'ok',sets:Array.from({length:cnt},()=>({w:EX[x.ex].type==='db'?10:EX[x.ex].type==='bar'?40:0,r:o.r,done:true}))}]});
            const g=H=>{S.history=H;S.prog.block=w;const s=suggest(it);return{w:s.w,m:s.mode,y:String(s.why),rt:s.rt}};const J=JSON.stringify;
            const voll=g([mk(it.sets,{n:it.sets,r:it.hi+2})]),kurz=g([mk(x.sets,{n:x.sets,r:it.hi+2})]);if(J([voll.w,voll.m,voll.rt])!==J([kurz.w,kurz.m,kurz.rt])||!['up','up2','top'].includes(kurz.m)||/verfehlt/.test(kurz.y))bad.push([k,'geschafft',voll,kurz]);
            if(['db','bar'].includes(EX[x.ex].type)){kg++;if(!(kurz.w>(EX[x.ex].type==='db'?10:40)))bad.push([k,'kein Schritt nach oben',kurz])}
            const ab=g([mk(x.sets-1,{n:x.sets,r:it.hi+2})]);if(['up','up2'].includes(ab.m)||ab.w>kurz.w-(['db','bar'].includes(EX[x.ex].type)?1e-9:-1e-9))bad.push([k,'Satz ausgelassen',ab]);
            const lo=g([mk(x.sets,{n:x.sets,r:Math.max(1,it.lo-1)})]);if(lo.m!=='hold')bad.push([k,'unter dem Ziel',lo]);
            const h2=o=>[mk(o,{n:o,r:Math.max(1,it.lo-1),eff:'hard',ago:6}),mk(o,{n:o,r:Math.max(1,it.lo-1),eff:'hard',ago:3})];const dv=g(h2(it.sets)),dk=g(h2(x.sets));if(J([dv.w,dv.m])!==J([dk.w,dk.m]))bad.push([k,'zweimal hart',dv,dk])}}
          paceInfo=_p;S=JSON.parse(sv);save();return{n,kg,bad:bad.slice(0,6),c:bad.length}}""");print(json.dumps(r,ensure_ascii=False)[:1500]);chk(r['n']>=100 and r['kg']>=40 and not r['c'],f"Zeitwahl × Steigerung: {r['n']} gekürzte Übungen ({r['kg']} mit Gewicht): alles Geplante geschafft = Steigerung wie nach der vollen Einheit, ausgelassener Satz oder unter dem Ziel = halten, zweimal hart gleich")
        # Plateau: gekürzte Einheiten zählen für diese Übung nicht, die Hauptübung zählt
        r=await q.evaluate("""(ex)=>{const mk=(i,n,tn,tb)=>({date:new Date(Date.now()-i*3*864e5).toISOString(),plan:'A',week:1,unit:true,cyc:1,dur:2700,...(tb?{tb,tc:[[ex,tn,n,4]]}:{}),log:[{ex:'bench',n:4,eff:'ok',z:[5,8],sets:[1,2,3,4].map(()=>({w:60,r:6,done:true}))},{ex,n,...(tn>n?{tn}:{}),eff:'ok',z:[8,15],sets:Array.from({length:n},()=>({w:0,r:12,done:true}))}]});
          const sv=[S.history,S.plat];S.plat={};co().off=true;/* sonst übernimmt der Coach */const o=[];S.history=[mk(9,3,3),mk(8,3,3),mk(7,3,3),mk(6,2,3,45),mk(5,2,3,45)];o.push(!!plateauOf(ex));S.history=[mk(9,3,3),mk(8,3,3),mk(7,3,3),mk(6,2,3,45),mk(5,2,3,45),mk(4,3,3)];o.push(!!plateauOf(ex),!!plateauOf('bench'));o.push(S.history.every(h=>coNormal(h)));
          const h1=S.history.slice();S.history=[mk(9,3,3),mk(8,2,3,45)];o.push(ztMiss(S.history[1],()=>true));[S.history,S.plat]=sv;delete co().off;return o}""",ex);chk(r==[False,True,True,True,1],f'Plateau: kürzere Einheiten lösen keins aus, volle schon; Coach zählt sie als normal {r}')
        r=await q.evaluate("()=>{const h=S.history[S.history.length-1];const c=coCtx(dkey(weekStart(new Date()).getTime()));const W=c.W;const real=W.reduce((a,h)=>a+h.log.filter(l=>['bizeps','trizeps'].includes(mgOf(l.ex))).reduce((x,l)=>x+l.sets.length,0),0);const miss=W.reduce((a,h)=>a+ztMiss(h,k=>['bizeps','trizeps'].includes(mgOf(k))),0);return[c.arm===real+miss,miss>0,c.n>=1]}");chk(r==[True,True,True],f'Coach: fehlende Arm-Sätze aus Zeitgründen ergeben keinen Tipp {r}')
        r=await q.evaluate("()=>{const d=expData('all');const t=d.trainings.filter(x=>x.zeitwahlMin);const c=expCsv(d).split('\\r\\n');return[t.length,t[0].zeitwahlMin,t[0].weggelassen.every(x=>x.name&&x.saetzeHeute<x.saetzePlan),t.every(x=>x.planEinheit&&!x.kurz),c[0].includes('Zeitwahl (min)'),c.slice(1).filter(x=>/,45,[^,]*$/.test(x)).length>0,c.slice(-3)]}");chk(r[0]>=2 and r[1:6]==[45,True,True,True,True],f'Export: Zeitwahl und Weggelassenes {r}')
        await q.evaluate("openHist(S.history.length-1)");chk('45 Minuten gewählt' in await q.evaluate("$('#sheet').textContent"),'Verlauf: gewählte Zeit steht dabei');await q.evaluate("closeSheet()")
        # ---------- 5) Neustart, Minimieren, Backup ----------
        await q.evaluate("()=>{S.prog={...S.prog,block:1,done:[]};ztSet(45);startSession('A');S.session.phase='work';S.session.wu=null;S.session.log[0].sets[0].done=true;S.session.si=1;save();renderTrain()}");i0=await q.evaluate("JSON.stringify([S.session.items,S.session.tb,S.session.tc,S.session.te,S.session.log])")
        await q.evaluate("miniGo()");await q.reload();await q.wait_for_timeout(400);r=await q.evaluate("[miniOn(),JSON.stringify([S.session.items,S.session.tb,S.session.tc,S.session.te,S.session.log])]");chk(r==[True,i0],'minimiert und App neu gestartet: gekürzte Einheit unverändert')
        await q.evaluate("miniBack()");bk=await q.evaluate("backupText()");r=await q.evaluate("(t)=>{const a=parseBackup(t).st,b=JSON.parse(t).state;const s=JSON.stringify;const c=parseBackup(s({...JSON.parse(t),state:a})).st;return[s(a.session.items)===s(b.session.items)&&a.session.tb===45&&s(a.session.tc)===s(b.session.tc),s(a.history)===s(b.history),s(a)===s(c)]}",bk);chk(r==[True,True,True],f'Backup mit gekürzter laufender Einheit: nichts verloren {r}')
        r=await q.evaluate("""(t)=>{const d=JSON.parse(t);d.state.session.tb=17;d.state.session.items[1].tn='x';d.state.history[0].tb='a';d.state.history[1].tc=[['gibtsnicht',3,1,3],['bench',3,4,3]];d.state.history[1].tb=45;d.state.history[2].log[0].tn=-1;const a=parseBackup(JSON.stringify(d)).st;return[a.session.tb,a.session.items[1].tn,a.history[0].tb,a.history[1].tc,a.history[2].log[0].tn,a.history.length===d.state.history.length].map(x=>x===undefined?null:x)}""",bk);chk(r==[None,None,None,None,None,True],f'kaputte Felder fallen weg, der Verlauf bleibt {r}')
        r=await q.evaluate(FIN,{'r':'hi'});chk(r['tb']==45 and r['unit'] is True,'nach Neustart gespeichert, Zeitwahl steht im Verlauf')
        bk=await q.evaluate("backupText()");r=await qo.evaluate("(t)=>{const a=parseBackup(t).st;return[a.history.length,a.prog.units]}",bk);chk(r==await q.evaluate("[S.history.length,S.prog.units]"),f'3.31 liest das neue Backup {r}')
        st=json.loads(json.dumps(base));st['settings']['quick']=True;st['history'][-1].update({'quick':True,'unit':False});q3=await page(st);r=await q3.evaluate("[S.settings.quick,S.history[S.history.length-1].quick,JSON.parse(localStorage.getItem(KEY)).settings.quick,document.querySelectorAll('[data-quick]').length,document.querySelectorAll('#ztSeg button').length]");chk(r==[False,True,False,0,4],f'Update mit altem Schalter „Kurz“: jetzt „Alles“, alte Kurz-Trainings bleiben {r}')
        old=json.loads(json.dumps(base));qo2=await page(old,u=UO);await qo2.evaluate("()=>{S.settings.quick=true;startSession('A');S.session.phase='work';save()}");s31=await qo2.evaluate("JSON.parse(JSON.stringify(S))");q4=await page(s31);r=await q4.evaluate("(FIN)=>{const n=S.session.items.length;const u=S.prog.units;const h=eval(FIN)({r:'hi'});return[n,h.quick,S.prog.units-u,h.tb===undefined]}",FIN);chk(r==[4,True,0,True],f'laufendes Kurz-Training aus 3.31 läuft nach dem Update normal zu Ende {r}')
        chk(not errs,f'keine Fehler in der Konsole {errs[:4]}');await b.close()
try:asyncio.run(main())
except Exception as e:
    import traceback;traceback.print_exc();fails.append('Abbruch');print('FAIL Abbruch '+str(e)[:300])
finally:srv.kill();srv2.kill()
print('ALL OK' if not fails else 'FAILS: '+str(len(fails)));sys.exit(1 if fails else 0)
