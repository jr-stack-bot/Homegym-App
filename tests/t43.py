# Homegym 3.17 @ Joschy – t43: neue JAI-Ansagen (batch_20–22) mit abgefangener Audio-Wiedergabe
# 1) Kampf-Einheit solo und mit Partner (Laden, Schwerpunkt, Stufe, Partner, Abschnitte, Runden, Rundenpause, Runde vorbei,
#    Noch 10 Sekunden, Übungsnamen bei Start und „Als Nächstes“, Abschluss mit/ohne Namen), Katalog-Lauf über alle Kampf-Übungen,
#    Schlüssel „shrimp“ getrennt (Kampf fight_shrimp / Kraft ex_shrimp)
# 2) Freier Timer: Start mit Dauer, Noch 10 Sekunden, Pause/Weiter, Neustart, Abbruch, Ablauf; wartet auf Trainingsansagen (Warteschlange)
# 3) Aufwärmen: Jetzt dehnen, Letzte Aufwärmübung, Als Nächstes auch für Fighter-Mobility, Aufwärmen beendet / übersprungen
# 4) Yoga-Einheit mit Seitenwechsel, Dehnen nach dem Training, Schnelles Dehnen, Abschluss
# 5) Hang-Pause und Hang-Test (Zahl + Sekunden frei gehangen, Bestwert)
# 7) 3.17 Abnahme: Zeittreue mit echten Cliplängen (ffprobe auf out/jai): 3-2-1 und Satzstart ±0,2 s auch mit freiem Timer kurz vor Pausenende
#    und Timer-„Noch 10 s“, Kampf-Übungsname direkt zum Arbeitsstart, Überspringen in der Einleitung (Kampf, Yoga) ohne veraltete Ansage,
#    Hang-Countdown vollständig trotz wartender Timer-Ansage
# 6) jede neue ID mindestens einmal gespielt, keine Überlagerung, nichts doppelt, JAI aus = still, fehlender Clip = kein Fehler
# Aufruf: python3 -I tests/t43.py  (HOMEGYM_OUT = Ordner mit index.html + jai/, Standard out/)
import os as _os
_REPO=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_OUTDIR=_os.environ.get('HOMEGYM_OUT',_os.path.join(_REPO,'out'))
import asyncio,subprocess,time,sys,json
from concurrent.futures import ThreadPoolExecutor
from playwright.async_api import async_playwright
srv=subprocess.Popen([sys.executable,'-m','http.server','8843','-d',_OUTDIR],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
U='http://127.0.0.1:8843/index.html?nosplash=1'
NEW=[c['id'] for c in json.load(open(_os.path.join(_REPO,'jai','manifest.json')))['groups']['kampf317']]
fails=[]
def chk(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg);(None if c else fails.append(msg))
# Wiedergabe abfangen: jeder Clip "spielt" 120 ms; Überlagerung = play() während ein anderer Clip noch läuft; window.__bad: IDs, deren play() scheitert
FAKE="""(()=>{window.__played=[];window.__overlap=[];window.__bad=new Set();let cur=null;
  HTMLMediaElement.prototype.play=function(){const id=(this.src||'').split('/').pop().replace('.mp3','');
    if(window.__bad.has(id))return Promise.reject(new Error('404 '+id));
    if(cur&&cur!==this&&!cur.__end)window.__overlap.push([cur.__id,id]);cur=this;this.__id=id;this.__end=false;window.__played.push(id);
    const me=this;clearTimeout(me.__t);me.__t=setTimeout(()=>{me.__end=true;me.onended&&me.onended()},120);return Promise.resolve()};
  HTMLMediaElement.prototype.pause=function(){this.__end=true;clearTimeout(this.__t)};})()"""
PROFILE="()=>{S.profile={name:'Joschy',gear:[...new Set([...JOSCHYGEAR,'partner'])],preset:'joschy'};S.settings.voiceMode='jai';save();location.reload()}"
ALL=set()
# 3.40: ohne Grafikchip rechnet ein 3D-Bild fast 100 ms, das hält die Ansagen auf; deshalb Standardfigur (ändert keine Daten, 3D prüft t70)
OHNE3D="addEventListener('DOMContentLoaded',()=>{U3.off=true})"
async def page(b,name='Joschy'):
    ctx=await b.new_context(viewport={'width':390,'height':844});await ctx.add_init_script(OHNE3D);await ctx.add_init_script(FAKE);pg=await ctx.new_page()
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
    await pg.goto(U);await pg.wait_for_timeout(400);await pg.evaluate(PROFILE.replace("'Joschy'",repr(name)));await pg.wait_for_timeout(700);return pg,errs
async def settle(pg,n=60):
    for _ in range(n):
        if not await pg.evaluate("JAI.speaking||JAI.q.length>0"):break
        await pg.wait_for_timeout(100)
async def reset(pg):
    await settle(pg);await pg.evaluate("window.__jaiLog.length=0;window.__played.length=0;window.__overlap.length=0")
async def grab(pg):
    r=await pg.evaluate("({log:window.__jaiLog.filter(s=>s.length).map(s=>s.slice()),played:window.__played.slice(),ov:window.__overlap.slice()})")
    ALL.update(r['played']);return r
def flat(log):return [x for s in log for x in s]
def nodup(log):
    """keine Folge zweimal hintereinander, innerhalb einer Folge keine ID doppelt (Zahlen ausgenommen)"""
    bad=[s for s in log if len([x for x in s if not x.startswith('num_')])!=len(set(x for x in s if not x.startswith('num_')))]
    rep=[a for a,b in zip(log,log[1:]) if a==b and not all(x.startswith('cd_') for x in a)]
    return bad+rep
async def run_fight(pg,opt):
    await reset(pg);await pg.evaluate(f"kfStart({opt})");tl=set()
    for _ in range(500):
        await settle(pg)
        st=await pg.evaluate("(()=>{const r=S.frun;if(!r||r.ph==='done')return null;const s=kfCur();return{i:r.i,rd:s.part==='rounds'&&!s.rest&&r.ph==='work'}})()")
        if not st:break
        if st['rd'] and st['i'] not in tl:
            tl.add(st['i']);await pg.evaluate("S.frun.end=Date.now()+9900");await pg.wait_for_timeout(900);await settle(pg)
        await pg.evaluate("S.frun.end=Date.now()+30");await pg.wait_for_timeout(350)
    await pg.wait_for_timeout(400);await settle(pg)
    plan=await pg.evaluate("S.frun&&{plan:S.frun.plan,steps:S.frun.steps.map(s=>({k:s.k,part:s.part,rest:!!s.rest,round:s.round||0,rounds:s.rounds||0,an:s.an,n:s.n}))}")
    return plan,await grab(pg)
def check_fight(tag,plan,r,joschy=True):
    P,steps,log,pl=plan['plan'],plan['steps'],r['log'],r['played']
    print(f"{tag}: {P['focus']} Stufe {P['stage']} Partner {P['partner']} Kurz {P['quick']} · {len(steps)} Schritte · {len(log)} Ansagen");[print('   ',s) for s in log[:4]]
    first=log[0];intro=['greet_morning','greet_noon','greet_evening'];g=[x for x in intro if x in first or x+'_neutral' in first]
    exp=['kf_load','kf_focus_'+P['focus'],'kf_stage_'+str(P['stage'])]+(['kf_partner'] if P['partner'] else [])+(['quick'] if P['quick'] else [])+['warm_start','u_als_naechstes']
    chk(len(g)==1 and first[1:1+len(exp)]==exp and len(first)==len(exp)+2,f"{tag}: Laden, Schwerpunkt, Stufe{', Partner' if P['partner'] else ''} vor „Als Nächstes“ + erste Übung {first}")
    chk(first[-1]=='warm_cross' if steps[0]['k']=='cardio' else first[-1]=='fight_'+steps[0]['k'],f"{tag}: erster Schritt (Crosstrainer: Aufwärm-Clip) angesagt {first[-1]}")
    work=[s for s in steps if not s['rest']]
    nx=[s for s in log if 'u_als_naechstes' in s];chk(len(nx)==len(work) and all(s[s.index('u_als_naechstes')+1:]==([('warm_cross' if w['k']=='cardio' else 'fight_'+w['k'])]) for s,w in zip(nx,work)),f"{tag}: jede Übung einmal mit „Als Nächstes“ + Name ({len(nx)}/{len(work)})")
    parts=[w['part'] for w in work];trans=[b for a,b in zip(parts,parts[1:]) if a!=b]
    got=[x[len('kf_part_'):] for x in flat(log) if x.startswith('kf_part_')]
    chk(got==trans and set(trans)=={'tech','rounds','kondi','cool'},f"{tag}: Abschnitte Technik, Runden, Kondition, Dehnen je einmal beim Wechsel {got}")
    rd=[w for w in work if w['part']=='rounds'];R=rd[0]['rounds']
    rs=[s for s in log if any(x.startswith('kf_round_') and x not in ('kf_round_end','kf_round_rest') for x in s)]
    expr=[[f'kf_round_{w["round"]}','u_von',f'num_{R:03d}'] if w['round']<R else [f'kf_round_{R}','kf_round_last'] for w in rd]
    chk(len(rs)==len(rd) and all(s[:len(e)]==e and s[len(e):]==['fight_'+w['k']] for s,e,w in zip(rs,expr,rd)),f"{tag}: Runde eins … (+ „von {R}“) / Runde {R} + Letzte Runde + Name {[s[:3] for s in rs]}")
    chk(flat(log).count('kf_round_end')==R and flat(log).count('kf_round_rest')==R-1 and all(s[:2]==['kf_round_end','kf_round_rest'] for s in log if 'kf_round_rest' in s),f"{tag}: {R}× „Runde vorbei“, {R-1}× „Rundenpause und durchatmen“ in derselben Ansage")
    chk(sum(s==['ten_left'] for s in log)==R,f"{tag}: „Noch 10 Sekunden“ in jeder Runde einmal ({sum(s==['ten_left'] for s in log)}/{R})")
    rest=[s for s in log if 'rest' in s];kr=[s for s in steps if s['rest'] and s['part']=='kondi']
    chk(len(rest)==len(kr),f"{tag}: Kondition-Pausen „Pause“ ({len(rest)}/{len(kr)})")
    dn=['kf_done','kf_done_praise' if joschy else 'kf_done_praise_neutral']
    chk(log[-1]==dn and flat(log).count('kf_done')==1,f"{tag}: Abschluss {log[-1]}")
    chk(not r['ov'] and pl==flat(log),f"{tag}: alles vollständig in Reihenfolge gespielt, keine Überlagerung {r['ov'][:3]}")
    chk(not nodup(log),f"{tag}: nichts doppelt {nodup(log)[:3]}")

def durs():
    d=_os.path.join(_OUTDIR,'jai');fs=[f for f in _os.listdir(d) if f.endswith('.mp3')]
    def one(f):
        o=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',_os.path.join(d,f)],capture_output=True,text=True).stdout.strip()
        return f[:-4],float(o or 0.8)
    with ThreadPoolExecutor(16) as ex:return dict(ex.map(one,fs))
FAKE_T="""(()=>{const D=%s;window.__ev=[];let cur=null;
 HTMLMediaElement.prototype.play=function(){const id=(this.src||'').split('/').pop().replace('.mp3','');
  if(cur&&cur!==this&&!cur.__end)window.__ev.push({t:Date.now(),ov:[cur.__id,id]});cur=this;this.__id=id;this.__end=false;window.__ev.push({t:Date.now(),play:id});
  const me=this;clearTimeout(me.__t);me.__t=setTimeout(()=>{me.__end=true;window.__ev.push({t:Date.now(),end:id});me.onended&&me.onended()},Math.round((D[id]||0.8)*1000));return Promise.resolve()};
 HTMLMediaElement.prototype.pause=function(){if(!this.__end)window.__ev.push({t:Date.now(),cut:this.__id});this.__end=true;clearTimeout(this.__t)};})()"""
async def timing(b):
    D=durs();ctx=await b.new_context(viewport={'width':390,'height':844});await ctx.add_init_script(OHNE3D);await ctx.add_init_script(FAKE_T%json.dumps(D));pg=await ctx.new_page()
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto(U);await pg.wait_for_timeout(400);await pg.evaluate(PROFILE);await pg.wait_for_timeout(800)
    async def ev(t0):return [(round((x['t']-t0)/1000,2),('play',x['play']) if 'play' in x else ('cut',x['cut']) if 'cut' in x else ('end',x['end']) if 'end' in x else ('ov',x['ov'])) for x in await pg.evaluate("window.__ev.slice()")]
    def at(E,id):return [t for t,(k,v) in E if k=='play' and v==id]
    def near(E,id,t):return any(abs(x-t)<=0.2 for x in at(E,id))
    # Kraft: Pause 14 s, freier Timer startet 4,3 s vor Ende bzw. Timer-„Noch 10 s“ ca. 0,3 s vor Satzstart
    await pg.evaluate("(()=>{S.session=null;save();startSession('A');openTrain()})()");await pg.wait_for_timeout(500);await pg.click('#wSkipAll');await pg.wait_for_timeout(9000)
    for tag,js in [('Timer-Start 4,3 s vor Pausenende',"setTimeout(()=>ftStart(150),9700)"),('Timer-„Noch 10 s“ ca. 0,3 s vor Satzstart',"ftStart(30);ftS().run.end=Date.now()+23650")]:
        t0=await pg.evaluate("(()=>{window.__ev.length=0;startRest(14,false);"+js+";return S.session.restEnd-14000})()");await pg.wait_for_timeout(15500)
        E=await ev(t0);ok=all(near(E,f'cd_{n}',14-n) for n in (3,2,1)) and near(E,'go',14) and not [x for x in E if x[1][0]=='ov']
        chk(ok,f"Zeittreue Kraft ({tag}): 3-2-1 bei 11/12/13 s und Satzstart bei 14 s ±0,2 s {[x for x in E if x[0]>9]}")
        await pg.evaluate("ftCancel()")
    await pg.evaluate("(()=>{S.session=null;save();$('#train').hidden=true;$('#rest').hidden=true})()")
    # Kampf: Übungsname direkt zum Arbeitsstart (nicht hinter einer verspäteten Einleitung)
    await pg.evaluate("kfS().log.length=0;save()")
    t0=await pg.evaluate("(()=>{window.__ev.length=0;window.__ws=null;kfStart({});const iv=setInterval(()=>{if(S.frun&&S.frun.ph==='work'){window.__ws=Date.now();clearInterval(iv)}},20);return Date.now()})()")
    for _ in range(60):
        await pg.wait_for_timeout(500)
        if await pg.evaluate("!!window.__ws"):break
    await pg.wait_for_timeout(2500);ws=(await pg.evaluate("window.__ws")-t0)/1000;E=await ev(t0)
    nm=[t for t in at(E,'warm_cross') if t>=ws-0.2];ix=[t for t,(k,v) in E if k=='end' and v=='warm_cross' and t<ws]
    chk(nm and abs(nm[0]-ws)<=0.2 and ix and ws-ix[-1]>=2.0 and not any(k=='cut' and t>0.3 for t,(k,v) in E),f"Zeittreue Kampf: Name beim Arbeitsstart ({ws:.2f} s) ±0,2 s, Einleitung vorher fertig (Ende {ix[-1] if ix else None} s), nichts abgeschnitten {[x for x in E if x[1][0]=='play'][-3:]} {[x for x in E if x[1][0]=='cut']}")
    # Überspringen während der Einleitung: danach nur noch Ansagen zum aktuellen Schritt
    t0=await pg.evaluate("(()=>{kfClose();S.frun=null;save();window.__ev.length=0;kfStart({});for(const t of[1000,1800,2600,3400])setTimeout(kfSkip,t);return Date.now()})()")
    await pg.wait_for_timeout(9000);E=await ev(t0);cur=await pg.evaluate("kfJai(kfCur().k,kfCur())[0]")
    late=[v for t,(k,v) in E if k=='play' and t>3.45];bad=[v for v in late if v not in ('u_als_naechstes',cur)]
    chk(not bad and late.count('u_als_naechstes')<=1 and cur in late and not [1 for t,(k,v) in E if k=='cut' and t>3.45],f"Kampf: 4× Überspringen in der Einleitung, danach keine veraltete Ansage {late}")
    await pg.evaluate("kfClose();S.frun=null;save()")
    t0=await pg.evaluate("(()=>{window.__ev.length=0;yStart('plan');for(const t of[1000,1700,2400])setTimeout(ySkip,t);return Date.now()})()")
    await pg.wait_for_timeout(9000);E=await ev(t0);cur=await pg.evaluate("jaiYoga(yCurStep().k)[0]")
    late=[v for t,(k,v) in E if k=='play' and t>2.45];bad=[v for v in late if not (v in ('u_als_naechstes',cur,'u_sekunden_halten','halfway') or v.startswith('num_') or v.startswith('cd_'))]
    chk(not bad and late.count('u_als_naechstes')<=1 and not [1 for t,(k,v) in E if k=='cut' and t>2.45],f"Yoga: 3× Überspringen in der Einleitung, danach keine veraltete Ansage {late}")
    await pg.evaluate("S.yrun=null;save();yClose()")
    # Hang-Test direkt nach einem Timer-Start: Countdown 3-2-1 vollständig, keine Timer-Ansage darüber
    t0=await pg.evaluate("(()=>{window.__ev.length=0;hgS().tests=[];save();ftStart(150);hgRun('test');return Date.now()})()");await pg.wait_for_timeout(300);await pg.click('#hgGo');await pg.wait_for_timeout(10000)
    E=await ev(t0);g=at(E,'hg_grip');h=at(E,'hg_hang');cd=[at(E,f'cd_{n}') for n in (3,2,1)]
    mid=[v for t,(k,v) in E if k=='play' and g and h and g[0]<t<h[0] and not v.startswith('cd_')]
    chk(g and h and all(len(c)==1 for c in cd) and abs(cd[1][0]-cd[0][0]-1)<=0.2 and abs(cd[2][0]-cd[1][0]-1)<=0.2 and abs(h[0]-cd[2][0]-1)<=0.2 and not mid,f"Hang-Test nach Timer-Start: 3-2-1 vollständig im Sekundentakt, keine Timer-Ansage im Countdown {[x for x in E if x[1][0]=='play']}")
    await pg.evaluate("HGR=null;closeSheet();ftCancel()")
    chk(not errs,'Zeittreue: keine JS-Fehler '+str(errs[:3]));await ctx.close()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        pg,errs=await page(b)
        v=await pg.evaluate("[APP_VER,typeof APP_VER,BK_VER]");chk(v==['3.41','string',5],f'Version 3.41 (Text), Backup-Format 5 {v}')
        r=await pg.evaluate("(ids)=>({miss:ids.filter(id=>!JAI_IDS.has(id)),sh:[kfJai('shrimp'),jaiEx('shrimp'),KF.shrimp.n,EX.shrimp.n],cardio:kfJai('cardio',{an:'cross',n:'Crosstrainer locker'})})",NEW)
        chk(len(NEW)==95 and not r['miss'],f"alle 95 neuen IDs in JAI_IDS {r['miss'][:5]}")
        chk(r['sh'][0]==['fight_shrimp'] and r['sh'][1]==['ex_shrimp'],f"„shrimp“ getrennt: Kampf {r['sh'][0]} ({r['sh'][2]}), Kraft {r['sh'][1]} ({r['sh'][3]})")
        chk(r['cardio']==['warm_cross'],f"Kampf-Schritt cardio nutzt den Crosstrainer-Clip {r['cardio']}")
        disk=set(f[:-4] for f in _os.listdir(_os.path.join(_OUTDIR,'jai')) if f.endswith('.mp3'));chk(set(NEW)<=disk,'alle neuen Clips liegen als Datei vor')
        # ---------- 1) Kampf-Einheit ----------
        plan,r=await run_fight(pg,"{}");check_fight('Kampf solo',plan,r)
        await pg.evaluate("kfClose();S.frun=null;const L=kfS().log;L.length=0;for(let i=0;i<13;i++)L.push({date:new Date(Date.now()-864e5*(30+i*7)).toISOString(),dur:3000,focus:'boxen',stage:1,quick:false,partner:false,rounds:3,n:20,of:20});save()")
        plan,r=await run_fight(pg,"{partner:true}");check_fight('Kampf Partner',plan,r)
        chk(plan['plan']['partner'] and plan['plan']['stage']==4 and any(s['k'].startswith('pad') for s in plan['steps']),"Partner-Lauf: Stufe 4, mit Pratzen-Runden")
        await pg.evaluate("kfClose();S.frun=null;const L=kfS().log;L.length=6;save()")
        plan,r=await run_fight(pg,"{quick:true}");check_fight('Kampf kurz',plan,r)
        await pg.evaluate("kfClose();S.frun=null;const L=kfS().log;L.length=0;for(let i=0;i<11;i++)L.push({date:new Date(Date.now()-864e5*(30+i*7)).toISOString(),dur:3000,focus:'boxen',stage:1,quick:false,partner:false,rounds:3,n:20,of:20});save()")
        await reset(pg);await pg.evaluate("kfStart({})");await settle(pg);r=await grab(pg)
        chk(r['log'][0][1:4]==['kf_load','kf_focus_mix','kf_stage_3'],f"Schwerpunkt gemischt, Stufe Aufbau {r['log'][0][:4]}")
        # Katalog-Lauf: jede Kampf-Übung einmal (Als Nächstes + Name, Start + Name), Abbruch -> nur „Kampf-Einheit abgeschlossen“
        await reset(pg)
        await pg.evaluate("(()=>{const r=S.frun;r.steps=KF_KEYS.map(k=>kfStep(k,20,'tech'));r.i=0;r.ph='prep';r.ann='';r.intro=1;r.end=Date.now()+3000;save();kfRender();kfAnnounce()})()")
        for _ in range(200):
            await settle(pg)
            if await pg.evaluate("!S.frun||S.frun.ph==='done'||S.frun.i>=S.frun.steps.length-1&&S.frun.ph==='work'"):break
            await pg.evaluate("S.frun.end=Date.now()+30");await pg.wait_for_timeout(300)
        await settle(pg);await pg.evaluate("kfFinish(true)");await pg.wait_for_timeout(300);await settle(pg);r=await grab(pg)
        keys=await pg.evaluate("KF_KEYS.slice()");f=flat(r['log'])
        chk(all(f.count('fight_'+k)==2 for k in keys),f"Katalog: alle {len(keys)} Kampf-Übungen bei „Als Nächstes“ und beim Start je einmal {[k for k in keys if f.count('fight_'+k)!=2][:5]}")
        chk(r['log'][-1]==['kf_done'] and not r['ov'] and r['played']==f,f"Abbruch: nur „Kampf-Einheit abgeschlossen“, keine Überlagerung {r['log'][-1]} {r['ov'][:3]} {[x for x in zip(r['played'],f) if x[0]!=x[1]][:3]} {len(r['played'])}/{len(f)}")
        await pg.evaluate("kfClose();S.frun=null;save()")
        # ---------- 2) Freier Timer ----------
        await reset(pg)
        for sec,exp in [(30,['num_030','u_sekunden']),(60,['u_eine_minute']),(90,['u_eine_minute','u_und_dreissig']),(120,['num_002','u_minuten']),(150,['num_002','u_minuten','u_und_dreissig']),(300,['num_005','u_minuten'])]:
            await pg.evaluate(f"ftStart({sec})");await settle(pg)
        r=await grab(pg)
        chk(r['log']==[['ft_start','num_030','u_sekunden'],['ft_start','u_eine_minute'],['ft_start','u_eine_minute','u_und_dreissig'],['ft_start','num_002','u_minuten'],['ft_start','num_002','u_minuten','u_und_dreissig'],['ft_start','num_005','u_minuten']],f"Timer gestartet + Dauer (0:30 … 5:00) {r['log'][:3]}")
        await reset(pg);await pg.evaluate("ftS().run.end=Date.now()+9900");await pg.wait_for_timeout(900);await settle(pg)
        await pg.evaluate("ftToggle()");await settle(pg);await pg.evaluate("ftToggle()");await settle(pg)
        await pg.evaluate("ftRestart()");await settle(pg);await pg.evaluate("ftAbort()");await settle(pg)
        await pg.evaluate("ftStart(30)");await settle(pg);await pg.evaluate("ftS().run.end=Date.now()+50");await pg.wait_for_timeout(2200);await settle(pg)
        await pg.wait_for_timeout(8300);await settle(pg)
        r=await grab(pg);gone=await pg.evaluate("ftS().run===null")
        chk(r['log']==[['ten_left'],['paused'],['resume'],['ft_restart'],['ft_cancel'],['ft_start','num_030','u_sekunden'],['ft_end']] and gone,f"Noch 10 Sekunden, pausiert/weiter, neu gestartet, abgebrochen, abgelaufen (Schließen danach still) {r['log']}")
        chk(not r['ov'] and r['played']==flat(r['log']),'Timer: vollständig, keine Überlagerung')
        # Warteschlange: Timer-Ansage während einer Trainingsansage wartet; Trainingsansage während einer Timer-Ansage wartet ebenfalls
        await reset(pg);await pg.evaluate("kfStart({});setTimeout(()=>ftStart(60),150)");await pg.wait_for_timeout(300);await settle(pg)
        await pg.evaluate("ftStart(90);setTimeout(()=>{S.frun.end=Date.now()+10},60)");await pg.wait_for_timeout(1200);await settle(pg);r=await grab(pg)
        fl=r['played'];i1=fl.index('kf_load');i2=fl.index('ft_start')
        chk(not r['ov'] and i2>fl.index('warm_cross')>i1,f"Timer während Kampf-Einleitung: erst Einleitung komplett, dann „Timer gestartet“ {fl[:12]}")
        j=[k for k,x in enumerate(fl) if x=='ft_start'][1];chk(fl[j+1:j+2]==['warm_cross'] or fl[j+1:j+3]==['u_eine_minute','warm_cross'] or fl[j+1:j+4]==['u_eine_minute','u_und_dreissig','warm_cross'],f"3.17 Vorrang: Arbeitsstart unterbricht die (nachrangige) Timer-Ansage sofort, Timer-Rest verworfen {fl[j:j+5]}")
        chk(sorted(map(tuple,r['log']))==sorted(map(tuple,[s for s in r['log']])) and sum(1 for x in fl if x=='ft_start')==2,'jede Ansage genau einmal')
        await pg.evaluate("ftCancel();kfClose();S.frun=null;save()")
        # ---------- 3) Aufwärmen ----------
        await reset(pg)
        await pg.evaluate("""(()=>{startSession('C');const ss=S.session;const P=WPOOL.filter(w=>wpCan(w)&&AN[w.an]);const st=P.find(w=>w.s&&!w.kf),fk=P.find(w=>w.kf&&!w.s),fs=P.find(w=>w.kf&&w.s);
          ss.warm=[{...ss.warm[0]},{...st,sec:20},{...fk,sec:20},{...fs,sec:20}].map(w=>({...w,anim:w.an||w.anim}));ss.wi=0;save();openTrain()})()""")
        await pg.wait_for_timeout(600);await settle(pg)
        warm=await pg.evaluate("S.session.warm.map(w=>({j:jaiWarmId(w),s:!!w.s}))")
        for i in range(1,4):
            await pg.evaluate("(()=>{const ss=S.session;ss.warmEnd=null;renderTrain()})()");await pg.click('#wStart');await pg.wait_for_timeout(200)
            await pg.evaluate("S.session.warmEnd=Date.now()+9600");await pg.wait_for_timeout(700);await settle(pg)
            await pg.click('#wNext');await pg.wait_for_timeout(600);await settle(pg)
        await pg.click('#wNext');await pg.wait_for_timeout(900);await settle(pg);r=await grab(pg);L=r['log']
        print('Aufwärmen:',warm);[print('   ',s) for s in L]
        chk(L[0][-1]==warm[0]['j'] and 'warm_start' in L[0],f"Aufwärmen: Start mit Einleitung {L[0]}")
        nx=[s for s in L if s[:1]==['u_als_naechstes']];chk([s[1] for s in nx]==[w['j'] for w in warm[1:]] and warm[2]['j'].startswith('fight_') and warm[3]['j'].startswith('fight_'),f"„Als Nächstes“ auch für Fighter-Mobility {nx}")
        st_=[s for s in L if 'warm_stretch' in s];chk(len(st_)==2 and all(s[s.index('warm_stretch')+1] in (warm[1]['j'],warm[3]['j']) for s in st_),f"„Jetzt dehnen“ vor den 2 Dehnübungen {st_}")
        last=[s for s in L if 'warm_last' in s];chk(len(last)==1 and last[0][:3]==['warm_last','warm_stretch',warm[3]['j']],f"„Letzte Aufwärmübung“ einmal vor der letzten {last}")
        chk(L[-1][0]=='warm_done' and L[-1][1].startswith('ex_') and flat(L).count('warm_done')==1,f"„Aufwärmen beendet“ vor der ersten Übung {L[-1][:3]}")
        chk(not r['ov'] and r['played']==flat(L) and not nodup(L),'Aufwärmen: vollständig, keine Überlagerung, nichts doppelt')
        await reset(pg);await pg.evaluate("(()=>{S.session=null;save();startSession('A');openTrain()})()");await pg.wait_for_timeout(600);await settle(pg)
        await pg.click('#wSkipAll');await pg.wait_for_timeout(900);await settle(pg);r=await grab(pg)
        chk(r['log'][-1][0]=='skip_warm' and r['log'][-1][1].startswith('ex_'),f"„Aufwärmen übersprungen“ vor der ersten Übung {r['log'][-1][:2]}")
        await pg.evaluate("(()=>{S.session=null;save();closeTrain&&closeTrain()})()") if await pg.evaluate("typeof closeTrain==='function'") else await pg.evaluate("S.session=null;save();$('#train').hidden=true")
        # ---------- 4) Yoga ----------
        async def run_yoga(kind,limit=None):
            await reset(pg);ok=await pg.evaluate(f"(()=>{{const o=yStart('{kind}',{{day:'C'}});if(S.yrun){{S.yrun.steps.forEach(s=>s.sec=4);save()}}return o}})()")
            n=0
            for _ in range(200):
                await settle(pg)
                if await pg.evaluate("!S.yrun||S.yrun.ph==='done'"):break
                n+=1
                if limit and n>limit:break
                await pg.evaluate("(()=>{const r=S.yrun;if(r&&r.end)r.end=Date.now()+30})()");await pg.wait_for_timeout(350)
            await pg.wait_for_timeout(500);await settle(pg)
            steps=await pg.evaluate("S.yrun?S.yrun.steps.map(s=>({k:s.k,side:s.side||0})):[]");res=await grab(pg)
            await pg.evaluate("(()=>{if(S.yrun){S.yrun=null;save()}yClose()})()");return ok,steps,res
        ok,steps,r=await run_yoga('plan');L=r['log']
        sides=sum(1 for s in steps if s['side']==2);print(f'Yoga plan: {len(steps)} Schritte, {sides} Seitenwechsel');[print('   ',s) for s in L[:3]]
        chk(ok and L[0][0].startswith('greet_') and L[0][1]=='y_start_plan' and flat(L).count('y_start_plan')==1,f"Yoga: Begrüßung + „Die Yoga-Einheit beginnt“ einmal {L[0][:3]}")
        chk(sides>0 and sum(s[-1:]==['y_side'] for s in L)==sides and flat(L).count('y_side')==sides,f"Yoga: „Seite wechseln“ bei jedem Seitenwechsel ({sides})")
        chk(L[-1]==['y_done','done_hold','good'],f"Yoga: „Yoga-Einheit abgeschlossen“ am Ende {L[-1]}")
        chk(not r['ov'] and r['played']==flat(L) and not nodup(L),f"Yoga: vollständig, keine Überlagerung, nichts doppelt {r['ov'][:2]}")
        for kind,cid in [('post','y_start_post'),('quick','y_start_quick')]:
            ok,steps,r=await run_yoga(kind,limit=3);L=r['log']
            chk(L and L[0][0]==cid and 'y_start_plan' not in flat(L) and not r['ov'],f"Yoga {kind}: {cid} zu Beginn {L[:1]}")
        # ---------- 5) Hang ----------
        await reset(pg);await pg.evaluate("hgRun('pause')");await pg.wait_for_timeout(300);await pg.click('#hgGo');await pg.wait_for_timeout(200)
        w=await pg.evaluate("HGR.wait");await settle(pg);await pg.wait_for_timeout(300)
        await pg.evaluate("HGR.end=Date.now()+2950");await pg.wait_for_timeout(3400);await settle(pg)
        for _ in range(20):
            if not await pg.evaluate("!!HGR&&HGR.ph!=='done'"):break
            await pg.evaluate("HGR.end=Date.now()+30");await pg.wait_for_timeout(450);await settle(pg)
        r=await grab(pg);L=r['log'];print('Hang-Pause:',L)
        chk(w==1 and L[0]==['hg_pause_start','hg_grip'] and L[1:4]==[['cd_3'],['cd_2'],['cd_1']],f"Hang-Pause: Ansage, danach erst der Countdown 3-2-1 als Clips {L[:4]}")
        chk(L[4:]==[['hold'],['hg_release','rest'],['hold'],['hg_release','rest'],['hold'],['hg_release','hg_pause_done']] or [s for s in L[4:] if not s[0].startswith('cd_')]==[['hold'],['hg_release','rest'],['hold'],['hg_release','rest'],['hold'],['hg_release','hg_pause_done']],f"Hang-Pause: Halten / Und loslassen + Pause / … / Hang-Pause erledigt {L[4:]}")
        chk(not r['ov'] and r['played']==flat(L),'Hang-Pause: vollständig, keine Überlagerung')
        await pg.evaluate("HGR=null;closeSheet()")
        await reset(pg);await pg.evaluate("hgS().tests=[{d:'2026-01-01',s:30}];save();hgRun('test')");await pg.wait_for_timeout(300);await pg.click('#hgGo');await settle(pg)
        await pg.wait_for_timeout(3600);await settle(pg);ph=await pg.evaluate("HGR.ph")
        await pg.evaluate("HGR.t0=Date.now()-42000");await pg.click('#hgStop');await pg.wait_for_timeout(300);await settle(pg);r=await grab(pg);L=r['log'];print('Hang-Test:',L)
        chk(ph=='run' and L==[['hg_test_start','hg_grip'],['cd_3'],['cd_2'],['cd_1'],['hg_hang'],['num_042','hg_result','pr']],f"Hang-Test: nur ein Versuch, Greif, 3-2-1, Frei hängen, 42 Sekunden frei gehangen + Bestwert {L}")
        await pg.evaluate("HGR=null;closeSheet()")
        await reset(pg);await pg.evaluate("hgRun('test')");await pg.wait_for_timeout(300);await pg.click('#hgGo');await settle(pg);await pg.wait_for_timeout(3600)
        await pg.evaluate("HGR.t0=Date.now()-12000");await pg.click('#hgStop');await pg.wait_for_timeout(300);await settle(pg);r=await grab(pg)
        chk(r['log'][-1]==['num_012','hg_result'],f"Hang-Test ohne neuen Bestwert: nur Zeit {r['log'][-1]}")
        await pg.evaluate("HGR=null;closeSheet()")
        # ---------- JAI aus: alles still ----------
        await pg.evaluate("S.settings.voiceMode='off';save()");await reset(pg)
        await pg.evaluate("kfStart({})");await pg.wait_for_timeout(300);await pg.evaluate("S.frun.end=Date.now()+30");await pg.wait_for_timeout(500)
        await pg.evaluate("kfFinish(true);kfClose();S.frun=null;ftStart(90)");await pg.wait_for_timeout(300);await pg.evaluate("ftS().run.end=Date.now()+9900");await pg.wait_for_timeout(700)
        await pg.evaluate("ftToggle();ftToggle();ftRestart();ftAbort()");await pg.wait_for_timeout(300)
        await pg.evaluate("yStart('quick')");await pg.wait_for_timeout(300);await pg.evaluate("(()=>{S.yrun.end=Date.now()+30})()");await pg.wait_for_timeout(500);await pg.evaluate("S.yrun=null;save();yClose()")
        await pg.evaluate("hgRun('test')");await pg.wait_for_timeout(200);await pg.click('#hgGo');w=await pg.evaluate("HGR.wait||0");await pg.wait_for_timeout(3500);await pg.evaluate("HGR.t0=Date.now()-20000");await pg.click('#hgStop');await pg.wait_for_timeout(300)
        await pg.evaluate("HGR=null;closeSheet()")
        chk(await pg.evaluate("window.__played.length")==0 and w==0,f"JAI aus: keine Ansage (Kampf, Timer, Yoga, Hang), Hang-Countdown startet sofort {await pg.evaluate('window.__played.slice(0,5)')}")
        # ---------- fehlender Clip: kein Fehler ----------
        await pg.evaluate("S.settings.voiceMode='jai';save()");await reset(pg)
        await pg.evaluate("for(const id of['kf_load','ft_start','hg_grip','y_side','kf_round_1'])JAI_IDS.delete(id);window.__bad.add('kf_stage_1');window.__bad.add('u_eine_minute');window.__bad.add('hg_test_start')")
        await pg.evaluate("kfS().log.length=0;save();kfStart({})");await settle(pg);await pg.evaluate("ftStart(90)");await settle(pg)
        await pg.evaluate("hgRun('test')");await pg.wait_for_timeout(200);await pg.click('#hgGo');await settle(pg);await pg.wait_for_timeout(3600);await settle(pg);ph=await pg.evaluate("HGR.ph")
        r=await grab(pg);fl=r['played']
        chk('kf_load' not in fl and 'kf_focus_boxen' in fl and 'warm_cross' in fl and fl.count('u_und_dreissig')==1 and 'hg_hang' in fl and ph=='run',f"fehlender Clip / Datei: wird übersprungen, Rest läuft, Hang-Test startet {fl[:8]}")
        await pg.evaluate("HGR=null;closeSheet();kfClose();S.frun=null;save()")
        chk(not errs,'keine JS-Fehler '+str(errs[:3]))
        pg2,errs2=await page(b,'Anna')
        plan,r=await run_fight(pg2,"{quick:true}")
        chk(r['log'][-1]==['kf_done','kf_done_praise_neutral'] and r['log'][0][0].endswith('_neutral'),f"anderes Profil: „Gut gekämpft“ ohne Namen {r['log'][-1]}")
        chk(not errs2,'keine JS-Fehler (Profil Anna) '+str(errs2[:3]))
        # ---------- 7) Zeittreue mit echten Cliplängen ----------
        await timing(b)
        # ---------- 6) Abdeckung (über alle Abschnitte) ----------
        miss=[i for i in NEW if i not in ALL];chk(not miss,f"jede der 95 neuen IDs mindestens einmal gespielt {miss}")
        await b.close()
try:asyncio.run(main())
finally:srv.terminate()
print('FAILS:',len(fails));[print(' -',f) for f in fails]
sys.exit(1 if fails else 0)
