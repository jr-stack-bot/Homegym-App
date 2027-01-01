# Homegym 3.6 @ Joschy – t36: JAI sagt die Namen der Übungen und Yoga-Haltungen an.
# 3.27: eigener Port 8867 (vorher 8836 wie t32)
# 1) Abdeckung: jede Übung (EX: program.js, kraft.js, hang.js) und jede Yoga-Haltung hat einen Clip, jede Clip-Datei existiert.
# 2) Abgefangene Audio-Wiedergabe: Reihenfolge der Ansagen in einer Krafteinheit, einer Yoga-Einheit und im Hang-Block,
#    keine Überlappung, Name nie doppelt, JAI aus = still, fehlender Clip = kein Fehler.
# Aufruf: python3 -I tests/t36.py  (HOMEGYM_OUT = Ordner mit index.html + jai/, Standard out/)
import os as _os
_REPO=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_OUTDIR=_os.environ.get('HOMEGYM_OUT',_os.path.join(_REPO,'out'))
import json as _json
NEU321=[e['id'] for e in _json.load(open(_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))),'jai','manifest.json'),encoding='utf-8'))['groups'].get('neu321',[])]
import asyncio,subprocess,time,sys
from playwright.async_api import async_playwright
srv=subprocess.Popen([sys.executable,'-m','http.server','8867','-d',_OUTDIR],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
U='http://127.0.0.1:8867/index.html?nosplash=1'
fails=[]
def chk(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg);(None if c else fails.append(msg))
# fake playback: every clip "plays" 120 ms; overlaps (play while another clip is still running) are counted
FAKE="""(()=>{window.__played=[];window.__overlap=[];let cur=null;
  HTMLMediaElement.prototype.play=function(){const id=(this.src||'').split('/').pop().replace('.mp3','');
    if(cur&&cur!==this&&!cur.__end)window.__overlap.push([cur.__id,id]);cur=this;this.__id=id;this.__end=false;window.__played.push(id);
    const me=this;clearTimeout(me.__t);me.__t=setTimeout(()=>{me.__end=true;me.onended&&me.onended()},120);return Promise.resolve()};
  HTMLMediaElement.prototype.pause=function(){this.__end=true;clearTimeout(this.__t)};})()"""
PROFILE="()=>{S.profile={name:'Joschy',gear:[...JOSCHYGEAR],preset:'joschy'};S.settings.voiceMode='jai';save();location.reload()}"
async def page(b):
    ctx=await b.new_context(viewport={'width':390,'height':844});await ctx.add_init_script(FAKE);pg=await ctx.new_page()
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
    await pg.goto(U);await pg.wait_for_timeout(400);await pg.evaluate(PROFILE);await pg.wait_for_timeout(700);await pg.evaluate("()=>{dly().rem=todayKey()}");return pg,errs # Abend-Erinnerung gilt als gezeigt, sonst stört ihr Fenster bei einem Lauf um diese Uhrzeit
# 3.25 (C5): feste Wartebedingungen statt reiner Zeit – „ruhig“ = keine Ansage läuft und keine wartet, 3 Abfragen in Folge
async def settle(pg):
    calm=0
    for _ in range(80):
        calm=calm+1 if await pg.evaluate("!JAI.speaking&&!(JAI.q&&JAI.q.length)") else 0
        if calm>=3:break
        await pg.wait_for_timeout(100)
async def until(pg,js,ms=4000):
    for _ in range(ms//100):
        if await pg.evaluate(js):return True
        await pg.wait_for_timeout(100)
    return False
async def run_kraft(pg,plan,from_blk=False):
    """runs a strength session; returns list of (kind, item index, sequence)"""
    await pg.evaluate(f"(()=>{{startSession('{plan}');openTrain()}})()");await pg.wait_for_timeout(500);await settle(pg)
    await pg.click('#wSkipAll');
    await pg.evaluate("""(fb)=>{const ss=S.session;let st=0;if(fb){st=Math.max(0,ss.items.findIndex(x=>x.blk)-1)}
      ss.items=ss.items.map(x=>({...x,sets:2}));ss.log.forEach(l=>l.sets=l.sets.slice(0,2));if(st){ss.ei=st;ss.si=0}save();renderTrain()}""",from_blk)
    ev=[]
    for _ in range(80):
        await pg.wait_for_timeout(700);await settle(pg)
        if await pg.is_visible('#saveS'):break
        ph=await pg.evaluate("S.session&&S.session.phase")
        if ph=='done':break
        if await pg.is_visible('#sheetBg'):
            c=await pg.query_selector('#sheet [data-close], #hStop')
            if c:await c.click();continue
        if await pg.is_visible('#rest'):
            await pg.evaluate("(()=>{S.session.restEnd=Date.now()+150;save()})()");continue
        await pg.click('#doneSet')
    return ev
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        pg,errs=await page(b)
        v=await pg.evaluate("[APP_VER,BK_VER]");chk(v==['3.39',5],'Version 3.39, Backup-Format bleibt 5 '+str(v))
        # ---------- 1) coverage ----------
        r=await pg.evaluate("""async()=>{/* 3.21: streng, auch die 121 neuen Namen (neu321) brauchen ihren Clip */const exMiss=Object.keys(EX).filter(k=>!jaiEx(k).length),yMiss=Object.keys(YP).filter(k=>!jaiYoga(k).length);
          const prog=[...new Set(PROGRAM.flatMap(b=>b.days.flatMap(d=>[...d.items.map(x=>x[0]),d.fin[0]])))].filter(k=>!jaiEx(k).length);
          const kx=Object.keys(KXD).filter(k=>!jaiEx(k).length),hg=HG_ALL.filter(k=>!jaiEx(k).length);
          const own=Object.keys(EX).filter(k=>jaiEx(k)[0]!=='ex_'+k);
          const files=[];for(const id of JAI_IDS){const r=await fetch('jai/'+id+'.mp3',{method:'HEAD'});if(!r.ok)files.push(id)}
          return{ex:Object.keys(EX).length,yp:Object.keys(YP).length,exMiss,yMiss,prog,kx,hg,own,files,ids:JAI_IDS.size,nx:JAI_IDS.has('u_als_naechstes'),
            al:['seitstuetz','unterarmstuetz','superman'].map(k=>jaiYoga(k)[0])}}""")
        n3=await pg.evaluate("(L)=>L.filter(id=>!JAI_IDS.has(id)||(id.startsWith('ex_')?jaiEx(id.slice(3))[0]:jaiYoga(id.slice(5))[0])!==id)",NEU321)
        chk(len(NEU321)==121 and not n3,f"3.21: alle {len(NEU321)} neuen Namen (neu321) aufgenommen und aktiv, keine Ausnahme {n3[:5]}")
        chk(not r['exMiss'] and not r['prog'] and not r['kx'] and not r['hg'],f"alle {r['ex']} Übungen (program/kraft/hang) haben einen Namens-Clip {r['exMiss'][:5]}")
        chk(not r['own'],f"jede Übung hat ihren eigenen Clip (kein Ausweichen auf die Basisübung) {r['own'][:5]}")
        chk(not r['yMiss'],f"alle {r['yp']} Yoga-Haltungen haben einen Namens-Clip {r['yMiss'][:5]}")
        chk(r['al']==['ex_sideplank','ex_plank','ex_superman'],'Yoga-Doppel nutzen vorhandene Clips '+str(r['al']))
        chk(r['nx'] and not r['files'],f"{r['ids']} Clip-IDs, jede Datei existiert {r['files'][:5]}")
        # 3.14: alle Aufwärmübungen (Kategorie „Aufwärmen“ und Pool) haben einen eigenen Namens-Clip, der beim Start der Übung gespielt wird
        w=await pg.evaluate("()=>{const miss=WX_KEYS.filter(k=>!JAI_IDS.has('warm_'+k));const P=WPOOL/* 3.17: auch die Fighter-Mobility hat jetzt eigene Clips (fight_*) */;const pool=P.filter(x=>!JAI_IDS.has(x.j)).map(x=>x.k);const seq=P.filter(x=>{const q=jaiWarmSeq({...x,anim:x.an});return q[x.s?1:0]!==x.j||(q[0]==='warm_stretch')!==!!x.s}).map(x=>x.k);return{n:WX_KEYS.length,p:P.length,kf:P.filter(x=>x.kf).length,miss,pool,seq}}")
        chk(not w['miss'] and not w['pool'] and not w['seq'],f"alle {w['n']} neuen Aufwärmübungen und alle {w['p']} Pool-Übungen (davon {w['kf']} Fighter-Mobility) haben einen eigenen Clip, der beim Start angesagt wird (Dehnübungen mit „Jetzt dehnen“ davor) {w['miss'][:5]} {w['pool'][:5]} {w['seq'][:5]}")
        disk=set(f[:-4] for f in _os.listdir(_os.path.join(_OUTDIR,'jai')) if f.endswith('.mp3'))
        ids=set(await pg.evaluate("[...JAI_IDS]"));chk(ids<=disk,f"alle IDs als Datei in jai/ ({len(disk)} Dateien)")
        # ---------- 2a) Kraft (Plan A) ----------
        await pg.evaluate("window.__jaiLog.length=0;window.__played.length=0;window.__overlap.length=0")
        await run_kraft(pg,'A')
        log=await pg.evaluate("window.__jaiLog.slice()");items=await pg.evaluate("S.session.items.map(x=>'ex_'+x.ex)")
        played=await pg.evaluate("window.__played.slice()");ov=await pg.evaluate("window.__overlap.slice()")
        print('Kraft-Ansagen:');[print('  ',s) for s in log if any(x.startswith('ex_') or x=='u_als_naechstes' for x in s)]
        starts=[s for s in log if 'u_saetze' in s];nexts=[s for s in log if 'u_als_naechstes' in s]
        # 3.7: Start JEDER Übung = Name, danach Sätze/Wdh./Gewicht; Pause = einmal "Als Nächstes" + Name; nie "Nächste Übung"
        chk(len(starts)==len(items) and all(s.count(it)==1 and sum(x.startswith('ex_') for x in s)==1 and s.index(it)<s.index('u_saetze') for s,it in zip(starts,items)),f"Kraft: jede der {len(items)} Übungen sagt beim Start ihren Namen genau einmal, danach Sätze/Gewicht")
        chk(not any('next_ex' in s for s in log),"Kraft 3.7: nie 'Nächste Übung'")
        chk(len(nexts)==len(items)-1 and all(s.count('u_als_naechstes')==1 and s[s.index('u_als_naechstes')+1:]==[it] for s,it in zip(nexts,items[1:])),"Kraft: in jeder Pause vor einer neuen Übung einmal 'Als Nächstes' + Name")
        order=[x for x in played if x=='u_als_naechstes' or x in items]
        exp=[items[0]]+[y for it in items[1:] for y in ('u_als_naechstes',it,it)]
        chk(order==exp and 'next_ex' not in played,'Kraft: Abspielreihenfolge Name (Start) → Als Nächstes + Name (Pause) → Name (Start) '+str(order[:7]))
        # Pausenende im Hintergrund (native Ansage): wie der Start, Name + Sätze, kein nacktes "Nächste Übung"
        r=await pg.evaluate("""()=>{const ss=S.session;const keep=[ss.ei,ss.si,ss.restEnd,ss.restNewEx];const o=[];let A_=window.Android;
          window.Android={trainingState:j=>o.push(JSON.parse(j)),isVisible:()=>true};$('#rest').hidden=false;ss.ei=1;ss.si=0;ss.restEnd=Date.now()+30000;ss.restNewEx=true;nativeState(true);
          ss.ei=keep[0];ss.si=keep[1];ss.restEnd=keep[2];ss.restNewEx=keep[3];$('#rest').hidden=true;window.Android=A_;return{seq:o.length?o[o.length-1].endSeq:null,ex:'ex_'+ss.items[1].ex}}""")
        chk(r['seq'] and r['seq'][0]==r['ex'] and 'u_saetze' in r['seq'] and 'next_ex' not in r['seq'],f"Pausenende im Hintergrund: Name + Sätze wie beim Start {r}")
        chk(not ov,f"Kraft: keine überlappenden Ansagen {ov[:3]}")
        chk(any(s[:1]==['halfway'] and 'u_als_naechstes' in s for s in log) or any(s==['halfway'] for s in log),'Kraft: Halbzeit kommt in derselben Sequenz (wird nicht abgeschnitten)')
        await pg.click('#saveS');await pg.wait_for_timeout(300)
        # ---------- 2a') 3.8: native Ansage am Pausenende, danach Rückkehr in die App -> keine zweite Ansage (annEi-Pfad) ----------
        async def rest_newex(pg):
            await pg.evaluate("(()=>{startSession('A');openTrain()})()");await pg.wait_for_timeout(500);await settle(pg)
            await pg.click('#wSkipAll');await pg.wait_for_timeout(300);await settle(pg)
            await pg.evaluate("(()=>{const ss=S.session;ss.items=ss.items.map(x=>({...x,sets:1}));ss.log.forEach(l=>l.sets=l.sets.slice(0,1));save();renderTrain()})()")
            await pg.wait_for_timeout(300);await settle(pg);await pg.click('#doneSet');await pg.wait_for_timeout(500)
            for _ in range(6):
                if await pg.is_visible('#sheetBg'):
                    c=await pg.query_selector('#sheet [data-close], #hStop')
                    if c:await c.click();await pg.wait_for_timeout(200)
            await settle(pg)
            return await pg.evaluate("(()=>{const ss=S.session;return{rest:!$('#rest').hidden,newEx:!!ss.restNewEx,ei:ss.ei,ex:'ex_'+ss.items[ss.ei].ex}})()")
        for played in (True,False):
            st=await rest_newex(pg)
            chk(st['rest'] and st['newEx'],f"Pause vor neuer Übung erreicht ({'nativ angesagt' if played else 'Kontrolle ohne native Ansage'}) {st}")
            await pg.evaluate("""(pl)=>{window.__vis=false;window.Android={trainingState:()=>{},isVisible:()=>window.__vis,wasPlayed:()=>pl,restEnd:()=>S.session.restEnd};S.session.restEnd=Date.now()+150;save()}""",played)
            await until(pg,"S.session&&Date.now()>S.session.restEnd+300",3000)
            bg=await pg.evaluate("!$('#rest').hidden")
            await pg.evaluate("window.__jaiLog.length=0;window.__vis=true;window.appResume&&window.appResume()");await until(pg,"$('#rest').hidden");await pg.wait_for_timeout(500);await settle(pg)
            r=await pg.evaluate("(()=>{const ss=S.session;return{rest:!$('#rest').hidden,annEi:ss.annEi,ei:ss.ei,log:window.__jaiLog.slice()}})()")
            named=[q for q in r['log'] if st['ex'] in q]
            if played:
                chk(bg and not r['rest'] and r['annEi']==r['ei']==st['ei'] and not named and not any('u_saetze' in q for q in r['log']),f"nach nativer Ansage + Rückkehr: Pause endet, annEi gesetzt, keine zweite Ansage {r}")
            else:
                chk(not r['rest'] and len(named)==1,f"Kontrolle ohne native Ansage: Name genau einmal beim Start {named}")
            await pg.evaluate("window.Android=undefined;delete window.Android");await pg.click('#saveS') if await pg.is_visible('#saveS') else None
            await pg.evaluate("(()=>{S.session=null;save()})()");await pg.wait_for_timeout(200)
        # ---------- 2b) Hang-Block (Plan B) ----------
        await pg.evaluate("window.__jaiLog.length=0;window.__played.length=0;window.__overlap.length=0")
        await run_kraft(pg,'B',True)
        log=await pg.evaluate("window.__jaiLog.slice()");it=await pg.evaluate("S.session.items.map(x=>({id:'ex_'+x.ex,blk:!!x.blk}))");ov=await pg.evaluate("window.__overlap.slice()")
        hb=[x['id'] for x in it if x['blk']];print('Hang-Block:',hb);[print('  ',s) for s in log if any(x in hb for x in s)]
        chk(hb and all(any(s[-2:]==['u_als_naechstes',h] and s.count('u_als_naechstes')==1 for s in log) and any('u_saetze' in s and h in s and s.index(h)<s.index('u_saetze') for s in log) for h in hb) and not any('next_ex' in s for s in log),'Hang-Block: Als Nächstes + Name in der Pause, Name beim Start, nie Nächste Übung')
        chk(not ov,f"Hang: keine überlappenden Ansagen {ov[:3]}")
        await pg.click('#saveS');await pg.wait_for_timeout(300)
        # ---------- 2c) Yoga (Schnell-Dehnen + Plan-Einheit) ----------
        for kind in ['quick','post']:
            await pg.evaluate("window.__jaiLog.length=0;window.__played.length=0;window.__overlap.length=0")
            await pg.evaluate(f"(()=>{{yStart('{kind}',{{day:'C'}});const r=S.yrun;r.steps.forEach(s=>s.sec=6);r.end=Date.now()+300;save()}})()")
            steps=await pg.evaluate("S.yrun.steps.map(s=>({k:s.k,side:s.side||0,c:jaiYoga(s.k)[0]}))")
            for _ in range(len(steps)*2+4):
                await pg.wait_for_timeout(900);await settle(pg)
                if await pg.evaluate("!S.yrun||S.yrun.ph==='done'"):break
                await pg.evaluate("(()=>{const r=S.yrun;if(r&&r.end)r.end=Date.now()+50})()")
            await pg.wait_for_timeout(600)
            log=[s for s in await pg.evaluate("window.__jaiLog.slice()") if s not in (['cd_1'],['cd_2'],['cd_3'])];ov=await pg.evaluate("window.__overlap.slice()")
            print(f'Yoga {kind} ({len(steps)} Schritte):');[print('  ',s) for s in log[:8]]
            hold=[s for s in log if 'u_sekunden_halten' in s];prep=[s for s in log if 'u_als_naechstes' in s]
            okh=len(hold)==len(steps) and all((st['c'] in s)==(st['side']!=2) and s.count(st['c'])<=1 and (st['side']==2 or s.index(st['c'])<s.index('u_sekunden_halten')) for s,st in zip(hold,steps))
            chk(okh,f"Yoga {kind}: Name beim Start jeder Haltung (nicht erneut bei Seite 2)")
            np_=[st for st in steps if st['side']!=2]  # 3.17: auch vor der ersten Haltung (Einleitung „Schnelles Dehnen“ / „Dehnen nach dem Training“ + Als Nächstes + Name)
            chk(len(prep)==len(np_) and all(s[-2:]==['u_als_naechstes',st['c']] for s,st in zip(prep,np_)),f"Yoga {kind}: in der Pause 'Als Nächstes' + Name")
            chk(bool(prep) and prep[0][0]==('y_start_quick' if kind=='quick' else 'y_start_post') and sum(x.startswith('y_start_') for s in log for x in s)==1,f"Yoga {kind} 3.17: Einleitung genau einmal vor der ersten Haltung {prep[:1]}")
            chk(not ov,f"Yoga {kind}: keine überlappenden Ansagen {ov[:3]}")
            chk(not any('next_ex' in s for s in log) and all(s.count('u_als_naechstes')==1 for s in prep),f"Yoga {kind}: 'Als Nächstes' je Pause einmal, nie 'Nächste Übung'")
            chk(sum(s.count('halfway') for s in log)<=1,f"Yoga {kind}: Halbzeit höchstens einmal")
            await pg.evaluate("(()=>{if(S.yrun){S.yrun=null;save()}yClose()})()")
        # ---------- 3) JAI aus / Handy-Stimme / fehlender Clip ----------
        await pg.evaluate("window.__played.length=0;S.settings.voiceMode='off';save()")
        await pg.evaluate("(()=>{yStart('quick');S.yrun.end=Date.now()+50;save()})()");await until(pg,"!S.yrun||S.yrun.i>0||S.yrun.ph!=='prep'",2500);await pg.wait_for_timeout(500)
        chk(await pg.evaluate("window.__played.length")==0,'JAI aus: keine Namensansagen')
        await pg.evaluate("(()=>{S.yrun=null;save();yClose();S.settings.voiceMode='jai';save()})()")
        r=await pg.evaluate("""async()=>{JAI_IDS.delete('yoga_baum');JAI_IDS.delete('ex_bench');window.__played.length=0;await jaiPlay(['u_als_naechstes',...jaiYoga('baum'),...jaiEx('bench')]);return{y:jaiYoga('baum'),e:jaiEx('bench'),p:window.__played.slice()}}""")
        chk(r['y']==[] and r['p']==['u_als_naechstes'],'fehlender Clip: kein Fehler, nur vorhandene Clips '+str(r))
        chk(not errs,'keine JS-Fehler '+str(errs[:3]))
        await b.close()
asyncio.run(main());srv.terminate()
print('\nFEHLER:' if fails else '\nALLE OK',fails if fails else '')
sys.exit(1 if fails else 0)
