# Homegym 3.18 @ Joschy – t44: neue Kurzhantel-Paare 22,5 und 25 kg
# 3.25 (A9): Einstellungen haben einklappbare Bereiche – der Test öffnet sie vorher mit setOpenAll() (App-Funktion hinter „Alle aufklappen“).
# 1) Ausrüstung: JOSCHY_DB und Geräte-Karte „Joschy Gym“ mit 10 Paaren bis 25 kg, Maße (DB_LOOK) für 22,5/25, Backup-Format bleibt 5.
# 2) Plan: Vorschläge und Steigerung nutzen 22,5 und 25 kg (20 -> 22,5 -> 25, 25 = schwerstes Paar), nie über 25 kg, neue Einheit mit 22,5/25.
# 3) Migration 3.17 -> 3.18 (dbMigrate318): Joschys gespeicherte 8 Paare bekommen 22,5/25, Marke db318, idempotent (zweiter Start
#    byte-gleich), spätere eigene Liste bleibt, fremde Profile/eigene Listen unverändert, altes 3.6-Profil direkt auf 10 Paare, 3.17-Backup.
# Aufruf: python3 -I tests/t44.py  (HOMEGYM_OUT = Ordner mit index.html, Standard out/)
import os as _os
_REPO=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_OUTDIR=_os.environ.get('HOMEGYM_OUT',_os.path.join(_REPO,'out'))
import asyncio,subprocess,time,sys,json
from playwright.async_api import async_playwright
srv=subprocess.Popen([sys.executable,'-m','http.server','8894','-d',_OUTDIR],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
U='http://127.0.0.1:8894/index.html?nosplash=1'
fails=[]
def chk(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg);(None if c else fails.append(msg))
OLD8=[2.5,5,7.5,10,12.5,15,17.5,20]
SET=OLD8+[22.5,25]
def st317(prof):
    return """()=>({settings:{...DEF.settings,voiceMode:'off'},history:[],next:0,session:null,body:[],profile:%s})"""%prof
P317="{name:'Joschy',gear:[...JOSCHYGEAR],gearV:3,preset:'joschy',db37:1,weights:{db:[2.5,5,7.5,10,12.5,15,17.5,20],kb:[8,12,16],band:[]}}"
async def put(pg,js):
    async with pg.expect_navigation():await pg.evaluate("(st)=>{window.__hgLock=true;localStorage.setItem(KEY,JSON.stringify(st));location.reload()}",await pg.evaluate(js))
    await pg.wait_for_timeout(500)
async def reload(pg):
    async with pg.expect_navigation():await pg.evaluate("location.reload()")
    await pg.wait_for_timeout(500)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();ctx=await b.new_context(viewport={'width':390,'height':844});pg=await ctx.new_page()
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        await pg.goto(U);await pg.wait_for_timeout(500)
        # ---------- 1) Ausrüstung ----------
        v=await pg.evaluate("[APP_VER,BK_VER,JOSCHY_DB,DB_MAX,EQUIPMENT['Joschy Gym'].join('|'),[22.5,25].map(k=>DB_LOOK[k]),dbDims(25).rr>dbDims(20).rr&&dbDims(22.5).th>dbDims(20).th]")
        chk(v[0]=='3.32' and v[1]==5,f'Version 3.32 (Text), Backup-Format bleibt 5 {v[:2]}')
        chk(v[2]==SET and v[3]==25,f'Joschys Kurzhanteln: 10 Paare 2,5–25 kg, schwerstes 25 kg {v[2]} {v[3]}')
        chk('20 · 22,5 · 25 kg' in v[4],'Joschy Gym: Set mit 22,5 und 25 kg eingetragen')
        chk(v[5]==[[16.6,40],[17.2,42]] and v[6],f'Maße 22,5/25 kg in DB_LOOK, Köpfe größer als 20 kg {v[5]}')
        await put(pg,st317(P317))
        await pg.evaluate("go('set')");await pg.evaluate("setOpenAll()");await pg.wait_for_timeout(300)
        t=await pg.text_content('#gearCard');chips=await pg.eval_on_selector_all('[data-wdel=db]','e=>e.map(x=>+x.dataset.v)')
        chk('22,5 · 25 kg' in t and chips==SET,f'Geräte-Karte: Paare 22,5 und 25 kg vorhanden {chips}')
        # ---------- 2) Plan ----------
        r=await pg.evaluate("""()=>{S.session=null;
          const H=(ex,w,reps,eff)=>{S.history=[{date:new Date(Date.now()-3*864e5).toISOString(),plan:'A',day:'A',week:1,dur:3000,log:[{ex,eff,sets:reps.map(r=>({w,r,done:true}))}]}]};
          const it={ex:'dbbench',sets:3,lo:8,hi:12};const o={};
          H('dbbench',20,[12,12,12],'ok');o.a=suggest(it);H('dbbench',22.5,[12,12,12],'ok');o.b=suggest(it);
          H('dbbench',25,[12,12,12],'ok');o.c=suggest(it);H('dbbench',25,[8,7,6],'hard');S.history.unshift({...S.history[0],date:new Date(Date.now()-6*864e5).toISOString()});o.d=suggest(it);
          H('dbbench',23,[10,10,10],'ok');o.e=suggest(it);H('dbbench',30,[10,10,10],'ok');o.f=suggest(it);
          o.step=[stepW(wList('dbbench'),20,1),stepW(wList('dbbench'),22.5,1),stepW(wList('dbbench'),25,1),stepW(wList('dbbench'),25,-1)];
          o.sets=initSets(it,o.a).map(s=>s.w);
          const bad=[];let top=0;const dbx=Object.keys(EX).filter(k=>wGearOf(k)==='db'&&EX[k].type==='db'&&canDo(k));
          for(const k of dbx)for(let w=15;w<=32;w+=.5)for(const [rs,ef] of [[[12,12,12],'ok'],[[15,15,15],'easy'],[[6,5,5],'hard']]){
            H(k,w,rs,ef);if(ef==='hard')S.history.unshift({...S.history[0]});const s=suggest({ex:k,sets:3,lo:8,hi:12});top=Math.max(top,s.w);if(!JOSCHY_DB.includes(s.w)||s.w>25)bad.push([k,w,ef,s.w])}
          S.history=[];startSession('A');let ss=S.session;const dx=(ss.items.find(x=>EX[x.ex].type==='db'&&wGearOf(x.ex)==='db')||{}).ex;S.session=null;
          H(dx,22.5,[20,20,20],'ok');startSession('A');ss=S.session;const i=ss.items.findIndex(x=>x.ex===dx);o.sess=[dx,i>=0?ss.log[i].sets.filter(s=>!s.done).map(s=>s.w):null];
          S.session=null;S.history=[];save();
          return{...Object.fromEntries(Object.entries(o).map(([k,v])=>[k,v&&v.w!=null?{w:v.w,mode:v.mode,why:v.why}:v])),bad:bad.slice(0,5),nbad:bad.length,ndb:dbx.length,top}}""")
        print(' ',{k:r[k] for k in 'abcdef'})
        chk(r['a']['w']==22.5 and r['a']['mode']=='up',f"20 kg, alle Sätze: nächstes Paar 22,5 kg {r['a']['w']}")
        chk(r['b']['w']==25,f"22,5 kg, alle Sätze: nächstes Paar 25 kg {r['b']['w']}")
        chk(r['c']['w']==25 and r['c']['mode']=='top' and 'schwerstes Paar' in r['c']['why'],f"25 kg ist das schwerste Paar: weiter über Wiederholungen/Tempo {r['c']['mode']}")
        chk(r['d']['w']==22.5,f"zweimal hart mit 25 kg: ein Paar leichter = 22,5 kg {r['d']['w']}")
        chk(r['e']['w']==22.5 and r['f']['w']==25,f"altes Gewicht aufs Paar gerundet (23 -> 22,5, 30 -> 25) {r['e']['w']} {r['f']['w']}")
        chk(r['step']==[22.5,25,25,22.5],f"+/- im Training: 20 -> 22,5 -> 25, nie über 25 {r['step']}")
        chk(r['sets']==[22.5]*3,f"Sätze übernehmen 22,5 kg {r['sets']}")
        chk(r['nbad']==0 and r['ndb']>=20 and r['top']==25,f"{r['ndb']} Kurzhantel-Übungen x 15–32 kg: Vorschlag immer ein Paar, Maximum 25 kg erreicht {r['bad']}")
        chk(r['sess'][0] and r['sess'][1] and all(w==25 for w in r['sess'][1]),f"neue Einheit: nach allen Sätzen mit 22,5 kg startet die Kurzhantel-Übung mit 25 kg {r['sess']}")
        # ---------- 3) Migration ----------
        await put(pg,st317(P317))
        raw1=await pg.evaluate("localStorage.getItem(KEY)");p1=json.loads(raw1)['profile']
        chk(p1['weights']['db']==SET and p1['db318']==1 and p1['db37']==1 and p1['weights']['kb']==[8,12,16],f"3.17-Stand: 22,5 und 25 kg ergänzt, Marke db318 {p1['weights']}")
        await reload(pg);raw2=await pg.evaluate("localStorage.getItem(KEY)")
        chk(raw1==raw2,'Migration idempotent: zweiter Start byte-gleich')
        r=await pg.evaluate("()=>{const a=JSON.parse(JSON.stringify(S));const c1=dbMigrate318(a),c2=dbMigrate(a);return[c1,c2,JSON.stringify(a.profile)===JSON.stringify(S.profile)]}")
        chk(r==[False,False,True],f'Migration nochmal direkt aufgerufen: keine Änderung {r}')
        await pg.evaluate("()=>{S.profile.weights.db=[2.5,5,7.5,10,12.5,15,17.5,20];save()}");await reload(pg)
        chk(await pg.evaluate("S.profile.weights.db")==OLD8,'spätere eigene Liste (25/22,5 wieder entfernt) bleibt')
        cases=[("{name:'Anna',gear:[...ALLGEAR],gearV:2,preset:'all',weights:{db:[2.5,5,7.5,10,12.5,15,17.5,20],kb:[8,12,16],band:[]}}",False,'fremdes Profil mit gleicher Liste'),
               ("{name:'Joschy',gear:[...JOSCHYGEAR],gearV:3,preset:'joschy',db37:1,weights:{db:[5,10,15],kb:[8,12,16],band:[]}}",False,'Joschy mit eigener Liste'),
               ("{name:'Joschy',gear:[...JOSCHYGEAR],gearV:2,preset:'joschy',weights:{db:[],kb:[8,12,16],band:[]}}",True,'altes 3.6-Profil (verstellbar)'),
               ("{name:'Yoshi',gear:['db','bench','band'],gearV:2,preset:'dbonly',db37:1,weights:{db:[20,17.5,15,12.5,10,7.5,5,2.5],kb:[8,12,16],band:[]}}",True,'Joschys Liste unsortiert unter Nur Kurzhanteln')]
        for prof,mig,label in cases:
            await put(pg,st317(prof));r=await pg.evaluate("()=>JSON.parse(localStorage.getItem(KEY)).profile")
            if mig:chk(r['weights']['db']==SET and r.get('db318')==1,f"{label}: auf 10 Paare umgestellt {r['weights']['db']}")
            else:chk(r['weights']['db']!=SET and 'db318' not in r,f"{label}: unverändert {r['weights']['db']}")
        # Backup aus 3.17 einspielen
        await put(pg,st317(P317))
        await pg.evaluate("()=>{S.profile.weights.db=[2.5,5,7.5,10,12.5,15,17.5,20];delete S.profile.db318;S.history=[{date:new Date(Date.now()-864e5).toISOString(),plan:'A',day:'A',week:1,dur:3000,log:[{ex:'dbbench',sets:[{w:20,r:10,done:true}]}]}]}")
        bk=await pg.evaluate("()=>{const t=JSON.parse(backupText());t.appVer='3.17';return JSON.stringify(t)}")
        await pg.evaluate("()=>{S.profile.weights.db=[5];S.history=[];save()}")
        async with pg.expect_navigation():await pg.evaluate("t=>applyBackup(parseBackup(t).st)",bk)
        await pg.wait_for_timeout(600)
        r=await pg.evaluate("()=>({db:S.profile.weights.db,f:S.profile.db318,h:S.history.length,bk:JSON.parse(backupText()).v})")
        chk(r['db']==SET and r['f']==1 and r['h']==1 and r['bk']==5,f'3.17-Backup eingespielt: umgestellt, neues Backup bleibt v5 {r}')
        chk(not errs,f'keine JS-Fehler {errs[:3]}')
        await b.close()
    srv.terminate()
    print('\nt44:', 'ALLES OK' if not fails else f'{len(fails)} FEHLER');sys.exit(1 if fails else 0)
asyncio.run(main())
