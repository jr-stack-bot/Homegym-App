#!/usr/bin/env python3
# 3.37: Bewegungen stimmig (@ Joschy)
# 1) Ellbogen beugen in die natürliche Richtung (Ausnahmen: Hände am Kopf/Rücken, Arm liegt neben dem Körper)  2) kein Ellbogen klappt um
# 3) Beine und Rumpf gehen nicht durch Bank, Kasten oder Stuhl, Hände und Füße nicht durch die Wand  4) Yoga: Ein- und Ausstieg ohne Ellbogen im Boden
import asyncio,os,sys
from playwright.async_api import async_playwright
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');OUT=os.path.abspath(os.environ.get('HOMEGYM_OUT') or os.path.join(R,'out'));F=0
def chk(c,t):
    global F
    print(('ok   ' if c else 'FAIL ')+t)
    if not c:F+=1
# Hände hinter dem Kopf, Stange auf dem Rücken, unter dem Kinn, hinter dem Rücken gefasst: Ellbogen steht seitlich ab, von der Seite sieht das wie „falsch herum“ aus
OK=set('squat pausesquat goodmorning boxsquat bbcalf crunch ballcrunch bicycle gmbw y_krokodil y_fischflattern y_ragdoll y_marichi1 y_schlaftaube y_meerjungfrau w_bwsvf w_brustwand pronepull y_faden'.split())
JS=r"""()=>{const c=(u,v)=>Math.atan2(u[0]*v[1]-u[1]*v[0],u[0]*v[0]+u[1]*v[1])*180/Math.PI,neg={},flip=[],box={},wall={};let n=0;
 for(const k in AN){const d=AN[k];if(!d||!d.A||d.view==='front')continue;n++;const T=d.tempo.reduce((a,b)=>a+b,0),N=48,bx=k==='nordicneg'?[]:d.eq.filter(e=>e.t==='box')/* dort hängen die Füße mit Absicht unter der Bank */,wl=d.eq.filter(e=>e.t==='wall');const pr={};
  for(const g of['m','f'])for(let i=0;i<N;i++){const o=animPose(d,T*i/N,g).o;
   for(const[e,h]of[['elbow','hand'],['elbow2','hand2']]){if(!o[e]||!o[h])continue;let v=c(sub(o[e],o.sh),sub(o[h],o[e]));if(d.flip)v=-v;if(v<(neg[k]??0))neg[k]=Math.round(v);
     const p=pr[g+e];if(p!=null&&p*v<0&&Math.min(Math.abs(p),Math.abs(v))>12&&Math.abs(v-p)<300)flip.push(k+':'+Math.round(p)+'>'+Math.round(v));pr[g+e]=v}
   /* Knochenlinie (Mitte) von Unter-/Oberschenkel und Rumpf darf nicht in der Fläche liegen */
   for(const e of bx)for(const[a,b]of[['hip','knee'],['knee','ankle'],['hip','knee2'],['knee2','ankle2'],['hip','sh']]){if(!o[a]||!o[b])continue;for(let s=0;s<=1;s+=.05){const x=o[a][0]+(o[b][0]-o[a][0])*s,y=o[a][1]+(o[b][1]-o[a][1])*s;
     const D=Math.min(x-e.x,e.x+e.w-x,e.y-y);if(D>(box[k]?box[k][0]:1.5))box[k]=[+D.toFixed(1),a+'-'+b,+(i/N).toFixed(2)]}}
   for(const e of wl)for(const j of['hand','hand2','ankle','ankle2','toe','toe2','hip','sh']){if(!o[j])continue;const D=(e.x<0?e.x-o[j][0]:o[j][0]-e.x);if(D>(wall[k]?wall[k][0]:.5))wall[k]=[+D.toFixed(1),j]}}}
 return{n,neg,flip:[...new Set(flip)],box,wall}}"""
YO=r"""()=>{const bad=[];let n=0;const od=drawFig;let cap;drawFig=function(x,d,o){cap=o};try{for(const y of YKEYS){const k='y_'+y;if(!AN[k]||AN[k].view==='front')continue;const c=document.createElement('canvas');c.style.cssText='position:fixed;left:0;top:0;width:60px;height:60px';document.body.appendChild(c);
 attachAnim(c,k,{g:'f'});RUN.delete(c);c._t0=0;const T=c._loop?c._loop.T:cycT(c._def);let lo=99;for(let i=0;i<60;i++){cap=null;renderCanvas(c,i/60*T*1000);if(!cap)continue;n++;for(const e of['elbow','elbow2'])if(cap[e])lo=Math.min(lo,cap[e][1])}c.remove();if(lo<-3)bad.push([k,+lo.toFixed(1)])}}finally{drawFig=od}return{n,bad}}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();q=await b.new_page(viewport={'width':360,'height':780});err=[];q.on('pageerror',lambda e:err.append(str(e)));await q.goto('file://'+OUT+'/index.html?nosplash=1');await q.wait_for_timeout(400)
        r=await q.evaluate(JS);chk(r['n']>400,f"{r['n']} Bewegungen von der Seite geprüft")
        n={k:v for k,v in r['neg'].items() if v<-45 and k not in OK};chk(not n,f'1: Ellbogen in natürlicher Richtung {n}')
        chk(not r['flip'],f"2: kein Ellbogen klappt um {r['flip'][:8]}")
        chk(not r['box'],f"3: nichts geht durch Bank, Kasten, Stuhl {r['box']}");chk(not r['wall'],f"3: nichts geht durch die Wand {r['wall']}")
        y=await q.evaluate(YO);chk(y['n']>5000 and not y['bad'],f"4: Yoga Ein-/Ausstieg, {y['n']} Bilder {y['bad'][:8]}")
        chk(not err,f'keine JS-Fehler {err[:3]}');await b.close()
    print('FAILS:',F);sys.exit(1 if F else 0)
asyncio.run(main())
