#!/usr/bin/env python3
# 3.41: Suchfeld in den Übungslisten (@ Joschy)
# 1) filtert in allen vier Listen, Umlaute egal  2) Treffer in anderen Listen als Knopf  3) Blättern nur in den Treffern  4) löschen zeigt alles  5) Speicher unverändert  6) Maße in 8 Designs × 3 Größen
import asyncio,os,sys
from playwright.async_api import async_playwright
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');OUT=os.path.abspath(os.environ.get('HOMEGYM_OUT') or os.path.join(R,'out'));F=0
def chk(c,t):
    global F
    print(('ok   ' if c else 'FAIL ')+t)
    if not c:F+=1
VIS="()=>[...document.querySelectorAll('#v-lib .libitem')].filter(b=>b.offsetParent).map(b=>b.querySelector('b').textContent.trim())"
LAY="""()=>{const bad=[],V=document.querySelector('#v-lib');if(document.documentElement.scrollWidth>innerWidth)bad.push('breit');for(const e of V.querySelectorAll('#lsQ,#lsX,.lsout .chip')){const r=e.getBoundingClientRect();if(r.height<44||r.width<44||r.right>innerWidth)bad.push('klein '+e.id+e.textContent)}for(const e of V.querySelectorAll('#lsQ,.lsout *'))if(parseFloat(getComputedStyle(e).fontSize)<12)bad.push('Schrift');return bad}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();err=[]
        c=await b.new_context(viewport={'width':412,'height':915},locale='de-DE',timezone_id='Europe/Berlin');q=await c.new_page();q.on('pageerror',lambda e:err.append(str(e)))
        await q.goto('file://'+OUT+'/index.html?nosplash=1');await q.wait_for_timeout(400);await q.evaluate("()=>{const o=document.querySelector('#onb');if(o)o.hidden=true;try{U3.off=true}catch(e){}}")
        V="()=>localStorage.getItem(KEY)";v0=await q.evaluate(V)
        for m,w in(('kraft','bankdruecken'),('yoga','Krähe'),('warm','kreis'),('fight','jab')):
            await q.evaluate("m=>{LSQ='';LIBMODE=m;go('lib')}",m);n0=len(await q.evaluate(VIS));await q.evaluate("w=>{const i=document.querySelector('#lsQ');i.value=w;i.dispatchEvent(new Event('input'))}",w);L=await q.evaluate(VIS)
            leer=await q.evaluate("()=>[...document.querySelectorAll('#v-lib [id^=cat-]')].filter(l=>l.offsetParent&&!(l.nextElementSibling&&l.nextElementSibling.offsetParent&&l.nextElementSibling.classList.contains('libitem'))&&![...document.querySelectorAll('#v-lib .libitem')].some(b=>b.offsetParent&&b.compareDocumentPosition(l)&2)).length")
            chk(0<len(L)<n0 and not leer,f'1 {m}: „{w}“ zeigt {len(L)} von {n0} {L[:4]}')
            if len(L)>1:
                await q.evaluate("()=>[...document.querySelectorAll('#v-lib .libitem')].find(b=>b.offsetParent).click()");t=await q.evaluate("()=>document.querySelector('.bltbar .num').textContent");chk(t==f'1/{len(L)}',f'3 {m}: Blättern nur in den Treffern {t}');await q.evaluate("closeSheet()")
            await q.evaluate("document.querySelector('#lsX').click()");chk(len(await q.evaluate(VIS))==n0,f'4 {m}: löschen zeigt wieder alle {n0}')
        await q.evaluate("()=>{LIBMODE='kraft';go('lib');const i=document.querySelector('#lsQ');i.value='sonnengruss';i.dispatchEvent(new Event('input'))}")
        await q.evaluate("()=>{const i=document.querySelector('#lsQ');i.value='kraehe';i.dispatchEvent(new Event('input'))}");a=await q.evaluate(VIS);await q.evaluate("document.querySelector('[data-lsm=yoga]').click()");z=await q.evaluate(VIS);w=await q.evaluate("document.querySelector('#lsQ').value")
        chk(not a and z and w=='kraehe',f'2: in Kraft nichts, Knopf führt zu Yoga {z}')
        await q.evaluate("()=>{const i=document.querySelector('#lsQ');i.value='<img src=x>xyz';i.dispatchEvent(new Event('input'))}");chk(not await q.evaluate(VIS) and 'nicht' in await q.evaluate("document.querySelector('#lsOut').textContent"),'2: ohne Treffer klare Meldung')
        await q.evaluate("RENDER.lib()");chk(await q.evaluate("document.querySelector('#lsQ').value")=='<img src=x>xyz' and not await q.evaluate("document.querySelectorAll('#v-lib img').length"),'2: Eingabe bleibt Text')
        chk(await q.evaluate(V)==v0,'5: Suchen schreibt nichts in den Speicher')
        r=await q.evaluate("""()=>{const a=S.history,o=[];const B=Object.keys(EX).filter(k=>EX[k].type==='bw')[0];for(const L of[[{w:0,r:12},{w:20,r:8}],[{w:20,r:2},{w:0,r:14}]]){S.history=[{date:new Date().toISOString(),log:[{ex:B,sets:L.map(x=>({...x,done:true}))}]}];const d=document.createElement('div');d.innerHTML=recordsCard();o.push(d.querySelector('.rec .num').textContent)}S.history=a;return o}""")
        chk(r==['20 kg × 8','14 Wdh.'],f'7: Bestleistung mit Zusatzgewicht {r}')
        r=await q.evaluate("()=>{const n=k=>Object.keys(AN).filter(x=>x.startsWith(k)).filter(x=>Object.keys(u3Mus(x)).length>1).length;return[n('y_'),n('w_'),n('f_'),u3Mus('y_trizeps').trizeps,u3Mus('bench').brust,Object.keys(u3Mus('y_gibtsnicht'))]}")
        chk(r[0]>190 and r[1]>40 and r[2]>38 and r[3]==1 and r[4]==1,f'8: Muskeln leuchten auch bei Yoga, Aufwärmen, Kampf {r}')
        bad=[]
        for W,H in((360,640),(360,780),(412,915)):
            await q.set_viewport_size({'width':W,'height':H})
            for i in range(await q.evaluate("THEME_KEYS.length")):
                x=await q.evaluate("i=>{applyTheme(THEME_KEYS[i]);LIBMODE='warm';go('lib');const e=document.querySelector('#lsQ');e.value='schulter';e.dispatchEvent(new Event('input'))}",i);x=await q.evaluate(LAY)
                if x:bad.append((W,i,x))
        chk(not bad,f'6: passt in allen Designs und Größen {bad[:3]}');await q.evaluate("applyTheme('arc')");await q.evaluate("scrollTo(0,0)")
        if os.environ.get('SHOT'):await q.screenshot(path=os.environ['SHOT'])
        chk(not err,f'0: keine Fehler {err[:2]}');await b.close()
    print('ALLES OK' if not F else 'FEHLER',F);sys.exit(1 if F else 0)
asyncio.run(main())
