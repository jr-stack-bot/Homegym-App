#!/usr/bin/env python3
# 3.41: In der Übungsansicht weiterblättern (@ Joschy)
# 1) Kraft, Yoga, Aufwärmen, Kämpfen: Weiter und Zurück zeigen genau die Nachbarn der Liste  2) Anfang und Ende gesperrt  3) Filter gilt auch beim Blättern
# 4) Leiste immer sichtbar, Tasten ≥ 44 px, Schrift ≥ 12 px, kein Überlauf, 8 Designs × 3 Größen  5) Schließen (X, Zurück-Taste, daneben tippen) zeigt die Stelle in der Liste  6) im Training keine Leiste, Speicher unverändert
import asyncio,os,sys
from playwright.async_api import async_playwright
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');OUT=os.path.abspath(os.environ.get('HOMEGYM_OUT') or os.path.join(R,'out'));F=0
DATA=open(os.path.join(R,'tests','t52_data.js'),encoding='utf-8').read()
def chk(c,t):
    global F
    print(('ok   ' if c else 'FAIL ')+t)
    if not c:F+=1
ST="()=>{const t=e=>e?e.textContent.trim():null,q=s=>document.querySelector(s);return{h:t(q('#sheet h2')),n:t(q('.bltbar .num')),z:t(q('.bltz')),w:t(q('.bltw')),zd:!!(q('.bltz')||{}).disabled,wd:!!(q('.bltw')||{}).disabled,auf:!q('#sheetBg').hidden,l:[...document.querySelectorAll('#v-lib .libitem b')].map(t),bars:document.querySelectorAll('.bltbar').length}}"
LAY="""()=>{const B=document.querySelector('.bltbar'),s=document.querySelector('#sheet'),r=B.getBoundingClientRect(),bad=[];if(r.bottom>innerHeight+1||r.top<innerHeight/2)bad.push('Lage '+Math.round(r.top)+'-'+Math.round(r.bottom));if(s.scrollWidth>s.clientWidth)bad.push('breit');
 for(const b of B.querySelectorAll('button')){const q=b.getBoundingClientRect();if(q.height<44||q.width<44)bad.push('klein');const t=b.querySelector('span');if(t.scrollWidth>t.clientWidth+1)bad.push('Text '+t.textContent)}for(const e of B.querySelectorAll('span'))if(parseFloat(getComputedStyle(e).fontSize)<12)bad.push('Schrift');return bad}"""
OPEN="i=>{const L=document.querySelectorAll('#v-lib .libitem');L[i<0?L.length+i:i].click()}"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();err=[]
        c=await b.new_context(viewport={'width':412,'height':915},locale='de-DE',timezone_id='Europe/Berlin');q=await c.new_page();q.on('pageerror',lambda e:err.append(str(e)))
        await q.goto('file://'+OUT+'/index.html?nosplash=1');await q.wait_for_timeout(300)
        st=await q.evaluate(DATA,{'today':{'sl':7.5,'en':4,'mk':2,'wa':4},'days':60,'block':1,'done':['A']})
        async with q.expect_navigation():await q.evaluate("st=>{window.__hgLock=true;localStorage.setItem(KEY,JSON.stringify(st));location.reload()}",st)
        await q.wait_for_timeout(500);await q.evaluate("()=>{if(window.U3)U3.off=true;try{U3.off=true}catch(e){}}")# ohne Grafikchip zu langsam, geprüft wird nur die Leiste
        V="()=>localStorage.getItem(KEY)"
        for m in('kraft','yoga','warm','fight'):
            await q.evaluate("m=>{LIBMODE=m;go('lib')}",m);v0=await q.evaluate(V);await q.evaluate(OPEN,1);a=await q.evaluate(ST);L=a['l']
            await q.click('.bltw');w=await q.evaluate(ST);await q.click('.bltz');await q.click('.bltz');z=await q.evaluate(ST)
            chk(a['h']==L[1] and w['h']==L[2] and z['h']==L[0] and w['n']==f'3/{len(L)}' and w['z']==L[1] and w['w']==L[3] and w['bars']==1,f"1 {m}: Weiter und Zurück zeigen die Nachbarn ({len(L)} Übungen) {w['z']} · {w['h']} · {w['w']}")
            await q.evaluate("closeSheet()");await q.evaluate(OPEN,-1);e=await q.evaluate(ST)
            chk(z['zd'] and not z['wd'] and e['wd'] and not e['zd'] and e['h']==L[-1],f'2 {m}: am Anfang und am Ende ist die Taste gesperrt');await q.evaluate("closeSheet()")
            chk(await q.evaluate(V)==v0,f'6 {m}: Blättern schreibt nichts in den Speicher')
        await q.evaluate("()=>{LIBMODE='fight';go('lib');document.querySelectorAll('[data-ksp]')[1].click()}");await q.evaluate(OPEN,0);f=await q.evaluate(ST);await q.click('.bltw');g=await q.evaluate(ST)
        chk(1<len(f['l'])<len(L) and g['h']==f['l'][1] and g['n']==f"2/{len(f['l'])}",f"3: nur die gefilterte Auswahl {g['n']}");await q.evaluate("()=>{closeSheet();document.querySelectorAll('[data-ksp]')[0].click();LIBMODE='kraft';go('lib')}")
        IN="n=>{const b=[...document.querySelectorAll('#v-lib .libitem')].find(x=>x.querySelector('b').textContent.trim()===n).getBoundingClientRect();return b.top>=0&&b.bottom<=innerHeight&&document.querySelector('#sheetBg').hidden}"
        for art,zu in(('X',"document.querySelector('#sheet [data-close]').click()"),('Zurück-Taste',"appBack()"),('daneben tippen',"document.querySelector('#sheetBg').click()")):
            await q.evaluate("scrollTo(0,0)");await q.evaluate(OPEN,0)
            for _ in range(12):await q.click('.bltw')
            n=(await q.evaluate(ST))['h'];await q.evaluate(zu);await q.wait_for_timeout(60);chk(await q.evaluate(IN,n),f'5 {art}: Liste steht bei „{n}“')
        bad=[]
        for w,h in((360,640),(360,780),(412,915)):
            await q.set_viewport_size({'width':w,'height':h})
            for i in range(await q.evaluate("THEME_KEYS.length")):
                await q.evaluate("i=>{applyTheme(THEME_KEYS[i])}",i)
                for m,k in(('kraft',0),('yoga',20),('warm',5),('fight',8)):
                    await q.evaluate("m=>{LIBMODE=m;go('lib')}",m);await q.evaluate(OPEN,k);x=await q.evaluate(LAY);await q.evaluate("document.querySelector('#sheet').scrollTop=9e9");x+=await q.evaluate(LAY)
                    if x:bad.append((w,i,m,x))
                    await q.evaluate("closeSheet()")
        chk(not bad,f'4: Leiste sichtbar und bedienbar in allen Designs und Größen {bad[:4]}')
        await q.evaluate("m=>{LIBMODE='warm';go('lib')}");lang=await q.evaluate("()=>{const o=[];for(const m of['kraft','yoga','warm','fight']){LIBMODE=m;go('lib');const L=[...document.querySelectorAll('#v-lib .libitem')].map(x=>x.querySelector('b').textContent).sort((a,b)=>b.length-a.length);o.push(L[0])}return o}")
        print('     längste Namen',lang)
        await q.evaluate("openExSheet('bench')");t=await q.evaluate(ST);chk(t['auf'] and t['bars']==0,'6: Anleitung außerhalb der Liste ohne Leiste');await q.evaluate("closeSheet()")
        chk(not err,f'0: keine Fehler {err[:2]}');await b.close()
    print('ALLES OK' if not F else 'FEHLER',F);sys.exit(1 if F else 0)
asyncio.run(main())
