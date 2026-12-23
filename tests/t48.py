# Homegym 3.25 @ Joschy – t48: Fehler, schnelle Gewinne, Satzbewertung, Ampel mit Schlaf-Schnitt
# 3.34: die Einstellungen sind in Gruppen eingeklappt – der Test klappt sie vorher auf (setOpenAll, wie „Alle aufklappen“); geprüft wird dasselbe wie vorher.
# C1  Block-4-Übungen: normale Woche mit Steigerung statt immer leicht, kein „Erstes Mal“ trotz „Letztes Mal“
# A3  „hart“ blockiert die Steigerung nicht, wenn alle Sätze oben sind; zweimal hart + verfehlt = leichter; Band → stärkeres Band
# A1/C2 „Satz erledigt“ und Stepper ohne Scrollen sichtbar (360×640, 360×780), Stepper nicht breiter als der Bildschirm
# B3  letzter Satz: Leicht/Passend/Hart speichert Satz + Anstrengung mit einem Tipp, keine zweite Frage in der Pause
# B7  Ampel: Gelb-Schwelle aus dem Schlaf-Schnitt (5,5–6,5 h), 3 kurze Nächte, Rot bleibt fest, Einstellung „Fest 6,5 h“
# C4  Speicherfehler: Hinweis + Backup aus dem Arbeitsspeicher, verschwindet nach erfolgreichem Speichern
# A8  Backup-Erinnerung (noch nie / > 28 Tage / Später), Datum nach dem Backup
# A10 Export mit lokaler Uhrzeit, Uhrzeit-Spalte in der CSV; A11 „pünktlich im Bett“; A4 Flasche; A5 n und „noch unsicher“
# A2 Texte, A6 Mindestschrift 12 px, A7 Aufwärmsätze, A9 Einstellungen einklappbar, C8 Körpergewicht im Volumen, C6/C7 nativ (Quelltext)
# Aufruf: python3 -I tests/t48.py  (HOMEGYM_OUT = Ordner mit index.html, Standard out/)
import os as _os
_REPO=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_OUTDIR=_os.environ.get('HOMEGYM_OUT',_os.path.join(_REPO,'out'))
import asyncio,subprocess,time,sys,json,re
from playwright.async_api import async_playwright
srv=subprocess.Popen([sys.executable,'-m','http.server','8849','-d',_OUTDIR],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
U='http://127.0.0.1:8849/index.html?nosplash=1'
fails=[]
def chk(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg);(None if c else fails.append(msg))
# Grundzustand: Joschys Geräte, Verlauf über 4 Blöcke (Block 4 = leichte Woche), Schlaf-Checks der letzten 20 Tage
BASE="""(o)=>{o=o||{};const now=Date.now();const ago=d=>new Date(now-d*864e5);
 const st={settings:{...DEF.settings,voiceMode:'off'},history:[],next:0,session:null,protein:{d:'',g:0,log:[]},body:[{d:dkey(ago(40)),kg:72}],
  profile:{name:'Joschy',gear:[...JOSCHYGEAR],gearV:2,preset:'joschy',db37:1,db318:1,weights:{db:[...JOSCHY_DB],kb:[8,12,16],band:[]}}};
 const days={};for(let i=20;i>=1;i--)days[dkey(ago(i))]={sl:o.sl!=null?o.sl:6,en:3,mk:2,wa:8,t:1};
 st.daily={v:1,cfg:o.cfg||{},days};st.prog={v:1,block:o.block||1,done:[],cycle:2,units:12,dlLeft:0,dlAt:0};
 if(o.hist)st.history=o.hist(ago);return st}"""
async def put(pg,arg=None):
    st=await pg.evaluate(BASE,arg)
    async with pg.expect_navigation():await pg.evaluate("(st)=>{window.__hgLock=true;localStorage.setItem(KEY,JSON.stringify(st));location.reload()}",st)
    await pg.wait_for_timeout(450)
async def putjs(pg,js):
    st=await pg.evaluate(js)
    async with pg.expect_navigation():await pg.evaluate("(st)=>{window.__hgLock=true;localStorage.setItem(KEY,JSON.stringify(st));location.reload()}",st)
    await pg.wait_for_timeout(450)
HIST4="""(ago)=>[
 {date:ago(30).toISOString(),plan:'A',day:'A',week:1,dur:3000,unit:true,log:[{ex:'bench',sets:[{w:60,r:8,done:true},{w:60,r:8,done:true},{w:60,r:8,done:true},{w:60,r:8,done:true}]},{ex:'lateral',sets:[{w:8,r:15,done:true},{w:8,r:15,done:true},{w:8,r:15,done:true}]}]},
 {date:ago(9).toISOString(),plan:'A',day:'A',week:4,dur:3000,unit:true,deload:true,log:[{ex:'incline',sets:[{w:15,r:10,done:true},{w:15,r:10,done:true},{w:15,r:10,done:true},{w:15,r:10,done:true}]},{ex:'closegrip',sets:[{w:40,r:7,done:true},{w:40,r:6,done:true},{w:40,r:6,done:true}]},{ex:'lateral',sets:[{w:5,r:15,done:true},{w:5,r:15,done:true},{w:5,r:15,done:true}]}]}]"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();ctx=await b.new_context(viewport={'width':390,'height':844},locale='de-DE',timezone_id='Europe/Berlin');pg=await ctx.new_page()
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        await pg.goto(U);await pg.wait_for_timeout(500)
        v=await pg.evaluate("[APP_VER,typeof APP_VER,BK_VER]");chk(v==['3.34','string',5],f'Version 3.34 (Text), Backup-Format bleibt 5 {v}')

        # ---------- C1: Block-4-Übungen ----------
        await pg.evaluate("()=>{}")
        st=await pg.evaluate(BASE,None)
        hist=await pg.evaluate(f"()=>{{const now=Date.now();const ago=d=>new Date(now-d*864e5);return ({HIST4})(ago)}}")
        st['history']=hist;st['prog']['block']=4
        async with pg.expect_navigation():await pg.evaluate("(st)=>{window.__hgLock=true;localStorage.setItem(KEY,JSON.stringify(st));location.reload()}",st)
        await pg.wait_for_timeout(450)
        r=await pg.evaluate("""()=>{const it={ex:'incline',sets:4,lo:8,hi:10,slot:0};const s=suggest(it);const c={ex:'closegrip',sets:3,lo:6,hi:8,slot:1};const s2=suggest(c);
          const l={ex:'lateral',sets:3,lo:12,hi:15,slot:3};const s3=suggest(l);return{b4:[b4own('incline'),b4own('lateral')],inc:[s.own4||false,s.w,s.mode],cg:[s2.own4||false,s2.w,s2.mode],lat:[s3.mode||null,s3.w]}}""")
        chk(r['b4']==[True,False],f'Schrägbank nur in Block 4 (keine normale Einheit), Seitheben hat normale Einheiten {r["b4"]}')
        chk(r['inc'][0] is True and r['inc'][1]>15 and r['inc'][2] in('up','up2'),f'C1: Schrägbank (Kurzhanteln) in Block 4 normal mit Steigerung (alle 10 geschafft → > 15 kg) {r["inc"]}')
        chk(r['cg'][0] is True and r['cg'][1]==40 and r['cg'][2]=='hold',f'C1: enges Bankdrücken hält 40 kg (Ziel 6–8 noch nicht oben) statt „Erstes Mal“ {r["cg"]}')
        chk(r['lat'][0]=='deload' and r['lat'][1]<8,f'Seitheben bleibt in Block 4 leicht (~60 % von 8 kg) {r["lat"]}')
        await pg.evaluate("()=>{S.settings.autoDeload=true;startSession('A');S.session.phase='work';if(S.session.wu)S.session.wu.skip=true;save();renderTrain()}");await pg.wait_for_timeout(300)
        # 3.27 (B5): Block 4 = Block 3 (A: Bankdrücken, dann Schrägbank). own4 greift nur noch als Übergang für Übungen, die bisher nur in alten Block-4-Einheiten liefen:
        # Schrägbank steht jetzt an 2. Stelle; Bankdrücken (normaler Verlauf) läuft leicht und ohne Aufwärmsätze.
        r=await pg.evaluate("()=>wuRows(S.session).length");chk(r==0,f'A7: Bankdrücken in der leichten Woche (60 %) ohne Aufwärmsätze {r}')
        await pg.evaluate("()=>{S.session.ei=1;S.session.si=0;save();renderTrain()}");await pg.wait_for_timeout(250)
        r=await pg.evaluate("()=>({ex:curItem().ex,first:!!document.querySelector('#firstHint'),why:(document.querySelector('#sgWhy')||{}).textContent||'',own:S.session.log[1].own4||0})")
        chk(r['ex']=='incline' and not r['first'] and 'Noch keine normale Einheit' in r['why'] and r['own']==1,f'C1 (Übergang): Trainingsbildschirm ohne „Erstes Mal“, mit Begründung, Log markiert {r}')
        await pg.evaluate("()=>{S.session=null;save()}")
        # „Erstes Mal“ nie, wenn es einen letzten Eintrag gibt (nur leichtere Einheiten → eigener Hinweis)
        r=await pg.evaluate("""()=>{S.history.push({date:new Date(Date.now()-3*864e5).toISOString(),plan:'B',day:'B',week:2,dur:2000,unit:true,lite:'r',log:[{ex:'dbrow',sets:[{w:20,r:10,done:true}]}]});save();/* 3.27: Face Pull ist jetzt an A – Einarm-Rudern (B, Block 2) */
          S.prog.block=2;startSession('B');const ss=S.session;ss.phase='work';if(ss.wu)ss.wu.skip=true;ss.ei=ss.items.findIndex(x=>x.ex==='dbrow');ss.si=0;save();renderTrain();
          const h=document.querySelector('#firstHint');const t=h?h.textContent:'';S.session=null;S.history.pop();S.prog.block=4;save();return[ss.ei,t]}""")
        chk(r[0]>=0 and 'Erstes Mal' not in r[1] and 'Bisher nur leichtere Einheiten' in r[1],f'C1: nur leichtere Einheiten → kein „Erstes Mal“, eigener Hinweis {r}')
        # Entlastung von Hand: alles leicht
        r=await pg.evaluate("()=>{S.settings.deload=true;const s=suggest({ex:'incline',sets:4,lo:8,hi:10,slot:0});S.settings.deload=false;return[s.mode,s.w]}")
        chk(r[0]=='deload' and r[1]<15,f'Entlastung von Hand bleibt für alle Übungen leicht (auch Block-4-Übungen ~60 %) {r}')

        # ---------- A3: Anstrengung bei Training bis zum Versagen ----------
        r=await pg.evaluate("""()=>{const mk=(ex,eff,reps,w,lite)=>({date:new Date().toISOString(),plan:'A',week:1,log:[{ex,eff,n:3/* 3.33: 3 Sätze waren geplant */,sets:reps.map(x=>({w,r:x,done:true}))}]});const H=S.history;const save0=H.slice();
          const run=(arr,it)=>{S.history=arr;const r=suggestRaw(it);return r.mode};
          const it={ex:'bench',sets:3,lo:6,hi:8};const band={ex:'pushdown',sets:3,lo:10,hi:15};
          const o={hardTop:run([mk('bench','hard',[8,8,8],60)],it),hardMiss:run([mk('bench','hard',[8,6,5],60)],it),hard2:run([mk('bench','hard',[7,5,5],60),mk('bench','hard',[7,6,5],60)],it),
            easyTop:run([mk('bench','easy',[8,8,8],60)],it),okTop:run([mk('bench','ok',[8,8,8],60)],it),hardMid:run([mk('bench','hard',[7,7,6],60)],it),bandHardTop:run([mk('pushdown','hard',[15,15,15],0)],band),
            timeHardTop:run([mk('plank','hard',[45,45,45],0)],{ex:'plank',sets:3,lo:30,hi:45})};S.history=save0;return o}""")
        chk(r['hardTop']=='up',f'A3: hart, aber alle Sätze oben → steigern {r["hardTop"]}')
        chk(r['hardMiss']=='hold' and r['hardMid']=='hold',f'A3: hart und Ziel verfehlt / nicht oben → halten {r["hardMiss"]},{r["hardMid"]}')
        chk(r['hard2']=='down',f'A3: zweimal hart + verfehlt → leichter {r["hard2"]}')
        chk(r['easyTop']=='up2' and r['okTop']=='up',f'leicht → größerer Schritt, passend → normal {r["easyTop"]},{r["okTop"]}')
        chk(r['bandHardTop']=='top' and r['timeHardTop']=='up',f'Band hart & oben → stärkeres Band, Halten hart & oben → +5 s {r["bandHardTop"]},{r["timeHardTop"]}')

        # ---------- A1 / C2 / B3: Satz-Bildschirm einhändig ----------
        for H in (640,780):
            await pg.set_viewport_size({'width':360,'height':H})
            await put(pg,{'block':2})
            await pg.evaluate("()=>{startSession('C');S.session.phase='work';if(S.session.wu)S.session.wu.skip=true;save();renderTrain()}");await pg.wait_for_timeout(300)
            r=await pg.evaluate("()=>{const d=document.querySelector('#doneSet').getBoundingClientRect();const st=document.querySelector('.steppers').getBoundingClientRect();const ft=document.querySelector('#ftimer');const fb=ft&&!ft.hidden?ft.getBoundingClientRect().top:innerHeight;const pl=[...document.querySelectorAll('.wdock [data-r], .wdock [data-w]')].map(b=>b.getBoundingClientRect());return{done:[d.top,d.bottom],lim:fb,st:[st.top,st.right],w:innerWidth,btn:Math.max(...pl.map(x=>x.right))}}")
            chk(r['done'][1]<=r['lim']+0.5 and r['done'][0]>0,f'A1 {H}: „Satz erledigt“ ohne Scrollen sichtbar {r["done"]} ≤ {r["lim"]}')
            chk(r['st'][0]>0 and r['st'][1]<=r['w'] and r['btn']<=r['w'],f'A1/C2 {H}: Stepper sichtbar, rechter Rand {r["st"][1]:.1f}/{r["btn"]:.1f} ≤ {r["w"]}')
            if H==780:
                await pg.screenshot(path='/tmp/t48_satz_360x780.png')
            # letzter Satz der ersten Übung
            await pg.evaluate("()=>{const ss=S.session;const lg=ss.log[0];lg.sets.forEach((s,i)=>{if(i<lg.sets.length-1)s.done=true});ss.si=lg.sets.length-1;save();renderTrain()}");await pg.wait_for_timeout(200)
            r=await pg.evaluate("()=>{const b=[...document.querySelectorAll('[data-effdone]')];const d=document.querySelector('#doneSet');const lim=(document.querySelector('#ftimer')&&!document.querySelector('#ftimer').hidden)?document.querySelector('#ftimer').getBoundingClientRect().top:innerHeight;return{n:b.length,vis:b.every(x=>{const r=x.getBoundingClientRect();return r.bottom<=lim+.5&&r.top>0&&r.height>=48}),lbl:b.map(x=>x.querySelector('b').textContent),done:d?d.textContent:''}}")
            chk(r['n']==3 and r['vis'] and r['lbl']==['Leicht','Passend','Hart'] and 'ohne Bewertung' in r['done'],f'B3 {H}: letzter Satz → 3 große Bewertungs-Knöpfe sichtbar {r}')
            if H==780:await pg.screenshot(path='/tmp/t48_letzter_satz_360x780.png')
        await pg.click('[data-effdone="hard"]');await pg.wait_for_timeout(300)
        r=await pg.evaluate("()=>{const ss=S.session;return{eff:ss.log[0].eff,done:ss.log[0].sets.every(s=>s.done),ei:ss.ei,rest:!$('#rest').hidden,q:!!document.querySelector('#effQ')}}")
        chk(r['eff']=='hard' and r['done'] and r['ei']==1 and r['rest'] and not r['q'],f'B3: ein Tipp speichert Satz + „hart“, Pause ohne zweite Frage {r}')
        await pg.evaluate("()=>{endRest();const ss=S.session;const lg=ss.log[1];lg.sets.forEach((s,i)=>{if(i<lg.sets.length-1)s.done=true});ss.si=lg.sets.length-1;save();renderTrain()}");await pg.wait_for_timeout(200)
        await pg.click('#doneSet');await pg.wait_for_timeout(300)
        r=await pg.evaluate("()=>({eff:S.session.log[1].eff||null,q:!!document.querySelector('#effQ')})")
        chk(r['eff'] is None and r['q'],f'B3: „ohne Bewertung“ → alte Frage in der Pause bleibt als zweite Chance {r}')
        await pg.evaluate("()=>{endRest();S.session=null;save();closeTrain()}")
        await pg.set_viewport_size({'width':390,'height':844})

        # ---------- B7: Ampel mit Schlaf-Schnitt ----------
        await put(pg,{'sl':6})
        r=await pg.evaluate("""()=>{const t=todayKey();const A=e=>{const a=ampel(e,t);return a&&a.l};return{thr:slThrY(t),g55:A({sl:5.5,en:3,mk:2}),y5:A({sl:5,en:3,mk:2}),r:A({sl:5.5,en:2,mk:2}),mk5:A({sl:8,en:5,mk:5}),
          why:ampel({sl:5,en:3,mk:2},t).why.join(', ')}}""")
        chk(abs(r['thr']['t']-5.5)<1e-9 and abs(r['thr']['b']-6)<1e-9,f'B7: Schnitt 6 h → Gelb-Schwelle 5,5 h {r["thr"]}')
        chk(r['g55']=='g' and r['y5']=='y' and 'dein Schnitt' in r['why'],f'B7: 5,5 h bei Schnitt 6 h grün, 5 h gelb mit Bezug {r["g55"]},{r["y5"]},{r["why"]}')
        chk(r['r']=='r' and r['mk5']=='r',f'B7: Rot bleibt fest (Schlaf < 6 & Energie < 3, Muskelkater 5) {r["r"]},{r["mk5"]}')
        r=await pg.evaluate("""()=>{const t=todayKey();dlyPut(dkShift(t,-1),{sl:5});dlyPut(dkShift(t,-2),{sl:5});const a=ampel({sl:6,en:3,mk:2},t);return[a.l,a.why.join(', ')]}""")
        chk(r[0]=='y' and '3 kurze Nächte' in r[1],f'B7: drei kurze Nächte (Ø 5,3 h) → Gelb {r}')
        await put(pg,{'sl':8})
        r=await pg.evaluate("()=>{const t=todayKey();return[slThrY(t).t,ampel({sl:6,en:3,mk:2},t).l]}");chk(r==[6.5,'y'],f'B7: Schnitt 8 h → Schwelle höchstens 6,5 h, 6 h gelb {r}')
        await put(pg,{'sl':4.5})
        r=await pg.evaluate("()=>{const t=todayKey();return[slThrY(t).t,ampel({sl:5,en:3,mk:2},t).l]}");chk(r==[5.5,'y'],f'B7: Schnitt 4,5 h → Schwelle nie unter 5,5 h {r}')
        await put(pg,{'sl':6,'cfg':{'ampRef':'fix'}})
        r=await pg.evaluate("()=>{const t=todayKey();return[slThrY(t).t,ampel({sl:6,en:3,mk:2},t).l,dly().cfg.ampRef]}");chk(r==[6.5,'y','fix'],f'B7: Einstellung „Fest 6,5 h“ {r}')
        await pg.evaluate("go('set');setOpenAll()");await pg.click('[data-aref="own"]');await pg.wait_for_timeout(150)
        r=await pg.evaluate("()=>[dly().cfg.ampRef,JSON.parse(localStorage.getItem(KEY)).daily.cfg.ampRef,$('#ampRefTxt').textContent]")
        chk(r[0]=='own' and r[1]=='own' and '5,5 h' in r[2],f'B7: Umschalten in den Einstellungen gespeichert {r}')
        r=await pg.evaluate("()=>[dlyNorm({cfg:{ampRef:'x'}}).cfg.ampRef,dlyNorm({cfg:{ampRef:'fix'}}).cfg.ampRef,dlyNorm(null).cfg.ampRef]");chk(r==['own','fix','own'],f'B7: Datenmodell tolerant {r}')

        # ---------- A11 / A4: Morgen-Check ----------
        await put(pg,{})
        await pg.evaluate("()=>{dlyPut(todayKey(),{sl:null,en:null,mk:null,t:null,wa:null});delete S.daily.days[todayKey()];save();go('home');renderHome()}");await pg.wait_for_timeout(200)
        await pg.click('[data-den="4"]');await pg.click('[data-dmk="2"]');await pg.click('#dMore summary');await pg.click('[data-dbt="1"]');await pg.click('#dBottle');await pg.click('#dBottle')
        r=await pg.evaluate("()=>({wa:DLY_DRAFT.wa,bt:DLY_DRAFT.bt})");chk(r=={'wa':4,'bt':True},f'A4/A11: 2× Flasche = 4 Gläser, pünktlich ja {r}')
        await pg.click('[data-dbt="1"]');r=await pg.evaluate("DLY_DRAFT.bt");chk(r is None,'A11: nochmal tippen = keine Angabe')
        await pg.click('[data-dbt="0"]');await pg.click('#dSave');await pg.wait_for_timeout(200)
        r=await pg.evaluate("()=>{const e=JSON.parse(localStorage.getItem(KEY)).daily.days[todayKey()];return{bt:e.bt,wa:e.wa}}");chk(r=={'bt':False,'wa':4},f'A11: gespeichert {r}')
        await pg.click('#hBottle');await pg.wait_for_timeout(150)
        r=await pg.evaluate("dlyDay(todayKey()).wa");chk(r==6,f'A4: Flasche auf der Startseite +2 Gläser {r}')
        r=await pg.evaluate("()=>[dlyNorm({days:{'2026-03-01':{sl:7,bt:true},'2026-03-02':{sl:7,bt:'ja'}}}).days]");chk(r[0]=={'2026-03-01':{'sl':7,'bt':True},'2026-03-02':{'sl':7}},f'A11: Datenmodell tolerant {r}')

        # ---------- A5: n und „noch unsicher“ ----------
        await putjs(pg,"""()=>{const now=Date.now();const st={settings:{...DEF.settings,voiceMode:'off'},history:[],next:0,session:null,protein:{d:'',g:0,log:[]},body:[],profile:{name:'Joschy',gear:[...JOSCHYGEAR],gearV:2,preset:'joschy',db37:1,db318:1,weights:{db:[...JOSCHY_DB],kb:[8,12,16],band:[]}}};
          const days={};for(let i=30;i>=1;i--){const k=dkey(new Date(now-i*864e5));days[k]={sl:i%3?7.5:6,en:i%3?4:3,mk:2,wa:i%2?10:5,t:1,bt:i%4!==0}}st.daily={v:1,cfg:{},days};return st}""")
        r=await pg.evaluate("()=>{const I=dlyInsights();return I.items.map(x=>[x.k,!!x.few,x.n||null,!!x.shaky,x.t])}")
        se=[x for x in r if x[0]=='sleepEnergy'][0];bed=[x for x in r if x[0]=='bed']
        chk(se[2]==[20,10] and 'n = 20 zu 10 Tage' in se[4] and not se[3],f'A5: Anzahl je Gruppe sichtbar {se}')
        chk(bed and bed[0][2]==[23,7] and not bed[0][1] and bed[0][3] is True,f'A11/A5: Zusammenhang „pünktlich im Bett → Schlaf“, 7 Nächte in einer Gruppe = noch unsicher {bed}')
        await pg.evaluate("()=>{go('hist');HSUB='alltag';renderHist()}");await pg.wait_for_timeout(300)
        r=await pg.evaluate("()=>[document.querySelectorAll('#insList .shaky').length,document.querySelector('#dInsCard').textContent.includes('noch unsicher')]")
        chk(r[0]>=1 and r[1],f'A5: Kennzeichnung und Erklärung „noch unsicher“ in der Übersicht {r}')

        # ---------- C8: Körpergewicht im Volumen ----------
        r=await pg.evaluate("""()=>{S.body=[{d:'2026-01-01',kg:70},{d:'2026-06-01',kg:74}];const h={date:'2026-03-10T18:00:00.000Z',log:[{ex:'pullup',sets:[{w:0,r:8,done:true},{w:5,r:6,done:true}]},{ex:'pushup',sets:[{w:0,r:10,done:true}]},{ex:'crunch',sets:[{w:0,r:20,done:true}]},{ex:'bench',sets:[{w:60,r:8,done:true}]}]};
          return[sesVol(h),bwAt('2026-03-10'),bwAt('2025-12-01'),bwShare('pullup'),bwShare('bench')]}""")
        chk(abs(r[0]-(70*8+75*6+0.65*70*10+0+480))<1e-6 and r[1]==70 and r[2]==70 and r[3]==1 and r[4]==0,f'C8: Klimmzug 100 %, Liegestütz 65 % vom Körpergewicht des Tages, Crunch 0 {r}')

        # ---------- A10: Export mit lokaler Uhrzeit ----------
        await putjs(pg,"""()=>{const st={settings:{...DEF.settings,voiceMode:'off'},history:[{date:new Date(Date.now()-2*864e5).toISOString().slice(0,11)+'18:42:00.000Z',plan:'A',day:'A',week:1,dur:3600,unit:true,log:[{ex:'pullup',sets:[{w:0,r:8,done:true}]}]}],next:0,session:null,protein:{d:'',g:0,log:[]},body:[{d:'2026-01-01',kg:72}],profile:{name:'Joschy',gear:[...JOSCHYGEAR],gearV:2,preset:'joschy',db37:1,db318:1,weights:{db:[...JOSCHY_DB],kb:[8,12,16],band:[]}}};
          st.daily={v:1,cfg:{},days:{}};st.daily.days[dkey(new Date(Date.now()-2*864e5))]={sl:6,en:3,mk:2,bt:true,t:1};return st}""")
        r=await pg.evaluate("()=>{const d=expData('4w');const t=d.trainings[0];const c=expCsv(d);const head=c.split('\\r\\n')[0];const day=d.tage.find(x=>x.trainings);return{zeit:t.zeit,beginn:t.beginn,ende:t.ende,erst:d.erstellt,tz:d.zeitzone,head,row:c.split('\\r\\n').find(l=>l.startsWith(day.datum)),bt:day.puenktlichImBettGestern,vol:t.uebungen[0].volumenKg,f:t.uebungen[0].koerpergewichtAnteil}}")
        chk(re.match(r'^\d{4}-\d\d-\d\dT19:42:00\+01:00$',r['zeit']) and r['ende']=='19:42' and r['beginn']=='18:42' and r['erst'].endswith('+01:00') and r['tz']=='Europe/Berlin',f'A10: lokale Uhrzeit mit Zeitzone (19:42 statt 18:42 UTC) {r["zeit"]} {r["beginn"]}–{r["ende"]} {r["erst"]} {r["tz"]}')
        chk('"Uhrzeit"' in r['head'] or ',Uhrzeit,' in r['head'],f'A10: CSV-Spalte Uhrzeit {r["head"][:200]}')
        chk('Pünktlich im Bett (gestern)' in r['head'] and ',ja,ja,18:42,' in r['row'] and r['bt'] is True,f'A11/A10: CSV-Zeile mit pünktlich + Uhrzeit {r["row"]}')
        chk(r['vol']==576 and r['f']==1,f'C8: Export-Volumen Klimmzüge = 72 kg × 8 {r["vol"]} {r["f"]}')

        # ---------- C4: Speicherfehler ----------
        await put(pg,{})
        r=await pg.evaluate("""()=>{const o=Storage.prototype.setItem;Storage.prototype.setItem=function(){const e=new Error('full');e.name='QuotaExceededError';throw e};S.protein.g=777;save();
          const bn=document.querySelector('#saveErr');const t=bn?bn.textContent:'';const bk=JSON.parse(backupText()).state.protein.g;Storage.prototype.setItem=o;save();return{t,bk,gone:!document.querySelector('#saveErr'),stored:JSON.parse(localStorage.getItem(KEY)).protein.g}}""")
        chk('Speichern fehlgeschlagen' in r['t'] and 'Speicher voll' in r['t'],f'C4: Hinweis bei Speicherfehler {r["t"]}')
        chk(r['bk']==777,f'C4: Backup nimmt den aktuellen Stand aus dem Arbeitsspeicher {r["bk"]}')
        chk(r['gone'] and r['stored']==777,f'C4: nach erfolgreichem Speichern verschwindet der Hinweis {r}')

        # ---------- A8: Backup-Erinnerung ----------
        await put(pg,{'hist':None})
        r=await pg.evaluate("()=>{S.history=[1,2,3].map(i=>({date:new Date(Date.now()-i*864e5).toISOString(),plan:'A',day:'A',week:1,dur:100,unit:true,log:[{ex:'bench',sets:[{w:40,r:8,done:true}]}]}));coStore();for(const k in co().w)co().w[k].r=true;/* Coach-Rückblick gelesen: höchstens eine Hinweis-Karte */save();go('home');renderHome();return!!document.querySelector('#bkHint')}")
        chk(r,'A8: noch nie ein Backup (ab 3 Trainings) → Hinweis auf der Startseite')
        await pg.click('#bkLater');await pg.wait_for_timeout(100)
        r=await pg.evaluate("()=>[!!document.querySelector('#bkHint'),bkT(S.bkSnooze)-Date.now()>6.9*864e5]");chk(r==[False,True],f'A8: „Später“ = 7 Tage Ruhe {r}')
        r=await pg.evaluate("()=>{delete S.bkSnooze;S.bkLast=new Date(Date.now()-29*864e5).toISOString();renderHome();const a=!!document.querySelector('#bkHint');const tag=document.querySelector('#bkHint .tag').textContent;S.bkLast=new Date(Date.now()-10*864e5).toISOString();renderHome();return[a,tag,!!document.querySelector('#bkHint')]}")
        chk(r==[True,'vor 29 Tagen',False],f'A8: > 28 Tage → Hinweis, 10 Tage → keiner {r}')
        r=await pg.evaluate("()=>{delete S.bkLast;renderHome();exportBackup();return[!!S.bkLast,Date.now()-bkT(S.bkLast)<5000,!!document.querySelector('#bkHint')]}")
        chk(r==[True,True,False],f'A8: Backup (Browser) setzt das Datum, Hinweis weg {r}')
        r=await pg.evaluate("()=>{delete S.bkLast;window.hgBackupSaved(true,'Downloads');return!!S.bkLast}");chk(r,'A8: Backup über Android meldet Erfolg → Datum gesetzt')
        r=await pg.evaluate("()=>{const st=JSON.parse(JSON.stringify(S));st.bkLast='kaputt';st.bkSnooze=5;sanitize3(st);return['bkLast' in st,'bkSnooze' in st]}");chk(r==[False,False],f'A8: Backup tolerant bei kaputten Feldern {r}')
        await pg.evaluate("go('set')");r=await pg.evaluate("document.querySelector('#bkLastTag').textContent");chk(r.startswith('zuletzt'),f'A8: Einstellungen zeigen das letzte Backup {r}')

        # ---------- A9: Einstellungen gegliedert ----------
        r=await pg.evaluate("()=>{const top=[...document.querySelectorAll('#v-set > .card, #v-set > details')].slice(0,2).map(x=>x.id);const secs=[...document.querySelectorAll('details.setsec')].map(d=>[d.dataset.sec,d.open]);return{top,secs,h:document.querySelector('#v-set').scrollHeight}}")
        chk(r['top']==['bkCard','sec_g_check'],f'A9/3.34: oben Datensicherung (offen), darunter Morgen-Check {r["top"]}')
        chk(sorted(s[0] for s in r['secs'])==['bar','extras','g_check','g_hk','g_look','g_train','g_ziel','gear','yoga'] and not any(s[1] for s in r['secs']),f'A9/3.34: alle Gruppen eingeklappt {r["secs"]}')
        h0=r['h'];await pg.click('#setAll');await pg.wait_for_timeout(200)
        r=await pg.evaluate("()=>[[...document.querySelectorAll('details.setsec')].every(d=>d.open),document.querySelector('#v-set').scrollHeight,$('#setAll').textContent]")
        chk(r[0] and r[1]>h0 and r[2]=='Alle zuklappen',f'A9: „Alle aufklappen“ (Seite {h0} → {r[1]} px) {r[2]}')
        await pg.click('[data-goal="2"]');await pg.wait_for_timeout(150)
        r=await pg.evaluate("[...document.querySelectorAll('details.setsec')].every(d=>d.open)");chk(r,'A9: Auf/Zu bleibt nach einer Änderung erhalten')
        await pg.evaluate("setOpenAll(false)")

        # ---------- A2: Texte ----------
        await pg.evaluate("go('tips')");r=await pg.evaluate("document.querySelector('#v-tips').textContent")
        chk('bis zum Muskelversagen' in r and 'Tank' not in r and 'totalen Versagen nötig' not in r and 'Alle 6–8 Blöcke' not in r,'A2: Tipps sprechen von Arbeitssätzen bis zum Muskelversagen, keine „2 im Tank“')
        src=open(_os.path.join(_OUTDIR,'index.html'),encoding='utf-8').read()
        chk('im Tank' not in src,'A2: kein „im Tank“ mehr in der App')

        # ---------- A7: Aufwärmsätze ----------
        await put(pg,{'block':1})
        r=await pg.evaluate("""()=>{const o={};startSession('C');let ss=S.session;ss.log[0].sets.forEach(s=>s.w=80);o.squat=wuRows(ss).length;
          ss.log[0].sets.forEach(s=>s.w=30);o.light=wuRows(ss).length;S.session=null;
          S.settings.deload=true;startSession('C');ss=S.session;ss.log[0].sets.forEach(s=>s.w=80);o.deload=wuRows(ss).length;S.session=null;S.settings.deload=false;
          return o}""")
        chk(r['squat']>0 and r['light']==0 and r['deload']==0,f'A7: Aufwärmsätze normal ja, bei 30 kg Langhantel und in der leichten Woche nein {r}')
        r=await pg.evaluate("()=>{const ss={wu:{ex:'dbbench',sets:[]},log:[{}]};return[wuNeed(ss,12.5),wuNeed(ss,15)]}");chk(r==[False,True],f'A7: Kurzhantel bis 12,5 kg ohne Aufwärmsätze {r}')

        # ---------- A6: Mindestschrift 12 px ----------
        small=[]
        async def scan(name):
            r=await pg.evaluate("""()=>{const out=[];const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){if(!n.textContent.trim())continue;const el=n.parentElement;if(!el)continue;const r=el.getBoundingClientRect();if(!r.width||!r.height)continue;const cs=getComputedStyle(el);if(cs.visibility==='hidden'||+cs.opacity===0)continue;const fs=parseFloat(cs.fontSize);if(fs<11.95)out.push([el.tagName+'.'+el.className,n.textContent.trim().slice(0,20),fs])}return out.slice(0,8)}""")
            small.extend([(name,)+tuple(x) for x in r])
        await put(pg,{'block':2})
        await pg.evaluate("()=>{go('home');renderHome()}");await scan('home')
        await pg.evaluate("()=>{go('hist');HSUB='alltag';renderHist()}");await pg.wait_for_timeout(300);await scan('alltag')
        await pg.evaluate("()=>{HSUB='kalender';renderHist()}");await pg.wait_for_timeout(300);await scan('kalender')
        await pg.evaluate("()=>{go('set');setOpenAll()}");await pg.wait_for_timeout(300);await scan('set')
        await pg.evaluate("()=>{go('home');openCheck(todayKey())}");await pg.wait_for_timeout(200);await scan('check');await pg.evaluate("closeSheet()")
        await pg.evaluate("()=>{startSession('A');S.session.phase='work';save();renderTrain()}");await pg.wait_for_timeout(300);await scan('satz')
        await pg.evaluate("()=>{S.session=null;save();closeTrain()}")
        chk(not small,f'A6: keine Schrift unter 12 px auf Start, Alltag, Kalender, Einstellungen, Check, Satz {small[:6]}')

        # ---------- C6/C7: nativ (Quelltext) ----------
        J=lambda f:open(_os.path.join(_REPO,'java','de','joschy','homegym',f),encoding='utf-8').read()
        br,rm,ma=J('BootReceiver.java'),J('Reminder.java'),J('MainActivity.java')
        chk('allowed(i.getAction())' in br and 'default:' in br and 'getExtras' not in br and 'getStringExtra' not in br,'C6: BootReceiver nimmt nur die erwarteten Aktionen an, liest keine Extras')
        chk('ensureDefaults' in rm and 'contains("remOn")' in rm and 'putInt("remH", 21).putInt("remM", 45)' in rm and 'Reminder.ensureDefaults(c)' in br and 'Reminder.ensureDefaults(this)' in ma,'C7: Standardwerte 21:45 beim Boot/Update/Start, wenn noch nichts gespeichert ist')
        chk('@ Joschy' in br and '@ Joschy' in rm and 'Homegym @ Joschy' in src,'Vermerk „@ Joschy“')

        chk(not errs,'keine JS-Fehler '+str(errs[:3]))
        await b.close()
    srv.terminate()
    print('FAILS:',len(fails))
    if fails:
        for f in fails:print('  -',f)
        sys.exit(1)
    print('ALL OK')
asyncio.run(main())
