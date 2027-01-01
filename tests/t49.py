# Homegym 3.26 @ Joschy – t49: Aktivitäten, Export pro Satz, Notizen, Zielband je Muskel, Morgen-Erinnerung, Lautstärketaste, letzter Satz mit Ziel
# 3.34: die Einstellungen sind in Gruppen eingeklappt – der Test klappt sie vorher auf (setOpenAll, wie „Alle aufklappen“); geprüft wird dasselbe wie vorher.
# B1  Aktivität in 3 Taps (Startseite → Art → Speichern), Dauer/Härte vom letzten Mal, Ampel-Hinweis, Zeile im Alltag-Raster, Zusammenhang, tolerante Daten
# B2  Export format 2: CSV pro Satz aus denselben Daten wie die JSON (Zeilen/Volumen stimmen), Yoga/Kampf/Hang/Aktivitäten/Notizen, Ziel/imZiel,
#     Pausen und Abstände, 1RM je Woche, Sätze je Muskel und Woche, Ortszeit; Tages-CSV mit neuen Spalten am Ende
# B4  Notiz je Tag (Morgen-Check) und je Training (Fertig-Bildschirm, Verlauf), sichtbar im Alltag und im Export
# B6  Zielband 8–12: Körpergewicht zählt voll, Bizeps/Trizeps ½, leichte Woche zählt nicht (außer own4), Hängen nicht, Hinweis nach 2 Wochen darunter
# B8  Morgen-Erinnerung (Standard an, 06:00, abschaltbar), Übergabe an Android, nativ eigener Alarm/Kanal/ID, Whitelist, Standardwerte
# B9  Lauter-Taste: nur auf dem Satz-Bildschirm scharf, Satz erledigt / beim letzten Satz „Passend“, sonst Lautstärke (Quelltext nativ)
# Hinweis Abnahme 3.25: beim letzten Satz steht das Ziel in der Überschrift über den Bewertungsknöpfen (360×640 sichtbar)
# Daten: Backup v5 – 3.25-Backup lässt sich laden, Sanitizing der neuen Felder, 3.25 liest ein 3.26-Backup ohne Absturz
# Aufruf: python3 -I tests/t49.py  (HOMEGYM_OUT = Ordner mit index.html, Standard out/)
import os as _os
_REPO=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_OUTDIR=_os.environ.get('HOMEGYM_OUT',_os.path.join(_REPO,'out'))
import asyncio,subprocess,time,sys,json,re,zipfile,tempfile
from playwright.async_api import async_playwright
srv=subprocess.Popen([sys.executable,'-m','http.server','8861','-d',_OUTDIR],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
_OLD=tempfile.mkdtemp(prefix='hg325_')
with zipfile.ZipFile(_os.path.join(_REPO,'releases','Homegym-3.25.apk')) as z:open(_os.path.join(_OLD,'index.html'),'wb').write(z.read('assets/index.html'))
srv2=subprocess.Popen([sys.executable,'-m','http.server','8862','-d',_OLD],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
U='http://127.0.0.1:8861/index.html?nosplash=1'
fails=[]
def chk(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg);(None if c else fails.append(msg))
BASE="""(o)=>{o=o||{};const now=Date.now();const ago=d=>new Date(now-d*864e5);
 const st={settings:{...DEF.settings,voiceMode:'off'},history:[],next:0,session:null,protein:{d:'',g:0,log:[]},body:[{d:dkey(ago(40)),kg:72}],
  profile:{name:'Joschy',gear:[...JOSCHYGEAR],gearV:2,preset:'joschy',db37:1,db318:1,weights:{db:[...JOSCHY_DB],kb:[8,12,16],band:[]}}};
 const days={};for(let i=20;i>=1;i--)days[dkey(ago(i))]={sl:7,en:3,mk:2,wa:8,t:1};
 st.daily={v:1,cfg:{},days};st.prog={v:1,block:o.block||1,done:[],cycle:1,units:3,dlLeft:0,dlAt:0};
 if(o.today)days[dkey(now)]=o.today;if(o.mod)o.mod(st,ago,days);return st}"""
async def put(pg,mod=None,today=None,block=None):
    o="{"+(f"mod:{mod},"if mod else"")+(f"today:{json.dumps(today)},"if today else"")+(f"block:{block},"if block else"")+"}"
    st=await pg.evaluate(f"()=>({BASE})({o})")
    async with pg.expect_navigation():await pg.evaluate("(st)=>{window.__hgLock=true;localStorage.setItem(KEY,JSON.stringify(st));location.reload()}",st)
    await pg.wait_for_timeout(450)
MOCK="""window.__vk=[];window.__rem=[];window.Android={setVolKey(v){window.__vk.push(v)},setReminder(j){window.__rem.push(JSON.parse(j));return JSON.stringify({on:true,next:0,mOn:true,mNext:0,notif:true,exact:true,sdk:34})},reminderStatus(){return'{}'}};"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        ctx=await b.new_context(viewport={'width':360,'height':640},locale='de-DE',timezone_id='Europe/Berlin');await ctx.add_init_script(MOCK);pg=await ctx.new_page()
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        await pg.goto(U);await pg.wait_for_timeout(500)
        v=await pg.evaluate("[APP_VER,typeof APP_VER,BK_VER]");chk(v==['3.39','string',5],f'Version 3.39 (Text), Backup-Format bleibt 5 {v}')

        # ---------- B1: Aktivität ----------
        await put(pg,today={'sl':7,'en':4,'mk':4,'wa':2,'t':1},mod="(st,ago,days)=>{days[dkey(ago(1))].act=[{k:'kampf',min:75,h:5}]}")
        chk(await pg.is_visible('#actAdd'),'B1: „+ Aktivität“ auf der Startseite')
        a=await pg.inner_text('#ampAct') if await pg.query_selector('#ampAct') else ''
        chk('Gestern Kampfsport 75 min' in a and 'Muskelkater 4' in a and 'leichtere Einheit' in a,f'B1: Ampel-Hinweis „gestern Kampfsport, Kater 4“ {a}')
        col=await pg.evaluate("ampToday().l");chk(col=='y','B1: Ampel-Farbe bleibt aus Schlaf/Energie/Kater (Kater 4 = gelb), Aktivität nur Hinweis')
        await pg.click('#actAdd');await pg.click('[data-actk="kampf"]');mn=await pg.inner_text('#actMin');await pg.click('#actSave');await pg.wait_for_timeout(200)
        r=await pg.evaluate("S.daily.days[todayKey()].act")
        chk(r==[{'k':'kampf','min':75,'h':5}] and '75' in mn,f'B1: 3 Taps speichern Kampfsport mit Dauer/Härte vom letzten Mal {r}')
        chk('Kampfsport 75 min' in await pg.inner_text('#actCard'),'B1: Eintrag auf der Startseite sichtbar')
        await pg.click('#actAdd');await pg.click('[data-actday]:nth-child(2)');await pg.click('[data-actk="lauf"]');await pg.click('[data-actmin="1"]');await pg.click('[data-acth="2"]');await pg.click('#actSave');await pg.wait_for_timeout(200)
        r=await pg.evaluate("[S.daily.days[dkShift(todayKey(),-1)].act,todayKey()]")
        chk(r[0][-1]=={'k':'lauf','min':45,'h':2},f'B1: „Gestern“, Laufen 30 + 15 min, Härte 2 {r[0]}')
        await pg.click('[data-actdel="0"]');await pg.click('#cOk');await pg.wait_for_timeout(150)
        chk(await pg.evaluate("!S.daily.days[todayKey()].act"),'B1: Löschen (mit Rückfrage)')
        r=await pg.evaluate("""()=>{const d=dlyNorm({v:1,days:{'2026-03-01':{act:[{k:'kampf',min:90,h:4},{k:'x',min:9,h:1},{k:'lauf',min:3,h:2},{k:'yoga',min:60,h:9},'q',{k:'sonst',min:45.5,h:3}],note:'  a\\nb  '}}}).days;const e=dlyNorm(dlyNorm({days:d}));return[d,e.days]}""")
        chk(r[0]=={'2026-03-01':{'act':[{'k':'kampf','min':90,'h':4}],'note':'a b'}} and r[0]==r[1],f'B1/B4: dlyNorm filtert kaputte Aktivitäten/Notizen, idempotent {r[0]}')
        # Alltag-Zeile + Zusammenhang
        await put(pg,mod="(st,ago,days)=>{for(let i=2;i<=18;i+=2){days[dkey(ago(i))].act=[{k:i%4?'kampf':'lauf',min:60,h:4}];days[dkey(ago(i-1))].mk=4}}")
        await pg.evaluate("()=>{go('hist');HSUB='alltag';renderHist()}");await pg.wait_for_timeout(300)
        r=await pg.evaluate("()=>{const rows=[...document.querySelectorAll('#dGridCard .dgr')].map(x=>x.querySelector('.dgl').textContent);const ak=[...document.querySelectorAll('#dGridCard .dgr')].find(x=>x.querySelector('.dgl').textContent==='Aktiv');return{rows,a:ak?ak.querySelectorAll('.dc.a').length:0,ins:document.querySelector('[data-ins=act]')?.textContent||''}}")
        chk('Aktiv' in r['rows'] and r['a']==9,f'B1: eigene Zeile „Aktiv“ im Alltag-Raster (9 harte Tage) {r["rows"]} {r["a"]}')
        chk('Muskelkater' in r['ins'] and 'n = ' in r['ins'],f'B1: Zusammenhang Aktivität → Kater/Energie am nächsten Morgen {r["ins"][:120]}')

        # ---------- B4: Notizen ----------
        await put(pg)
        await pg.evaluate("()=>{delete S.daily.days[todayKey()];DLY_DRAFT=null;go('home')}");await pg.wait_for_timeout(200)
        await pg.click('#dMore summary');await pg.click('#dNoteOn');await pg.fill('#dNote','Schulter zwickt, Arzttermin 3.1.');await pg.click('[data-den="3"]');await pg.click('[data-dmk="2"]');await pg.click('#dSave');await pg.wait_for_timeout(200)
        chk(await pg.evaluate("S.daily.days[todayKey()].note")=='Schulter zwickt, Arzttermin 3.1.','B4: Notiz zum Tag im Morgen-Check gespeichert')
        await pg.evaluate("()=>{startSession('A');const ss=S.session;ss.phase='work';if(ss.wu)ss.wu.skip=true;save();renderTrain()}");await pg.wait_for_timeout(300)
        await pg.click('#doneSet');await pg.wait_for_timeout(150);await pg.evaluate("endRest()");await pg.wait_for_timeout(100);await pg.click('#doneSet');await pg.wait_for_timeout(150)
        await pg.evaluate("()=>{const ss=S.session;ss.restEnd=Date.now()-1;endRest();ss.phase='done';save();renderTrain()}");await pg.wait_for_timeout(300)
        await pg.fill('#sNote','Neues Band probiert');await pg.click('#saveS');await pg.wait_for_timeout(300)
        h=await pg.evaluate("S.history[S.history.length-1]")
        chk(h.get('note')=='Neues Band probiert','B4: Notiz zum Training auf dem Fertig-Bildschirm gespeichert')
        s0=h['log'][0]
        chk(all(isinstance(s.get('at'),(int,float)) for s in s0['sets']) and isinstance(s0['sets'][1].get('rp'),(int,float)) and s0.get('z') and len(s0['z'])==2,f'B2: Satz-Zeitpunkt, tatsächliche Pause und Ziel im Verlauf {s0}')
        await pg.evaluate("openHist(S.history.length-1)");await pg.wait_for_timeout(200)
        chk(await pg.input_value('#hNote')=='Neues Band probiert','B4: Notiz im Verlauf sichtbar')
        await pg.fill('#hNote','Neues Band probiert (grün)');await pg.evaluate("closeSheet()")
        chk(await pg.evaluate("S.history[S.history.length-1].note")=='Neues Band probiert (grün)','B4: Notiz im Verlauf bearbeitbar')
        await pg.evaluate("()=>{go('hist');HSUB='alltag';renderHist()}");await pg.wait_for_timeout(300)
        t=await pg.inner_text('#dNotesCard');chk('Schulter zwickt' in t and 'grün' in t,'B4: Notizen (Tag + Training) im Alltag')

        # ---------- B2: Export ----------
        await put(pg,mod="""(st,ago,days)=>{const t0=new Date(dT(dkey(ago(3)))+7*36e5).getTime();days[dkey(ago(3))].note='Kopfweh, ja "gut", aber';days[dkey(ago(3))].act=[{k:'yoga',min:60,h:2}];
          st.history.push({date:new Date(t0+3600e3).toISOString(),plan:'A',day:'A',week:1,dur:3600,unit:true,note:'Test, Komma',warmup:[{ex:'bench',sets:[{w:20,r:8},{w:40,r:5}]}],
            log:[{ex:'bench',eff:'ok',z:[6,8],sets:[{w:60,r:8,done:true,at:t0+600e3},{w:60,r:7,done:true,at:t0+780e3,rp:150},{w:60,r:5,done:true,at:t0+960e3,rp:120}]},
                 {ex:'pullup',z:[6,10],sets:[{w:0,r:10,done:true,at:t0+1200e3,rp:90}]},{ex:'plank',sets:[{w:0,r:45,done:true}]}]});
          st.yoga={log:[{date:ago(2).toISOString(),kind:'plan',week:1,dur:1200,n:8}]};st.fight={v:1,log:[{date:ago(5).toISOString(),dur:1800,focus:'boxen',stage:1,quick:false,partner:false,rounds:3,n:5,of:5}],high:false,day:5};
          st.hang={v:1,tests:[{d:dkey(ago(4)),s:35}],pauses:[{d:dkey(ago(6)),n:3}],base:null}}""")
        r=await pg.evaluate("""()=>{const d=expData('4w');const j=expFile('4w','json'),c=expFile('4w','csv'),s=expFile('4w','csvs');const t=d.trainings.find(x=>x.notiz);
          const rows=s.text.replace(/^\\ufeff/,'').split('\\r\\n').filter(Boolean);const head=rows[0].split(',');
          const parse=l=>{const o=[];let cur='',q=false;for(let i=0;i<l.length;i++){const ch=l[i];if(q){if(ch=='"'&&l[i+1]=='"'){cur+='"';i++}else if(ch=='"')q=false;else cur+=ch}else if(ch=='"')q=true;else if(ch==','){o.push(cur);cur=''}else cur+=ch}o.push(cur);return o};
          const R=rows.slice(1).map(parse);const vi=head.indexOf('Volumen (kg)'),ai=head.indexOf('Art');
          const nSets=d.trainings.reduce((a,x)=>a+x.saetze+(x.aufwaermsaetze||[]).reduce((b,w)=>b+w.saetze.length,0),0);
          const vol=R.filter(r=>r[ai]==='Arbeit').reduce((a,r)=>a+(+r[vi]||0),0),volJ=d.trainings.reduce((a,x)=>a+x.volumenKg,0);
          const dc=c.text.replace(/^\\ufeff/,'').split('\\r\\n').filter(Boolean);const dh=parse(dc[0]);const day=dc.map(parse).find(x=>x[0]===t.datum);
          return{f:d.format,keys:['yoga','kampf','hang','aktivitaeten','e1rmProWoche','saetzeProMuskelUndWoche'].map(k=>k in d),t:{notiz:t.notiz,zeit:t.zeit,u:t.uebungen[0]},n:[R.length,nSets],cols:R.every(r=>r.length===head.length),
            vol:[Math.round(vol*100)/100,Math.round(volJ*100)/100],head,yoga:d.yoga,kampf:d.kampf,hang:d.hang,akt:d.aktivitaeten,rm:d.e1rmProWoche,mg:d.saetzeProMuskelUndWoche.slice(-1)[0],
            names:[j.name,s.name,s.mime],dh:dh.slice(-9),dayNote:day[dh.indexOf('Notiz Training')],tagNote:d.tage.find(x=>x.notiz),row:R.find(r=>r[head.indexOf('Key')]==='bench'&&r[ai]==='Arbeit'&&r[head.indexOf('Satz')]==='2')}}""")
        chk(r['f']==2 and all(r['keys']),f'B2: JSON format 2 mit yoga/kampf/hang/aktivitaeten/e1rm/saetzeProMuskel {r["keys"]}')
        u=r['t']['u'];s2=u['saetze'][1]
        chk(r['t']['notiz']=='Test, Komma' and re.match(r'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d\d:\d\d$',r['t']['zeit']),f'B2: Training mit Notiz, Ortszeit mit Offset {r["t"]["zeit"]}')
        chk(u['zielVon']==6 and u['zielBis']==8 and u['muskelgruppe']=='brust' and s2['imZiel'] is True and s2['oben'] is False and s2['pauseSek']==150 and s2['abstandVorherSek']==180 and re.match(r'^\d\d:\d\d:\d\d$',s2['uhrzeit']) and u['saetze'][2]['imZiel'] is False,f'B2: Ziel, im Ziel, Pause, Abstand, Satz-Uhrzeit {s2}')
        chk(r['n'][0]==r['n'][1] and r['cols'],f'B2: CSV pro Satz = alle Arbeits- und Aufwärmsätze der JSON, gleiche Spaltenzahl {r["n"]}')
        chk(abs(r['vol'][0]-r['vol'][1])<0.05,f'B2: Volumen CSV pro Satz = JSON {r["vol"]}')
        chk(r['row'] and r['row'][r['head'].index('Pause (s)')]=='150' and r['row'][r['head'].index('Im Ziel')]=='ja' and r['row'][r['head'].index('Notiz Training')]=='Test, Komma',f'B2: Satzzeile mit Pause, im Ziel, Notiz (Komma korrekt maskiert) {r["row"]}')
        chk(r['names'][0].startswith('homegym-verlauf-') and r['names'][1].startswith('homegym-verlauf-saetze-') and r['names'][2]=='text/csv',f'B2: Dateinamen {r["names"]}')
        chk(len(r['yoga'])==1 and r['yoga'][0]['dauerMin']==20 and len(r['kampf'])==1 and r['kampf'][0]['schwerpunkt']=='boxen' and r['hang']['tests'][0]['sek']==35 and r['hang']['pausen'][0]['saetze']==3,f'B2: Yoga-, Kampf- und Hang-Einheiten {r["yoga"]} {r["kampf"]} {r["hang"]}')
        chk(any(a['art']=='yoga' and a['haerte']==2 for a in r['akt']) and r['tagNote'] and r['tagNote']['aktivitaeten'][0]['dauerMin']==60,'B2: Aktivitäten und Tagesnotiz in der JSON')
        chk(any(x['uebung']=='bench' and abs(x['kg']-76)<.1 for x in r['rm']),f'B2: geschätztes 1RM Bankdrücken je Woche (60×8 → 76) {r["rm"]}')
        chk(r['dh']==['Aktivitäten','Aktivität (min)','Yoga App (min)','Kampf App (min)','Hang-Test (s)','Notiz Tag','Notiz Training','Zeitwahl (min)','Häkchen'] and r['dayNote']=='Test, Komma',f'B2: Tages-CSV mit neuen Spalten am Ende {r["dh"]}')
        chk(isinstance(r['mg'],dict) and 'gruppen' in r['mg'] and 'brust' in r['mg']['gruppen'],'B2/B6: Sätze pro Muskel und Woche im Export')
        await pg.evaluate("()=>{EXP.fmt='csvs';openExport()}");await pg.wait_for_timeout(150)
        chk('CSV · pro Satz' in await pg.text_content('#sheet') and 'saetze' in await pg.text_content('#expInfo'),'B2: Format „CSV · pro Satz“ im Export-Blatt');await pg.evaluate("closeSheet()")

        # ---------- B6: Zielband ----------
        await put(pg,mod="""(st,ago)=>{const W=d=>{const ws=weekStart(new Date()).getTime();return new Date(wkShift(ws,-d)+(2*864e5)+19*36e5).toISOString()};
          const S5=(w,r)=>Array.from({length:5},()=>({w,r,done:true}));
          st.history.push({date:W(0),plan:'B',day:'B',week:1,dur:3000,unit:true,log:[{ex:'pullup',sets:S5(0,8)},{ex:'bench',sets:S5(60,8).slice(0,4)},{ex:'deadhang',sets:S5(0,30).slice(0,3)},{ex:'ohp',sets:S5(30,8).slice(0,2)}]});
          st.history.push({date:W(1),plan:'A',day:'A',week:4,dur:3000,unit:true,deload:true,log:[{ex:'bench',sets:S5(36,8)},{ex:'incline',own4:1,sets:S5(15,10).slice(0,3)}]});
          for(const d of[2,3])st.history.push({date:W(d),plan:'A',day:'A',week:2,dur:3000,unit:true,log:[{ex:'bench',sets:S5(60,8)},{ex:'pullup',sets:S5(0,8).slice(0,3)},{ex:'curl',sets:S5(12,10).slice(0,2)}]})}""")
        r=await pg.evaluate("()=>{const W=mgBandWeeks(null,null,4);return{w:W.map(x=>({l:x.light,n:x.n,g:x.g})),low:mgBandLow().map(x=>[x.k,x.v])}}")
        g0=r['w'][3]['g'];g1=r['w'][2]
        chk(g0.get('ruecken')==5 and g0.get('brust')==4 and g0.get('schulter')==2 and abs(g0.get('bizeps',0)-2.5)<1e-9 and abs(g0.get('trizeps',0)-3)<1e-9,f'B6: Klimmzüge ohne Zusatzgewicht zählen voll, Bizeps/Trizeps je ½, Hängen nicht {g0}')
        chk(g1['l'] is True and g1['g'].get('brust',0)==3 and 'trizeps' in g1['g'],f'B6: leichte Woche – 60 %-Sätze zählen nicht, own4-Schrägbank schon, Woche als leicht markiert {g1}')
        lk=dict(r['low'])
        chk(lk.get('bizeps')==[3.5,3.5] and lk.get('brust')==[5,5] and lk.get('ruecken')==[3,3],f'B6: Hinweis nach 2 normalen Wochen unter 8 (leichte Woche übersprungen) {r["low"]}')
        await pg.evaluate("()=>{go('hist');HSUB='muskeln';renderHist()}");await pg.wait_for_timeout(300)
        t=await pg.inner_text('#mgBand');chk('8–12' in t and 'Bizeps (3,5 / 3,5)' in t and 'Oberarme' in t,f'B6: Karte „Zielband 8–12“ mit Hinweis {t[:200]}')
        chk(await pg.query_selector('#mgNow') is not None and '10–20' in await pg.text_content('#mgNow'),'B6: bisherige Muskel-Übersicht bleibt')

        # ---------- B8: Morgen-Erinnerung ----------
        await put(pg)
        r=await pg.evaluate("()=>{const p=remPayload();return{m:p.mrem,c:dlyCfg(),last:window.__rem[window.__rem.length-1]}}")
        chk(r['m']=={'on':True,'h':6,'m':0,'title':'Morgen-Check (20 s)','text':r['m']['text']} and r['c']['mrem'] is True and r['c']['mremT']=='06:00' and r['last'] and 'mrem' in r['last'],f'B8: Standard an, 06:00, an Android übergeben {r["m"]}')
        await pg.evaluate("()=>{delete S.daily.days[todayKey()];DLY_DRAFT=null;go('home')}");await pg.wait_for_timeout(150)
        await pg.click('[data-den="4"]');await pg.click('[data-dmk="1"]');await pg.click('#dSave');await pg.wait_for_timeout(150)
        chk(await pg.evaluate("window.__rem[window.__rem.length-1].checkDay===todayKey()"),'B8: Check erledigt → checkDay an Android (heute keine Morgen-Mitteilung)')
        await pg.evaluate("()=>{go('set');setOpenAll()}");await pg.wait_for_timeout(200);await pg.click('[data-mrem="0"]');await pg.wait_for_timeout(150)
        chk(await pg.evaluate("[dlyCfg().mrem,window.__rem[window.__rem.length-1].mrem.on]")==[False,False],'B8: abschaltbar in den Einstellungen')
        chk(await pg.evaluate("dlyNorm({cfg:{mrem:'ja',mremT:'25:00'}}).cfg.mremT+'|'+dlyNorm({cfg:{mrem:'ja'}}).cfg.mrem")=='06:00|true','B8: kaputte Werte → Standard')
        J=lambda f:open(_os.path.join(_REPO,'java','de','joschy','homegym',f),encoding='utf-8').read()
        rm,br,bd,ma=J('Reminder.java'),J('BootReceiver.java'),J('Bridge.java'),J('MainActivity.java')
        chk('ACT_M = "de.joschy.homegym.REMIND_M"' in rm and 'REQ_M = 49' in rm and 'NID_M = 4712' in rm and 'CH_M = "morgencheck"' in rm and 'am.cancel(p);' in rm,'B8 nativ: eigener Alarm (Aktion, Request-Code, ID, Kanal), vor dem Setzen gelöscht')
        chk('else return; // whitelist' in rm and 'contains("mremOn")' in rm and 'putInt("mremH", 6).putInt("mremM", 0)' in rm and 'mremDone' in rm and 'Reminder.ensureDefaults(c)' in br,'B8 nativ: Whitelist, Standardwerte 06:00 (auch nach Update), heute schon erledigt → keine Mitteilung')
        man=open(_os.path.join(_REPO,'android','AndroidManifest.xml'),encoding='utf-8').read()
        chk(man.count('uses-permission')==12 and 'INTERNET' not in man,'Nativ: keine neuen Berechtigungen, kein Netzwerk')

        # ---------- B9: Lauter-Taste ----------
        await put(pg)
        await pg.evaluate("()=>{window.__vk=[];go('home')}")
        chk(await pg.evaluate("volArmed()") is False,'B9: außerhalb des Trainings nicht scharf')
        await pg.evaluate("()=>{startSession('A');const ss=S.session;ss.phase='work';if(ss.wu)ss.wu.skip=true;save();openTrain()}");await pg.wait_for_timeout(300)
        chk(await pg.evaluate("[volArmed(),window.__vk[window.__vk.length-1]]")==[True,True],'B9: Satz-Bildschirm → scharf, an Android gemeldet')
        r=await pg.evaluate("()=>{const ok=hgVolKey('up');return[ok,S.session.log[0].sets[0].done,!document.querySelector('#rest').hidden,volArmed(),window.__vk[window.__vk.length-1],document.querySelector('#toast').textContent]}")
        chk(r[0] is True and r[1] is True and r[2] and r[3] is False and r[4] is False and 'Satz erledigt' in r[5],f'B9: Lauter = Satz erledigt, Meldung, in der Pause nicht mehr scharf {r}')
        chk(await pg.evaluate("[hgVolKey('up'),S.session.log[0].sets[1].done]")==[False,False],'B9: in der Pause regelt die Taste die Lautstärke (nicht verbraucht)')
        await pg.evaluate("endRest()");await pg.wait_for_timeout(150)
        chk(await pg.evaluate("[hgVolKey('down'),S.session.log[0].sets[1].done]")==[False,False],'B9: Leiser-Taste nie belegt')
        await pg.evaluate("openExSheet(curItem().ex)");await pg.wait_for_timeout(100);chk(await pg.evaluate("volArmed()") is False,'B9: Blatt offen → nicht scharf');await pg.evaluate("closeSheet()")
        await pg.evaluate("()=>{const ss=S.session;const lg=ss.log[0];lg.sets.forEach((s,i)=>{if(i<lg.sets.length-1)s.done=true});ss.si=lg.sets.length-1;save();renderTrain()}");await pg.wait_for_timeout(200)
        r=await pg.evaluate("()=>{const ok=hgVolKey('up');return[ok,S.session.log[0].eff,S.session.log[0].sets.every(s=>s.done)]}")
        chk(r==[True,'ok',True],f'B9: letzter Satz: Lauter = „Passend“ {r}')
        await pg.evaluate("()=>{endRest();S.settings.volKey=false;save();renderTrain()}");await pg.wait_for_timeout(150)
        chk(await pg.evaluate("[volArmed(),hgVolKey('up')]")==[False,False],'B9: in den Einstellungen abschaltbar')
        await pg.evaluate("()=>{S.settings.volKey=true;S.session=null;save();closeTrain();go('set');setOpenAll()}");await pg.wait_for_timeout(200)
        t=await pg.inner_text('#volKeyField');chk('Passend' in t and 'Leiser' in t,'B9: Belegung in den Einstellungen erklärt')
        chk('KEYCODE_VOLUME_UP' in ma and 'KEYCODE_VOLUME_DOWN' not in ma and 'getRepeatCount() == 0' in ma and 'volumeUp()' in ma and 'ADJUST_RAISE' in ma and 'setVolKey' in bd and 'volKey = false;' in ma,'B9 nativ: nur Lauter-Taste, eine Aktion je Druck, sonst Lautstärke wie gewohnt')

        # ---------- letzter Satz: Ziel sichtbar (360×640) ----------
        await put(pg)
        await pg.evaluate("()=>{startSession('A');const ss=S.session;ss.phase='work';if(ss.wu)ss.wu.skip=true;const lg=ss.log[0];lg.sets.forEach((s,i)=>{if(i<lg.sets.length-1)s.done=true});ss.si=lg.sets.length-1;save();openTrain()}");await pg.wait_for_timeout(300)
        r=await pg.evaluate("()=>{const h=document.querySelector('#effHead');const b=h.getBoundingClientRect();const ft=document.querySelector('#ftimer');const lim=ft&&!ft.hidden?ft.getBoundingClientRect().top:innerHeight;return{t:h.textContent,lbl:repLabel(curItem()),vis:b.top>0&&b.bottom<=lim,fs:parseFloat(getComputedStyle(h).fontSize),btn:[...document.querySelectorAll('[data-effdone]')].every(x=>{const q=x.getBoundingClientRect();return q.bottom<=lim+.5&&q.height>=48})}}")
        chk(r['t']==f"Letzter Satz – Ziel {r['lbl']} – wie war's?" and r['vis'] and r['fs']>=12 and r['btn'],f'Letzter Satz: Ziel in der Überschrift, sichtbar bei 360×640 {r}')
        await pg.evaluate("()=>{S.session=null;save();closeTrain()}")

        # ---------- Mindestschrift neue Elemente ----------
        await put(pg,mod="(st,ago,days)=>{days[dkey(ago(2))].note='x';days[dkey(ago(2))].act=[{k:'kampf',min:90,h:4}]}",today={'sl':7,'en':4,'mk':2,'wa':2,'t':1,'act':[{'k':'lauf','min':30,'h':3}]})
        SM="()=>{const o=[];for(const el of document.querySelectorAll(SEL)){for(const x of [el,...el.querySelectorAll('*')]){if(![...x.childNodes].some(n=>n.nodeType===3&&n.textContent.trim()))continue;const f=parseFloat(getComputedStyle(x).fontSize);if(f<12)o.push(x.className+':'+f)}}return o}"
        sm=await pg.evaluate(SM.replace('SEL',"'#actCard,#ampBox'"))
        await pg.click('#actAdd');await pg.click('[data-actk="yoga"]');sm+=await pg.evaluate(SM.replace('SEL',"'#sheet'"));await pg.evaluate("closeSheet()")
        await pg.evaluate("()=>{go('hist');HSUB='alltag';renderHist()}");await pg.wait_for_timeout(200);sm+=await pg.evaluate(SM.replace('SEL',"'#dGridCard,#dNotesCard'"))
        await pg.evaluate("()=>{HSUB='muskeln';renderHist()}");await pg.wait_for_timeout(200);sm+=await pg.evaluate(SM.replace('SEL',"'#mgBand'"))
        await pg.evaluate("()=>{go('set');setOpenAll()}");await pg.wait_for_timeout(200);sm+=await pg.evaluate(SM.replace('SEL',"'#mremField,#volKeyField'"))
        chk(not sm,f'Keine Schrift unter 12 px in den neuen Bereichen {sm[:5]}')

        # ---------- Backup ----------
        r=await pg.evaluate("""()=>{const old={app:'homegym',kind:'backup',v:5,appVer:'3.25',state:{history:[{date:new Date().toISOString(),plan:'A',week:1,dur:60,log:[{ex:'bench',sets:[{w:60,r:8,done:true}]}]}],settings:{},body:[],daily:{v:1,cfg:{rem:true,remT:'21:45',ampRef:'own'},days:{'2026-12-01':{sl:7,en:3,mk:2}}}}};
          const a=parseBackup(JSON.stringify(old)).st;
          const bad=JSON.parse(JSON.stringify(old));bad.state.history[0].note=5;bad.state.history[0].log[0].z=[9,3];bad.state.history[0].log[0].sets[0].at='x';bad.state.history[0].log[0].sets[0].rp=-1;bad.state.settings.volKey='ja';bad.state.daily.days['2026-12-01'].act=[{k:'kampf',min:90,h:7}];bad.state.daily.days['2026-12-01'].note=['x'];
          const b=parseBackup(JSON.stringify(bad)).st;const s0=b.history[0];
          const good=JSON.parse(backupText());const c=parseBackup(JSON.stringify(good)).st;const c2=sanitize3(JSON.parse(JSON.stringify(c)));
          return{a:[a.daily.cfg.mrem,a.daily.cfg.mremT,a.history.length],b:['note' in s0,'z' in s0.log[0],'at' in s0.log[0].sets[0],'rp' in s0.log[0].sets[0],'volKey' in b.settings,!!b.daily.days['2026-12-01'].act,'note' in b.daily.days['2026-12-01']],idem:JSON.stringify(c)===JSON.stringify(c2),bk:good}}""")
        chk(r['a']==[True,'06:00',1],f'Backup: 3.25-Backup lädt, neue Felder mit Standardwerten {r["a"]}')
        chk(r['b']==[False]*7,f'Backup: kaputte neue Felder werden entfernt, Rest bleibt {r["b"]}')
        chk(r['idem'],'Backup: Sanitizing idempotent')
        # 3.25 liest ein 3.26-Backup (mit Notizen, Aktivitäten, Zeitstempeln) ohne Absturz
        bk=r['bk'];st=bk['state'];st['history']=[{'date':'2026-12-18T19:00:00.000Z','plan':'A','week':1,'dur':3000,'note':'Notiz','log':[{'ex':'bench','z':[6,8],'eff':'ok','sets':[{'w':60,'r':8,'done':True,'at':1797700000000,'rp':120}]}]}]
        st['daily']['days']['2026-12-18']={'sl':7,'en':3,'mk':2,'act':[{'k':'kampf','min':90,'h':4}],'note':'Tag'};st['daily']['cfg']['mrem']=True;st['daily']['cfg']['mremT']='06:00';st['settings']['volKey']=True
        p2=await ctx.new_page();e2=[];p2.on('pageerror',lambda e:e2.append(str(e)))
        await p2.goto('http://127.0.0.1:8862/index.html?nosplash=1');await p2.wait_for_timeout(500)
        o=await p2.evaluate("(t)=>{try{const r=parseBackup(t);return{ok:true,ver:APP_VER,n:r.n,d:r.st.daily.days['2026-12-18']}}catch(e){return{ok:false,e:String(e)}}}",json.dumps(bk))
        if o.get('ok'):
            async with p2.expect_navigation():await p2.evaluate("(t)=>applyBackup(parseBackup(t).st)",json.dumps(bk))
            await p2.wait_for_timeout(600);o['home']=await p2.evaluate("!!document.querySelector('#nextCard')&&S.history.length")
        chk(o.get('ok') and o.get('ver')=='3.25' and o.get('n')==1 and o.get('home')==1 and not e2,f'Backup: 3.25 liest ein 3.27-Backup ohne Absturz {o} {e2[:2]}')
        await p2.close()

        src=open(_os.path.join(_OUTDIR,'index.html'),encoding='utf-8').read()
        chk('@ Joschy' in rm and '@ Joschy' in bd and '@ Joschy' in ma and 'Homegym · Version ${APP_VER} · @ Joschy' in src,'Vermerk „@ Joschy“')
        chk(not errs,'keine JS-Fehler '+str(errs[:3]))
        await b.close()
    srv.terminate();srv2.terminate()
    print('FAILS:',len(fails))
    if fails:
        for f in fails:print('  -',f)
        sys.exit(1)
    print('ALL OK')
asyncio.run(main())
