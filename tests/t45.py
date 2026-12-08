# Homegym 3.21 @ Joschy – t45: neue Übungen (60 Kraft, 61 Yoga/Flows) und vorbereitete JAI-Clips
# 1) Kraft: 60 neue Übungen in EX mit Kategorie/Bewegungsmuster/Tag, Anleitung (4 Punkte), Fehlern, Atmung, Stufe, Bereich, leichterer
#    Variante (vorhanden), Animation (Mann + Frau zeichnen ohne Fehler), Joschys Geräte reichen; keine doppelten Namen; im Wechselzyklus
#    Tauschen bietet bis zu 2 davon an (je nach Ausgangsübung und Woche, mind. 25 verschiedene), Wechselzyklus und Finisher bleiben wie 3.20 (Pläne exakt wie bisher).
# 2) Yoga: 61 neue Haltungen/Flows in YP (Stufe, Region, 3 Hinweise, Atem, Haltezeit, Profi mit leichterer Variante), Animation mit Weg
#    (Mann + Frau), jede genau einmal im 24-Wochen-Plan, Plan-Dauer bleibt bei der Zielzeit.
# 3) JAI: 121 Einträge in manifest.json (Gruppe neu321, batch_23–26, erzeugt und geschnitten); alle IDs sind in JAI_IDS, jede Datei
#    existiert, Ansage = Name + Sätze/Wiederholungen bzw. Haltezeit.
# 4) Abnahme 3.21: Hackenschmidt (Stange hinter den Beinen), Halbes Kamel (Hand an der Ferse), Uttana Padasana (Scheitel auf
#    der Matte), Handgelenk-Curls (Unterarme auf den Oberschenkeln), Jefferson Curl (Sicherheitshinweis).
# Aufruf: python3 -I tests/t45.py  (HOMEGYM_OUT = Ordner mit index.html, Standard out/)
import os as _os
_REPO=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_OUTDIR=_os.environ.get('HOMEGYM_OUT',_os.path.join(_REPO,'out'))
import asyncio,subprocess,time,sys,json
from playwright.async_api import async_playwright
srv=subprocess.Popen([sys.executable,'-m','http.server','8895','-d',_OUTDIR],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
U='http://127.0.0.1:8895/index.html?nosplash=1'
fails=[]
def chk(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg);(None if c else fails.append(msg))
MAN=json.load(open(_os.path.join(_REPO,'jai','manifest.json'),encoding='utf-8'))
NEU=MAN['groups'].get('neu321',[])
KX=[e['id'][3:] for e in NEU if e['id'].startswith('ex_')];YK=[e['id'][5:] for e in NEU if e['id'].startswith('yoga_')]
JS=r"""([KX,YK])=>{const r={};const c=document.createElement('canvas');c.style.cssText='position:fixed;left:0;top:0;width:200px;height:240px';document.body.appendChild(c);
 const draw=(k,g)=>{try{attachAnim(c,k,{g});RUN.delete(c);const L=c._loop;const T=L?L.T:cycT(AN[k]);for(let i=0;i<8;i++)renderCanvas(c,T*i/8*1000);return true}catch(e){return String(e)}};
 r.kbad=[];for(const k of KX){const e=EX[k];if(!e){r.kbad.push(k+' fehlt');continue}
  const ok=e.kx&&CAT[k]&&e.cues&&e.cues.length===4&&e.bad&&e.bad.length>=2&&e.atem&&e.lvl&&e.m&&e.eq&&(!e.easy||EX[e.easy])&&AN[animOf(k)]&&(e.type==='time'?e.hr:true)&&(e.type==='bw'&&!e.rr?false:true);
  if(!ok)r.kbad.push(k+' Felder');for(const g of['m','f']){const d=draw(k,g);if(d!==true)r.kbad.push(k+' '+g+' '+d)}}
 r.kgear=KX.filter(k=>{S.profile={name:'Joschy',gear:[...JOSCHYGEAR],preset:'joschy'};return!canDo(k)});
 r.ybad=[];for(const k of YK){const p=YP[k];if(!p||!YKEYS.includes(k)){r.ybad.push(k+' fehlt');continue}
  const ok=p.n&&[1,2,3].includes(p.lv)&&YREG.some(x=>x[0]===p.r)&&p.c&&p.c.length===3&&p.a&&p.sec>0&&(p.lv<3||(p.alt&&YP[p.alt]))&&AN['y_'+k];
  if(!ok)r.ybad.push(k+' Felder');for(const g of['m','f']){const d=draw('y_'+k,g);if(d!==true)r.ybad.push(k+' '+g+' '+d)}}
 const inPlan={};for(let w=1;w<=YN;w++)for(const it of yPlan(w).items)inPlan[it.k]=(inPlan[it.k]||0)+1;r.yplan=YK.filter(k=>inPlan[k]!==1);
 r.ytime=[];for(let w=1;w<=YN;w++){const p=yPlan(w);if(Math.abs(p.secs-yTarget(w))>90)r.ytime.push([w,p.secs,yTarget(w)])}
 const names=Object.keys(EX).map(k=>EX[k].n.toLowerCase()).concat(Object.keys(YP).map(k=>YP[k].n.toLowerCase()));const nn=KX.map(k=>EX[k].n.toLowerCase()).concat(YK.map(k=>YP[k].n.toLowerCase()));r.dups=nn.filter(n=>names.filter(x=>x===n).length>1);
 const so=(d,P)=>solve({...d[P],anchor:d.anchor,at:d[P].at||d.at});{const d=AN.hackensq,a=so(d,'A'),b=so(d,'B');r.hack=[a.hand[0]<a.knee[0]-12&&a.hand[0]>a.hip[0]&&a.hand[1]<a.hip[1],b.hand[0]<b.hip[0]-6,d._bc===0]}
 {const d=YP.halbkamel.an,o=so(d,'A');r.kamel=Math.hypot(o.hand[0]-o.ankle[0],o.hand[1]-o.ankle[1])}
 {const d=YP.uttanapad.an,o=so(d,'A');r.utt=[o.head[1],o.hip[1]]}
 r.wrist=['wristcurl','revwrist'].map(k=>{const d=AN[k],o=so(d,'A');return o.elbow[0]>o.hip[0]+15&&o.elbow[0]<o.knee[0]&&Math.abs(o.elbow[1]-o.hip[1]-9)<5&&o.hand[0]>o.knee[0]});r.jeff=EX.jeffcurl.note||'';
 r.nEX=Object.keys(EX).length;r.nYP=YKEYS.length;r.nAN=Object.keys(AN).length;
 r.jai=[...KX.map(k=>'ex_'+k),...YK.map(k=>'yoga_'+k)].filter(id=>JAI_IDS.has(id));r.ids=JAI_IDS.size;
 S.profile={name:'Joschy',gear:[...JOSCHYGEAR],preset:'joschy'};const it={ex:KX[0],sets:3,lo:8,hi:12};r.seq=jaiExSeq(it,{sets:[{w:0}]});
 const picks={};for(let rr=1;rr<=4;rr++){KX_MEMO.k=null;const P=kxRoundPlan(rr);for(const x in P)for(const i in P[x].pick)picks[P[x].pick[i]]=1}r.rot=KX.filter(k=>picks[k]);r.fin=KX.filter(k=>DAYS.some(D=>DAYFIN[D].includes(k)));
 const sw=new Set();let big=0;for(let w=1;w<=24;w++)for(const d of DAYS){const items=planItems(d,false,w);S.session={plan:d,items,week:w};for(const it of items){const p=swapPool(it,d);if(p.filter(k=>KX321.has(k)).length>2)big++;for(const k of p)sw.add(k)}S.session=null}r.big=big;r.swap=KX.filter(k=>sw.has(k));return r}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport={'width':390,'height':844});errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto(U);await pg.wait_for_timeout(700)
        chk(len(KX)>=60 and len(YK)>=60,f'manifest neu321: {len(KX)} Kraft, {len(YK)} Yoga')
        r=await pg.evaluate(JS,[KX,YK])
        chk(not r['kbad'],f"Kraft: alle Felder + Animation m/f {r['kbad'][:5]}")
        chk(not r['kgear'],f"Kraft: mit Joschys Geräten machbar {r['kgear']}")
        chk(not r['ybad'],f"Yoga: alle Felder + Weg-Animation m/f {r['ybad'][:5]}")
        chk(not r['yplan'],f"Yoga: jede neue Haltung genau einmal im 24-Wochen-Plan {r['yplan'][:5]}")
        chk(not r['ytime'],f"Yoga: Plan-Dauer bleibt bei der Zielzeit {r['ytime'][:3]}")
        chk(all(r['hack']),f"Hackenschmidt: Stange hinter den Beinen (unten hinter dem Knie, oben hinter dem Oberschenkel, nicht vor die Schienbeine geschoben) {r['hack']}")
        chk(r['kamel']<14,f"Halbes Kamel: Hand an der Ferse (Abstand {r['kamel']:.1f})")
        chk(r['utt'][0]<14,f"Uttana Padasana: Scheitel auf der Matte (Kopf {r['utt'][0]:.1f}, Hüfte {r['utt'][1]:.1f})")
        chk(all(r['wrist']),f"Handgelenk-Curls: Unterarme liegen auf den Oberschenkeln, Handgelenke über den Knien {r['wrist']}")
        chk('leichtes Gewicht' in r['jeff'] and 'Rückenbeschwerden' in r['jeff'],f"Jefferson Curl: Sicherheitshinweis ({r['jeff']})")
        chk(not r['dups'],f"neue Namen kommen nur einmal vor {r['dups'][:5]}")
        chk(r['nEX']>=259+60 and r['nYP']>=154+60 and r['nAN']>=503+120,f"Bestand {r['nEX']} Übungen, {r['nYP']} Haltungen, {r['nAN']} Animationen")
        files=set(f[:-4] for f in _os.listdir(_os.path.join(_OUTDIR,'jai'))) if _os.path.isdir(_os.path.join(_OUTDIR,'jai')) else set()
        chk(len(r['jai'])==len(NEU) and all(i in files for i in r['jai']),f"alle {len(NEU)} neuen Namen aktiv, jede Datei vorhanden ({len(r['jai'])} aktiv, JAI_IDS {r['ids']})")
        chk(r['seq'][0]=='ex_'+KX[0] and 'u_wiederholungen' in r['seq'],f"Ansage: Name + Sätze/Wiederholungen {r['seq']}")
        chk(not r['rot'] and not r['fin'],f"Wechselzyklus und Finisher bleiben wie 3.20 (keine neuen Übungen eingesetzt) {r['rot'][:3]} {r['fin'][:3]}")
        chk(len(r['swap'])>=25 and r['big']==0,f"Tauschen bietet neue Übungen an ({len(r['swap'])} verschiedene, höchstens 2 je Dialog)")
        bt=[MAN['batches'].get(f'batch_{n}') for n in (23,24,25,26)]
        chk(all(x and x['generated'] is True and x.get('takes')==1 and x.get('credits') and x.get('split_check') and x.get('clips_ok')==len(x['order']) and 25<=len(x['order'])<=35 for x in bt) and sum(len(x['order']) for x in bt)==len(NEU) and not any(e.get('pending') for e in NEU) and MAN.get('total_chars_open')==0,'batch_23–26 erzeugt (1 Take, Credits, Schnittprüfung, alle Clips), nichts mehr offen')
        chk(not errs,'keine JS-Fehler '+str(errs[:3]))
        await b.close()
    print('ALL OK' if not fails else 'FAILED: '+str(len(fails)))
try: asyncio.run(main())
finally: srv.terminate()
sys.exit(1 if fails else 0)
