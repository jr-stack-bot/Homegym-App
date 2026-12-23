# Homegym 3.27 @ Joschy – t50: neuer Plan (B5, von Joschy freigegeben) und Technikbruch-Hinweis
# 1) Feste Hauptübung je Tag: Bankdrücken (A, inkl. Pause-Variante), Kreuzheben (B), Kniebeuge (C, inkl. Pausen-Variante) je 4× in 12 Einheiten
# 2) Zusätzlicher Curl-Satz je B-Tag (4 Sätze Curl-Variante) und Hip Thrust 2 Sätze (3.27b), bleiben auch mit Joschys Geräten und Griffkraft-Block erhalten
# 3) Block 4 = Block 3 (gleiche Übungen/Sätze/Ziele) mit ca. 60 % Gewicht; keine Block-4-eigenen Übungen mehr
# 4) Technikbruch: Kreuzheben und schwere Kniebeuge – Hinweis auf dem Satz-Bildschirm, in der Überschrift des letzten Satzes und im Übungsblatt; Bankdrücken nicht
# 5) Zeitgrenze: A/C komplett ≤ 59 min, B komplett ≤ 62 min (3.27b, Joschy: „Beides, bis ca. 62 min“), Kurz-Training ≤ 59 min, Zyklus 1 und 2, mehrere Geräte-Sets
# 6) Migration eines 3.26-Zustands mitten im Zyklus: S.prog und Verlauf unverändert, laufende Einheit bleibt, S.rr nur für Hauptübungen gelöscht, idempotent
# 7) own4 greift nur noch als Übergang (Übung bisher nur in alten Block-4-Einheiten), danach nie
# 8) Abnahme 3.27: Startgewicht der Pause-/Front-Varianten aus der Grundübung, Umrechnung bei neuem Wiederholungsbereich (Epley),
#    own4-Text nur mit echtem Verlauf, Rotation Zyklus 2 (keine zwei Ausfallschritt-Varianten, Curl-Platz echter Bizeps, Block 4 = Block 3),
#    Technikbruch-Zeile beim ersten Satz ohne Scrollen sichtbar (360×640, 360×780, 412×800)
# Aufruf: python3 -I tests/t50.py  (HOMEGYM_OUT = Ordner mit index.html, Standard out/)
import os as _os
_REPO=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_OUTDIR=_os.environ.get('HOMEGYM_OUT',_os.path.join(_REPO,'out'))
import asyncio,subprocess,time,sys,json
from playwright.async_api import async_playwright
srv=subprocess.Popen([sys.executable,'-m','http.server','8866','-d',_OUTDIR],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
U='http://127.0.0.1:8866/index.html?nosplash=1'
fails=[]
def chk(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg);(None if c else fails.append(msg))
BASE="""(o)=>{o=o||{};const now=Date.now();const ago=d=>new Date(now-d*864e5);
 const st={settings:{...DEF.settings,voiceMode:'off'},history:[],next:0,session:null,protein:{d:'',g:0,log:[]},body:[{d:dkey(ago(40)),kg:72}],
  profile:{name:'Joschy',gear:[...JOSCHYGEAR],gearV:2,preset:'joschy',db37:1,db318:1,weights:{db:[...JOSCHY_DB],kb:[8,12,16],band:[]}}};
 st.daily={v:1,cfg:{},days:{}};st.prog={v:1,block:1,done:[],cycle:1,units:0,dlLeft:0,dlAt:0};if(o.mod)o.mod(st,ago);return st}"""
async def put(pg,mod=None,keep=False):
    st=await pg.evaluate(f"()=>({BASE})({{{'mod:'+mod if mod else ''}}})")
    async with pg.expect_navigation():await pg.evaluate("(st)=>{window.__hgLock=true;localStorage.setItem(KEY,JSON.stringify(st));location.reload()}",st)
    await pg.wait_for_timeout(450)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();ctx=await b.new_context(viewport={'width':360,'height':640},locale='de-DE',timezone_id='Europe/Berlin');pg=await ctx.new_page()
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        await pg.goto(U);await pg.wait_for_timeout(500)
        v=await pg.evaluate("[APP_VER,typeof APP_VER,BK_VER]");chk(v==['3.31','string',5],f'Version 3.31 (Text), Backup-Format bleibt 5 {v}')
        await put(pg)
        # ---------- 1) Häufigkeit ----------
        r=await pg.evaluate("""()=>{const raw={},pl={};for(let w=1;w<=4;w++)for(const d of DAYS){raw[w+d]=dayDef(w,d).items[0][0];pl[w+d]=planItems(d,false,w)[0].ex}
          const fam={A:['bench','benchpause'],B:['deadlift'],C:['squat','pausesquat']};const cnt=m=>Object.fromEntries(Object.entries(fam).map(([d,ks])=>[d,Object.entries(m).filter(([k,x])=>k.endsWith(d)&&ks.includes(x)).length]));
          return{raw,pl,cr:cnt(raw),cp:cnt(pl),bench:Object.values(raw).filter(x=>x==='bench').length,len:PROGRAM.length}}""")
        chk(r['len']==4 and r['cr']=={'A':4,'B':4,'C':4},f'Hauptübung je Tag in allen 4 Blöcken (Plan) {r["raw"]}')
        chk(r['cp']=={'A':4,'B':4,'C':4},f'… und so auch in den Einheiten mit Joschys Geräten {r["pl"]}')
        chk(r['raw']['2A']=='benchpause' and r['raw']['2C']=='pausesquat' and r['bench']==3,'Variante rotiert: Block 2 = Pause-Bankdrücken / Pausen-Kniebeuge')
        r=await pg.evaluate("()=>[1,2,3].map(w=>['A','B','C'].map(d=>dayDef(w,d).items[0].slice(2).join('–')))")
        chk(r[0]==['5–8','5–6','5–8'] and r[1]==['6–8','6–8','5–6'] and r[2]==['8–10','5–6','8–10'],f'Wiederholungsbereiche je Block (schwer · Pause · Volumen) {r}')
        # ---------- 2) Curl-Zusatz ----------
        r=await pg.evaluate("""()=>{const C=['curl','bbcurl'];return[1,2,3,4].map(w=>{const raw=dayDef(w,'B').items.filter(x=>C.includes(x[0])).map(x=>x[1]);
          const it=planItems('B',false,w);const ht=dayDef(w,'B').items.filter(x=>x[0]==='hipthrust').map(x=>x[1]);const row=dayDef(w,'B').items[2];
          return{raw,pl:it.filter(x=>C.includes(x.ex)).map(x=>x.sets),blk:it.some(x=>x.blk),ht,htp:it.filter(x=>x.ex==='hipthrust').map(x=>x.sets),row:row[0]+':'+row[1],
            rowp:(it.find(x=>x.ex===row[0])||{}).sets,pu:dayDef(w,'B').items[1][1],min:Math.round(estSecs(it,false)/6)/10}})}""")
        chk(all(x['raw']==[4] and x['pl']==[4] and x['blk'] for x in r),f'Curl-Variante 4 Sätze an jedem B-Tag, mit Griffkraft-Block, nicht weggekürzt {r}')
        chk(all(x['ht']==[2] and x['htp']==[2] and x['row'].endswith(':4') and x['pu']==4 and x['min']<=62 for x in r),f'3.27b: B-Tag mit Hip Thrust 2 (nicht weggekürzt), Plan Rudern 4 / Klimmzüge 4, ≤ 62 min {r}')
        chk(all(x['rowp']>=2 for x in r) and r[0]['rowp']==3 and r[2]['rowp']==3,f'3.27b: Rudern mit Joschys Geräten 3/2/3/3 Sätze (Rest der 62 min, Plan-Sätze zurück, soweit sie passen) {[x["rowp"] for x in r]}')
        # ---------- 3) Block 4 = Block 3 mit 60 % ----------
        r=await pg.evaluate("""()=>({eq:DAYS.every(d=>JSON.stringify(dayDef(4,d).items)===JSON.stringify(dayDef(3,d).items)&&JSON.stringify(dayDef(4,d).fin)===JSON.stringify(dayDef(3,d).fin)),
          sep:dayDef(4,'A').items!==dayDef(3,'A').items,
          only4:(()=>{const s=new Set();for(let w=1;w<=3;w++)for(const d of DAYS)for(const x of dayDef(w,d).items)s.add(x[0]);return DAYS.flatMap(d=>dayDef(4,d).items.map(x=>x[0])).filter(k=>!s.has(k))})()})""")
        chk(r['eq'] and r['sep'] and r['only4']==[],f'Block 4 = Block 3 (eigene Kopie), keine Block-4-eigenen Übungen {r}')
        await put(pg,"(st,ago)=>{st.prog.block=4;st.history=[{date:ago(6).toISOString(),plan:'A',day:'A',week:3,dur:3000,unit:true,log:[{ex:'bench',sets:[{w:80,r:10,done:true},{w:80,r:9,done:true},{w:80,r:9,done:true},{w:80,r:8,done:true}]},{ex:'incline',sets:[{w:20,r:10,done:true},{w:20,r:10,done:true},{w:20,r:9,done:true}]}]}]}")
        r=await pg.evaluate("()=>{const a=suggest({ex:'bench',sets:4,lo:8,hi:10,slot:0}),b=suggest({ex:'incline',sets:3,lo:8,hi:10,slot:1});return[a.mode,a.w,!!a.own4,b.mode,b.w,!!b.own4,dlAuto(4)]}")
        chk(r[0]=='deload' and 45<=r[1]<=50 and not r[2] and r[3]=='deload' and r[4]<=12.5 and not r[5] and r[6],f'Block 4: Bankdrücken und Schrägbank mit ca. 60 % (80 → 47,5/50 kg), kein own4 {r}')
        # ---------- 7) own4 nur als Übergang ----------
        await put(pg,"(st,ago)=>{st.prog.block=4;st.history=[{date:ago(20).toISOString(),plan:'A',day:'A',week:4,dur:3000,unit:true,deload:true,log:[{ex:'closegrip',own4:1,sets:[{w:40,r:8,done:true},{w:40,r:7,done:true},{w:40,r:7,done:true}]}]}]}")
        r=await pg.evaluate("()=>{const a=b4own('closegrip');S.history.push({date:new Date().toISOString(),plan:'A',day:'A',week:3,dur:3000,unit:true,log:[{ex:'closegrip',sets:[{w:40,r:8,done:true}]}]});return[a,b4own('closegrip')]}")
        chk(r==[True,False],f'own4: Übergang für Übungen aus alten Block-4-Einheiten, nach einer normalen Einheit nie mehr {r}')
        # ---------- 4) Technikbruch ----------
        await put(pg,"(st)=>{st.prog.block=1;st.prog.done=['A']}")
        await pg.evaluate("()=>{startSession('B');const ss=S.session;ss.phase='work';if(ss.wu)ss.wu.skip=true;save();openTrain()}");await pg.wait_for_timeout(400)
        r=await pg.evaluate("()=>({ex:curItem().ex,h:document.querySelector('#techHint')?.textContent||'',t:document.querySelector('#techHint')?.title||''})")
        # 3.28 (Abnahme 3.27): die Zeile in der Animationsfläche ist einzeilig und kurz („nicht bis zum Versagen“), der volle Text steht im title/aria-label und im Übungsblatt
        chk(r['ex']=='deadlift' and 'Technikbruch' in r['h'] and 'nicht bis zum Versagen' in r['h'] and 'nicht bis zum Muskelversagen' in r['t'],f'Satz-Bildschirm Kreuzheben: Hinweis Technikbruch {r}')
        await pg.screenshot(path='/tmp/t50_kreuzheben_satz.png')
        await pg.evaluate("()=>{const ss=S.session;const lg=ss.log[0];lg.sets.forEach((s,i)=>{if(i<lg.sets.length-1)s.done=true});ss.si=lg.sets.length-1;save();renderTrain()}");await pg.wait_for_timeout(200)
        r=await pg.evaluate("()=>{const h=document.querySelector('#effHead');const q=h.getBoundingClientRect();return[h.textContent,q.top>0&&q.bottom<=innerHeight,parseFloat(getComputedStyle(h).fontSize),document.querySelectorAll('[data-effdone]').length]}")
        chk('bis Technikbruch' in r[0] and 'Ziel 5–6' in r[0] and r[1] and r[2]>=12 and r[3]==3,f'Letzter Satz Kreuzheben: Überschrift mit Technikbruch und Ziel, sichtbar bei 360×640 {r}')
        await pg.evaluate("()=>{S.session=null;save();closeTrain()}")
        await pg.evaluate("()=>{S.prog.done=[];save();startSession('A');const ss=S.session;ss.phase='work';if(ss.wu)ss.wu.skip=true;save();openTrain()}");await pg.wait_for_timeout(300)
        r=await pg.evaluate("()=>[curItem().ex,!!document.querySelector('#techHint')]")
        chk(r==['bench',False],f'Bankdrücken bleibt bis zum Muskelversagen (kein Hinweis) {r}')
        await pg.evaluate("()=>{S.session=null;save();closeTrain();openExSheet('squat')}");await pg.wait_for_timeout(200)
        t=await pg.text_content('#techSheet') if await pg.query_selector('#techSheet') else ''
        chk('Technikbruch' in t and 'ohne Sicherung' in t and 'Sicherungsablagen' in t,f'Übungsblatt Kniebeuge: Hinweis {t[:90]}')
        await pg.evaluate("()=>{closeSheet();openExSheet('lateral')}");await pg.wait_for_timeout(100)
        chk(not await pg.query_selector('#techSheet'),'Übungsblatt Seitheben: kein Hinweis');await pg.evaluate("closeSheet()")
        r=await pg.evaluate("()=>Object.keys(TECH_BREAK).filter(k=>EX[k]).sort()")
        chk('deadlift' in r and 'squat' in r and 'pausesquat' in r and 'bench' not in r,f'Technikbruch-Liste {r}')
        # ---------- 5) Zeitgrenze ----------
        r=await pg.evaluate("""()=>{const sets={joschy:[...JOSCHYGEAR],none:[],db:['db','bench'],bar:['barbell','rack','bench','pullbar'],full:GEAR.map(g=>g.id)};let mx=0,arg='',mq=0;const miss=[];
          let mb=0,argb='';const keep=[];
          for(const[gn,g]of Object.entries(sets)){S.profile={...S.profile,gear:g,preset:gn==='joschy'?'joschy':null};ADAPT_MEMO.k=null;
            for(const cyc of[1,2]){S.prog={...S.prog,cycle:cyc};for(let w=1;w<=4;w++)for(const d of DAYS){const it=planItems(d,false,w),q=planItems(d,true,w);const m=estSecs(it,false)/60,mq_=estSecs312(q)/60;
              if(d==='B'){if(m>mb){mb=m;argb=gn+cyc+w+d}{const nf=it.filter(x=>!x.fin);if(nf.length!==6||nf[3].sets!==2||nf[4].sets!==4)keep.push(gn+cyc+w+d+':'+nf.map(x=>x.ex+x.sets).join(','))}/* Platz 3 = Hip Thrust bzw. Ersatz, Platz 4 = Curl-Variante */}
              else if(m>mx){mx=m;arg=gn+cyc+w+d}mq=Math.max(mq,mq_);if(it.some(x=>x.noGear))miss.push(gn+w+d)}}}
          return{mx:Math.round(mx*10)/10,arg,mb:Math.round(mb*10)/10,argb,mq:Math.round(mq*10)/10,miss,keep,lim:[fhLimit('A'),fhLimit('B'),fhLimit('C')]}}""")
        chk(r['mx']<=59 and r['mb']<=62 and r['mq']<=59 and not r['miss'],f'A/C ≤ 59 min, B ≤ 62 min komplett, Kurz-Training ≤ 59 min inkl. Aufwärmen (5 Geräte-Sets, Zyklus 1/2) {r}')
        chk(not r['keep'] and r['lim']==[3540,3720,3540],f'3.27b: Hip Thrust (bzw. Ersatz) und Curl 4 an jedem B-Tag aller Geräte-Sets, Grenze nur für B 62 min {r["keep"]} {r["lim"]}')
        r=await pg.evaluate("""()=>{S.profile={...S.profile,gear:[...JOSCHYGEAR],preset:'joschy'};ADAPT_MEMO.k=null;S.prog={...S.prog,cycle:1};return[1,2,3].map(w=>{const q=planItems('B',true,w);return[Math.round(estSecs312(q)/6)/10,q.map(x=>x.ex+':'+x.sets).join(' ')]})}""")
        chk(all(x[0]<=59 for x in r),f'Kurz-Training B wie bisher (Kürzung auf ≤ 59 min, 3.12-Zeitansatz) {r}')
        # ---------- 8) Abnahme 3.27 ----------
        await put(pg,"(st,ago)=>{st.history=[{date:ago(5).toISOString(),plan:'A',day:'A',week:1,dur:3000,unit:true,log:[{ex:'bench',z:[5,8],sets:[{w:85,r:7,done:true},{w:85,r:6,done:true},{w:85,r:6,done:true},{w:85,r:5,done:true}]}]},{date:ago(4).toISOString(),plan:'C',day:'C',week:1,dur:3000,unit:true,log:[{ex:'squat',z:[5,8],sets:[{w:100,r:7,done:true},{w:100,r:6,done:true}]}]}]}")
        r=await pg.evaluate("""()=>{const f=(ex,lo,hi)=>{const x=suggest({ex,sets:4,lo,hi,slot:0});return[x.w,x.mode||'',(x.why||'').replace(/<[^>]+>/g,''),!!x.derived]};
          return{bp:f('benchpause',6,8),ps:f('pausesquat',5,6),fs:EX.frontsquat?f('frontsquat',6,8):null,b810:f('bench',8,10),b58:f('bench',5,8),cg:f('closegrip',6,8)}}""")
        chk(74<=r['bp'][0]<=77.5 and r['bp'][3] and 'Abgeleitet aus Bankdrücken' in r['bp'][2] and 'Erstes Mal' not in r['bp'][2],f'Pause-Bankdrücken ohne Verlauf: Start ca. 85–90 % von Bankdrücken 85 kg {r["bp"]}')
        chk(85<=r['ps'][0]<=90 and 'Abgeleitet aus Kniebeuge' in r['ps'][2],f'Pausen-Kniebeuge ohne Verlauf: Start ca. 85–90 % von Kniebeuge 100 kg {r["ps"]}')
        chk(r['fs'] is None or (75<=r['fs'][0]<=80 and 'Kniebeuge' in r['fs'][2]),f'Frontkniebeuge ohne Verlauf: ca. 75–80 % der Kniebeuge {r["fs"]}')
        chk(r['b810'][1]=='rr' and 75<=r['b810'][0]<=80 and 'Neuer Wiederholungsbereich 8–10' in r['b810'][2] and 'verfehlt' not in r['b810'][2],f'Bankdrücken 85 kg × 7/6/6/5 (5–8) → Block 3 (8–10): Gewicht umgerechnet, keine „verfehlt“-Begründung {r["b810"]}')
        # 3.31: Vorbelegung nach einem Bereichswechsel liegt im neuen Ziel, das vorgeschlagene Gewicht bleibt; ohne Wechsel wie das letzte Mal
        x=await pg.evaluate("""()=>{const h=S.history;const f=(z,reps,lo,hi)=>{S.history=[{date:new Date(Date.now()-4*864e5).toISOString(),plan:'A',week:1,dur:4000,unit:true,log:[{ex:'bench',z,eff:'ok',sets:reps.map(r=>({w:80,r,done:true}))}]}];const it={ex:'bench',sets:4,lo,hi,slot:0};const s=suggest(it),L=initSets(it,s);return[s.mode,L.map(x=>x.r),L.every(x=>x.w===startW('bench',s))]};const o=[f([8,10],[9,8,8,7],5,8),f([5,8],[8,7,6,5],8,10),f([5,8],[9,8,7,4],5,8)];S.history=h;return o}""")
        chk(x==[['rr',[8,8,8,7],True],['rr',[8,8,8,8],True],['hold',[9,8,7,4],True]],f'Vorbelegte Wiederholungen: nach Bereichswechsel im Ziel, sonst wie letztes Mal, Gewicht wie vorgeschlagen {x}')
        chk(r['b58'][1]=='hold' and r['b58'][0]==85,f'Gleicher Bereich (5–8): normale Progression, 85 kg halten {r["b58"]}')
        chk(r['cg'][0] is None and not r['cg'][3],f'Übung ohne Verlauf und ohne Grundübung: kein Vorschlag (normaler Erstes-Mal-Text) {r["cg"]}')
        r=await pg.evaluate("""()=>{S.history.push({date:new Date().toISOString(),plan:'B',day:'B',week:2,dur:3000,unit:true,log:[{ex:'deadlift',z:[6,8],sets:[{w:100,r:8,done:true},{w:100,r:7,done:true},{w:100,r:7,done:true}]}]});
          const x=suggest({ex:'deadlift',sets:3,lo:5,hi:6,slot:0});return[x.w,x.mode,x.up]}""")
        chk(r[1]=='rr' and 102.5<=r[0]<=110 and r[2],f'Kreuzheben 100 kg × 8/7/7 (6–8) → 5–6: Gewicht hoch, höchstens +10 % {r}')
        # Block 4 ohne jeden Verlauf: kein own4-Text; mit Verlauf nur in leichten Wochen: own4
        await put(pg,"(st,ago)=>{st.prog.block=4}")
        r=await pg.evaluate("()=>{const a=suggest({ex:'incline',sets:3,lo:8,hi:10,slot:1});return[!!a.own4,(a.why||''),b4own('incline')]}")
        chk(not r[0] and 'leichten Wochen' not in r[1] and r[2] is False,f'own4-Text nicht bei Übungen ohne Verlauf {r}')
        await put(pg,"(st,ago)=>{st.prog.block=4;st.history=[{date:ago(3).toISOString(),plan:'A',day:'A',week:3,dur:3000,unit:true,log:[{ex:'bench',z:[8,10],sets:[{w:80,r:9,done:true}]}]}]}")
        r=await pg.evaluate("()=>{const a=suggest({ex:'benchpause',sets:4,lo:6,hi:8,slot:0});return[!!a.own4,a.mode,a.w]}")
        chk(not r[0] and r[1]=='deload' and 40<=r[2]<=45,f'Block 4: abgeleiteter Start ohne own4, leichte Woche ca. 60 % davon {r}')
        # Rotation Zyklus 2 und 4 (Joschys Geräte, weitere Sets)
        r=await pg.evaluate("""()=>{const sets={joschy:[...JOSCHYGEAR],db:['db','bench'],bar:['barbell','rack','bench','pullbar'],full:GEAR.map(g=>g.id)};const bad=[],cur=[],b4=[];
          for(const[gn,g]of Object.entries(sets)){S.profile={...S.profile,gear:g,preset:gn==='joschy'?'joschy':null};ADAPT_MEMO.k=null;
            for(const cyc of[2,4]){S.prog={...S.prog,cycle:cyc};KX_MEMO.k=null;const P={};
              for(let w=1;w<=4;w++)for(const d of DAYS){const it=planItems(d,false,w).filter(x=>!x.fin);P[w+d]=it.map(x=>x.ex);
                const fam=it.filter(x=>kxFam(x.ex)==='lunge');if(fam.length>1)bad.push(gn+cyc+w+d+':'+fam.map(x=>x.ex));
                if(d==='B'){const c=it[4];if(!c||!/^Bizeps/.test(EX[c.ex].m)||c.ex==='revcurl')cur.push(gn+cyc+w+d+':'+(c&&c.ex))}}
              for(const d of DAYS)if(JSON.stringify(P[4+d])!==JSON.stringify(P[3+d]))b4.push(gn+cyc+d)}}
          S.profile={...S.profile,gear:[...JOSCHYGEAR],preset:'joschy'};S.prog={...S.prog,cycle:1};KX_MEMO.k=null;return{bad,cur,b4}}""")
        chk(not r['bad'],f'Rotation: nie zwei Ausfallschritt-/Split-Squat-Varianten in einer Einheit (4 Geräte-Sets, Zyklus 2/4) {r["bad"][:3]}')
        chk(not r['cur'],f'Rotation: Curl-Platz am B-Tag immer echte Bizeps-Übung (keine Reverse Curls) {r["cur"][:3]}')
        chk(not r['b4'],f'Rotation: Block 4 = Block 3 desselben Zyklus (gleiche Übungen) {r["b4"][:3]}')
        # Technikbruch-Zeile beim ersten Satz sichtbar (nicht hinter dem Dock)
        vis=[]
        for W,H in [(360,640),(360,780),(412,800)]:
            await pg.set_viewport_size({'width':W,'height':H});await put(pg,"(st)=>{st.prog.done=['A']}")
            await pg.evaluate("()=>{startSession('B');const ss=S.session;ss.phase='work';if(ss.wu)ss.wu.skip=true;save();openTrain()}");await pg.wait_for_timeout(300)
            v=await pg.evaluate("()=>{const t=document.querySelector('#techHint'),k=document.querySelector('#wDock');if(!t||!k)return null;const a=t.getBoundingClientRect(),q=k.getBoundingClientRect();return[a.top>=0&&a.bottom<=q.top+.5,Math.round(a.bottom),Math.round(q.top),parseFloat(getComputedStyle(t).fontSize)]}")
            vis.append((W,H,v));await pg.evaluate("()=>{S.session=null;save();closeTrain()}")
        await pg.set_viewport_size({'width':360,'height':640})
        chk(all(v and v[0] and v[3]>=12 for _,_,v in vis),f'Technikbruch-Zeile beim ersten Satz ohne Scrollen sichtbar, über dem Dock {vis}')
        # ---------- 6) Migration 3.26 mitten im Zyklus ----------
        st=await pg.evaluate(f"""()=>{{const st=({BASE})({{}});const t=Date.now();st.prog={{v:1,block:2,done:['A'],cycle:3,units:25,dlLeft:0,dlAt:0}};st.rr={{bench:[8,12],squat:[10,12],deadlift:[6,8],curl:[12,15]}};
          st.history=[{{date:new Date(t-2*864e5).toISOString(),plan:'A',day:'A',week:2,dur:3000,unit:true,cyc:3,log:[{{ex:'ohp',sets:[{{w:40,r:6,done:true}}]}}]}}];
          st.session={{plan:'B',day:'B',week:2,quick:false,unit:true,phase:'work',ei:1,si:0,start:t-600e3,warm:[],items:[{{ex:'chestrow',sets:4,lo:8,hi:10,slot:0}},{{ex:'negpull',sets:3,lo:5,hi:8,slot:1}}],
            log:[{{ex:'chestrow',sets:[{{w:30,r:10,done:true}},{{w:30,r:10,done:true}},{{w:30,r:9,done:true}},{{w:30,r:9,done:true}}]}},{{ex:'negpull',sets:[{{w:0,r:6}},{{w:0,r:6}},{{w:0,r:6}}]}}]}};return st}}""")
        async with pg.expect_navigation():await pg.evaluate("(st)=>{window.__hgLock=true;localStorage.setItem(KEY,JSON.stringify(st));location.reload()}",st)
        await pg.wait_for_timeout(500)
        r=await pg.evaluate("()=>{const s=JSON.parse(localStorage.getItem(KEY));return{prog:s.prog,rr:s.rr,m:s.plan327,h:s.history.length,ss:!!s.session&&s.session.items.map(x=>x.ex),next:nextUnit(),pl:planItems(nextUnit(),false,prog().block)[0].ex}}")
        chk(r['prog']['block']==2 and r['prog']['done']==['A'] and r['prog']['cycle']==3 and r['prog']['units']==25 and r['h']==1,f'Migration: Block, erledigte Einheiten, Zyklus und Verlauf unverändert {r["prog"]}')
        chk(r['ss']==['chestrow','negpull'] and r['next']=='B' and r['pl']=='deadlift',f'Laufende Einheit (alter Plan) bleibt, nächste B-Einheit = Kreuzheben {r}')
        chk(r['rr']=={'curl':[12,15]} and r['m']==1,f'S.rr nur für Hauptübungen gelöscht, Marke gesetzt {r["rr"]}')
        await pg.evaluate("()=>{S.rr.bench=[6,10];save()}")
        async with pg.expect_navigation():await pg.evaluate("location.reload()")
        await pg.wait_for_timeout(400)
        chk(await pg.evaluate("JSON.parse(localStorage.getItem(KEY)).rr")=={'curl':[12,15],'bench':[6,10]},'Migration idempotent: neu gesetzter Bereich bleibt nach dem Neuladen')
        r=await pg.evaluate("()=>{const bk={app:'homegym',kind:'backup',v:5,appVer:'3.26',state:{history:[],settings:{},body:[],rr:{squat:[10,12]},plan327:'x'}};const st=parseBackup(JSON.stringify(bk)).st;return['plan327' in st,planMig327(st),st.rr,planMig327(st)]}")
        chk(r==[False,True,{},False],f'3.26-Backup: Marke fehlt → Migration beim Laden, idempotent {r}')
        src=open(_os.path.join(_OUTDIR,'index.html'),encoding='utf-8').read()
        chk('Homegym 3.27 @ Joschy' in src and '@ Joschy' in src,'Vermerk „@ Joschy“ im Plan')
        chk(not errs,'keine JS-Fehler '+str(errs[:3]))
        await b.close()
    srv.terminate()
    print('FAILS:',len(fails))
    if fails:
        for f in fails:print('  -',f)
        sys.exit(1)
    print('ALL OK')
asyncio.run(main())
