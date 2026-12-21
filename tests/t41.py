# Homegym 3.15 @ Joschy – t41: Kategorie „Kämpfen“ und Kampf-Einheit
# 1) Kategorie: ca. 40–50 Übungen (15–20 Fighter-Mobility), Filter Sportart (Boxen / Muay Thai-Kickboxen / MMA / Kondition / Mobility)
#    und Solo/Partner, Übungsblatt; jede Übung: Anleitung, Atmung, Achtung, Gerätebedingung, Runden/Wdh., eigene Animation
#    (Mann/Frau, mit/ohne Kostüm zeichnet etwas; kein Ruck, nicht durch Boden oder Sack)
# 2) Kampf-Einheit 1× pro Woche (danach „erledigt“, kein zweiter Start), Dauer <= 59 min, Kurz ca. 30 min, für viele Einheiten und Gerätesets
# 3) Schwerpunkt wechselt wöchentlich (Boxen → Muay Thai → MMA → Gemischt), Progression (mehr/längere Runden, schwierigere Kombinationen),
#    hohe Kicks nur auf Wunsch ab Stufe 3
# 4) Runden-Timer: Arbeit/Pause, Gong bei Rundenstart und -ende, 3-2-1, holt nach Hintergrund nach, Speichern zählt für Verlauf/Statistik
# 5) Partner-Schalter (Standard solo, Pratzen nur mit Partner und nur wenn das Gerät „Trainingspartner“ an ist), Geräte beachtet
# 6) Speicherung S.fight: idempotente Migration, Geräte-Migration (gearV 3), Backup v5 mit Feld, alte Backups lesbar, kaputte Daten tolerant
# 7) Kreidetafel der Start-Animation („Heute: Kämpfen“ + Schwerpunkt), Startkarte, Verlauf „Kampf“, Kalender-Marke
# 8) Kraftplan exakt wie 3.14 (releases/Homegym-3.14.apk): Zyklen 1-8 × Blöcke × Tage × Gerätesets × Aufwärmsätze × KB × Pausen, voll/kurz
# 9) Fighter-Mobility im Aufwärm-Pool: Regeln 3.14 (10 min, Crosstrainer zuerst, höchstens 2 Dehnungen, passend zum Tag)
# Aufruf: python3 -I tests/t41.py  (HOMEGYM_OUT = Ordner mit index.html, Standard out/)
import os as _os
_REPO=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_OUTDIR=_os.environ.get('HOMEGYM_OUT',_os.path.join(_REPO,'out'))
_SHOTS=_os.environ.get('HOMEGYM_SHOTS','/tmp/homegym-shots/')
import asyncio,subprocess,time,sys,json,tempfile,zipfile
from playwright.async_api import async_playwright
_V314=tempfile.mkdtemp(prefix='hg314-')
with zipfile.ZipFile(_os.path.join(_REPO,'releases','Homegym-3.14.apk')) as z:open(_os.path.join(_V314,'index.html'),'wb').write(z.read('assets/index.html'))
srv=subprocess.Popen([sys.executable,'-m','http.server','8881','-d',_OUTDIR],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
srv2=subprocess.Popen([sys.executable,'-m','http.server','8882','-d',_V314],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
U='http://127.0.0.1:8881/index.html?nosplash=1';U14='http://127.0.0.1:8882/index.html?nosplash=1'
fails=[]
# 3.27 (B5): neuer Plan. Die Vergleichs-Version läuft mit dem neuen Plan (PROGRAM) und den neuen Tages-Pools (Beine hinten → B, hintere Schulter → A):
# verglichen wird so weiter die Logik (Ersetzen, Kürzen auf ≤ 59 min, Kurz-Training, Bonus), nicht der alte Übungsplan.
# 3.27b (Joschy: „Beides, bis ca. 62 min“): Der B-Tag hat komplett eine eigene Grenze von 62 min und schützt Curl 4/Hip Thrust 2 (FH_DAYLIM/FH_KEEP).
# Der Vergleich mit der alten Version prüft die Kürzungslogik ohne diese Sonderregel (NOB); mit Regel gelten A/C ≤ 59, B komplett ≤ 62, Kurz ≤ 59 (Details in t50).
NOB="()=>{window.__fhB=[FH_DAYLIM.B,FH_KEEP.B];delete FH_DAYLIM.B;delete FH_KEEP.B}"
RESB="()=>{FH_DAYLIM.B=window.__fhB[0];FH_KEEP.B=window.__fhB[1]}"
INJ327="""(P)=>{PROGRAM.splice(0,PROGRAM.length,...P);if(!window.__dx327){window.__dx327=1;const mv=(f,t,g)=>{const keep=[];for(const k of DAYEX[f]){if(g(k)){if(!DAYEX[t].includes(k))DAYEX[t].push(k)}else keep.push(k)}DAYEX[f]=keep};
  if(typeof mgOf==='function'){mv('C','B',k=>mgOf(k)==='hinten');mv('B','A',k=>mgOf(k)==='schulter')}}for(const m of['ADAPT_MEMO','KX_MEMO'])try{const o=eval(m);if(o)o.k=null}catch(e){}}"""
def chk(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg,flush=True);(None if c else fails.append(msg))
PROFILE="()=>{S.profile={name:'Joschy',gear:[...JOSCHYGEAR],preset:'joschy',gearV:3};S.settings.voiceMode='off';save();location.reload()}"
OLDJ=["barbell","rack","bench","db","pullbar","band","grips","bag","tread","cross","gymball","roller"]
NEWJ=OLDJ+["rope","gloves","shin","partner"]
ALL14=["barbell","rack","bench","db","pullbar","band","grips","bag","tread","cross","kb","ez","dip","cable","legmach","rings","trx","box","mball","abwheel","rope","gymball","roller","rower","bike"]
DUMP=r"""(G)=>{const keep=JSON.stringify(S);const o={};
 for(const [gn,g] of Object.entries(G))for(const ws of [true,false])for(const km of [true,false])for(const rf of [.8,1.2])for(let c=1;c<=8;c++)for(let w=1;w<=4;w++)for(const d of DAYS)for(const q of [false,true]){
  S.profile={name:'J',gear:[...g],preset:'x',kbMix:km};S.settings.restF=rf;S.settings.warmSets=ws;S.prog={v:1,block:w,done:[],cycle:c,units:0,dlLeft:0,dlAt:4};S.history=[];if(S.hang)S.hang.base=null;
  const it=planItems(d,q,w);o[[gn,ws,km,rf,c,w,d,q].join('|')]=[estSecs(it,q),it.map(x=>[x.ex,x.sets,x.lo,x.hi,x.fin?(x.blk?'blk':'fin'):''])]}
 S=JSON.parse(keep);save();return o}"""
RCHK=open(_os.path.join(_REPO,'tests','rotchk.js'),encoding='utf-8').read()
NOFAM="()=>{window.__kxf=kxFam;kxFam=function(){return null};ADAPT_MEMO.k=null;KX_MEMO.k=null}"
RESFAM="()=>{kxFam=window.__kxf;ADAPT_MEMO.k=null;KX_MEMO.k=null}"
CHK=open(_os.path.join(_REPO,'tests','t41_anim.js'),encoding='utf-8').read()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();ctx=await b.new_context(viewport={'width':390,'height':844});pg=await ctx.new_page()
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append(m.text) if m.type=='error' and 'jai/' not in m.text and 'Failed to load' not in m.text else None)
        await pg.goto(U);await pg.wait_for_timeout(400);await pg.evaluate(PROFILE);await pg.wait_for_timeout(800)
        v=await pg.evaluate("[APP_VER,typeof APP_VER,BK_VER]");chk(v==['3.28','string',5],f'Version 3.28 (Text), Backup-Format 5 {v}')
        # ---------- 1) Kategorie und Übungsdaten ----------
        r=await pg.evaluate("""()=>{const K=KF_KEYS.map(k=>({k,...KF[k]}));const cnt={};for(const f of K)cnt[f.sp]=(cnt[f.sp]||0)+1;
          const bad=K.filter(f=>!(f.n&&f.t&&f.b&&f.x&&f.dos&&f.z&&f.sec>0&&[1,2,3].includes(f.lv)&&KF_SP.some(s=>s[0]===f.sp)&&AN['f_'+f.k])).map(f=>f.k);
          const gear=K.filter(f=>f.nd&&!f.nd.every(a=>a.every(id=>GEAR.some(g=>g.id===id)))).map(f=>f.k);
          const pt=K.filter(f=>f.pt);const ptBad=pt.filter(f=>!f.nd||!f.nd.every(a=>a.includes('partner'))).map(f=>f.k);
          const names=new Set(K.map(f=>f.n));const exN=new Set([...Object.values(EX).map(e=>e.n),...Object.values(YP).map(y=>y.n),...Object.values(WX).map(w=>w.n)]);
          const dup=K.filter(f=>exN.has(f.n)).map(f=>f.k);
          const need=['stance','footwork','jab','cross','hook','uppercut','jabcross','combo3','slip','roll','teep','lowkick','bodykick','knee','clinchknee','elbow','sprawl','shrimp','techstand','gnp','seil','shadow','bagrnd'];
          const bagK=K.filter(f=>/Sack/.test(f.n)&&!f.nd).map(f=>f.k);const warnBag=/Handschuh/.test(KF_SAFE)&&/nicht voll durchziehen/.test(KF_SAFE);
          const high=KF.highkick.lv===3&&/optional/i.test(KF.highkick.n)&&KF.teep.lv===1&&KF.lowkick.lv===1&&KF.bodykick.lv===2;
          const wr=['jab','cross','bagrnd','burnout','gnp'].every(k=>/Handgelenk|Handschuh|Bandage|Ellbogen|Schulter/.test(KF[k].x));
          return{n:K.length,cnt,bad,gear,ptN:pt.length,ptBad,uniq:names.size===K.length,dup,miss:need.filter(k=>!KF[k]),bagK,warnBag,high,wr,
            gearIds:['gloves','shin','partner','rope'].every(id=>GEAR.some(g=>g.id===id)),grp:GEAR_GROUPS.some(g=>g[2].includes('gloves')),eq:EQUIPMENT['Zubehör'].join(' | ')}}""")
        print('   Kämpfen:',r['n'],'Übungen',r['cnt'])
        chk(40<=r['n']<=50 and 15<=r['cnt'].get('mob',0)<=20 and all(r['cnt'].get(s,0)>=4 for s in ['boxen','muay','mma','kondi']),f"40–50 Übungen, davon 15–20 Fighter-Mobility, alle Sportarten belegt {r['cnt']}")
        chk(not r['bad'] and r['uniq'] and not r['dup'] and not r['miss'],f"jede Übung: Name, Anleitung, Atmung, Achtung, Runden/Wdh., Zeit, Stufe, Sportart, Animation; eindeutige Namen {r['bad']} {r['dup']} {r['miss']}")
        chk(not r['gear'] and r['ptN']>=3 and not r['ptBad'] and not r['bagK'],f"Gerätebedingungen gültig, Partner-Drills brauchen den Trainingspartner {r['gear']} {r['ptBad']} {r['bagK']}")
        chk(r['warnBag'] and r['high'] and r['wr'],'Sicherheit: Handschuhe, nicht voll durchziehen; Teep/Low Kick zuerst, Body Kick später, hoher Kick optional; Achtung-Hinweise zu Handgelenk/Schulter')
        chk(r['gearIds'] and r['grp'] and 'Boxhandschuhe' in r['eq'] and 'Springseil' in r['eq'] and 'Schienbeinschoner' in r['eq'] and 'Pratzen' in r['eq'],f"Geräte: Handschuhe/Bandagen, Schienbeinschoner, Partner, Springseil; „Joschy Gym · Zubehör“ ergänzt ({r['eq']})")
        # Bibliothek mit Filtern und Übungsblatt
        await pg.click('[data-tab=lib]');await pg.wait_for_timeout(200);await pg.click('[data-lm=fight]');await pg.wait_for_timeout(500)
        tot=await pg.text_content('#kCount');res={}
        for sp in ['boxen','muay','mma','kondi','mob']:
            await pg.click(f'[data-ksp={sp}]');await pg.wait_for_timeout(150);res[sp]=await pg.text_content('#kCount')
        await pg.click('[data-ksp=""]');await pg.click('[data-kpt="1"]');await pg.wait_for_timeout(150);res['partner']=await pg.text_content('#kCount')
        labels=await pg.evaluate("[...document.querySelectorAll('[data-ksp]')].map(b=>b.textContent)")
        chk(int(tot.split()[0])==r['n'] and all(int(res[s].split()[0])==r['cnt'][s] for s in ['mob','mma','kondi']) and int(res['partner'].split()[0])==r['ptN'] and labels==['Alle','Boxen','Muay Thai · Kickboxen','MMA','Kondition','Mobility'],f"Reiter „Kämpfen“ mit Filter Sportart und Solo/Partner {tot} {res} {labels}")
        await pg.click('[data-kpt="0"]');await pg.wait_for_timeout(100);await pg.click('[data-kfx=lowkick]');await pg.wait_for_timeout(900)
        t=await pg.inner_text('#sheet');chk('Atmung:' in t and 'Achtung:' in t and 'Schienbeinschoner' in t and 'Handschuhen' in t,'Übungsblatt: Anleitung, Atmung, Achtung, Sicherheit am Sandsack')
        await pg.screenshot(path=_SHOTS.rstrip('/')+'_t41_blatt.png');await pg.evaluate("closeSheet()")
        # Animationen: Mann/Frau, mit/ohne Kostüm zeichnen etwas; Ruck/Boden/Sack
        r=await pg.evaluate("""()=>{const blank=[];const c=document.createElement('canvas');c.style.cssText='width:200px;height:200px;position:fixed;left:0;top:0';document.body.appendChild(c);
          for(const k of KF_KEYS)for(const g of ['m','f'])for(const cos of [null,'karate','box']){attachAnim(c,'f_'+k,{g});c._cos=cos?{m:cos,f:cos}:null;const T=cycT(AN['f_'+k]);for(const f of [0,.5]){const now=performance.now();c._t0=now-f*T*1000;renderCanvas(c,now);
            const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=3;i<d.length;i+=16)if(d[i]>0)n++;if(n<200)blank.push(k+g+cos)}RUN.delete(c)}c.remove();return blank}""")
        chk(not r,f'alle Animationen zeichnen (Mann/Frau, ohne/mit Kostüm) {r[:4]}')
        r=await pg.evaluate(CHK)
        FAST={'jab','cross','hook','uppercut','jabcross','combo3','burnout','bagrnd','padjab','padcombo','padslip','shadow','elbow','seil','seilboxer','lowkick','bodykick','highkick','teep','knee','clinchknee','padknee','gnp','checkblock','sprawl','stance','techstand'}
        bad=[x for x in r if x[6]>(16 if x[0] in FAST else 4) or x[3]>2.0 or x[5]>0.5]
        chk(not bad,f'Animationen: kein Ruck/Sprung, nicht durch den Boden, nicht durch den Sack ({len(r)} geprüft) {bad[:3]}')
        # ---------- 2) Dauer, 1× pro Woche ----------
        r=await pg.evaluate("""()=>{const keep=JSON.stringify(S.profile);const G={joschy:[...JOSCHYGEAR],none:[],bagonly:['bag'],nocross:JOSCHYGEAR.filter(g=>g!=='cross'),ropeonly:['rope']};const out={};
          for(const [gn,g] of Object.entries(G)){S.profile.gear=g;const L=[];for(let n=0;n<40;n++)for(const q of [false,true])for(const pt of [false,true]){const P=kfPlan(n,{quick:q,partner:pt});L.push({n,q,pt,m:P.secs/60,st:P.steps.length,mob:P.steps.filter(s=>KF[s.k]&&KF[s.k].sp==='mob').length,parts:[...new Set(P.steps.map(s=>s.part))].join(),okAll:P.steps.every(s=>s.k==='cardio'||s.k==='rest'||kfCan(s.k))})}out[gn]=L}
          S.profile=JSON.parse(keep);return out}""")
        allL=[x for L in r.values() for x in L];full=[x['m'] for x in allL if not x['q']];qk=[x['m'] for x in allL if x['q']]
        chk(max(full)<=59 and min(full)>=40 and 25<=min(qk) and max(qk)<=33,f'Dauer komplett {min(full):.1f}–{max(full):.1f} min (<= 59), Kurz {min(qk):.1f}–{max(qk):.1f} min (ca. 30) über 40 Einheiten × 5 Gerätesets × Partner')
        jf=[x['m'] for x in r['joschy'] if not x['q']]
        chk(min(jf)>=43 and max(jf)<=56,f'mit Joschys Geräten komplett ca. 45–55 min ({min(jf):.1f}–{max(jf):.1f})')
        chk(all(x['parts']=='warm,tech,rounds,kondi,cool' and x['mob']>=(6 if x['q'] else 10) and x['okAll'] for x in allL),'Ablauf immer Aufwärmen → Technik → Runden → Kondition → Cool-down, Fighter-Mobility fester Teil, nur machbare Übungen')
        r=await pg.evaluate("()=>{S.fight={v:1,log:[],high:false,day:5};S.frun=null;save();renderHome();const a=!!document.querySelector('#kfStartBtn');S.fight.log.push({date:new Date().toISOString(),dur:2700,focus:'boxen',stage:1,quick:false,partner:false,rounds:3,n:30,of:30});save();renderHome();return[a,!!document.querySelector('#kfStartBtn'),document.querySelector('#kfCard').innerText,kfWeekDone(),kfFocusOf(kfFull())]}")
        chk(r[0] and not r[1] and 'erledigt' in r[2] and r[3] and r[4]=='muay',f'1× pro Woche: nach der Einheit „erledigt“, kein zweiter Start, nächster Schwerpunkt Muay Thai {r[2][:120]!r}')
        r=await pg.evaluate("()=>{const L=S.fight.log;L[0].date=new Date(Date.now()-8*864e5).toISOString();save();renderHome();return[kfWeekDone(),!!document.querySelector('#kfStartBtn')]}")
        chk(r==[False,True],f'neue Woche: Kampf-Einheit wieder offen {r}')
        # ---------- 3) Schwerpunkt und Progression ----------
        r=await pg.evaluate("""()=>{const seq=[];for(let n=0;n<12;n++)seq.push(kfFocusOf(n));const st=[];for(let n=0;n<20;n+=4){const P=kfPlan(n);const R=P.steps.filter(s=>s.part==='rounds'&&!s.rest);st.push([P.stage,R.length,R[0].sec,R.map(s=>s.txt).join('|').length])}
          const tech={};for(const n of [0,1,2,3]){tech[kfFocusOf(n)]=kfPlan(n).steps.filter(s=>s.part==='tech').map(s=>KF[s.k].sp)}
          const hk=[];for(const h of [false,true])for(let n=0;n<40;n++)if(kfPlan(n,{high:h}).steps.some(s=>s.k==='highkick'))hk.push([h,kfStageOf(n)]);
          const bk=[];for(let n=0;n<8;n++)if(kfPlan(n).steps.some(s=>s.k==='bodykick'||s.k==='combo3'||s.k==='roll'))bk.push(kfStageOf(n));
          return{seq,st,tech,hk,bk,hiTxt:kfComboFor('muay',1,0,{high:false})}}""")
        chk(r['seq'][:4]==['boxen','muay','mma','mix'] and r['seq'][4:8]==r['seq'][:4],f"Schwerpunkt wechselt wöchentlich {r['seq'][:8]}")
        st=r['st'];chk(all(st[i][0]<=st[i+1][0] and st[i][1]<=st[i+1][1] and st[i][2]<=st[i+1][2] for i in range(len(st)-1)) and st[-1][1]>st[0][1] and st[-1][2]>st[0][2],f"Progression: Stufe, Rundenzahl und Rundenlänge steigen {st}")
        chk(all(x in('boxen',) for x in r['tech']['boxen']) and all(x=='muay' for x in r['tech']['muay']) and all(x=='mma' for x in r['tech']['mma']) and len(set(r['tech']['mix']))>=2,f"Technikblock passt zum Schwerpunkt {r['tech']}")
        chk(r['hk'] and all(h and s>=3 for h,s in r['hk']) and all(s>=2 for s in r['bk']),f"hohe Kicks nur auf Wunsch ab Stufe 3, Body Kick/Kombinationen ab Stufe 2 {r['hk'][:2]} {r['bk']}")
        # ---------- 4) Runden-Timer ----------
        r=await pg.evaluate("""async()=>{S.fight.log=[];save();const B=[];const kb=beep;beep=(f,d,v)=>B.push(Math.round(f));try{kfStart({});const R=S.frun;const iR=R.steps.findIndex(s=>s.part==='rounds'&&!s.rest);
            const rounds=R.steps.filter(s=>s.part==='rounds'&&!s.rest),rests=R.steps.filter(s=>s.part==='rounds'&&s.rest);
            R.i=iR;R.ph='prep';R.end=Date.now()+3200;R.ann='';R.cue='';save();kfRender();await new Promise(r=>setTimeout(r,3500));const g1=B.slice();
            R.end=Date.now()-1;kfTick();const afterRound={i:R.i,rest:!!kfCur().rest,ph:R.ph};await new Promise(r=>setTimeout(r,1500));const g2=B.slice(g1.length);
            const tl=document.querySelector('#kfLbl').textContent;
            /* Hintergrund: 2 Schritte übersprungen, holt nach */const i0=R.i;R.end=Date.now()-(kfCur().sec+KF_PREP+5)*1000;kfTick();const caught=R.i-i0;
            return{n:rounds.length,lens:[...new Set(rounds.map(s=>s.sec))],rest:[...new Set(rests.map(s=>s.sec))],g1,g2,afterRound,tl,caught,txt:rounds.every(s=>s.txt&&s.round&&s.rounds)}}finally{beep=kb}}""")
        print('   Gong/Piepser:',r['g1'],r['g2'])
        chk(r['n']==3 and r['lens']==[120] and r['rest']==[60] and r['txt'],f"Stufe 1: 3 Runden à 2 min, 1 min Pause, je Runde eine Kombination {r['n']} {r['lens']} {r['rest']}")
        chk(r['g1'].count(740)>=2 and 988 in r['g1'] and 523 in r['g1'],f"3-2-1-Piepser vor der Runde und Gong zum Start {r['g1']}")
        chk(r['afterRound']['rest'] and 523 in r['g2'] and r['g2'].count(523)>=2 and 'Pause nach Runde' in r['tl'],f"Rundenende: Gong (mehrfach), dann 1 min Pause {r['afterRound']} {r['g2']} {r['tl']!r}")
        chk(r['caught']>=1,f"nach dem Hintergrund holt der Timer über Zeitstempel nach ({r['caught']} Schritte)")
        await pg.screenshot(path=_SHOTS.rstrip('/')+'_t41_runde.png')
        r=await pg.evaluate("()=>{kfFinish(true);const L=S.fight.log;const e=L[L.length-1];const t=document.querySelector('#fightInner').innerText;document.querySelector('#kfDone').click();go('hist');HSUB='kampf';renderHist();const h=document.querySelector('#hsub').textContent;HSUB='kalender';renderHist();const cf=document.querySelectorAll('#calCard .cf').length;go('home');return{e,t,h,cf,open:!$('#fight').hidden,run:S.frun}}")
        chk(r['e']['n']>0 and r['e']['rounds']>=1 and 'geschafft' in r['t'].lower() and 'Einheiten' in r['h'] and 'Runden' in r['h'] and r['cf']>=1 and not r['open'] and r['run'] is None,f"Speichern: zählt für Verlauf (Reiter Kampf) und Kalender (Marke F) {r['e']} cf={r['cf']}")
        # ---------- 5) Partner-Schalter und Geräte ----------
        r=await pg.evaluate("""()=>{const keep=JSON.stringify(S.profile);const pad=P=>P.steps.filter(s=>KF[s.k]&&KF[s.k].pt).map(s=>s.k);const o={};S.fight.log=[];save();
          S.profile.gear=[...JOSCHYGEAR];o.solo=pad(kfPlan(0));o.def=KF_UI.partner;o.with=pad(kfPlan(0,{partner:true}));o.with5=pad(kfPlan(5,{partner:true}));renderHome();o.seg=!!document.querySelector('[data-kfp]');
          S.profile.gear=JOSCHYGEAR.filter(g=>g!=='partner');o.noGear=pad(kfPlan(0,{partner:true}));renderHome();o.seg2=!!document.querySelector('[data-kfp]');
          S.profile.gear=JOSCHYGEAR.filter(g=>g!=='bag');const nb=kfPlan(2);o.noBag=nb.steps.filter(s=>['bagrnd','gnp','burnout','clinchknee'].includes(s.k)).length;o.noBagR=nb.steps.filter(s=>s.part==='rounds'&&!s.rest).map(s=>s.k);
          S.profile.gear=JOSCHYGEAR.filter(g=>g!=='rope');o.noRope=kfPlan(0).steps.filter(s=>s.k==='seil'||s.k==='seilboxer').length;
          S.profile.gear=JOSCHYGEAR.filter(g=>g!=='cross');o.first=kfPlan(0).steps[0].k;S.profile.gear=[];o.first0=kfPlan(0).steps[0].k;
          S.profile.gear=JOSCHYGEAR.filter(g=>g!=='shin');o.shinTxt=kfPlan(1).steps.filter(s=>s.txt&&/Kick/.test(s.txt)).every(s=>/ohne Schienbeinschoner/.test(s.txt));
          S.profile.gear=[...JOSCHYGEAR];o.first1=kfPlan(0).steps[0].k;S.profile=JSON.parse(keep);save();renderHome();return o}""")
        chk(not r['solo'] and r['def'] is False and r['with'] and r['with5'] and r['seg'] and not r['noGear'] and not r['seg2'],f"Partner: Standard solo, Pratzen nur mit Partner-Wahl und Gerät {r['with']} {r['with5']}")
        chk(r['noBag']==0 and set(r['noBagR'])=={'shadow'} and r['noRope']==0 and r['first']=='seil' and r['first0']=='shadow' and r['first1']=='cardio' and r['shinTxt'],f"Geräte beachtet: ohne Sack Schattenboxen, ohne Seil kein Seil, Crosstrainer → Seil → Schattenboxen, Kicks ohne Schoner nur in der Luft {r}")
        # ---------- 6) Speicherung, Migration, Backup ----------
        r=await pg.evaluate("""()=>{const a=kfNorm(undefined),b=kfNorm(kfNorm({log:[{date:'2026-11-01T10:00:00Z',dur:'x',focus:'zzz',rounds:3},{date:'kaputt'},null,5],high:'ja',day:9}));const c=kfNorm(b);
          const st={profile:{name:'Joschy',gear:[...OLD],gearV:2,preset:'joschy'}};const m1=kfGearMig(st),g1=st.profile.gear.join(),m2=kfGearMig(st),g2=st.profile.gear.join();
          const ot={profile:{name:'Anna',gear:['db'],gearV:2,preset:'x'}};kfGearMig(ot);
          return{a,b,idem:JSON.stringify(b)===JSON.stringify(c),m1,m2,g1,g2,ot:ot.profile.gear.join()+'|'+ot.profile.gearV}}""".replace('OLD',json.dumps(OLDJ)))
        chk(r['a']=={'v':1,'log':[],'high':False,'day':5} and r['idem'] and len(r['b']['log'])==1 and r['b']['log'][0]['focus']=='mix' and r['b']['day']==5 and r['b']['high'] is False,f"S.fight: Migration idempotent, kaputte Einträge fallen weg {r['b']}")
        chk(r['m1'] and not r['m2'] and r['g1']==r['g2'] and all(x in r['g1'] for x in ['rope','gloves','shin','partner']) and r['ot']=='db|2',f"Geräte-Migration einmalig (gearV 3), nur Joschys Liste, fremde Profile unverändert {r['g1']} / {r['ot']}")
        r=await pg.evaluate("""()=>{S.fight.log.push({date:'2026-11-20T18:00:00.000Z',dur:3000,focus:'mma',stage:1,quick:false,partner:true,rounds:3,n:28,of:30});S.fight.day=2;S.fight=kfNorm(S.fight);save();const t=backupText();const d=JSON.parse(t);
          const p=parseBackup(t);const old=JSON.parse(t);delete old.state.fight;delete old.state.frun;delete old.state.timer;const po=parseBackup(JSON.stringify(old));
          const bad=JSON.parse(t);bad.state.fight={log:'x',day:'Mo'};bad.state.frun={steps:5};const pb=parseBackup(JSON.stringify(bad));
          return{v:d.v,app:d.appVer,f:JSON.stringify(p.st.fight)===JSON.stringify(S.fight),po:po.st.fight,pb:pb.st.fight,pbr:pb.st.frun}}""")
        chk(r['v']==5 and r['app']=='3.28' and r['f'] and r['po']=={'v':1,'log':[],'high':False,'day':5} and r['pb']['log']==[] and r['pbr'] is None,f"Backup v5 enthält S.fight, alte Backups ohne Feld lesbar, kaputte Daten tolerant {r['po']} {r['pb']}")
        keep=await pg.evaluate("JSON.stringify(S.fight)")
        await pg.evaluate("()=>{applyBackup(parseBackup(backupText()).st)}");await pg.wait_for_timeout(1200)
        r=await pg.evaluate("JSON.stringify(S.fight)");chk(r==keep,'Backup wiederherstellen: Kampf-Verlauf unverändert')
        await pg.reload();await pg.wait_for_timeout(600);r=await pg.evaluate("JSON.stringify(S.fight)");chk(r==keep,'Neuladen ändert S.fight nicht (idempotent)')
        # ---------- 7) Kreidetafel ----------
        r=await pg.evaluate("""()=>{const o={};const RD=Date.prototype.getDay;S.fight.log=[];S.history=[];S.session=null;S.frun=null;S.fight.day=5;save();
          Date.prototype.getDay=function(){return 6};o.due=splToday();Date.prototype.getDay=function(){return 1};o.notDue=splToday();Date.prototype.getDay=RD;
          kfStart({});o.run=splToday();kfFinish(true);S.frun=null;kfClose();o.done=splToday();S.fight.log=[];save();return o}""")
        chk(r['due'][0]=='Heute: Kämpfen' and r['due'][1]=='Boxen' and r['notDue'][0]!='Heute: Kämpfen' and r['run'][0]=='Heute: Kämpfen' and 'läuft' in r['run'][2] and r['done'][0].startswith('Heute: erledigt'),f"Kreidetafel: „Heute: Kämpfen“ + Schwerpunkt am Wunschtag, läuft, erledigt {r}")
        await pg.reload();await pg.wait_for_timeout(500)
        r=await pg.evaluate("()=>{const sp=document.createElement('div');sp.innerHTML='<div class=\"spl-in\"><svg></svg></div>';document.body.appendChild(sp);const RD=Date.prototype.getDay;Date.prototype.getDay=function(){return 6};let t='';try{splashRoom(sp,false);const bd=sp.querySelector('.splBoard');t=bd?bd.getAttribute('data-text'):''}finally{Date.prototype.getDay=RD;sp.remove()}return t}")
        chk(r.startswith('Heute: Kämpfen | Boxen'),f'Tafel der Start-Animation zeigt „Heute: Kämpfen | Boxen“ ({r})')
        # ---------- 10) Abnahme 3.15: Deckung frontal, Haken, Seitenlage, Low Kick, Shrimp, Pratze, Handschuhe, Rundentexte, Schwerpunkt ----------
        r=await pg.evaluate("""()=>{const o={};const at=(k,u,g)=>{const d=AN['f_'+k];return solveFront({...poseAtU(d,u,u,1,u)},g||'m')};
          o.guard=[];for(const k of ['hook','slip','roll','kosak','guarddreh'])for(const g of ['m','f']){const p=at(k,0,g);const dx=p.handR[0]-p.head[0],dl=p.handL[0]-p.head[0];const ok=dx>0&&dl<0&&dx<=16&&dl>=-16&&p.handR[1]>=p.head[1]-16&&p.handR[1]<=p.head[1]+2&&p.elbR[1]<p.handR[1]-18&&p.elbL[1]<p.handL[1]-18;if(!ok)o.guard.push(k+g)}
          const D=AN.f_hook,T=cycT(D);let out=-1e9;for(let t=0;t<D.tempo[0];t+=.01){const p=animPose(D,t,'m').o;out=Math.max(out,p.handR[0])}const e=animPose(D,D.tempo[0]+.05,'m').o;
          o.hook={out:Math.round(out),end:Math.round(e.handR[0]),elbHand:Math.round(Math.abs(e.elbR[1]-e.handR[1]))};
          const ob=AN.f_openbook;o.ob={front:ob.view==='front',lean:ob.A.lean,maxY:0};for(let t=0;t<cycT(ob);t+=.1){const p=animPose(ob,t,'m').o;o.ob.maxY=Math.max(o.ob.maxY,p.head[1],p.hipL[1],p.hipR[1])}
          const lk=AN.f_lowkick;const pb=animPose(lk,lk.tempo[0]+.02,'m').o;o.lk={torso:lk.B.torso,ank:Math.round(pb.ankle[1]),foot2:lk.B.foot2};
          const sh=AN.f_shrimp;o.shrimp=Math.round(Math.abs(sh.B.at[0]-sh.A.at[0]));
          const pj=AN.f_padjab;const m=pj.eq.find(x=>x.t==='kfmitt');let best=1e9;for(let t=0;t<cycT(pj);t+=.01){const p=animPose(pj,t,'m').o;for(const h of [p.hand,p.hand2])best=Math.min(best,Math.hypot(h[0]-m.x,h[1]-m.y))}o.pad=Math.round(best);
          const gn=AN.f_gnp;const g0=animPose(gn,0,'m').o;o.gnp=[Math.round(g0.knee[1]),Math.round(g0.knee2[1]),Math.round(g0.ankle[1]),Math.round(g0.ankle2[1])];
          o.rim=KF_KEYS.filter(k=>!AN['f_'+k].view&&!AN['f_'+k].eq.some(x=>x.t==='kfrim'));return o}""")
        print('   Abnahme:',r)
        chk(not r['guard'],f"Deckung frontal: Fäuste an den Wangen, Ellbogen unten, kein X vor dem Hals {r['guard']}")
        chk(r['hook']['out']>=r['hook']['end']+20 and r['hook']['end']<=20 and r['hook']['elbHand']<=8,f"Haken kommt von außen zur Mitte, Ellbogen etwa auf Faust-Höhe {r['hook']}")
        chk(r['ob']['front'] and r['ob']['lean']==90 and r['ob']['maxY']<=50,f"Buch öffnen: echte Seitenlage {r['ob']}")
        chk(r['lk']['torso']<=92 and r['lk']['ank']>=35 and r['lk']['foot2']<0,f"Low Kick aufrecht, Schienbein auf Oberschenkelhöhe, Standbein gedreht {r['lk']}")
        chk(r['shrimp']>=30 and r['pad']<=8,f"Shrimp mit deutlicher Hüftflucht ({r['shrimp']}), Pratzen-Jab trifft die Pratze ({r['pad']})")
        chk(max(r['gnp'][:2])<=8 and min(r['gnp'][:2])>=0 and not r['rim'],f"Ground and Pound auf beiden Knien {r['gnp']}, fernes Bein mit Kontur {r['rim']}")
        r=await pg.evaluate("""()=>{const keep=JSON.stringify(S.profile);const o={};S.profile.gear=JOSCHYGEAR.filter(g=>g!=='gloves');o.noGl=[];for(let n=0;n<8;n++)o.noGl.push(...kfPlan(n).steps.filter(s=>['bagrnd','burnout','gnp'].includes(s.k)).map(s=>s.k));
            o.noGlR=[...new Set(kfPlan(0).steps.filter(s=>s.part==='rounds'&&!s.rest).map(s=>s.k))];S.profile=JSON.parse(keep);
            openFightSheet('gnp');o.gnpSafe=!!document.querySelector('#kfSafeSheet');closeSheet();
            const R=P=>P.steps.filter(s=>s.part==='rounds'&&!s.rest);o.mma=[];for(const n of [2,6,10,14])for(const s of R(kfPlan(n)))o.mma.push([s.k,/Ground and Pound/.test(s.txt)]);
            o.box1=R(kfPlan(0)).map(s=>s.txt);o.mix1=R(kfPlan(3)).map(s=>s.txt);o.tech1=kfPlan(0).steps.filter(s=>s.part==='tech').map(s=>s.k);
            const L=S.fight.log;S.fight.log=[];const f0=kfNextPlan().focus;S.fight.log=[{date:new Date(Date.now()-10*864e5).toISOString(),dur:1700,focus:'boxen',stage:1,quick:true,partner:false,rounds:3,n:15,of:15}];
            const f1=kfNextPlan().focus,s1=kfNextPlan().stage;S.fight.log=L;save();openSheet('');kfPlanSheet();o.planTxt=/pro Kampf-Einheit/.test(document.querySelector('#sheet').textContent);closeSheet();o.foc=[f0,f1,s1];return o}""")
        chk(not r['noGl'] and r['noGlR']==['shadow'],f"ohne Handschuhe/Bandagen keine Sack-Runden, stattdessen Schattenboxen {r['noGl'][:3]} {r['noGlR']}")
        chk(r['gnpSafe'],'Sicherheitshinweis am Sandsack auch auf dem Blatt „Ground and Pound am Sack“')
        chk(all((k=='gnp')==g for k,g in r['mma']),f"MMA: Rundentext passt zur Runde (Boden bzw. Stand) {r['mma'][:6]}")
        chk(not any('Haken' in x for x in r['box1']+r['mix1']) and 'combo3' not in r['tech1'] and 'hook' in r['tech1'],f"Boxen/Gemischt Stufe 1 ohne Haken-Kombination (combo3 erst ab Stufe 2) {r['box1']}")
        chk(r['foc']==['boxen','muay',1] and r['planTxt'],f"Schwerpunkt wechselt pro Kampf-Einheit, auch nach einer Kurz-Einheit (Stufe bleibt) {r['foc']}")
        # ---------- 9) Aufwärm-Pool der Kraft-Einheiten ----------
        r=await pg.evaluate("""()=>{const o={n:0,bad:[],kf:0};for(const d of DAYS)for(let m=0;m<60;m++){const l=warmList(false,true,d,m);const sec=l.reduce((a,w)=>a+w.sec,0);const st=l.slice(1).filter(w=>w.s).length;o.n++;o.kf+=l.filter(w=>(w.k||'').startsWith('f_')).length;
            if(l[0].anim!=='cross'||sec<540||sec>660||st<1||st>2)o.bad.push(d+m)}const P=WPOOL.filter(w=>w.kf);o.pool=P.length;o.days=P.every(w=>/^[ABC]+$/.test(w.d)&&w.an===('f_'+w.k.slice(2))&&w.j===('fight_'+w.k.slice(2)));return o}""")
        chk(not r['bad'] and r['kf']>=20 and r['pool']>=15 and r['days'],f"Fighter-Mobility im Aufwärm-Pool ({r['pool']}), Regeln 3.14: 10 min, Crosstrainer zuerst, 1–2 Dehnungen ({r['kf']} Einsätze in {r['n']} Einheiten) {r['bad'][:3]}")
        # ---------- 8) Kraftplan exakt wie 3.14 ----------
        G={'joschy14':OLDJ,'joschy15':NEWJ,'all':ALL14,'dbonly':['db','bench','band'],'none':[]}
        curB=await pg.evaluate(DUMP,G);await pg.evaluate(NOB);cur=await pg.evaluate(DUMP,G);await pg.evaluate(RESB)
        pr=await ctx.new_page();await pr.goto(U14);await pr.wait_for_timeout(400);await pr.evaluate(PROFILE);await pr.wait_for_timeout(800);await pr.evaluate(INJ327,await pg.evaluate('JSON.parse(JSON.stringify(PROGRAM))'))
        v14=await pr.evaluate("APP_VER");ref=await pr.evaluate(DUMP,G)
        # 3.27 · Abnahme: Rotation (gerade Zyklen) wählt bewusst anders – kein zweiter Ausfallschritt, Curl-Platz echter Bizeps, Block 4 = Block 3 –,
        # ohne Geräte keine zweite Ausfallschritt-Variante (C-Tag). Diese Einheiten werden gegen die alte Version nur noch in Hauptübung (Platz 0)
        # und Griff-/Hang-Block verglichen; die neuen Regeln selbst prüft t50.
        def relk(k):
            f=k.split('|');return int(f[4])%2==0 or (f[0]=='none' and f[6]=='C')
        def relok(a,b):
            a1,b1=a[1],b[1];return a1[0][:4]==b1[0][:4] and [x[:4] for x in a1 if 'blk' in x]==[x[:4] for x in b1 if 'blk' in x]
        # 3.28 (Abnahme 3.27, Gegenprobe g4/g5/g6): in diesen Einheiten wieder Sätze/Wdh. jeder Nebenübung und Pool des Tages prüfen (tests/rotchk.js),
        # und den C-Tag ohne Geräte in ungeraden Zyklen exakt wie 3.14, wenn die neue Familien-Regel (kxFam) ausgeschaltet ist: nur die Übungswahl darf abweichen.
        rc=await pg.evaluate(RCHK,{'G':G,'cyc':[1,2,3,4,5,6,7,8],'ws':[True,False],'km':[True,False],'rf':[.8,1.2],'none':'none'})
        chk(rc['n']>0 and rc['nr']>0 and rc['nbad']==0,f"Rotation/ohne Geräte (C): {rc['n']} Einheiten, {rc['nr']} neue Übungen – Sätze 2..Plan, Wdh. wie Plan bzw. Regel, Übung im Pool des Tages {rc['bad'][:3]}")
        await pg.evaluate(NOB);await pg.evaluate(NOFAM);curN=await pg.evaluate(DUMP,G);await pg.evaluate(RESFAM);await pg.evaluate(RESB)
        dN=[k for k in curN if k.split('|')[0]=='none' and k.split('|')[6]=='C' and int(k.split('|')[4])%2==1 and curN[k]!=ref.get(k)]
        chk(len([k for k in curN if k.split('|')[0]=='none' and k.split('|')[6]=='C'])>0 and not dN,f"C-Tag ohne Geräte (ungerade Zyklen) ohne die Familien-Regel exakt wie 3.14 (Ersatzwahl, Sätze, Wdh.) {dN[:3]}")
        d=[k for k in cur if cur[k]!=ref.get(k) and not (relk(k) and relok(cur[k],ref[k]))];mx=max(v[0] for k,v in curB.items() if not k.endswith('|true') and not k.endswith('|B|false'));mxb=max(v[0] for k,v in curB.items() if k.endswith('|B|false'))
        chk(v14=='3.14' and len(cur)==len(ref)==7680 and not d,f"Kraftplan exakt wie 3.14 (Hauptübungen, Sätze, Wdh., Bonus, Dauer) in allen {len(cur)} Fällen inkl. Joschys neuer Ausrüstung {d[:3]}")
        chk(mx<=59*60 and mxb<=62*60,f'Kraft-Einheiten <= 59 min, B komplett <= 62 min ({mx/60:.1f} / {mxb/60:.1f})')
        chk(not errs,f'keine JS-Fehler {errs[:3]}')
        await b.close()
try:asyncio.run(main())
finally:srv.kill();srv2.kill()
print('\nFAILS:',len(fails));[print(' -',f) for f in fails]
sys.exit(1 if fails else 0)
