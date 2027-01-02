/* ================= 3.15 · KATEGORIE KÄMPFEN (@ Joschy) =================
   Eigene Kategorie in der Übungsbibliothek (Reiter „Kämpfen“ neben Kraft, Yoga & Dehnen und Aufwärmen): Boxen, Muay Thai/Kickboxen,
   MMA-Bodenarbeit (solo), Kondition und Fighter-Mobility für den ganzen Körper. Dazu eine eigene Kampf-Einheit 1× pro Woche
   (zusätzlich zum Kraftplan, der unverändert bleibt): Aufwärmen, Technik, Sack-/Schattenbox-Runden mit Runden-Timer, Kondition, Cool-down.
   Progression vom Einsteiger an: erst Technik und Haltung, Teep und Low Kick vor Body Kick, hohe Kicks erst später und nur auf Wunsch.
   Felder: n Name, sp Sportart (boxen · muay · mma · kondi · mob), z Ziel, lv Stufe (1 Einsteiger · 2 ab Stufe 2 · 3 später/optional),
   nd Geräte (Alternativen wie NEEDS), pt nur „mit Partner“, dos Runden bzw. Wiederholungen, sec Zeit im Plan, t Anleitung, b Atmung,
   x Achtung, an Animation (AN["f_"+k]), wp Aufwärm-Pool der Kraft-Einheiten (nur Mobility: d Tage, c Kernbereich, s Dehnen, g Gruppe, pos).
   JAI-Clip "fight_"+k: fehlt er, bleibt JAI still. Zustand S.fight (Verlauf der Kampf-Einheiten), laufende Einheit S.frun. */
const KF_SP=[["boxen","Boxen"],["muay","Muay Thai · Kickboxen"],["mma","MMA"],["kondi","Kondition"],["mob","Mobility"]];
const KF_LVN=["","Einsteiger","ab Stufe 2","später · optional"];
/* ---------- Posen-Helfer: Hüfte und Füße in Weltkoordinaten, die Beinwinkel rechnet eine 2-Gelenk-IK (Knie nach vorn) ---------- */
function kfLeg(h,a,fw){const dx=a[0]-h[0],dy=a[1]-h[1];const d=Math.min(Math.hypot(dx,dy),91.6);const base=Math.atan2(dy,dx)*180/Math.PI;const off=Math.acos(Math.min(1,d/92))*180/Math.PI;const s=fw==null?1:fw;return[base+s*off,base-s*off]}
/* Stand: f1 = hinteres (nahes) Bein, f2 = vorderes (fernes) Bein; hand = hintere Hand, hand2 = Führhand (relativ zur Schulter) */
function kfSt(hip,f1,f2,torso,x){const[t1,s1]=kfLeg(hip,f1,x&&x.fw1),[t2,s2]=kfLeg(hip,f2,x&&x.fw2);const o={at:hip.slice(),torso,thigh:t1,shin:s1,thigh2:t2,shin2:s2,foot:0,foot2:0,neck:-4,...x};delete o.fw1;delete o.fw2;return o}
const KG={hand:[15,3],hand2:[19,1],bend:-1,bend2:-1};/* Deckung: Fäuste am Kinn */
const kfG=(hip,f1,f2,torso,x)=>kfSt(hip,f1,f2,torso,{...KG,...x});
const KH=[0,88],KF1=[-20,0],KF2=[14,0];/* Grundstellung */
const KGL=[{t:"kfglove",at:"hand"},{t:"kfglove2",at:"hand2"}];/* Boxhandschuhe */
const KFIST=[{t:"kffist"}];
/* Vorderansicht: Deckung */
const KFG={yf:1,ua:-96,us:.6,fa:100,fs:1,uaL:-84,usL:.6,faL:80,fsL:1,aR:[14,0],aL:[-14,0],kR:[15,46],kL:[-15,46]};/* Fäuste an den Wangen, Ellbogen unten an den Rippen (Unterarme zeigen zur Kamera, daher verkürzt) */
const KVF={shin:186,thigh:-90,torso:10,foot:180,at:[-45.7,.2]};/* Vierfüßler wie im Aufwärmen */
const KF={
  /* ================= BOXEN ================= */
  stance:{n:"Grundstellung und Deckung",sp:"boxen",z:"Haltung · Balance · Deckung",lv:1,sec:120,dos:"2 × 1 min, locker federn",
    t:"Füße gut schulterbreit, der linke Fuß vorn (Linkshänder umgekehrt), Knie weich, Gewicht auf den Fußballen. Fäuste an die Wangen, Ellbogen vor den Rippen, Kinn leicht gesenkt. Locker auf der Stelle federn, die Deckung bleibt oben.",
    b:"Ruhig durch die Nase atmen, Schultern locker.",x:"Nicht auf den Fersen stehen und nicht mit durchgestreckten Knien. Schultern nicht hochziehen.",
    an:{anchor:"hip",A:kfG([0,88],KF1,KF2,84),B:kfG([0,86],KF1,KF2,85,{neck:-6}),eq:KFIST,floor:0,tempo:[.45,.05,.45,.05],ph:["Federn","Federn"]}},
  footwork:{n:"Fußarbeit Schritt vor und zurück",sp:"boxen",z:"Fußarbeit · Balance",lv:1,sec:120,dos:"2 × 1 min",
    t:"Aus der Grundstellung: Vorderer Fuß macht einen kurzen Schritt nach vorn, der hintere zieht gleich nach. Zurück genauso: hinterer Fuß zuerst. Die Füße kreuzen nie, der Abstand bleibt gleich.",
    b:"Gleichmäßig atmen, bei jedem Schritt kurz ausatmen.",x:"Kleine Schritte, nicht springen. Die Deckung bleibt oben.",
    an:{anchor:"hip",A:kfG([0,88],KF1,KF2,84),B:kfG([14,88],[-6,0],[28,0],84),K:[{t:.5,...kfG([8,87],KF1,[28,0],84)}],eq:KFIST,floor:0,tempo:[.7,.25,.7,.25],ph:["Vor","Zurück"]}},
  jab:{n:"Jab Führhand gerade",sp:"boxen",z:"Führhand · Schulter · Timing",lv:1,sec:120,dos:"2 × 1 min · 20–30 Jabs",
    t:"Aus der Deckung die vordere Faust gerade nach vorn schnellen lassen, die Faust dreht am Ende nach innen. Sofort auf demselben Weg zurück ans Kinn. Die hintere Hand bleibt an der Wange.",
    b:"Bei jedem Schlag kurz und scharf ausatmen.",x:"Arm nicht ganz durchstrecken, Ellbogen nicht überstrecken. Bei Schulterbeschwerden locker und halb so schnell.",
    an:{anchor:"hip",A:kfG(KH,KF1,KF2,84),B:kfG([2,88],KF1,KF2,82,{hand2:[56,4]}),eq:KFIST,floor:0,tempo:[.16,.1,.24,.6],ph:["Jab","Deckung"]}},
  cross:{n:"Cross Schlaghand gerade",sp:"boxen",z:"Schlaghand · Hüftdrehung",lv:1,sec:120,dos:"2 × 1 min · 20–30 Crosses",
    t:"Die hintere Faust gerade zum Ziel schlagen. Die Kraft kommt aus dem hinteren Fuß: Ferse hebt sich, Hüfte und Schulter drehen mit. Sofort zurück in die Deckung.",
    b:"Beim Schlag kurz ausatmen.",x:"Nicht nach vorn fallen, das Kinn bleibt hinter der Schulter. Ellbogen nie ganz durchstrecken.",
    an:{anchor:"hip",A:kfG(KH,KF1,KF2,84),B:kfG([4,88],[-18,4],KF2,80,{hand:[56,6],foot:-24}),eq:KFIST,floor:0,tempo:[.2,.1,.26,.6],ph:["Cross","Deckung"]}},
  hook:{n:"Haken mit der Führhand",sp:"boxen",z:"Schulter · Rumpfdrehung",lv:1,sec:120,dos:"2 × 1 min · je 15–20 Haken",
    t:"Aus der Deckung den Ellbogen anheben, bis er etwa auf Höhe der Faust ist, Unterarm waagerecht, Winkel etwa 90 Grad. Die Faust kommt von außen zur Mitte: Drehung aus Hüfte und vorderem Fuß, der Arm schwingt als Ganzes mit. Danach sofort zurück an die Wange.",
    b:"Beim Haken kurz ausatmen.",x:"Arm nicht weit ausholen und nicht hinter den Körper ziehen. Schulter schmerzfrei halten, sonst kleiner und langsamer.",
    an:{view:"front",A:{...KFG,hx:0,lean:0},B:{...KFG,ua:-5,us:.6,fa:178,fs:.7,hx:-3,lean:-4,aR:[12,2],kR:[13,47]},K:[{t:.45,ua:-34,us:.72,fa:62,fs:.72,hx:-1,lean:-1}],K2:[{t:.5,ua:-50,us:.66,fa:140,fs:.85,hx:-2,lean:-2}]/* zurück auf kurzem Weg an die Wange */,eq:KFIST,tempo:[.34,.12,.36,.6],ph:["Haken","Deckung"]}},
  uppercut:{n:"Aufwärtshaken",sp:"boxen",z:"Beine · Hüfte · Schlaghand",lv:1,sec:120,dos:"2 × 1 min · je 15 Aufwärtshaken",
    t:"Leicht in die Knie gehen und die hintere Hüfte nach vorn drehen. Die Faust kommt von unten senkrecht nach oben, Handfläche zeigt zu dir, der Ellbogen bleibt gebeugt. Zurück in die Deckung.",
    b:"Beim Hochkommen ausatmen.",x:"Nicht weit ausholen und den Arm nicht fallen lassen. Knie zeigen in Richtung Zehen.",
    an:{anchor:"hip",A:kfG([0,85],KF1,KF2,82,{hand:[12,-10]}),B:kfG([3,89],KF1,KF2,86,{hand:[24,14]}),K:[{t:.4,...kfG([1,86],KF1,KF2,83,{hand:[20,-4]})}],eq:KFIST,floor:0,tempo:[.28,.12,.3,.5],ph:["Hoch","Deckung"]}},
  jabcross:{n:"Kombination Jab und Cross",sp:"boxen",z:"Kombination · Rhythmus",lv:1,sec:120,dos:"2 × 1 min · 15–20 Kombinationen",
    t:"Jab und gleich danach der Cross: eins, zwei. Die erste Hand kommt zurück, während die zweite rausgeht. Danach beide Fäuste an die Wangen und kurz bewegen.",
    b:"Bei jedem Schlag kurz ausatmen: tsch, tsch.",x:"Nicht nach vorn fallen, Kinn unten. Lieber sauber als schnell.",
    an:{anchor:"hip",A:kfG(KH,KF1,KF2,84),B:kfG([4,88],[-18,4],KF2,80,{hand:[56,6],foot:-24}),K:[{t:.4,...kfG([2,88],KF1,KF2,82,{hand2:[56,4]})}],eq:KFIST,floor:0,tempo:[.45,.12,.3,.6],ph:["Eins zwei","Deckung"]}},
  combo3:{n:"Kombination Jab Cross Haken",sp:"boxen",z:"Kombination · Rumpfdrehung",lv:2,sec:120,dos:"2 × 1 min · 10–15 Kombinationen",
    t:"Jab, Cross und mit der Führhand der Haken: eins, zwei, drei. Der Cross dreht die Hüfte nach vorn, der Haken dreht sie zurück. Danach Deckung und ein kleiner Schritt.",
    b:"Bei jedem Schlag kurz ausatmen.",x:"Erst langsam, bis die Drehung sitzt. Den Haken nicht weit ausholen, Schulter schmerzfrei.",
    an:{anchor:"hip",A:kfG(KH,KF1,KF2,84),B:kfG([1,88],KF1,KF2,84,{hand2:[30,6],bend2:1}),K:[{t:.3,...kfG([2,88],KF1,KF2,82,{hand2:[56,4]})},{t:.62,...kfG([4,88],[-18,4],KF2,80,{hand:[56,6],foot:-24})}],eq:KFIST,floor:0,tempo:[.75,.12,.35,.6],ph:["Eins zwei drei","Deckung"]}},
  slip:{n:"Abtauchen seitlich (Slip)",sp:"boxen",z:"Ausweichen · Rumpf · Beine",lv:1,sec:120,dos:"2 × 1 min · im Wechsel links und rechts",
    t:"Aus der Deckung den Kopf mit einer kleinen Drehung und leichtem Kniebeugen seitlich aus der Schlaglinie nehmen, gerade so weit, dass ein gerader Schlag am Kopf vorbeigeht. Zurück in die Mitte, dann zur anderen Seite.",
    b:"Beim Abtauchen ausatmen.",x:"Nur kleine Bewegung aus Hüfte und Knien, nicht weit zur Seite kippen. Augen bleiben vorn.",
    an:{view:"front",A:{...KFG,hx:-6,hy:88,lean:-9,aR:[14,0],aL:[-14,0],kR:[17,45],kL:[-14,45]},B:{...KFG,hx:6,hy:88,lean:9,aR:[14,0],aL:[-14,0],kR:[14,45],kL:[-17,45]},K:[{t:.5,...KFG,hx:0,hy:91,lean:0}],eq:KFIST,tempo:[.45,.3,.45,.3],ph:["Links","Rechts"]}},
  roll:{n:"Abrollen unter dem Haken",sp:"boxen",z:"Ausweichen · Beine · Rumpf",lv:2,sec:120,dos:"2 × 1 min · im Wechsel",
    t:"In einem U unter einem gedachten Haken durchtauchen: Knie beugen, den Oberkörper tief zur einen Seite führen und auf der anderen Seite wieder hochkommen. Die Deckung bleibt an den Wangen.",
    b:"Beim Abtauchen ausatmen, beim Hochkommen einatmen.",x:"Aus den Knien tauchen, nicht aus dem Rücken. Kopf nicht unter die Hüfte senken. Bei Hüft- oder Knieproblemen flacher.",
    an:{view:"front",A:{...KFG,hx:-7,hy:88,lean:-8,aR:[16,0],aL:[-16,0]},B:{...KFG,hx:7,hy:88,lean:8,aR:[16,0],aL:[-16,0]},K:[{t:.5,...KFG,hx:0,hy:70,lean:0,aR:[16,0],aL:[-16,0],kR:[25,40],kL:[-25,40]}],eq:KFIST,tempo:[.9,.3,.9,.3],ph:["Durchtauchen","Zurück"]}},
  /* ================= MUAY THAI · KICKBOXEN ================= */
  teep:{n:"Teep Fußstoß nach vorn",sp:"muay",z:"Hüftbeuger · Gesäß · Balance",lv:1,sec:120,dos:"2 × 1 min · je Bein 10",
    t:"Vorderes Knie zur Brust heben, dann den Fuß mit der Sohle gerade nach vorn stoßen, als würdest du eine Tür aufdrücken. Die Hüfte schiebt mit. Fuß zurückziehen und wieder in die Grundstellung.",
    b:"Beim Stoß ausatmen.",x:"Standbein leicht gebeugt, Oberkörper nur wenig zurück. Erst auf Bauchhöhe, nicht höher. Hüfte schmerzfrei halten.",
    /* 3.19 (@ Joschy): Knie erst zur Brust (Kammer), dann das Bein fast gestreckt auf Bauchhöhe nach vorn, Sohle voraus (Zehen hoch),
       Hüfte schiebt mit, Oberkörper leicht zurück; das Standbein bleibt auf dem Ballen stehen (plantToe), keine Knie-Korrekturen mehr */
    an:{anchor:"hip",plantToe:1,A:kfG(KH,KF1,KF2,84),B:kfG([4,90],[-8,0],KF2,97,{thigh2:4,shin2:-4,foot2:84}),K:[{t:.45,...kfG([0,89],[-8,0],KF2,91,{thigh2:42,shin2:-62,foot2:10})}],eq:KFIST,floor:0,tempo:[.5,.2,.5,.6],ph:["Stoßen","Zurück"]}},
  lowkick:{n:"Low Kick zum Oberschenkel",sp:"muay",z:"Hüfte · Rumpfdrehung · Balance",lv:1,sec:120,dos:"2 × 1 min · je Seite 10",
    t:"Mit dem hinteren Bein: Standfuß auf dem Ballen nach außen drehen (Ferse hebt leicht ab), Hüfte dreht mit, Oberkörper bleibt aufrecht. Das Schienbein schwingt fast gestreckt auf Oberschenkelhöhe des Gegners. Der Arm auf der Kickseite schwingt nach hinten, die andere Hand schützt das Kinn.",
    b:"Beim Treffpunkt ausatmen.",x:"Am Sack nur mit Schienbeinschonern. Locker anfangen, nicht voll durchziehen. Bei Hüftschmerz kleiner und langsamer.",
    /* 3.19 (@ Joschy): echter Low Kick: das hintere Bein schwingt fast gestreckt und tief von hinten herum (keine Knie-Kammer wie beim
       Vorwärtskick), Treffpunkt Schienbein auf Oberschenkelhöhe, Fuß gestreckt; Hüfte dreht ein, Oberkörper bleibt aufrecht (leicht zurück), der
       Arm der Kickseite schwingt nach unten hinten, die Führhand deckt das Kinn; der Standfuß dreht auf dem Ballen (Ferse hoch, plantToe 2) */
    an:{anchor:"hip",plantToe:2,A:kfG(KH,KF1,KF2,84),B:kfG([6,89],KF1,[14,4],92,{thigh:-24,shin:-12,foot:-14,foot2:-16,hand:[-20,-40],hand2:[16,8],neck:-8}),K:[{t:.42,...kfG([2,89],KF1,[14,3],89,{thigh:-48,shin:-126,foot:-62,foot2:-12,hand:[-6,-28],hand2:[17,6]})}],eq:KFIST,floor:0,tempo:[.45,.15,.5,.6],ph:["Kick","Zurück"]}},
  checkblock:{n:"Low Kick abblocken (Check)",sp:"muay",z:"Hüftbeuger · Balance",lv:1,sec:120,dos:"2 × 1 min · im Wechsel",
    t:"Das vordere Knie schnell anheben und leicht nach außen drehen, das Schienbein zeigt schräg nach vorn: So fängt es einen Low Kick ab. Die Deckung bleibt oben. Fuß zurück und wieder federn.",
    b:"Beim Anheben ausatmen.",x:"Auf dem Standbein stabil bleiben, Knie leicht gebeugt. Erst langsam, bis die Balance sicher ist.",
    an:{anchor:"hip",plantToe:1,A:kfG(KH,KF1,KF2,84),B:kfG([-2,90],[-10,0],[30,50],86,{fw2:1}),eq:KFIST,floor:0,tempo:[.3,.3,.35,.6],ph:["Knie hoch","Zurück"]}},
  bodykick:{n:"Body Kick zur Rippe",sp:"muay",z:"Hüfte · Rumpfdrehung · Beweglichkeit",lv:2,sec:120,dos:"2 × 1 min · je Seite 8",
    t:"Wie der Low Kick, nur höher: auf dem Standballen drehen, Hüfte ganz eindrehen, das Schienbein trifft auf Rippenhöhe. Der Arm der Kickseite schwingt nach hinten, die andere Hand bleibt am Kinn.",
    b:"Beim Treffpunkt ausatmen.",x:"Erst wenn der Low Kick sauber sitzt. Nur so hoch, wie die Hüfte schmerzfrei mitgeht. Am Sack nur mit Schienbeinschonern.",
    an:{anchor:"hip",plantToe:2,A:kfG(KH,KF1,KF2,84),B:kfG([4,91],[86,72],KF2,104,{hand:[-10,-26],foot:10}),K:[{t:.45,...kfG([3,90],[44,28],KF2,94,{hand:[10,-14]})}],eq:KFIST,floor:0,tempo:[.5,.15,.55,.6],ph:["Kick","Zurück"]}},
  highkick:{n:"Hoher Kick (optional)",sp:"muay",z:"Hüfte · Beweglichkeit · Balance",lv:3,sec:120,dos:"2 × 1 min · je Seite 5, langsam",
    t:"Nur auf Wunsch und erst später: wie der Body Kick, das Bein schwingt bis auf Schulter- oder Kopfhöhe. Langsam beginnen und nur so hoch, wie die Hüfte sauber mitgeht.",
    b:"Beim Treffpunkt ausatmen.",x:"Optional. Nicht mit Schwung über die Grenze, die Hüfte muss vorher warm sein. Bei Hüft- oder Leistenziehen sofort tiefer kicken.",
    an:{anchor:"hip",plantToe:2,A:kfG(KH,KF1,KF2,84),B:kfG([4,92],[74,140],KF2,112,{hand:[-10,-24],foot:20}),K:[{t:.45,...kfG([3,90],[52,50],KF2,98,{hand:[10,-12]})}],eq:KFIST,floor:0,tempo:[.6,.2,.65,.7],ph:["Kick","Zurück"]}},
  knee:{n:"Gerades Knie",sp:"muay",z:"Hüftbeuger · Rumpf",lv:1,sec:120,dos:"2 × 1 min · je Seite 10",
    t:"Hände greifen einen gedachten Nacken und ziehen nach unten, gleichzeitig das hintere Knie nach vorn oben stoßen, die Hüfte schiebt nach vorn. Fuß zurück und wieder in die Grundstellung.",
    b:"Beim Knie ausatmen.",x:"Oberkörper bleibt aufrecht, nicht rund machen. Standbein leicht gebeugt.",
    an:{anchor:"hip",plantToe:2,A:kfG(KH,KF1,KF2,84,{hand:[24,14],hand2:[28,12]}),B:kfG([6,90],[14,60],KF2,96,{hand:[22,-2],hand2:[26,-4],foot:-60,fw1:1}),eq:KFIST,floor:0,tempo:[.35,.15,.4,.5],ph:["Knie","Zurück"]}},
  clinchknee:{n:"Clinch-Knie am Sack",sp:"muay",z:"Hüftbeuger · Rumpf · Griff",lv:1,sec:120,nd:[["bag"]],dos:"2 × 1 min · im Wechsel",
    t:"Den Sack oben mit beiden Händen umfassen wie einen Nacken, Ellbogen eng. Den Sack leicht zu dir ziehen und abwechselnd die Knie nach vorn in den Sack stoßen. Zwischen den Knien kurz auf den Ballen umsetzen.",
    b:"Bei jedem Knie ausatmen.",x:"Mit kontrollierter Kraft, nicht voll durchziehen bei Schmerzen in Knie oder Hüfte. Den Sack nicht reißen.",
    an:{anchor:"hip",A:kfSt([-6,88],[-26,0],[6,0],90,{hand:[38,6],hand2:[40,4]}),B:kfSt([-2,90],[12,64],[6,0],96,{hand:[38,8],hand2:[40,6],foot:-60}),eq:[{t:"bag",x:48},...KGL],floor:0,tempo:[.35,.15,.4,.5],ph:["Knie","Umsetzen"]}},
  elbow:{n:"Ellbogen waagerecht",sp:"muay",z:"Schulter · Rumpfdrehung",lv:2,sec:120,dos:"2 × 1 min · je Seite 10",
    t:"Den Arm der Schlagseite eng anwinkeln, die Faust kommt zur eigenen Schulter. Den Ellbogen auf Kinnhöhe waagerecht nach vorn ziehen, Hüfte und Schulter drehen mit. Die andere Hand bleibt am Kinn.",
    b:"Beim Ellbogen ausatmen.",x:"Kurz und eng schlagen, nicht weit ausholen. Am Sack nur leicht und nur mit Bandagen.",
    an:{anchor:"hip",A:kfG(KH,KF1,KF2,84),B:kfG([3,88],[-18,3],KF2,80,{hand:[4,16],foot:-20}),K:[{t:.4,...kfG([1,88],KF1,KF2,82,{hand:[8,10]})}],eq:KFIST,floor:0,tempo:[.28,.12,.3,.6],ph:["Ellbogen","Deckung"]}},
  /* ================= MMA (solo) ================= */
  sprawl:{n:"Sprawl",sp:"mma",z:"Ganzkörper · Hüfte · Kondition",lv:1,sec:60,dos:"3 × 30 s · ca. 6–10 Sprawls",
    t:"Aus der Grundstellung die Hände zum Boden, die Beine schnell nach hinten schießen und die Hüfte flach zum Boden drücken, Brust oben. Sofort die Füße wieder unter den Körper holen und in die Deckung aufrichten.",
    b:"Beim Rausschießen ausatmen.",x:"Hüfte zum Boden, nicht ins Hohlkreuz fallen. Für den Anfang langsam und mit den Knien zuerst ablegen. Handgelenke weich abfangen.",
    an:{anchor:"hip",A:kfG(KH,KF1,KF2,84),B:{at:[-14,16],torso:16,thigh:-176,shin:-178,thigh2:-174,shin2:-178,foot:-90,foot2:-90,neck:22,hand:[2,-27],hand2:[6,-27],bend:-1,bend2:-1},K:[{t:.2,at:[-4,90],torso:44,thigh:-112,shin:-120,thigh2:-108,shin2:-114,foot:0,foot2:0,neck:8,hand:[14,-26],hand2:[18,-26]},{t:.45,at:[-8,44],torso:24,thigh:-150,shin:-160,thigh2:-148,shin2:-160,foot:-30,foot2:-30,neck:12,hand:[2,-46],hand2:[6,-46]}],eq:KFIST,floor:0,tempo:[.75,.35,.8,.5],ph:["Rausschießen","Aufstehen"]}},
  levelchange:{n:"Abtauchen zum Takedown (Level-Wechsel)",sp:"mma",z:"Beine · Hüfte · Rumpf",lv:1,sec:60,dos:"3 × 30 s · ca. 8 Wiederholungen",
    t:"Aus der Grundstellung die Hüfte tief senken, als wolltest du unter einem Schlag durchtauchen: Knie beugen, Rücken gerade, Kopf oben, Hände vor dem Gesicht. Kurz halten und wieder hochkommen.",
    b:"Beim Abtauchen ausatmen.",x:"Aus den Beinen senken, nicht den Rücken rund machen. Knie zeigen über die Zehen. Bei Kniebeschwerden weniger tief.",
    an:{anchor:"hip",A:kfG(KH,KF1,KF2,84),B:kfSt([-2,58],[-26,0],[24,0],56,{hand:[18,-2],hand2:[22,-4],neck:20}),K:[{t:.5,...kfSt([-1,74],[-24,0],[20,0],70,{hand:[14,4],hand2:[19,2],neck:8})}],eq:KFIST,floor:0,tempo:[.6,.3,.6,.5],ph:["Abtauchen","Hoch"]}},
  shrimp:{n:"Shrimp Hüftflucht am Boden",sp:"mma",z:"Hüfte · Rumpf · Bodenbewegung",lv:1,sec:60,dos:"2 × 30 s · ca. 6 je Seite",
    t:"Auf dem Rücken liegen, Füße aufgestellt. Über die Schulter auf die Seite drehen, mit dem Fuß abdrücken und die Hüfte weit nach hinten schieben, die Hände drücken einen gedachten Gegner weg. Zurück auf den Rücken, andere Seite.",
    b:"Beim Wegschieben ausatmen.",x:"Kopf nicht in den Boden drücken, Kinn leicht zur Brust. Auf einer Matte üben.",
    an:{anchor:"hip",mat:1,A:{at:[0,9],torso:176,thigh:52,shin:-60,thigh2:58,shin2:-58,foot:0,foot2:0,neck:-20,hand:[20,24],hand2:[22,26]},B:{at:[-38,12],torso:172,thigh:-4,shin:-8,thigh2:23.6,shin2:-27.8,foot:0,foot2:0,neck:-24,hand:[34,18],hand2:[36,20]},K:[{t:.4,at:[-14,14],torso:174,thigh:30,shin:-40,thigh2:44,shin2:-50,hand:[28,22],hand2:[30,24]}],eq:[],floor:0,tempo:[.9,.4,1,.4],ph:["Hüfte weg","Zurück"]}},
  techstand:{n:"Technisches Aufstehen",sp:"mma",z:"Ganzkörper · Hüfte · Schulter",lv:1,sec:60,dos:"2 × 30 s · ca. 4 je Seite",
    t:"Im Sitzen: eine Hand hinten aufstützen, den Fuß der anderen Seite aufstellen. Hüfte anheben, das freie Bein unter dem Körper nach hinten durchziehen und in einen sicheren Ausfallschritt kommen, Hände vor dem Gesicht. Wieder hinsetzen, andere Seite.",
    b:"Beim Anheben der Hüfte ausatmen.",x:"Stützhand mit gebeugtem Ellbogen, Schulter nicht überstrecken. Langsam üben, die Hüfte mit Kraft heben, nicht schwingen.",
    an:{anchor:"hip",mat:1,A:{at:[0,10],torso:120,thigh:38,shin:-52,thigh2:30,shin2:-40,foot:0,foot2:0,neck:-6,handAt:[-28,0],bend:1,hand2:[18,-12]},B:kfSt([-4,86],[24,0],[-26,0],84,{handAt:[16,147],bend:1,hand2:[15,8],neck:-4}),K:[{t:.3,...kfSt([8,32],[64,1],[42,10],108,{handAt:[-28,0],hand2:[20,-8],neck:-8})},{t:.47,...kfSt([0,52],[64,1],[0,0],96,{handAt:[-28,0],hand2:[20,-6],neck:-6}),thigh2:-40,shin2:175,foot2:180},{t:.62,...kfSt([-6,50],[40,0],[-70,4],76,{handAt:[-14,30],hand2:[18,0],neck:-4,foot2:180})},{t:.82,...kfSt([-5,68],[30,0],[-44,0],80,{handAt:[16,100],hand2:[18,4],neck:-4})}],eq:[],floor:0,tempo:[1.8,.4,1.4,.6],ph:["Aufstehen","Hinsetzen"]}},
  gnp:{n:"Ground and Pound am Sack",sp:"mma",z:"Schulter · Rumpf · Kondition",lv:1,sec:120,nd:[["bag","gloves"]],dos:"2–3 × 1 min",
    t:"Den Sack flach auf die Matte legen und davor auf beide Knie gehen (kniebreit auseinander), Hüfte über den Knien. Abwechselnd mit den Fäusten von oben in den Sack schlagen, nach jedem Schlag Hand zurück und Oberkörper wieder aufrichten.",
    b:"Bei jedem Schlag kurz ausatmen.",x:"Nur mit Handschuhen schlagen und nicht voll durchziehen bei Schmerzen in Handgelenk oder Schulter. Auf einer Matte knien, Knie weich polstern.",
    an:{anchor:"hip",A:{at:[-6,52],torso:86,thigh:-84,shin:184,thigh2:-100,shin2:182,foot:184,foot2:182,neck:-14,hand:[14,8],hand2:[18,6]},B:{at:[-4,51],torso:50,thigh:-80,shin:184,thigh2:-96,shin2:182,foot:184,foot2:182,neck:-24,hand:[10,-56],hand2:[18,6]},eq:[{t:"kfbagF",x:16,w:86},...KGL],floor:0,tempo:[.22,.08,.3,.4],ph:["Schlag","Hoch"]}},
  bridge:{n:"Brücke und Drehen (Upa)",sp:"mma",z:"Gesäß · Hüfte · Rumpf",lv:1,sec:60,dos:"2 × 30 s · ca. 6 je Seite",
    t:"Auf dem Rücken, Füße nah am Po aufgestellt. Die Hüfte explosiv hoch drücken und über eine Schulter nach hinten oben drehen, als würdest du jemanden abwerfen. Kontrolliert zurück und zur anderen Seite.",
    b:"Beim Hochdrücken ausatmen.",x:"Über die Schulter drehen, nicht auf den Nacken. Kein Hohlkreuz, das Gesäß arbeitet.",
    an:{anchor:"hip",mat:1,A:{at:[0,9],torso:176,thigh:50,shin:-62,thigh2:56,shin2:-60,foot:0,foot2:0,neck:-18,upper:-178,fore:-178,upper2:-176,fore2:-176},B:{at:[0,40],torso:212,thigh:11,shin:-83,thigh2:14,shin2:-80,foot:0,foot2:0,neck:-34,upper:-178,fore:-178,upper2:120,fore2:110},eq:[],floor:0,tempo:[.6,.4,.8,.5],ph:["Hoch und drehen","Ablegen"]}},
  /* ================= KONDITION ================= */
  seil:{n:"Springseil Grundsprung",sp:"kondi",z:"Waden · Kondition · Rhythmus",lv:1,sec:180,nd:[["rope"]],dos:"3 × 1 min · 30 s Pause",
    t:"Seil hinter den Fersen, Ellbogen nah am Körper, die Handgelenke drehen das Seil. Auf den Fußballen kleine Sprünge, gerade so hoch, dass das Seil durchpasst.",
    b:"Gleichmäßig und locker weiteratmen.",x:"Nur kleine Sprünge, weich auf den Ballen landen. Bei Waden- oder Achillessehnenziehen Pause.",
    an:{anchor:"foot",A:{shin:-90,thigh:-90,torso:88,at:[0,0],upper:-78,fore:-30,foot:0,neck:-2},B:{shin:-88,thigh:-92,torso:88,at:[0,8],upper:-80,fore:-24,foot:-38,neck:-2},eq:[{t:"rope"}],floor:0,tempo:[.2,.03,.2,.03],ph:["",""]}},
  seilboxer:{n:"Springseil Boxer-Schritt",sp:"kondi",z:"Waden · Koordination · Kondition",lv:1,sec:180,nd:[["rope"]],dos:"3 × 1 min · 30 s Pause",
    t:"Wie der Grundsprung, aber das Gewicht wechselt bei jedem Seildurchgang leicht von einem Fuß auf den anderen, wie ein lockeres Tänzeln. Der andere Fuß tippt nur kurz auf.",
    b:"Gleichmäßig atmen.",x:"Locker bleiben, nicht hoch springen. Bei Wadenziehen langsamer oder Pause.",
    an:{anchor:"hip",A:{at:[0,96],torso:88,thigh:-90,shin:-90,thigh2:-80,shin2:-104,foot:0,foot2:-16,neck:-2,upper:-78,fore:-30},B:{at:[0,96],torso:88,thigh:-80,shin:-104,thigh2:-90,shin2:-90,foot:-16,foot2:0,neck:-2,upper:-80,fore:-26},eq:[{t:"rope"}],floor:4,tempo:[.24,.02,.24,.02],ph:["",""]}},
  shadow:{n:"Schattenboxen-Runde",sp:"kondi",z:"Technik · Kondition · Fußarbeit",lv:1,sec:180,dos:"Runden je 2–3 min · 1 min Pause",
    t:"Frei boxen gegen einen gedachten Gegner: Jab, Cross, Haken, dazu Schritte, Abtauchen und Deckung. Locker und mit Tempo-Wechseln, die Technik bleibt sauber. Zur Rundenansage gibt es den Gong.",
    b:"Bei jedem Schlag kurz ausatmen, in den Bewegungspausen ruhig weiteratmen.",x:"Arme nie ganz durchstrecken. Bei Schulterschmerz nur gerade Schläge und langsamer.",
    an:{anchor:"hip",A:kfG(KH,KF1,KF2,84),B:kfG([10,86],[-10,0],[26,0],84,{neck:-6}),K:[{t:.15,...kfG([2,88],KF1,KF2,82,{hand2:[56,4]})},{t:.32,...kfG([4,88],[-18,4],KF2,80,{hand:[56,6],foot:-24})},{t:.5,...kfG([2,85],KF1,KF2,78,{neck:-10})},{t:.7,...kfG([6,87],KF1,[24,0],84)}],eq:KFIST,floor:0,tempo:[1.6,.2,1,.3],ph:["Kombination","Bewegen"]}},
  bagrnd:{n:"Sandsack-Runde",sp:"kondi",z:"Technik · Kraftausdauer · Kondition",lv:1,sec:180,nd:[["bag","gloves"]],dos:"Runden je 2–3 min · 1 min Pause",
    t:"Mit Handschuhen am Sack: Kombinationen schlagen, nach jeder Kombination aus der Linie bewegen und den Sack umkreisen. Die App sagt pro Runde an, welche Techniken dran sind.",
    b:"Bei jedem Schlag kurz ausatmen.",x:"Immer mit Handschuhen und Bandagen schlagen, Faust fest, Handgelenk gerade. Nicht voll durchziehen bei Schmerzen. Kicks am Sack nur mit Schienbeinschonern.",
    an:{anchor:"hip",A:kfG([-4,88],[-24,0],[10,0],84),B:kfG([0,88],[-22,4],[10,0],80,{hand:[50,6],foot:-24}),K:[{t:.35,...kfG([-2,88],[-24,0],[10,0],82,{hand2:[48,4]})},{t:.7,...kfG([-4,88],[-24,0],[10,0],84)}],eq:[{t:"bag",x:62},...KGL],floor:0,tempo:[.6,.12,.35,.5],ph:["Kombination","Deckung"]}},
  burnout:{n:"Tempo-Geraden am Sack",sp:"kondi",z:"Schultern · Kondition",lv:2,sec:60,nd:[["bag","gloves"]],dos:"3 × 20 s Vollgas · 40 s Pause",
    t:"Dicht am Sack, Füße fest: schnelle, kurze Geraden im Wechsel, so viele wie sauber möglich. Danach locker ausschütteln.",
    b:"Kurz und rhythmisch ausatmen.",x:"Kurze Schläge, nicht ganz durchstrecken. Mit Handschuhen. Bei Schulter- oder Handgelenkschmerz sofort locker werden.",
    an:{anchor:"hip",A:kfG([-4,86],[-24,0],[12,0],82,{hand:[38,8],hand2:[20,8]}),B:kfG([-4,86],[-24,0],[12,0],82,{hand:[14,10],hand2:[40,6]}),eq:[{t:"bag",x:50},...KGL],floor:0,tempo:[.14,0,.14,0],ph:["Links","Rechts"]}},
  /* ================= PARTNER · PRATZEN (nur „mit Partner“) ================= */
  padjab:{n:"Pratzen Jab und Cross",sp:"boxen",pt:1,z:"Treffgenauigkeit · Timing",lv:1,sec:180,nd:[["partner","gloves"]],dos:"Runden je 2 min · 1 min Pause",
    t:"Der Partner hält die Pratzen auf Kopfhöhe vor sich. Er ruft „eins“ oder „eins zwei“, du schlägst Jab bzw. Jab und Cross mitten auf die Pratze und gehst sofort zurück in die Deckung.",
    b:"Bei jedem Schlag kurz ausatmen.",x:"Der Partner hält locker gegen, nicht entgegenschlagen. Mit Handschuhen, Arme nie ganz durchstrecken.",
    an:{anchor:"hip",A:kfG(KH,KF1,KF2,84),B:kfG([4,88],[-18,4],KF2,80,{hand:[50,6],foot:-24}),K:[{t:.4,...kfG([2,88],KF1,KF2,82,{hand2:[52,5]})}],eq:[{t:"kfmitt",x:64,y:150},...KGL],floor:0,tempo:[.45,.12,.3,.6],ph:["Eins zwei","Deckung"]}},
  padcombo:{n:"Pratzen Haken-Kombinationen",sp:"boxen",pt:1,z:"Kombination · Rumpfdrehung",lv:2,sec:180,nd:[["partner","gloves"]],dos:"Runden je 2 min · 1 min Pause",
    t:"Der Partner dreht eine Pratze zur Seite: Jab, Cross und Haken auf die gedrehte Pratze. Er ruft die Kombination, du schlägst sauber und bewegst dich danach.",
    b:"Bei jedem Schlag kurz ausatmen.",x:"Haken eng schlagen, nicht ausholen. Partner hält locker gegen. Schulter schmerzfrei.",
    an:{anchor:"hip",A:kfG(KH,KF1,KF2,84),B:kfG([1,88],KF1,KF2,84,{hand2:[30,6],bend2:1}),K:[{t:.3,...kfG([2,88],KF1,KF2,82,{hand2:[52,5]})},{t:.62,...kfG([4,88],[-18,4],KF2,80,{hand:[50,6],foot:-24})}],eq:[{t:"kfmitt",x:64,y:150},...KGL],floor:0,tempo:[.75,.12,.35,.6],ph:["Eins zwei drei","Deckung"]}},
  padslip:{n:"Pratzen Abtauchen und Kontern",sp:"boxen",pt:1,z:"Ausweichen · Reaktion",lv:2,sec:180,nd:[["partner","gloves"]],dos:"Runden je 2 min · 1 min Pause",
    t:"Der Partner schwingt die Pratze langsam auf Kopfhöhe nach dir. Du tauchst mit den Knien darunter weg und konterst sofort mit einem Cross auf die andere Pratze.",
    b:"Beim Abtauchen ausatmen, beim Konter kurz ausatmen.",x:"Der Partner schwingt langsam und kontrolliert, ohne zu treffen. Nicht mit dem Kopf voraus abtauchen.",
    an:{anchor:"hip",A:kfG(KH,KF1,KF2,84),B:kfG([4,88],[-18,4],KF2,80,{hand:[50,6],foot:-24}),K:[{t:.4,...kfG([0,74],[-24,0],[18,0],72,{neck:-10})}],eq:[{t:"kfmitt",x:62,y:150},...KGL],floor:0,tempo:[.8,.12,.35,.6],ph:["Abtauchen und Konter","Deckung"]}},
  padknee:{n:"Pratzen Knie",sp:"muay",pt:1,z:"Hüftbeuger · Rumpf",lv:1,sec:180,nd:[["partner"]],dos:"Runden je 2 min · 1 min Pause",
    t:"Der Partner hält die Pratzen übereinander vor seinen Bauch. Du greifst seine Schultern locker im Clinch und stößt abwechselnd die Knie mitten auf die Pratzen.",
    b:"Bei jedem Knie ausatmen.",x:"Mit kontrollierter Kraft, der Partner hält fest gegen. Oberkörper aufrecht.",
    an:{anchor:"hip",A:kfSt([-6,88],[-26,0],[6,0],88,{hand:[30,10],hand2:[32,8]}),B:kfSt([-2,90],[12,64],[6,0],94,{hand:[30,10],hand2:[32,8],foot:-60}),eq:[{t:"kfmitt",x:40,y:92,v:1}],floor:0,tempo:[.35,.15,.4,.5],ph:["Knie","Umsetzen"]}},
  /* ================= FIGHTER-MOBILITY (ganzer Körper) ================= */
  f90:{n:"90-90-Wechsel im Sitzen",sp:"mob",z:"Hüfte innen und außen",lv:1,sec:60,dos:"60 s · ruhig hin und her",
    t:"Aufrecht sitzen, beide Knie etwa 90 Grad gebeugt, die Füße weit auseinander. Beide Knie gleichzeitig zur einen Seite ablegen, dann über die Mitte zur anderen Seite. Hände dürfen hinten stützen.",
    b:"Beim Ablegen ausatmen.",x:"Nur so weit ablegen, wie die Hüfte schmerzfrei mitgeht. Rücken lang, nicht rund werden.",wp:{d:"C",c:"C",s:1,g:"sitz",pos:0},
    an:{view:"front",mat:1,A:{yf:1,hy:9,aR:[36,3],aL:[-18,12],kR:[40,22],kL:[-34,6],hR:[16,92],hL:[-16,92],bR:1,bL:-1,lean:3},B:{yf:1,hy:9,aR:[18,12],aL:[-36,3],kR:[34,6],kL:[-40,22],hR:[16,92],hL:[-16,92],bR:1,bL:-1,lean:-3},K:[{t:.5,aR:[30,4],aL:[-30,4],kR:[34,34],kL:[-34,34],lean:0}],tempo:[1.6,.6,1.6,.6],ph:["Zur Seite","Zur anderen Seite"]}},
  frosch:{n:"Frosch-Schaukel",sp:"mob",z:"Hüfte innen · Leiste",lv:1,sec:60,dos:"60 s · langsam vor und zurück",
    t:"Auf die Unterarme und Knie, die Knie weit auseinander, Unterschenkel parallel. Das Gesäß langsam nach hinten zu den Fersen schieben, kurz halten und wieder nach vorn.",
    b:"Beim Zurückschieben ausatmen.",x:"Sanft dehnen, nicht in einen Schmerz in der Leiste drücken. Knie auf weicher Unterlage.",wp:{d:"C",c:"C",s:1,g:"vf",pos:1},
    an:{anchor:"foot",mat:1,A:{...KVF,torso:4,thigh:-90,upper:-90,fore:0,neck:-8},B:{...KVF,torso:-2,thigh:-52,upper:-60,fore:0,neck:-6},tempo:[1.8,.8,1.6,.5],ph:["Nach hinten","Nach vorn"]}},
  hydrant:{n:"Hüftöffner im Vierfüßler",sp:"mob",z:"Hüfte außen · Gesäß",lv:1,sec:60,dos:"60 s · je Seite 30 s",
    t:"Vierfüßlerstand. Ein Knie gebeugt seitlich nach außen anheben, kurz oben halten und kontrolliert wieder absetzen. Nach 30 s Seite wechseln.",
    b:"Beim Anheben ausatmen.",x:"Rücken bleibt ruhig, nicht zur Seite kippen. Langsam, ohne Schwung.",wp:{d:"C",c:"C",g:"vf",pos:1},
    an:{anchor:"hip",at:[0,51],mat:1,A:{torso:10,thigh:-90,shin:182,foot:180,thigh2:-90,shin2:186,foot2:180,upper:-90,fore:-90,neck:-4},B:{torso:10,thigh:-40,shin:200,foot:180,thigh2:-90,shin2:186,foot2:180,upper:-90,fore:-90,neck:-4},K:[{t:.5,thigh:-70,shin:184,foot:180}],tempo:[1.6,.4,1.4,.4],ph:["Knie öffnen","Absetzen"]}},
  tiefaus:{n:"Tiefer Ausfallschritt mit Ellbogen nach innen",sp:"mob",z:"Hüftbeuger · Leiste · Gesäß",lv:1,sec:60,dos:"60 s · je Seite 30 s, sanft wippen",
    t:"Großer Ausfallschritt, hinteres Knie auf der Matte, beide Hände innen neben dem vorderen Fuß. Den Ellbogen sanft Richtung Boden sinken lassen und mit der Hüfte langsam vor und zurück wippen. Nach 30 s Seite wechseln.",
    b:"Beim Sinken ausatmen.",x:"Vorderes Knie bleibt über dem Fuß. Nur so tief, wie es angenehm zieht.",wp:{d:"C",c:"C",s:1,g:"lunge",pos:1},
    an:{anchor:"foot",noBal:1,mat:1,A:{shin:-112,thigh:-6,torso:22,thigh2:-120,shin2:180,foot2:180,upper:-92,fore:-66,hand2:[6,-52],bend2:-1,neck:-10},B:{shin:-120,thigh:-2,torso:14,thigh2:-128,shin2:180,foot2:180,upper:-90,fore:-54,hand2:[6,-44],bend2:-1,neck:-6},tempo:[1.4,.6,1.4,.6],ph:["Sinken","Zurück"]}},
  seitkick:{n:"Seitkick-Mobility im Vierfüßler",sp:"mob",z:"Hüfte außen · Gesäß · Rumpf",lv:1,sec:60,dos:"60 s · je Seite 30 s",
    t:"Aus dem Vierfüßler die Knie kurz anheben. Ein Bein unter dem Körper durch zur Seite strecken wie einen Seitkick, Ferse führt. Zurück und wieder ablegen. Nach 30 s Seite wechseln.",
    b:"Beim Strecken ausatmen.",x:"Kontrolliert und ohne Schwung. Handgelenke unter den Schultern.",wp:{d:"C",g:"vf",pos:1},
    an:{anchor:"hip",at:[0,51],mat:1,A:{torso:10,thigh:-90,shin:182,foot:180,thigh2:-90,shin2:186,foot2:180,upper:-90,fore:-90,neck:-4},B:{torso:10,thigh:-200,shin:-196,foot:-110,thigh2:-90,shin2:186,foot2:180,upper:-90,fore:-90,neck:-2},K:[{t:.4,thigh:-120,shin:120,foot:160}],tempo:[1.2,.5,1.2,.5],ph:["Strecken","Zurück"]}},
  schwungwand:{n:"Beinschwung seitlich an der Wand",sp:"mob",z:"Hüfte innen und außen",lv:1,sec:60,dos:"60 s · je Bein 15 Schwünge",
    t:"Mit dem Gesicht zur Wand stehen, Hände auf Schulterhöhe an der Wand. Ein Bein locker vor dem Körper von Seite zu Seite schwingen, erst klein, dann größer. Nach der Hälfte Bein wechseln.",
    b:"Gleichmäßig weiteratmen.",x:"Oberkörper bleibt ruhig, nicht mitdrehen. Nur so weit, wie die Hüfte locker mitgeht.",wp:{d:"C",c:"C",g:"beinpendel",pos:2},
    an:{view:"front",A:{yf:1,hx:-3,lean:-2,aR:[-18,10],aL:[-14,0],kL:[-14,46],kR:[-6,52],hR:[24,150],hL:[-24,150],bR:1,bL:-1},B:{yf:1,hx:-5,lean:-6,aR:[54,24],aL:[-14,0],kL:[-14,46],kR:[34,62],hR:[24,150],hL:[-24,150],bR:1,bL:-1},tempo:[.8,0,.8,0],ph:["Schwingen","Schwingen"]}},
  kosak:{n:"Kosaken-Verlagerung",sp:"mob",z:"Leiste · Hüfte · Sprunggelenke",lv:1,sec:60,dos:"60 s · langsam von Seite zu Seite",
    t:"Sehr breiter Stand, Fußspitzen leicht nach außen. Das Gewicht auf ein Bein verlagern und dort tief beugen, das andere Bein bleibt gestreckt. Über die Mitte zur anderen Seite. Hände in der Deckung.",
    b:"Beim Sinken ausatmen.",x:"Ferse des gebeugten Beins bleibt am Boden, Knie zeigt über die Zehen. Nur so tief, wie es angenehm ist.",wp:{d:"C",c:"C",s:1,g:"kosak",pos:2},
    an:{view:"front",A:{yf:1,hx:-22,hy:62,aR:[38,0],aL:[-38,0],kL:[-42,34],kR:[18,32],ua:-96,us:.6,fa:100,fs:1,uaL:-84,usL:.6,faL:80,fsL:1,lean:-4},B:{yf:1,hx:22,hy:62,aR:[38,0],aL:[-38,0],kR:[42,34],kL:[-18,32],ua:-96,us:.6,fa:100,fs:1,uaL:-84,usL:.6,faL:80,fsL:1,lean:4},K:[{t:.5,hx:0,hy:80,kR:[30,42],kL:[-30,42],lean:0}],tempo:[1.8,.6,1.8,.6],ph:["Zur Seite","Zur anderen Seite"]}},
  hueftkreis:{n:"Hüftkreisen im Stand",sp:"mob",z:"Hüftgelenk · Balance",lv:1,sec:60,dos:"60 s · je Bein 5 Kreise pro Richtung",
    t:"Auf einem Bein stehen, eine Hand an Wand oder Türrahmen. Das andere Knie anheben und damit langsam einen großen Kreis malen: nach vorn, zur Seite, nach hinten. Danach Richtung und Bein wechseln.",
    b:"Ruhig weiteratmen.",x:"Langsam und kontrolliert, das Becken bleibt gerade. Kreis nur so groß, wie es schmerzfrei geht.",wp:{d:"C",c:"C",g:"beinpendel",pos:2},
    an:{anchor:"foot",noBal:1,A:{shin:-92,thigh:-88,torso:88,thigh2:-10,shin2:-100,foot2:-10,upper:-65,fore:-40,hand2:[-12,-20],bend2:-1,neck:-4},B:{shin:-92,thigh:-88,torso:88,thigh2:-10,shin2:-100,foot2:-10,upper:-65,fore:-40,hand2:[-12,-20],bend2:-1,neck:-4},K:[{t:.33,thigh2:-60,shin2:-150,foot2:-60},{t:.66,thigh2:-130,shin2:-200,foot2:-120}],eq:[{t:"post",x:-24,w:7,h:180}],tempo:[6,0,0.001,0],ph:["Kreisen","Kreisen"]}},
  schultercars:{n:"Schulterkreisen mit langem Arm",sp:"mob",z:"Schultergelenk · Schulterblatt",lv:1,sec:60,dos:"60 s · je Arm 3 langsame Kreise pro Richtung",
    t:"Aufrecht stehen, Bauch leicht fest. Einen Arm gestreckt langsam und so groß wie möglich kreisen: vorn hoch, über oben nach hinten und unten. Die Hand der anderen Seite hält die Rippen ruhig. Richtung und Arm wechseln.",
    b:"Ruhig weiteratmen.",x:"Sehr langsam und nur im schmerzfreien Bereich. Bei leichten Schulterproblemen den Kreis kleiner machen. Kein Hohlkreuz.",wp:{d:"AB",c:"A",g:"schulter",pos:2},
    an:{anchor:"foot",noBal:1,A:{shin:-90,thigh:-90,torso:88,upper:-95,fore:-95,hand2:[10,-20],bend2:-1,neck:-2},B:{shin:-90,thigh:-90,torso:88,upper:265,fore:265,hand2:[10,-20],bend2:-1,neck:-2},K:[{t:.25,upper:-5,fore:-5},{t:.5,upper:85,fore:85},{t:.75,upper:175,fore:175}],tempo:[6,0,.001,0],ph:["Kreisen","Kreisen"]}},
  openbook:{n:"Buch öffnen in Seitenlage",sp:"mob",z:"Brustwirbelsäule · Brust",lv:1,sec:60,dos:"60 s · je Seite 30 s",
    t:"Auf der Seite liegen, Beine leicht gebeugt übereinander, der untere Arm liegt lang als Kissen. Den oberen Arm vor der Brust ablegen und in einem Bogen über oben nach hinten führen, Blick folgt der Hand. Kurz offen halten und zurück. Nach 30 s Seite wechseln.",
    b:"Beim Öffnen einatmen, beim Schließen ausatmen.",x:"Die Knie bleiben zusammen am Boden. Nur so weit öffnen, wie die Schulter schmerzfrei bleibt.",wp:{d:"AB",c:"A",s:1,g:"bws",pos:0},
    /* 3.19 (@ Joschy): Hüfte und Knie gebeugt (Knie aufeinander, Oberschenkel zur Kamera verkürzt): die Lendenwirbelsäule bleibt ruhig */
    an:{view:"front",mat:1,A:{yf:1,hx:-10,hy:20,lean:90,aR:[-60,6],kR:[-31,10],aL:[-59,17],kL:[-30,21],ua:90,us:.9,fa:92,fs:.9,uaL:20,usL:.4,faL:20,fsL:.4,tilt:0},B:{yf:1,hx:-10,hy:20,lean:90,aR:[-60,6],kR:[-31,10],aL:[-59,17],kL:[-30,21],ua:90,us:.9,fa:92,fs:.9,uaL:200,usL:.45,faL:200,fsL:.45,tilt:-30},K:[{t:.5,uaL:180,usL:1,faL:180,fsL:1,tilt:-15}],tempo:[2,1,2,.6],ph:["Öffnen","Schließen"]}},
  guarddreh:{n:"Rumpfdrehen in der Deckung",sp:"mob",z:"Brustwirbelsäule · Rumpf",lv:1,sec:60,dos:"60 s · locker im Wechsel",
    t:"Grundstellung, Fäuste an den Wangen. Den Oberkörper locker nach links und rechts drehen, die Hüfte dreht ein wenig mit, die hintere Ferse hebt leicht ab.",
    b:"Gleichmäßig weiteratmen.",x:"Locker drehen, nicht reißen. Die Knie bleiben weich.",wp:{d:"ABC",g:"rumpf",pos:2},
    an:{view:"front",A:{...KFG,hx:-2,lean:-2,us:.5,usL:.7,ua:-100,faL:76},B:{...KFG,hx:2,lean:2,us:.7,usL:.5,uaL:-80,fa:104},tempo:[.9,.2,.9,.2],ph:["Drehen","Drehen"]}},
  nacken:{n:"Nacken Kinn einziehen und nicken",sp:"mob",z:"Nacken · obere Halswirbelsäule",lv:1,sec:60,dos:"60 s · 10–12 langsame Wiederholungen",
    t:"Aufrecht in der Deckung stehen. Das Kinn gerade nach hinten ziehen (Doppelkinn), dann langsam zur Brust nicken und wieder heben. Fighter brauchen einen stabilen Nacken.",
    b:"Beim Nicken ausatmen.",x:"Langsam und klein, nicht ruckartig. Bei Kribbeln in den Armen sofort aufhören.",wp:{d:"AB",g:"nacken",pos:2},
    an:{anchor:"foot",noBal:1,A:{...KG,shin:-90,thigh:-90,torso:88,neck:0},B:{...KG,shin:-90,thigh:-90,torso:88,neck:-30},tempo:[1.4,.6,1.4,.6],ph:["Nicken","Heben"]}},
  sprung:{n:"Sprunggelenk-Wippen im Kniestand",sp:"mob",z:"Sprunggelenk · Wade",lv:1,sec:60,dos:"60 s · je Seite 30 s",
    t:"Halber Kniestand, ein Fuß vorn aufgestellt. Das vordere Knie langsam weit über die Zehen nach vorn schieben, die Ferse bleibt am Boden, dann zurück. Nach 30 s Seite wechseln.",
    b:"Beim Vorschieben ausatmen.",x:"Ferse bleibt unten, Knie zeigt über die Zehen. Sanft wippen, nicht drücken.",wp:{d:"C",c:"C",g:"fuss",pos:1},
    an:{anchor:"foot",noBal:1,mat:1,A:{shin:-90,thigh:0,torso:88,thigh2:-117,shin2:180,foot2:180,hand:[16,-24],hand2:[18,-24],neck:-4,foot:0},B:{shin:-60,thigh:-4,torso:82,thigh2:-136.6,shin2:180,foot2:180,hand:[16,-24],hand2:[18,-24],neck:-6,foot:0},tempo:[1.2,.4,1.2,.4],ph:["Knie vor","Zurück"]}},
  handkreis:{n:"Handgelenk-Kreisen mit verschränkten Fingern",sp:"mob",z:"Handgelenke · Unterarme",lv:1,sec:60,dos:"60 s · je Richtung 30 s",
    t:"Finger vor der Brust verschränken und die Handgelenke in weichen Achten und Kreisen bewegen. Nach 30 s die Richtung wechseln. Gut vor jeder Einheit mit Schlägen.",
    b:"Gleichmäßig weiteratmen.",x:"Locker bewegen, nicht mit Druck. Bei Schmerz im Handgelenk kleiner machen.",wp:{d:"AB",g:"hand",pos:2},
    an:{view:"front",A:{yf:1,hR:[2,132],hL:[-2,132],bR:1,bL:-1,s:10},B:{yf:1,hR:[2,132],hL:[-2,132],bR:1,bL:-1,s:10},K:[{t:.25,hR:[8,138],hL:[4,138]},{t:.5,hR:[2,144],hL:[-2,144]},{t:.75,hR:[-4,138],hL:[-8,138]}],tempo:[2,0,.001,0],ph:["Kreisen","Kreisen"]}},
  handvf:{n:"Unterarm-Dehnung im Kniestand",sp:"mob",z:"Handgelenke · Unterarme",lv:1,sec:60,dos:"60 s · sanft wippen",
    t:"Im Kniestand die Handflächen vor den Knien auf die Matte, Finger zeigen zu den Knien. Das Gesäß langsam Richtung Fersen schieben, bis die Unterarme sanft ziehen, und wieder nach vorn.",
    b:"Beim Zurückschieben ausatmen.",x:"Nur leichter Zug, kein Schmerz. Mit gebeugten Ellbogen beginnen. Wichtig fürs Handgelenk vor dem Schlagen.",wp:{d:"AB",s:1,g:"vf",pos:1},
    an:{anchor:"foot",mat:1,A:{...KVF,thigh:-80,torso:9,handAt:[32,1],bend:1,neck:2},B:{...KVF,thigh:-40,torso:25,handAt:[32,1],bend:1,neck:0},tempo:[1.6,.6,1.4,.5],ph:["Zurück","Nach vorn"]}},
  brustoeffner:{n:"Brustöffner aus der Deckung",sp:"mob",z:"Brust · vordere Schulter",lv:1,sec:60,dos:"60 s · ruhiger Rhythmus",
    t:"Grundstellung, Fäuste an den Wangen. Beide Arme auf Schulterhöhe weit nach hinten öffnen, die Schulterblätter ziehen zusammen. Zurück in die Deckung.",
    b:"Beim Öffnen einatmen, zurück ausatmen.",x:"Nicht mit Schwung nach hinten reißen, nur so weit, wie die Schulter frei bleibt.",wp:{d:"A",c:"A",s:1,g:"armopen",pos:2},
    an:{anchor:"foot",noBal:1,A:{...KG,shin:-90,thigh:-90,torso:88,neck:-2},B:{shin:-90,thigh:-90,torso:90,neck:2,hand:[-50,8],hand2:[-46,10]},K:[{t:.5,hand:[-6,-26],hand2:[-2,-26]}],tempo:[1.5,.5,1.5,.4],ph:["Öffnen","Deckung"]}}
};
const KF_KEYS=Object.keys(KF);
for(const k of KF_KEYS){const d=KF[k].an;const def={eq:[],floor:0,tempo:[1.2,.3,1.2,.3],ph:["",""],lag:.08,noLoop:1,_tn:1/* Tempi bleiben wie angelegt */,...d};def.A={...d.A};def.B={...d.B};if(d.K)def.K=d.K.map(x=>({...x}));if(d.view!=="front")def.eq=[{t:"kfrim"},...def.eq];/* fernes Bein mit heller Kontur (dunkle Hose auf dunklem Grund) */AN["f_"+k]=def}
/* ---------- Geräte-Zeichnung: Boxhandschuhe, Fäuste, Sack am Boden, Pratze ---------- */
GRIP_ALL.add("kffist");GRIP_ALL.add("kfglove");GRIP_ALL.add("kfglove2");GRIP_ALL.add("kfgloveF");GRIP_ALL.add("kfbagF");
Object.assign(EXTRA_EQ_LAYER,{kfrim:"back",kffist:"back",kfglove:"front",kfglove2:"back",kfgloveF:"front",kfbagF:"back",kfmitt:"back"});
{const _d=drawExtraEq;drawExtraEq=function(ctx,e,o,P,R,fl,front){
  const glove=(h,el)=>{if(!h||!el)return;const d=[h[0]-el[0],h[1]-el[1]],l=Math.hypot(d[0],d[1])||1,u=[d[0]/l,d[1]/l];const c=P([h[0]+u[0]*1.2,h[1]+u[1]*1.2]);const cf=P([h[0]-u[0]*3.6,h[1]-u[1]*3.6]);
    const a=Math.atan2(-(u[1]),u[0]);ctx.save();ctx.translate(c[0],c[1]);ctx.rotate(a);const rx=R(5.4),ry=R(4.7);const g=ctx.createRadialGradient(-rx*.3,-ry*.4,ry*.1,0,0,rx*1.1);g.addColorStop(0,"#ff7a6b");g.addColorStop(.5,"#c8262a");g.addColorStop(1,"#5c0d10");
    ctx.fillStyle=g;ctx.beginPath();ctx.ellipse(0,0,rx,ry,0,0,7);ctx.fill();ctx.restore();ctx.save();ctx.strokeStyle="#f2f2f2";ctx.lineCap="round";ctx.lineWidth=Math.max(1.2,R(2.6));
    const n=[-u[1],u[0]];const q1=P([h[0]-u[0]*3.6+n[0]*3.2,h[1]-u[1]*3.6+n[1]*3.2]),q2=P([h[0]-u[0]*3.6-n[0]*3.2,h[1]-u[1]*3.6-n[1]*3.2]);ctx.beginPath();ctx.moveTo(q1[0],q1[1]);ctx.lineTo(q2[0],q2[1]);ctx.stroke();ctx.restore();void cf};
  if(e.t==="kfrim"){if(!o.hip||!o.knee2||!o.ankle2)return;const a=P(o.hip),b=P(o.knee2),c=P(o.ankle2);ctx.save();ctx.lineCap="round";ctx.lineJoin="round";ctx.strokeStyle="rgba(150,205,230,.34)";ctx.lineWidth=Math.max(2,R(12.5));
    ctx.beginPath();ctx.moveTo(a[0],a[1]);ctx.lineTo(b[0],b[1]);ctx.lineTo(c[0],c[1]);ctx.stroke();ctx.restore();return}
  if(e.t==="kffist")return;
  if(e.t==="kfglove"){glove(o.hand,o.elbow);return}
  if(e.t==="kfglove2"){glove(o.hand2,o.elbow2);return}
  if(e.t==="kfgloveF"){glove(o.handR,o.elbR);glove(o.handL,o.elbL);return}
  if(e.t==="kfbagF"){const w=e.w||86,h=e.h||30;const A=P([e.x,h]);ctx.save();const g=ctx.createLinearGradient(0,A[1],0,A[1]+R(h));g.addColorStop(0,"#2c3137");g.addColorStop(.45,"#15191c");g.addColorStop(1,"#050608");ctx.fillStyle=g;ctx.beginPath();ctx.roundRect?ctx.roundRect(A[0],A[1],R(w),R(h),R(h*.45)):ctx.rect(A[0],A[1],R(w),R(h));ctx.fill();
    ctx.fillStyle="rgba(200,60,45,.85)";const t=P([e.x+w-14,h-2]);ctx.fillRect(t[0],t[1],R(5),R(h-4));ctx.restore();return}
  if(e.t==="kfmitt"){const x=e.x,y=e.y;ctx.save();/* Arm des Partners kommt von rechts ins Bild, die Pratze zeigt zur Figur */
    const a=P([x+5,y-1]),b=P([x+30,y-12]),sh=P([x+40,y+14]);ctx.lineCap="round";ctx.lineJoin="round";ctx.strokeStyle="#8a5a3c";ctx.lineWidth=R(6);ctx.beginPath();ctx.moveTo(a[0],a[1]);ctx.lineTo(b[0],b[1]);ctx.stroke();
    ctx.strokeStyle="#33495c";ctx.lineWidth=R(8);ctx.beginPath();ctx.moveTo(b[0],b[1]);ctx.lineTo(sh[0],sh[1]);ctx.stroke();/* Partner: Unterarm, Ärmel bis zur Schulter (rechts aus dem Bild) */
    const hw=e.v?13:5,hh=e.v?7:12;const A=P([x-hw/2,y+hh]);const g=ctx.createLinearGradient(A[0],0,A[0]+R(hw),0);g.addColorStop(0,"#f1d34a");g.addColorStop(1,"#9a7a12");ctx.fillStyle=g;ctx.beginPath();ctx.roundRect?ctx.roundRect(A[0],A[1],R(hw),R(hh*2),R(3)):ctx.rect(A[0],A[1],R(hw),R(hh*2));ctx.fill();
    ctx.fillStyle="#1a1d21";const c=P([x+(e.v?0:-hw/2+1.2),y]);ctx.beginPath();ctx.arc(c[0],c[1],R(e.v?3:2.4),0,7);ctx.fill();ctx.restore();return}
  return _d(ctx,e,o,P,R,fl,front)};
 const _b=extraBounds;extraBounds=function(e,o,inc){if(e.t==="kfbagF"){inc([e.x,0]);inc([e.x+(e.w||86),e.h||30]);return}if(e.t==="kfmitt"){inc([e.x-8,e.y-14]);inc([e.x+44,e.y+18]);return}
  if(e.t==="kfglove"&&o.hand)inc(o.hand,7);if(e.t==="kfglove2"&&o.hand2)inc(o.hand2,7);if(e.t==="kfgloveF"){if(o.handR)inc(o.handR,7);if(o.handL)inc(o.handL,7)}return _b(e,o,inc)}}
/* ---------- Geräte: Handschuhe/Bandagen, Schienbeinschoner, Trainingspartner (Springseil gibt es schon) ---------- */
GEAR.push({id:"gloves",l:"Boxhandschuhe & Bandagen",d:"für Sack und Pratzen"},{id:"shin",l:"Schienbeinschoner",d:"für Kicks am Sack"},{id:"partner",l:"Trainingspartner mit Pratzen",d:"für Partner-Drills"});
GEAR_GROUPS.push(["f","Kampfsport",["gloves","shin","partner"]]);ALLGEAR.push("gloves","shin","partner");
for(const g of["rope","gloves","shin","partner"])if(!JOSCHYGEAR.includes(g))JOSCHYGEAR.push(g);
EQUIPMENT["Zubehör"].push("Kampfsport: Boxhandschuhe und Bandagen, Springseil, Schienbeinschoner","Trainingspartner mit Pratzen");
/* idempotente Migration (Marke gearV 3): Joschys Profil bzw. Preset bekommt die Kampfsport-Ausrüstung einmal dazu, eigene Listen bleiben */
function kfGearMig(st){const pr=st&&st.profile;if(!pr||typeof pr!=="object"||!Array.isArray(pr.gear)||(+pr.gearV||0)>=3)return false;
  const mine=pr.preset==="joschy"||/^(joschy|yoshi)$/i.test(String(pr.name||"").trim());if(!mine)return false;/* fremde Profile bleiben unverändert */let ch=false;for(const g of["rope","gloves","shin","partner"])if(!pr.gear.includes(g)){pr.gear.push(g);ch=true}pr.gearV=3;return ch}/* true = Liste geändert (nur dann sofort speichern) */
if(kfGearMig(S))save();
function kfCan(k){const n=KF[k].nd;return!n||n.some(s=>s.every(hasGear))}
function kfGear(k){const n=KF[k].nd;if(!n)return"Ohne Geräte";return n.map(a=>a.map(id=>(GEAR.find(g=>g.id===id)||{l:id}).l).join(" + ")).join(" oder ")}
function kfSpName(s){const x=KF_SP.find(a=>a[0]===s);return x?x[1]:s}
/* ---------- Fighter-Mobility zusätzlich im Aufwärm-Pool der Kraft-Einheiten (Regeln aus 3.14 bleiben: wpBuild) ---------- */
for(const k of KF_KEYS){const f=KF[k];if(!f.wp)continue;const w=f.wp;WPOOL.push({k:"f_"+k,n:f.n,an:"f_"+k,d:w.d,c:w.c||"",j:"fight_"+k,pos:w.pos,g:w.g,nd:f.nd,s:w.s?1:0,t:f.t,b:f.b,x:f.x,dos:f.dos,nw:1,kf:1})}
/* ---------- Bibliothek: vierter Reiter „Kämpfen“ ---------- */
let KLF={sp:"",pt:0};
libSeg=function(){return`<div class="seg" id="libSeg">${[["kraft","Kraft"],["yoga","Yoga & Dehnen"],["warm","Aufwärmen"],["fight","Kämpfen"]].map(([k,l])=>`<button data-lm="${k}" aria-pressed="${LIBMODE===k}">${l}</button>`).join("")}</div>`};
function renderFightLib(){const ks=KF_KEYS.filter(k=>(!KLF.sp||KF[k].sp===KLF.sp)&&(!KLF.pt||(KLF.pt===1?KF[k].pt:!KF[k].pt)));const nM=KF_KEYS.filter(k=>KF[k].sp==="mob").length;
  $("#v-lib").innerHTML=`${libSeg()}<h1 style="font-size:34px">Kämpfen</h1><p class="muted" style="margin:-8px 0 0">${KF_KEYS.length} Übungen für Boxen, Muay Thai, MMA und Kondition, davon ${nM} Fighter-Mobility. Einmal pro Woche als eigene Kampf-Einheit, zusätzlich zum Kraftplan. Erst Technik und Haltung, hohe Kicks erst später.</p>
   <div class="label">Sportart</div><div class="row" style="flex-wrap:wrap;gap:6px"><button class="chip" data-ksp="" aria-pressed="${!KLF.sp}">Alle</button>${KF_SP.map(([k,l])=>`<button class="chip" data-ksp="${k}" aria-pressed="${KLF.sp===k}">${esc(l)}</button>`).join("")}</div>
   <div class="label">Training</div><div class="row" style="flex-wrap:wrap;gap:6px">${[[0,"Alle"],[2,"Solo"],[1,"Mit Partner"]].map(([v,l])=>`<button class="chip" data-kpt="${v}" aria-pressed="${KLF.pt===v}">${l}</button>`).join("")}</div>
   <div class="label" id="kCount">${ks.length} Übungen</div>
   ${ks.map(k=>{const f=KF[k];const ok=kfCan(k);return`<button class="libitem${ok?"":" off"}" data-kfx="${k}"><canvas data-kmini="${k}"></canvas><span><b>${esc(f.n)}</b><small>${ok?esc(kfSpName(f.sp))+" · "+esc(f.z):"Gerät fehlt: "+esc(kfGear(k))}</small></span><span class="sr">${f.pt?`<span class="tag ktag">Partner</span>`:f.lv>1?`<span class="tag">${esc(KF_LVN[f.lv])}</span>`:""}</span></button>`}).join("")||`<div class="empty">Keine Übung für diese Auswahl.</div>`}`;
  bindLibSeg();for(const c of document.querySelectorAll("[data-kmini]"))attachAnim(c,"f_"+c.dataset.kmini,{still:1});
  for(const b of document.querySelectorAll("[data-ksp]"))b.onclick=()=>{KLF.sp=b.dataset.ksp;renderFightLib()};
  for(const b of document.querySelectorAll("[data-kpt]"))b.onclick=()=>{KLF.pt=+b.dataset.kpt;renderFightLib()};
  for(const b of document.querySelectorAll("[data-kfx]"))b.onclick=()=>openFightSheet(b.dataset.kfx)}
function openFightSheet(k){const f=KF[k];const ok=kfCan(k);
  openSheet(`<div class="row between"><div><div class="label">Kämpfen · ${esc(kfSpName(f.sp))}</div><h2 style="font-size:28px;margin-top:4px">${esc(f.n)}</h2></div><button class="iconbtn" data-close aria-label="Schließen"><svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div>
   <div class="stage"><canvas id="ksc"></canvas><span class="phase" id="ksp"></span><span class="readout">${esc(f.z.toUpperCase())}</span></div>
   <div class="tagline"><span class="tag">${esc(KF_LVN[f.lv])}</span><span class="tag">${esc(f.dos)}</span><span class="tag">${esc(kfGear(k))}</span>${f.pt?`<span class="tag ktag">nur mit Partner</span>`:""}${f.wp?`<span class="tag wtag">auch im Aufwärmen</span>`:""}</div>
   <div><div class="label" style="margin-bottom:8px">So geht's</div><p style="margin:0">${esc(f.t)}</p></div>
   <div class="hint"><b>Atmung:</b> ${esc(f.b)}</div><div class="ywarn"><b>Achtung:</b> ${esc(f.x)}</div>
   ${f.sp==="boxen"||f.sp==="muay"||f.sp==="kondi"||(f.nd||[]).flat().includes("bag")?`<div class="hint" id="kfSafeSheet">${esc(KF_SAFE)}</div>`:""}
   ${ok?"":`<div class="hint"><b>Gerät fehlt:</b> ${esc(kfGear(k))}. In der Kampf-Einheit wird diese Übung nicht eingeplant.</div>`}`);
  attachAnim($("#ksc"),"f_"+k,{phaseEl:$("#ksp")})}
const KF_SAFE="Sicherheit am Sandsack: nur mit Handschuhen und Bandagen schlagen, Handgelenk gerade halten und bei Schmerzen nicht voll durchziehen.";
{const st=document.createElement("style");st.textContent=`.tag.ktag{color:color-mix(in srgb,var(--red) 62%,var(--fg));border-color:rgba(230,80,70,.5)}#libSeg button{padding-left:3px;padding-right:3px;font-size:12px;letter-spacing:.02em;hyphens:none;word-break:keep-all}`;document.head.appendChild(st);
  const _lib=renderLib;renderLib=function(){if(LIBMODE==="fight"){renderFightLib();return}_lib()};RENDER.lib=renderLib}
/* ================= KAMPF-EINHEIT (1× pro Woche, zusätzlich zum Kraftplan) ================= */
/* S.fight = {v:1, log:[{date,dur,focus,stage,quick,partner,rounds,n,of}], high:false (hohe Kicks auf Wunsch), day:0–6 (Wunschtag, Mo = 0)}.
   Schwerpunkt und Stufe ergeben sich aus der Zahl der kompletten Einheiten (kein zweiter Zähler, Backups bleiben stimmig).
   Kurz-Einheiten zählen für Woche, Verlauf und Statistik und schalten den Schwerpunkt weiter (pro Kampf-Einheit), die Stufe zählt nur komplette Einheiten. */
const KF_FOC=[["boxen","Boxen"],["muay","Muay Thai"],["mma","MMA"],["mix","Gemischt"]];
const KF_STAGE=[null,{n:"Einsteiger",r:3,len:120},{n:"Grundlagen",r:4,len:120},{n:"Aufbau",r:4,len:150},{n:"Fortgeschritten",r:5,len:180}];
const KF_REST=60,KF_PREP=8;
const KF_DAYN=["Montag","Dienstag","Mittwoch","Donnerstag","Freitag","Samstag","Sonntag"];
const KF_PARTN={warm:"Aufwärmen",tech:"Technik",rounds:"Runden",kondi:"Kondition",cool:"Cool-down"};
function kfLogOk(l){return!!l&&typeof l==="object"&&!Array.isArray(l)&&typeof l.date==="string"&&!isNaN(new Date(l.date))}
function kfNorm(f){const o={v:1,log:[],high:false,day:5};if(!f||typeof f!=="object"||Array.isArray(f))return o;
  if(Array.isArray(f.log))o.log=f.log.filter(kfLogOk).map(l=>{const fin=(v,d)=>typeof v==="number"&&isFinite(v)&&v>=0?Math.round(v):d;
    return{date:new Date(l.date).toISOString(),dur:fin(l.dur,0),focus:KF_FOC.some(x=>x[0]===l.focus)?l.focus:"mix",stage:Math.min(4,Math.max(1,fin(l.stage,1)||1)),quick:l.quick===true,partner:l.partner===true,rounds:fin(l.rounds,0),n:fin(l.n,0),of:fin(l.of,0)}}).sort((a,b)=>a.date<b.date?-1:a.date>b.date?1:0);
  o.high=f.high===true;o.day=Number.isInteger(f.day)&&f.day>=0&&f.day<=6?f.day:5;return o}
function kfS(){if(!S.fight||S.fight.v!==1||!Array.isArray(S.fight.log)||typeof S.fight.high!=="boolean"||!Number.isInteger(S.fight.day))S.fight=kfNorm(S.fight);return S.fight}
{const b=JSON.stringify(S.fight===undefined?null:S.fight);kfS();if(JSON.stringify(S.fight)!==b)save()}
function kfFull(){return kfS().log.filter(l=>!l.quick).length}
function kfUnits(){return kfS().log.length}/* alle Kampf-Einheiten (auch Kurz): bestimmt den Schwerpunkt */
function kfNextPlan(o){return kfPlan(kfFull(),{fi:kfUnits(),...(o||{})})}
function kfFocusOf(n){return KF_FOC[((n%4)+4)%4][0]}
function kfFocName(f){const x=KF_FOC.find(a=>a[0]===f);return x?x[1]:f}
function kfStageOf(n){return Math.min(4,1+Math.floor(n/4))}
function kfWeekDone(){const ws=weekStart(new Date()).getTime();return kfS().log.some(l=>new Date(l.date).getTime()>=ws)}
function kfToday(){const t=todayKey();return kfS().log.filter(l=>dkey(new Date(l.date).getTime())===t)}
/* ---------- Plan einer Einheit (rein: hängt nur von n, Geräten und Optionen ab) ---------- */
function kfOk(k,partner){const f=KF[k];return!!f&&kfCan(k)&&(!f.pt||!!partner)}
function kfRot(a,s,c){if(!a.length)return[];const o=[];for(let i=0;i<a.length&&o.length<c;i++)o.push(a[(s+i)%a.length]);return o}
const KF_TECH={boxen:["footwork","jab","cross","jabcross","hook","uppercut","combo3","slip","roll"],muay:["teep","lowkick","checkblock","knee","elbow","bodykick","highkick"],mma:["sprawl","levelchange","shrimp","techstand","bridge"],mix:["jabcross","teep","lowkick","sprawl","slip","knee","combo3","levelchange","bodykick"]};
const KF_COMBO={
  boxen:["Jab, doppelter Jab, Jab und Cross, nach jeder Kombination ein Schritt","Eins zwei, dann zur Seite raus","Jab zum Körper, Jab zum Kopf, Cross","Eins zwei drei: Jab, Cross, Haken","Eins zwei, Abtauchen, eins zwei","Eins zwei drei zwei, dazu Aufwärtshaken","Frei: alle Kombinationen, Tempo wechseln"],
  muay:["Teep und Jab, Deckung oben","Eins zwei, Low Kick","Knie aus dem Clinch, Teep zum Abstand","Eins zwei, Knie, Ellbogen","Low Kick checken, sofort Konter mit Eins zwei","Eins zwei, Body Kick","Frei: Fäuste, Knie, Teep und Kicks"],
  mma:["Eins zwei, Abtauchen, Sprawl","Abtauchen zum Takedown, dann Eins zwei","Sprawl, aufstehen, Eins zwei","Abtauchen, Eins zwei, Knie","Eins zwei, Sprawl, Level-Wechsel","Frei im Stand: Fäuste, Knie und Sprawls"],
  mmag:["Ground and Pound locker, dann technisch aufstehen","Ground and Pound, aufstehen, zwei Sprawls, wieder runter","Shrimp, technisch aufstehen, Ground and Pound","Ground and Pound im Wechsel mit Brücke und Drehen","Frei am Boden: Ground and Pound und aufstehen"],
  mix:["Eins zwei, Teep","Eins zwei, Low Kick, Sprawl","Teep, Eins zwei, Abtauchen","Jab, Cross, Haken, Knie","Abtauchen, Eins zwei, Low Kick","Eins zwei drei, Body Kick","Frei: alles gemischt"]};
function kfComboFor(focus,stage,r,opt,kind){const g=focus==="mma"&&kind==="gnp";const L=g?KF_COMBO.mmag:(KF_COMBO[focus]||KF_COMBO.mix);/* MMA: Text passt zur Runde (Boden bzw. Stand) */
  const i=Math.min(L.length-1,(stage-1)+(g?Math.floor(r/2):r));let t=L[i];
  if(!opt.high&&/Body Kick/.test(t)&&stage<2)t=t.replace("Body Kick","Low Kick");
  if((focus==="muay"||focus==="mix")&&/Kick/.test(t)&&!hasGear("shin"))t+=" (Kicks ohne Schienbeinschoner nur in der Luft)";
  return t}
function kfStep(k,sec,part,x){const f=KF[k];return{k,an:"f_"+k,n:f?f.n:k,sec,part,...x}}
function kfMobList(focus,cnt,seed,stretch){const hip=["f90","frosch","hydrant","tiefaus","seitkick","kosak","schwungwand","hueftkreis"];const up=["schultercars","openbook","guarddreh","nacken","handkreis","handvf","brustoeffner","sprung"];
  let H=hip.filter(k=>kfOk(k)),U=up.filter(k=>kfOk(k));if(stretch){H=H.filter(k=>KF[k].wp&&KF[k].wp.s);U=U.filter(k=>KF[k].wp&&KF[k].wp.s)}
  const nh=Math.ceil(cnt/2);const a=kfRot(H,seed,nh),b=kfRot(U,seed,cnt-a.length);const o=[];for(let i=0;i<cnt;i++){const x=i%2?b[i>>1]:a[i>>1];if(x)o.push(x)}
  for(const k of[...a,...b])if(o.length<cnt&&!o.includes(k))o.push(k);return o.slice(0,cnt)}
function kfPlan(n,opt){opt=opt||{};n=Number.isInteger(n)&&n>=0?n:kfFull();const quick=!!opt.quick,partner=!!opt.partner&&hasGear("partner");const fi=Number.isInteger(opt.fi)&&opt.fi>=0?opt.fi:n;/* Schwerpunkt pro Kampf-Einheit (auch Kurz), Stufe nach kompletten Einheiten */const focus=kfFocusOf(fi),stage=kfStageOf(n),ST=KF_STAGE[stage];
  const high=opt.high!=null?!!opt.high:kfS().high;const seed=Math.floor(n/4)+n;const steps=[];
  /* 1) Aufwärmen: Crosstrainer bzw. Springseil bzw. lockeres Schattenboxen, dann Fighter-Mobility */
  const cs=quick?180:300;
  if(hasGear("cross"))steps.push({k:"cardio",an:"cross",n:"Crosstrainer locker",sec:cs,part:"warm",t:"Locker auf dem Crosstrainer, Puls langsam hoch. Du solltest noch reden können."});
  else if(kfOk("seil"))steps.push(kfStep("seil",cs,"warm",{t:"Locker springen, kleine Sprünge, bei Bedarf kurz pausieren."}));
  else steps.push(kfStep("shadow",cs,"warm",{n:"Schattenboxen locker",t:"Ganz locker boxen und bewegen, nur zum Warmwerden."}));
  for(const k of kfMobList(focus,quick?4:6,seed,false))steps.push(kfStep(k,quick?45:60,"warm"));
  /* 2) Technik: langsam und sauber, Stufe bestimmt, welche Techniken dran sind */
  const T=KF_TECH[focus].filter(k=>kfOk(k)&&(KF[k].lv<=1||(KF[k].lv===2&&stage>=2)||(KF[k].lv===3&&high&&stage>=3)));
  for(const k of kfRot(T,seed,quick?3:stage<=2?5:4))steps.push(kfStep(k,quick?120:150,"tech"));/* Einsteiger: mehr Technik, weniger Runden */
  /* 3) Runden: Sandsack (sonst Schattenboxen), mit Partner im Wechsel Pratzen; MMA-Schwerpunkt mit Ground and Pound */
  const rounds=quick?3:ST.r,len=quick?Math.min(ST.len,150):ST.len;
  const bag=kfOk("bagrnd"),gnp=focus==="mma"&&kfOk("gnp");
  const pad=partner?(focus==="muay"&&kfOk("padknee",1)?"padknee":stage>=2&&focus==="mix"&&kfOk("padslip",1)?"padslip":stage>=2&&kfOk("padcombo",1)?"padcombo":kfOk("padjab",1)?"padjab":null):null;
  for(let r=0;r<rounds;r++){let k=bag?"bagrnd":"shadow";if(gnp&&r%2===1)k="gnp";if(pad&&r%2===1)k=pad;
    steps.push(kfStep(k,len,"rounds",{round:r+1,rounds,txt:kfComboFor(focus,stage,r,{high},k)}));if(r<rounds-1)steps.push({k:"rest",an:null,n:"Rundenpause",sec:KF_REST,part:"rounds",rest:1,round:r+1,rounds})}
  /* 4) Kondition in Intervallen */
  const iv=(k,w,p,c)=>{for(let i=0;i<c;i++){steps.push(kfStep(k,w,"kondi",{set:i+1,sets:c}));if(i<c-1)steps.push({k:"rest",an:null,n:"Kurze Pause",sec:p,part:"kondi",rest:1})}};
  if(kfOk("seil"))iv("seil",60,30,quick?2:3);else iv("shadow",60,30,quick?2:3);
  if(!quick){if((focus==="mma"||focus==="mix"||!kfOk("burnout")||stage<2))iv("sprawl",30,30,3);else iv("burnout",20,40,3)}
  /* 5) Cool-down: ruhige Fighter-Mobility zum Dehnen */
  for(const k of kfMobList(focus,quick?3:5,seed+3,true))steps.push(kfStep(k,60,"cool"));
  const secs=kfSecs(steps);return{n,fi,focus,stage,quick,partner,high,steps,secs,min:Math.round(secs/60),rounds}}
function kfSecs(steps){return steps.reduce((a,s)=>a+s.sec+(s.rest?0:KF_PREP),0)}
/* ---------- Ablauf (zeitstempelbasiert wie Yoga: holt nach, wenn die App kurz im Hintergrund war) ---------- */
let KF_UI={quick:false,partner:false};/* Standard: komplett und solo; gilt nur für den nächsten Start */
let kfT=null;
function kfRunOk(r){return!!r&&typeof r==="object"&&Array.isArray(r.steps)&&r.steps.length>0&&Number.isInteger(r.i)&&r.i>=0&&r.i<=r.steps.length&&["prep","work","done"].includes(r.ph)&&typeof r.start==="number"&&r.steps.every(s=>s&&typeof s==="object"&&typeof s.sec==="number"&&s.sec>0)}
function kfStart(opt){opt=opt||{};audio();const P=kfNextPlan({quick:!!opt.quick,partner:!!opt.partner});const now=Date.now();
  S.frun={plan:{n:P.n,fi:P.fi,focus:P.focus,stage:P.stage,quick:P.quick,partner:P.partner,rounds:P.rounds},title:"Kämpfen · "+kfFocName(P.focus),steps:P.steps,i:0,ph:"prep",end:now+KF_PREP*1000,paused:false,left:0,start:now,ann:"",cue:""};
  if(S.frun.steps[0].rest)S.frun.ph="work";else if(jaiOn()&&!nativeBg())S.frun.wait=1;/* 3.17: erste Vorbereitung beginnt erst nach der JAI-Einleitung */
  save();kfOpen();kfAnnounce();return true}
function kfOpen(){if(!S.frun)return;closeSheet();$("#fight").hidden=false;kfRender();clearInterval(kfT);kfT=setInterval(kfTick,250);nativeState(true)}
function kfClose(){clearInterval(kfT);kfT=null;$("#fight").hidden=true;nativeState(true);if(TAB==="home")renderHome();else if(TAB==="hist")renderHist()}
function kfCur(){const r=S.frun;return r&&r.steps[Math.min(r.i,r.steps.length-1)]}
function kfGong(n){for(let i=0;i<(n||1);i++)setTimeout(()=>{beep(523,.55,.32);setTimeout(()=>beep(784,.45,.18),60)},i*420);vib(n>1?[200,120,200]:250)}
function kfAdvance(quiet){const r=S.frun;if(!r||r.ph==="done")return;const st=kfCur();
  if(r.ph==="prep"){r.ph="work";r.end=r.end+st.sec*1000;if(!quiet&&st.part==="rounds"&&!st.rest)kfGong(1)}
  else{if(!quiet&&st.part==="rounds"&&!st.rest){kfGong(3);r.rEnd=1}r.i++;if(r.i>=r.steps.length){kfFinish();return}const nx=kfCur();if(nx.rest){r.ph="work";r.end=r.end+nx.sec*1000}else{r.ph="prep";r.end=r.end+KF_PREP*1000}}
  if(!quiet)kfAnnounce()}
/* 3.17 (@ Joschy): Kampf-Ansagen. Clip-Schlüssel immer "fight_"+KF-Schlüssel (Kampf-Hüftflucht "shrimp" -> fight_shrimp,
   der Shrimp Squat aus EX bleibt ex_shrimp: kein Rückgriff auf EX-Clips). Crosstrainer-Schritt "cardio" nutzt den Aufwärm-Clip. */
function kfJai(k,st){if(k==="cardio"&&st&&typeof jaiWarmId==="function"){const id=jaiWarmId({anim:st.an,n:st.n});return id?[id]:[]}return k&&KF[k]&&JAI_IDS.has("fight_"+k)?["fight_"+k]:[]}
function kfRoundSeq(st){if(!st.round)return[];return st.round<st.rounds?["kf_round_"+st.round,"u_von",...jaiNum(st.rounds)]:["kf_round_"+st.round,"kf_round_last"]}/* letzte: „Runde drei. Letzte Runde.“ */
function kfIntro(r){const P=r.plan||{};return[jaiGreet(),"kf_load","kf_focus_"+P.focus,"kf_stage_"+P.stage,...(P.partner?["kf_partner"]:[]),...(P.quick?["quick"]:[])]}
function kfAnnounce(){const r=S.frun;if(!r||r.ph==="done"||nativeBg())return;const st=kfCur();const key=r.i+":"+r.ph;if(r.ann===key)return;r.ann=key;
  const re=r.rEnd?["kf_round_end"]:[];r.rEnd=0;/* „Runde vorbei“ in derselben Ansage wie das Folgende: nichts schneidet sich ab */
  if(st.rest){announce((re.length?"Runde vorbei. ":"")+(st.part==="rounds"?"Rundenpause. Durchatmen.":"Kurze Pause"),[...re,st.part==="rounds"?"kf_round_rest":"rest"]);return}
  const pv=r.steps.slice(0,r.i).filter(x=>!x.rest).pop();const part=r.i===0?(st.part==="warm"?["warm_start"]:[]):pv&&pv.part!==st.part?["kf_part_"+st.part]:[];
  if(r.ph==="prep"){const intro=r.i===0&&!r.intro;if(intro)r.intro=1;
    announce(`${intro?"Kampf-Einheit wird geladen. ":""}Gleich: ${st.n}`,[...(intro?kfIntro(r):[]),...re,...part,"u_als_naechstes",...kfJai(st.k,st)],intro?{pling:true,protect:true}:undefined)}
  else{beep(880,.12);vib(80);announce(st.round?`${st.round<st.rounds?`Runde ${st.round} von ${st.rounds}`:`Runde ${st.round}. Letzte Runde`}. ${st.n}`:st.n,[...re,...kfRoundSeq(st),...kfJai(st.k,st)],{urgent:true})}}
function kfTick(){const r=S.frun;if(!r||$("#fight").hidden)return;if(r.ph==="done")return;const now=Date.now();let ch=false;
  if(r.wait){if(!r.paused&&r.ph==="prep"&&JAI.speaking&&JAI.prot)r.end=Math.max(r.end,now+KF_PREP*1000);else r.wait=0}
  if(!r.paused){let n=0;const bg=nativeBg();while(r.ph!=="done"&&now>=r.end&&n<400){const last=now<r.end+1500;kfAdvance(bg||!last);n++;ch=true}}
  if(ch){save();kfRender();nativeState();return}
  const left=r.paused?r.left:(r.end-now)/1000;const st=kfCur();const s=Math.ceil(left);
  /* Ansagen: 10 s vor Rundenende Klopfzeichen, 3-2-1 vor jedem Start */
  if(!r.paused){const cue=r.i+":"+r.ph+":"+s;if(r.cue!==cue){r.cue=cue;if(r.ph==="work"&&st.part==="rounds"&&!st.rest&&s===10&&st.sec>15){beep(1200,.06,.2);setTimeout(()=>beep(1200,.06,.2),180);setTimeout(()=>announce("Noch zehn Sekunden",["ten_left"],{urgent:true}),420)}
    if(r.ph==="work"&&!st.rest&&s===Math.round(st.sec/2)&&KF[st.k]){const k=sideCue((KF[st.k].dos||"")+" · "+(KF[st.k].t||""));if(k)sideSay(k)}/* 3.36 */
    if(((r.ph==="prep")||(st.rest))&&s>=1&&s<=3)beep(s===1?988:740,.1,.22)}}
  const t=$("#kfTm");if(t)t.textContent=mmss(left);const c=$("#kfClock");if(c)c.textContent=mmss((now-r.start)/1000);
  const tot=r.ph==="prep"?KF_PREP:st.sec;const ring=$("#kfRing");if(ring)ring.style.strokeDashoffset=String(KF_C*(1-Math.max(0,Math.min(1,left/tot))))}
const KF_C=2*Math.PI*44;
function kfPause(){const r=S.frun;if(!r||r.ph==="done")return;const now=Date.now();if(r.paused){r.end=now+r.left*1000;r.paused=false}else{r.left=Math.max(0,(r.end-now)/1000);r.paused=true}save();kfRender();nativeState()}
function kfSkip(){const r=S.frun;if(!r||r.ph==="done")return;const now=Date.now();r.wait=0;jaiStop();/* Überspringen: laufende und wartende Ansagen verwerfen */if(r.ph==="prep"){r.ph="work";r.end=now+kfCur().sec*1000}else{r.end=now;kfAdvance(true);if(S.frun&&S.frun.ph!=="done"){const nx=kfCur();S.frun.end=now+(S.frun.ph==="prep"?KF_PREP:nx.sec)*1000}}
  if(S.frun&&S.frun.paused){S.frun.left=(S.frun.end-now)/1000}save();kfRender();kfAnnounce();nativeState()}
function kfDoneCount(r){return r.steps.slice(0,Math.min(r.i,r.steps.length)).filter(s=>!s.rest).length}
function kfFinish(early){const r=S.frun;if(!r)return;const of=r.steps.filter(s=>!s.rest).length;const n=early?kfDoneCount(r):of;const rd=r.steps.slice(0,early?r.i:r.steps.length).filter(s=>s.part==="rounds"&&!s.rest).length;
  const full=!r.plan.quick&&n>=Math.ceil(of*.6);
  r.rec={dur:Math.round((Date.now()-r.start)/1000),n,of,rounds:rd};
  kfS().log.push({date:new Date().toISOString(),dur:r.rec.dur,focus:r.plan.focus,stage:r.plan.stage,quick:!full,partner:!!r.plan.partner,rounds:rd,n,of});
  r.ph="done";r.i=Math.min(r.i,r.steps.length);save();beep(660,.15);setTimeout(()=>beep(880,.25),180);vib([120,80,240]);
  announce(early?"Kampf-Einheit abgeschlossen":"Kampf-Einheit abgeschlossen. Gut gekämpft",early?["kf_done"]:["kf_done",jaiNamed("kf_done_praise")],{interrupt:true});kfRender();nativeState(true)}
function kfAskClose(){const r=S.frun;if(!r)return;if(r.ph==="done"){S.frun=null;save();kfClose();return}const n=kfDoneCount(r);
  openSheet(`<h2 style="font-size:24px">Kampf-Einheit beenden?</h2><p class="muted" style="margin:0">${n?`Bisher ${n} Übungen bzw. Runden geschafft. Speichern zählt für Verlauf und Statistik.`:"Noch nichts geschafft."}</p>
   ${n?`<button class="btn primary block" id="kfEndSave">Speichern und beenden</button>`:""}<button class="btn block" id="kfEndDrop">Verwerfen</button><button class="btn ghost block" data-close>Weiter trainieren</button>`);
  const b=$("#kfEndSave");if(b)b.onclick=()=>{closeSheet();kfFinish(true)};$("#kfEndDrop").onclick=()=>{closeSheet();S.frun=null;save();kfClose()}}
function kfRender(){const r=S.frun;const el=$("#fightInner");if(!r||!el)return;
  if(r.ph==="done"){const rec=r.rec||{dur:0,n:0,rounds:0};
    el.innerHTML=`<div style="text-align:center;padding:18px 0 6px"><div class="donecheck">✓</div><h1 style="font-size:34px;margin-top:10px">Einheit geschafft</h1><p class="muted" style="margin:6px 0 0">${esc(r.title)} · Stufe ${r.plan.stage} ${esc(KF_STAGE[r.plan.stage].n)}${r.plan.quick?" · Kurz":""}${r.plan.partner?" · mit Partner":""}</p></div>
     <div class="stats">${statTile(mmss(rec.dur),"Dauer")}${statTile(rec.rounds,"Runden")}${statTile(rec.n+"/"+rec.of,"Übungen")}</div>
     <div class="hint">Nächste Kampf-Einheit ab nächster Woche, Schwerpunkt <b>${esc(kfFocName(kfFocusOf(kfUnits())))}</b>. Trinken, locker auslaufen, Handgelenke und Schultern ausschütteln.</div>
     <button class="btn primary block" id="kfDone" style="margin-top:auto">Fertig</button>`;
    $("#kfDone").onclick=()=>{S.frun=null;save();kfClose();toast("Kampf-Einheit gespeichert")};return}
  const st=kfCur();const n=r.steps.length;const prep=r.ph==="prep";const nx=r.steps[r.i+1];const f=KF[st.k];
  const pct=Math.round(100*(r.i+(prep?0:.5))/n);const left=r.paused?r.left:Math.max(0,(r.end-Date.now())/1000);
  const lbl=st.rest?(st.part==="rounds"?`Pause nach Runde ${st.round}`:"Pause"):prep?"Gleich geht's los":r.paused?"Pausiert":st.round?`Runde ${st.round} von ${st.rounds}`:st.set?`Satz ${st.set} von ${st.sets}`:"Los";
  const showAn=!st.rest&&st.an&&AN[st.an];const nxAn=st.rest&&nx&&nx.an&&AN[nx.an];
  const bagWarn=st.k==="bagrnd"||st.k==="burnout"||st.k==="gnp"||st.k==="clinchknee"||(st.k||"").startsWith("pad");
  el.innerHTML=`<div class="tbar"><button class="iconbtn" id="kfX" aria-label="Kampf-Einheit beenden"><svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></svg></button>
    <div style="text-align:center;min-width:0"><div class="label">${esc(r.title)} · ${esc(KF_PARTN[st.part]||"")}</div><div class="num" id="kfClock" style="font-size:18px">${mmss((Date.now()-r.start)/1000)}</div></div>
    <button class="iconbtn" id="kfInfo" aria-label="Übung erklären"${f?"":" disabled"}><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5v.5"/></svg></button></div>
   <div class="progress" aria-label="Fortschritt der Einheit"><span style="width:${pct}%"></span></div>
   <div class="row between" style="font-size:12.5px"><span class="muted" id="kfPos">Schritt ${r.i+1} von ${n}</span><span class="muted">Danach: ${esc(nx?nx.n:"Ende der Einheit")}</span></div>
   ${bagWarn?`<div class="ywarn" role="note" id="kfSafe"><b>Sicherheit:</b> ${esc(KF_SAFE)}</div>`:""}
   <div class="stage ystage">${showAn||nxAn?`<canvas id="kfcv"></canvas>`:`<div class="kfrest">Durchatmen</div>`}<span class="phase" id="kfph"></span><span class="readout">${esc((f?f.z:st.part==="warm"?"Puls hoch":"Erholung").toUpperCase())}</span></div>
   <div class="row between" style="align-items:center;gap:12px">
     <div style="min-width:0"><div class="label" id="kfLbl">${esc(lbl)}</div><h1 class="exname" style="font-size:26px;margin:2px 0 0">${esc(st.rest&&nx?"Gleich: "+nx.n:st.n)}</h1>
       ${st.txt?`<div class="kfcombo" id="kfCombo"><b>Diese Runde:</b> ${esc(st.txt)}</div>`:""}${!st.rest&&(st.t||f)?`<p class="muted" style="margin:4px 0 0;font-size:13px">${esc(st.sec===60?st.t||f.t:(st.t||f.t).replace(/Nach 30 s /g,"Nach der Hälfte "))}</p>`:""}</div>
     <div class="kfdial"><svg viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="44" class="kfbg"/><circle cx="50" cy="50" r="44" id="kfRing" class="kffg" style="stroke-dasharray:${KF_C};stroke-dashoffset:${KF_C*(1-Math.min(1,left/(prep?KF_PREP:st.sec)))}"/></svg><span class="num" id="kfTm">${mmss(left)}</span></div></div>
   <div class="row kfbtns" style="gap:8px"><button class="btn${r.paused?" primary":""}" id="kfP" style="flex:1">${r.paused?"Weiter":"Pause"}</button><button class="btn" id="kfN" style="flex:1">Überspringen</button></div>`;
  $("#kfX").onclick=kfAskClose;$("#kfP").onclick=()=>{audio();kfPause()};$("#kfN").onclick=kfSkip;const ib=$("#kfInfo");if(ib&&f)ib.onclick=()=>openFightSheet(st.k);
  const cv=$("#kfcv");if(cv)attachAnim(cv,showAn?st.an:nx.an,{phaseEl:$("#kfph")})}
{const st=document.createElement("style");st.textContent=`.kfdial{position:relative;width:104px;height:104px;flex:none}.kfdial svg{width:100%;height:100%;transform:rotate(-90deg)}.kfdial .kfbg{fill:none;stroke:var(--line);stroke-width:7}.kfdial .kffg{fill:none;stroke:var(--red);stroke-width:7;stroke-linecap:round}
.kfdial .num{position:absolute;inset:0;display:grid;place-items:center;font-size:26px}.kfcombo{margin-top:6px;font-size:14px;border-left:3px solid var(--red);padding:4px 8px;background:rgba(230,80,70,.08)}
.kfrest{display:grid;place-items:center;height:100%;min-height:160px;font-size:22px;color:var(--muted)}.kfcard .ktitle{font-size:17px}.kfcard .seg{margin-top:6px}
.week i.kfd{box-shadow:0 0 0 2px var(--red) inset}.cday .cf{position:absolute;right:2px;bottom:1px;font-size:12px;color:var(--red);font-style:normal;font-weight:700}.lgd.lf{color:var(--red)}
body.pip #fight{display:none!important}`;document.head.appendChild(st);
  const ov=document.createElement("div");ov.id="fight";ov.className="overlay";ov.hidden=true;ov.innerHTML=`<div class="inner" id="fightInner"></div>`;document.body.insertBefore(ov,$("#onb"))}
/* ---------- Startbildschirm: Karte „Kampf-Einheit“ ---------- */
function kfDueToday(){if(!S.profile||kfWeekDone()||S.session||S.frun)return false;if(trainedToday().length)return false;const wd=(new Date().getDay()+6)%7;
  const ws=weekStart(new Date());const kraft=S.history.filter(h=>h&&new Date(h.date)>=ws).length;return wd===kfS().day||kraft>=(+S.settings.goal||3)}/* Wunschtag oder Kraft-Wochenziel erreicht */
function kfHomeCard(){const r=S.frun;const n=kfFull(),u=kfUnits();const foc=kfFocusOf(u),stg=kfStageOf(n);const full=kfNextPlan({quick:false,partner:KF_UI.partner}),qk=kfNextPlan({quick:true,partner:KF_UI.partner});const tot=kfS().log.length;const tt=trainedToday().length;
  let main;
  if(r&&r.ph!=="done")main=`<div class="row between"><div><b class="ktitle">${esc(r.title)}</b><div class="muted" style="font-size:13px">läuft · Schritt ${Math.min(r.i+1,r.steps.length)} von ${r.steps.length}</div></div><button class="btn small" id="kfResume">Fortsetzen</button></div>`;
  else if(kfWeekDone())main=`<div><b class="ktitle">Kämpfen diese Woche erledigt ✓</b><div class="muted" style="font-size:13px">Nächste Einheit ab Montag · Schwerpunkt ${esc(kfFocName(foc))}</div></div>`;
  else main=`<div style="min-width:0"><b class="ktitle">Einheit ${u+1} · Schwerpunkt ${esc(kfFocName(foc))}</b><div class="muted" style="font-size:13px">Stufe ${stg} von 4 · ${esc(KF_STAGE[stg].n)} · ${tt?"heute war schon Krafttraining, lieber an einem freien Tag":kfDueToday()?"heute passt es gut":"am besten "+KF_DAYN[kfS().day]+" oder an einem anderen freien Tag"}</div></div>
     <div class="seg" role="group" aria-label="Dauer"><button data-kfq="0" aria-pressed="${!KF_UI.quick}">Komplett · ${full.min} Min.</button><button data-kfq="1" aria-pressed="${KF_UI.quick}">Kurz · ${qk.min} Min.</button></div>
     ${hasGear("partner")?`<div class="seg" role="group" aria-label="Partner"><button data-kfp="0" aria-pressed="${!KF_UI.partner}">Solo</button><button data-kfp="1" aria-pressed="${KF_UI.partner}">Mit Partner</button></div>`:`<div class="muted" style="font-size:12.5px">Solo. Partner-Drills mit Pratzen gibt es, wenn „Trainingspartner mit Pratzen“ bei den Geräten an ist.</div>`}
     <button class="btn primary block" id="kfStartBtn">Kampf-Einheit starten</button>`;
  return`<div class="card kfcard" id="kfCard"><div class="row between"><div class="label">Zusatz · Kämpfen</div><button class="chip" id="kfPlanBtn">Plan</button></div>${main}
   <div class="muted" style="font-size:12.5px">1× pro Woche zusätzlich zum Kraftplan: Aufwärmen, Technik, Runden am Sack, Kondition, Cool-down.${tot?` Bisher ${tot} Kampf-Einheit${tot>1?"en":""}.`:""}</div></div>`}
function kfBindHome(){const b=(id,fn)=>{const e=$(id);if(e)e.onclick=fn};
  b("#kfStartBtn",()=>kfStart({quick:KF_UI.quick,partner:KF_UI.partner}));b("#kfResume",()=>{audio();kfOpen()});b("#kfPlanBtn",kfPlanSheet);
  for(const e of document.querySelectorAll("[data-kfq]"))e.onclick=()=>{KF_UI.quick=e.dataset.kfq==="1";renderHome()};
  for(const e of document.querySelectorAll("[data-kfp]"))e.onclick=()=>{KF_UI.partner=e.dataset.kfp==="1";renderHome()}}
function kfPlanSheet(){const P=kfNextPlan({quick:KF_UI.quick,partner:KF_UI.partner});const F=kfS();let part="";
  const rows=P.steps.filter(s=>!s.rest).map(s=>{const h=s.part!==part?`<div class="label" style="margin-top:8px">${esc(KF_PARTN[s.part])}</div>`:"";part=s.part;return h+`<div class="row between" style="font-size:13.5px;padding:3px 0"><span>${esc(s.n)}${s.round?` <span class="tag">Runde ${s.round}</span>`:""}</span><span class="muted">${mmss(s.sec)}</span></div>${s.txt?`<div class="muted" style="font-size:12px;margin:-2px 0 2px">${esc(s.txt)}</div>`:""}`}).join("");
  openSheet(`<div class="row between"><h2 style="font-size:24px">Kampf-Plan</h2><button class="iconbtn" data-close aria-label="Schließen"><svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div>
   <p class="muted" style="margin:0;font-size:13.5px">Der Schwerpunkt wechselt pro Kampf-Einheit (auch nach einer Kurz-Einheit): Boxen → Muay Thai → MMA → Gemischt. Alle 4 kompletten Einheiten steigt die Stufe: mehr Runden, längere Runden, schwierigere Kombinationen. Runden-Timer mit Gong, 1 Minute Pause.</p>
   <div class="card"><b>Nächste Einheit: ${esc(kfFocName(P.focus))} · Stufe ${P.stage} ${esc(KF_STAGE[P.stage].n)}</b><div class="muted" style="font-size:13px">${P.rounds} Runden × ${mmss(P.steps.find(s=>s.part==="rounds").sec)} · ca. ${P.min} Min.${P.quick?" · Kurz":""}${P.partner?" · mit Partner":""}</div>${rows}</div>
   <div class="label">Wunschtag</div><div class="row" style="flex-wrap:wrap;gap:6px">${KF_DAYN.map((d,i)=>`<button class="chip" data-kfday="${i}" aria-pressed="${F.day===i}">${d.slice(0,2)}</button>`).join("")}</div>
   <div class="label">Hohe Kicks</div><div class="seg"><button data-kfh="0" aria-pressed="${!F.high}">Aus</button><button data-kfh="1" aria-pressed="${F.high}">Ab Stufe 3 erlaubt</button></div>
   <div class="hint">Hohe Kicks nur auf Wunsch und erst ab Stufe 3. Am Anfang zählen Technik und Haltung, Teep und Low Kick kommen vor dem Body Kick. ${esc(KF_SAFE)}</div>`);
  for(const e of document.querySelectorAll("[data-kfday]"))e.onclick=()=>{kfS().day=+e.dataset.kfday;save();kfPlanSheet();if(TAB==="home")renderHome()};
  for(const e of document.querySelectorAll("[data-kfh]"))e.onclick=()=>{kfS().high=e.dataset.kfh==="1";save();kfPlanSheet()}}
{const _home=renderHome;renderHome=function(){_home();const y=$("#yCard");const wk=document.querySelector("#v-home .week");const card=y||(wk&&wk.closest(".card"));const h=kfHomeCard();
    if(card)card.insertAdjacentHTML("afterend",h);else $("#v-home").insertAdjacentHTML("beforeend",h);kfBindHome();
    /* Woche: Tage mit Kampf-Einheit rot umrandet */const ws=weekStart(new Date()).getTime();const cells=document.querySelectorAll("#v-home .week > div > i");
    for(const l of kfS().log){const t=new Date(l.date).getTime();if(t<ws)continue;const d=(new Date(l.date).getDay()+6)%7;const c=cells[d];if(c){c.classList.add("kfd");c.title="Kampf-Einheit"}}};RENDER.home=renderHome}
/* ---------- Kreidetafel der Start-Animation ---------- */
{const _sp=splToday;splToday=function(){try{const r=S.frun;if(r&&r.ph!=="done")return["Heute: Kämpfen",kfFocName(r.plan.focus),"läuft · Stufe "+r.plan.stage];
    if(!S.session){if(kfToday().length&&!trainedToday().length)return["Heute: erledigt ✓","Kämpfen geschafft",""];
      if(kfDueToday()){const n=kfFull();return["Heute: Kämpfen",kfFocName(kfFocusOf(kfUnits())),"Stufe "+kfStageOf(n)+" · ca. "+kfNextPlan().min+" Min."]}}}catch(e){}return _sp()}}
/* ---------- Verlauf: Unterreiter „Kampf“, Kalender-Marke ---------- */
HSUBS.push(["kampf","Kampf"]);
function kfStreak(){const L=kfS().log;if(!L.length)return 0;const set=new Set(L.map(l=>weekStart(new Date(l.date)).getTime()));let w=weekStart(new Date());let n=0;if(!set.has(w.getTime()))w.setDate(w.getDate()-7);while(set.has(w.getTime())){n++;w.setDate(w.getDate()-7)}return n}
function kfHistView(){const L=kfS().log;const mins=Math.round(L.reduce((a,l)=>a+l.dur,0)/60),rd=L.reduce((a,l)=>a+l.rounds,0);const n=kfFull();
  if(!L.length)return emptyCard("Noch keine Kampf-Einheit. Die erste startest du auf dem Startbildschirm, 1× pro Woche zusätzlich zum Kraftplan.","kfEmpty");
  return`<div class="card" id="kfStats"><div class="label">Kämpfen</div><div class="kpis"><div><span class="num">${L.length}</span><span class="kl">Einheiten</span></div><div><span class="num">${rd}</span><span class="kl">Runden</span></div><div><span class="num">${mins}</span><span class="kl">Minuten</span></div><div><span class="num">${kfStreak()}</span><span class="kl">Wochen in Folge</span></div></div>
    <div class="muted fine">Stufe ${kfStageOf(n)} von 4 (${esc(KF_STAGE[kfStageOf(n)].n)}) · nächster Schwerpunkt ${esc(kfFocName(kfFocusOf(kfUnits())))}</div>
    <div class="row" style="flex-wrap:wrap;gap:6px;margin-top:6px">${KF_FOC.map(([k,l])=>`<span class="tag">${esc(l)}: ${L.filter(x=>x.focus===k).length}</span>`).join("")}</div></div>
   <div class="card"><div class="label">Letzte Einheiten</div>${L.slice(-12).reverse().map(l=>`<div class="row between" style="padding:5px 0;border-top:1px solid var(--line);font-size:13.5px"><span>${new Date(l.date).toLocaleDateString("de-DE",{weekday:"short",day:"numeric",month:"short"})} · <b>${esc(kfFocName(l.focus))}</b>${l.quick?` <span class="tag">kurz</span>`:""}${l.partner?` <span class="tag ktag">Partner</span>`:""}</span><span class="muted">${mmss(l.dur)} · ${l.rounds} Runden</span></div>`).join("")}</div>`}
{const _hs=renderHsub;renderHsub=function(){if(HSUB==="kampf"){const el=$("#hsub");if(!el)return;el.innerHTML=kfHistView();return}_hs();
  if(HSUB==="kalender"&&calM!=null){const d0=new Date(calM),y=d0.getFullYear(),m=d0.getMonth();const days=new Set(kfS().log.map(l=>{const d=new Date(l.date);return d.getFullYear()===y&&d.getMonth()===m?d.getDate():0}).filter(Boolean));
    const cells=[...document.querySelectorAll("#calCard .cal .cday:not(.pad)")];for(const d of days){const c=cells[d-1];if(c){c.style.position="relative";c.insertAdjacentHTML("beforeend",`<i class="cf" aria-hidden="true">F</i>`);c.setAttribute("aria-label",(c.getAttribute("aria-label")||d+".")+", Kampf-Einheit")}}
    const lg=$("#calCard .calleg");if(lg)lg.insertAdjacentHTML("beforeend",`<span><i class="lgd lf">F</i>Kämpfen</span>`)}}}
/* ---------- Backup (v5 bleibt): S.fight und S.frun tolerant prüfen, alte Backups bekommen den leeren Zustand ---------- */
{const _san=sanitize3;sanitize3=function(st){_san(st);st.fight=kfNorm(st.fight);if(st.frun!=null&&!kfRunOk(st.frun))st.frun=null;return st}/* Geräte-Migration läuft nach dem Wiederherstellen beim Laden */}
/* ---------- Android: Benachrichtigung, Bild-im-Bild, Zurück-Taste ---------- */
function kfNative(force){const A=nat();if(!A||!S.frun||$("#fight").hidden)return false;const r=S.frun;const st=kfCur();
  const o={active:true,pip:S.settings.pip!==false,notif:S.settings.notif!==false,jai:jaiOn(),sound:S.settings.sound!==false,start:r.start,yoga:true};
  if(r.ph==="done"){o.phase="done";o.title="Kampf-Einheit geschafft";o.text="Tippen zum Abschließen"}
  else if(r.paused){o.phase="set";o.title="Kämpfen pausiert";o.text=st.n}
  else{const nx=r.steps[r.i+1];o.phase="rest";o.endTime=r.end;o.title=`Kämpfen · ${st.n}${st.round?" · Runde "+st.round:""}`;o.text=`Schritt ${r.i+1} von ${r.steps.length} · ${r.title}`;o.alert=r.ph==="prep"?"Los: "+st.n:nx?"Weiter: "+nx.n:"Kampf-Einheit geschafft";o.endSeq=[]}
  const j=JSON.stringify(o);if(!force&&j===nativeState._last)return true;nativeState._last=j;window.__natLog&&window.__natLog.push(o);try{A.trainingState(j)}catch(e){hgErr("Trainings-Benachrichtigung",e)}return true}
{const _ns=nativeState;nativeState=function(force){if(kfNative(force))return;return _ns(force)};
  const _pip=pipRender;pipRender=function(){const v=$("#pipView");if(v&&S.frun&&!$("#fight").hidden){const r=S.frun;if(r.ph==="done"){v.innerHTML=`<div class="pipL">Kämpfen</div><div class="pipT">✓</div><div class="pipS">Geschafft</div>`;return}
      const st=kfCur();const left=r.paused?r.left:Math.max(0,(r.end-Date.now())/1000);v.innerHTML=`<div class="pipL">${esc(st.round?"Runde "+st.round:KF_PARTN[st.part]||"")}</div><div class="pipT">${mmss(left)}</div><div class="pipS">${esc(st.n)}</div>`;return}return _pip()};
  const _back=window.appBack;window.appBack=function(){if(!$("#fight").hidden&&$("#sheetBg").hidden&&$("#onb").hidden){kfAskClose();return}return _back()};
  document.addEventListener("visibilitychange",()=>{if(!document.hidden&&S.frun&&!$("#fight").hidden)kfTick()})}
/* laufende Einheit nach Neustart der App wieder öffnen */
if(S.frun){if(!kfRunOk(S.frun)){S.frun=null;save()}else if(S.frun.ph==="done"){S.frun=null;save()}else{const r=S.frun;if(!r.paused){/* 3.36: App war beendet: angehalten beim aktuellen Schritt weiter, wie beim Yoga. Vorher lief die Zeit durch und die Einheit galt als geschafft */const n=Date.now();if(r.end>0&&n>r.end)r.start+=n-r.end;const st=r.steps[Math.min(r.i,r.steps.length-1)];r.paused=true;r.wait=0;r.left=r.ph==="prep"?KF_PREP:st.sec;save()}setTimeout(()=>{if(S.frun&&$("#fight").hidden)kfOpen()},0)}}
/* ================= 3.15 · FREIER TIMER (@ Joschy) =================
   Schwebender Knopf unten rechts in allen aktiven Trainings-Ansichten (Kraft inkl. Aufwärmen und Pause, Yoga/Dehnen, Hang, Kampf,
   Übungsblätter). Auswahl 0:30 bis 5:00 in 30-s-Schritten, Start sofort; Pille mit Restzeit und Ring: Tippen = Pause/Weiter,
   × = Abbruch, ↻ bzw. lang drücken = gleicher Wert neu. Zuletzt gewählte Zeit in S.timer.last („Nochmal“).
   Zeitstempelbasiert (läuft über Ansichtswechsel, Drehen und kurzen Hintergrund weiter), völlig unabhängig von Satz- und Pausen-Timern.
   Ende: Gong (beep) + Vibration + Blinken, 3-2-1-Piepser; während einer JAI-Ansage wird gewartet, nichts überlagert sich. */
const FT_VALS=[30,60,90,120,150,180,210,240,270,300];
function ftNorm(t){const o={v:1,last:null,run:null};if(!t||typeof t!=="object"||Array.isArray(t))return o;if(FT_VALS.includes(t.last))o.last=t.last;
  const r=t.run;if(r&&typeof r==="object"&&FT_VALS.includes(r.dur)&&typeof r.end==="number"&&isFinite(r.end)){o.run={dur:r.dur,end:r.end,paused:r.paused===true,left:typeof r.left==="number"&&r.left>=0&&r.left<=r.dur?r.left:r.dur,fired:r.fired===true}}return o}
function ftS(){if(!S.timer||S.timer.v!==1||!("run" in S.timer)||!("last" in S.timer))S.timer=ftNorm(S.timer);return S.timer}
{const b=JSON.stringify(S.timer===undefined?null:S.timer);ftS();if(JSON.stringify(S.timer)!==b)save()}
{const _san=sanitize3;sanitize3=function(st){_san(st);st.timer=ftNorm(st.timer);return st}}
let FT={open:false,cue:"",blink:0,lp:null,iv:null,wait:false};
function ftOtherEnd(){try{const ss=S.session;if(ss&&ss.restEnd&&!$("#rest").hidden)return ss.restEnd;if(S.yrun&&!S.yrun.paused&&S.yrun.ph!=="done"&&typeof yHoldEnd==="function")return yHoldEnd();if(S.frun&&!S.frun.paused&&S.frun.ph!=="done")return S.frun.end}catch(e){}return null}
function ftLeft(){const r=ftS().run;if(!r)return 0;return r.paused?r.left:Math.max(0,(r.end-Date.now())/1000)}
/* 3.17 (@ Joschy): JAI-Ansagen des freien Timers laufen über die Warteschlange (queue + protect): sie warten auf eine laufende Trainingsansage
   und werden selbst nicht abgeschnitten. Bei „JAI aus“ still (announce), fehlt ein Clip, entfällt er (jaiPlay filtert). */
function ftK(){const r=ftS().run;return r?r.end+":"+r.paused+":"+r.fired:"-"}
function ftSay(text,seq,o){announce(text,seq,{low:true,keyFn:ftK,...(o||{})})}/* nachrangig, nie geschützt, verfällt bei Timer-Änderung */
function ftStart(sec,re){if(!FT_VALS.includes(sec))return false;audio();const T=ftS();T.last=sec;T.run={dur:sec,end:Date.now()+sec*1000,paused:false,left:sec,fired:false};FT.open=false;FT.cue="";save();ftRender();nativeState(true);
  if(re)ftSay("Timer neu gestartet",["ft_restart"]);else ftSay("Timer gestartet, "+ftDurTxt(sec),["ft_start",...jaiDur(sec)]);return true}
function ftDurTxt(s){const m=Math.floor(s/60),h=s%60===30;return!m?s+" Sekunden":(m===1?"eine Minute":m+" Minuten")+(h?" und dreißig Sekunden":"")}
function ftToggle(){const r=ftS().run;if(!r)return;if(r.fired){ftCancel();return}const now=Date.now();if(r.paused){r.end=now+r.left*1000;r.paused=false;ftSay("Weiter",["resume"])}else{r.left=Math.max(0,(r.end-now)/1000);r.paused=true;ftSay("Timer pausiert",["paused"])}save();ftRender();nativeState(true)}
function ftCancel(){const T=ftS();T.run=null;FT.blink=0;save();ftRender();nativeState(true)}
function ftRestart(){const T=ftS();const d=T.run?T.run.dur:T.last;if(d)ftStart(d,true)}
function ftAbort(){const r=ftS().run;const user=!!r&&!r.fired;ftCancel();if(user)ftSay("Timer abgebrochen",["ft_cancel"])}/* nur echter Abbruch, nicht das Schließen nach Ablauf */
function ftEnd(){const T=ftS();const r=T.run;if(!r||r.fired)return;r.fired=true;r.paused=false;save();FT.blink=Date.now();
  const ring=()=>{beep(523,.6,.34);setTimeout(()=>beep(784,.5,.22),70);setTimeout(()=>{beep(523,.6,.3);setTimeout(()=>beep(784,.6,.2),70)},520);vib([300,150,300]);window.__ftLog&&window.__ftLog.push({end:Date.now()})};
  const go=(n)=>{if(typeof JAI!=="undefined"&&JAI.speaking&&n<40){setTimeout(()=>go(n+1),150);return}ring();setTimeout(()=>ftSay("Timer abgelaufen",["ft_end"]),1250)};go(0);
  toast("Timer abgelaufen");ftRender();setTimeout(()=>{const T2=ftS();if(T2.run&&T2.run.fired&&Date.now()-FT.blink>=7900){T2.run=null;save();ftRender();nativeState(true)}},8000)}
/* sichtbar: in jeder aktiven Trainings-Ansicht; läuft ein Timer, auch sonst (damit er nie verloren geht) */
function ftCtx(){const vis=id=>{const e=$(id);return!!e&&!e.hidden};if(vis("#onb")||!$("#ftimer"))return null;
  if(!miniOn()&&(vis("#train")||vis("#rest")||vis("#yoga")||vis("#fight")))return"ov";if(vis("#sheetBg")&&document.querySelector("#sheet .stage"))return"sheet";
  return null}/* Startbildschirm & Co.: Timer läuft unsichtbar weiter, Ende mit Ton, Vibration und Hinweis */
/* 3.30 (@ Joschy): Takt nur, solange der freie Timer läuft; Ansichtswechsel meldet der Beobachter unten (sofort statt alle 250 ms abfragen) */
function ftSync(){const r=ftS().run;const on=!!r&&!r.paused&&!r.fired;if(on&&!FT.iv)FT.iv=setInterval(ftTick,250);else if(!on&&FT.iv){clearInterval(FT.iv);FT.iv=null}}
function ftRender(){const el=$("#ftimer");if(!el)return;ftSync();const ctx=ftCtx();const T=ftS();const r=T.run;
  el.hidden=!ctx;document.body.classList.toggle("ftOn",!!ctx);if(!ctx){FT.open=false;return}
  el.dataset.ctx=ctx;el.classList.toggle("ftRun",!!r);el.classList.toggle("ftBlink",!!(r&&r.fired));
  if(!r){el.innerHTML=`${FT.open?`<div class="ftpick" role="dialog" aria-label="Timer wählen"><div class="label">Timer · @ Joschy</div><div class="ftgrid">${FT_VALS.map(v=>`<button class="chip" data-ft="${v}">${mmss(v)}</button>`).join("")}</div>${T.last?`<button class="btn small block" data-ft="${T.last}" id="ftAgain">Nochmal ${mmss(T.last)}</button>`:""}</div>`:""}
      <span class="ftlbl">Timer</span><button class="ftbtn" id="ftBtn" aria-label="${FT.open?"Timer-Auswahl schließen":"Freier Timer"}" aria-expanded="${FT.open}"><svg viewBox="0 0 24 24"><circle cx="12" cy="13" r="8"/><path d="M12 9v4l3 2M9 2h6M12 2v3"/></svg></button>`;
    $("#ftBtn").onclick=()=>{audio();FT.open=!FT.open;ftRender()};for(const b of el.querySelectorAll("[data-ft]"))b.onclick=()=>ftStart(+b.dataset.ft);return}
  const left=ftLeft();const C=2*Math.PI*16;
  el.innerHTML=`<span class="ftlbl">${r.fired?"Timer abgelaufen":r.paused?"Timer pausiert":"Timer"}</span><div class="ftpill" role="timer" aria-live="off"><button class="ftmain" id="ftMain" aria-label="${r.fired?"Timer abgelaufen, schließen":r.paused?"Timer fortsetzen":"Timer pausieren"}"><svg class="ftring" viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="16" class="ftbg"/><circle cx="20" cy="20" r="16" class="ftfg" id="ftRing" style="stroke-dasharray:${C};stroke-dashoffset:${C*(1-left/r.dur)}"/></svg><span class="num" id="ftT">${r.fired?"0:00":mmss(Math.ceil(left))}</span>${r.paused?`<span class="ftp">II</span>`:""}</button>
     <button class="ftx" id="ftRe" aria-label="Timer neu starten"><svg viewBox="0 0 24 24"><path d="M4 12a8 8 0 1 0 2.4-5.7M4 4v4h4"/></svg></button><button class="ftx" id="ftX" aria-label="Timer abbrechen"><svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div>`;
  const m=$("#ftMain");let lp=false;m.onpointerdown=()=>{lp=false;clearTimeout(FT.lp);FT.lp=setTimeout(()=>{lp=true;vib(40);ftRestart()},650)};
  m.onpointerup=m.onpointerleave=m.onpointercancel=()=>clearTimeout(FT.lp);m.onclick=()=>{if(lp)return;audio();ftToggle()};
  $("#ftRe").onclick=()=>{audio();ftRestart()};$("#ftX").onclick=ftAbort}
function ftTick(){if(!$("#ftimer"))return;const T=ftS();const r=T.run;const el=$("#ftimer");const ctx=ftCtx();if(!!ctx===(el&&el.hidden)){ftRender();return}if(el&&ctx&&el.dataset.ctx!==ctx)ftRender();
  if(!r)return;if(r.fired)return;const left=ftLeft();
  if(!r.paused&&left<=0){ftEnd();return}
  if(!r.paused){const s=Math.ceil(left);const cue=r.end+":"+s;if(FT.cue!==cue){FT.cue=cue;if(s>=1&&s<=3&&!(typeof JAI!=="undefined"&&JAI.speaking)&&!nativeBg())beep(s===1?988:740,.1,.22);if(s===10&&r.dur>15)ftSay("Noch zehn Sekunden",["ten_left"],{maxAge:2500})}}
  const t=$("#ftT");if(t)t.textContent=mmss(Math.ceil(left));const g=$("#ftRing");if(g)g.style.strokeDashoffset=String(2*Math.PI*16*(1-left/r.dur))}
{const st=document.createElement("style");st.textContent=`#ftimer{position:fixed;left:0;right:0;bottom:0;z-index:45;height:calc(64px + env(safe-area-inset-bottom,0px));padding:0 calc(12px + env(safe-area-inset-right,0px)) env(safe-area-inset-bottom,0px) calc(12px + env(safe-area-inset-left,0px));
  display:flex;align-items:center;justify-content:flex-end;background:var(--bg);border-top:1px solid var(--line2);box-shadow:0 -6px 18px rgba(0,0,0,.35)}
#ftimer[hidden]{display:none!important}#ftimer .ftlbl{margin-right:auto;font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:var(--muted)}
.ftbtn{width:48px;height:48px;border-radius:50%;border:1px solid var(--arc);background:var(--surface2);color:var(--fg);display:grid;place-items:center;box-shadow:0 0 12px rgba(var(--ac),.3);cursor:pointer}
.ftbtn svg,.ftx svg{width:24px;height:24px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.ftpick{position:absolute;right:calc(12px + env(safe-area-inset-right,0px));bottom:calc(100% + 8px);background:linear-gradient(180deg,var(--sheet1),var(--sheet2));border:1px solid var(--arc);border-radius:12px;padding:10px;width:min(276px,calc(100vw - 24px));box-shadow:0 8px 30px rgba(0,0,0,.55);display:grid;gap:8px}
.ftgrid{display:grid;grid-template-columns:repeat(5,1fr);gap:6px}.ftgrid .chip{min-height:44px;padding:0;justify-content:center;font-size:15px;font-variant-numeric:tabular-nums}
.ftpill{display:flex;align-items:center;gap:4px;background:var(--surface2);border:1px solid var(--arc);border-radius:30px;padding:3px}
.ftmain{display:flex;align-items:center;gap:6px;background:none;border:0;color:var(--fg);padding:0 8px 0 0;cursor:pointer;position:relative}.ftmain .num{font-size:24px;min-width:3.1ch;text-align:left;font-variant-numeric:tabular-nums;color:var(--fg)}
.ftring{width:38px;height:38px;transform:rotate(-90deg)}.ftbg{fill:none;stroke:var(--line);stroke-width:4}.ftfg{fill:none;stroke:var(--arc);stroke-width:4;stroke-linecap:round}
.ftp{position:absolute;left:13px;top:10px;font-size:12px;font-weight:700;color:var(--fg)}.ftx{width:40px;height:40px;border-radius:50%;border:1px solid var(--line2);background:transparent;color:var(--fg);display:grid;place-items:center;cursor:pointer}
#ftimer.ftBlink .ftpill{animation:ftbl .5s ease-in-out 6;border-color:var(--red)}@keyframes ftbl{50%{background:var(--red);color:#fff}}
/* Platz für den Timer: Trainings-Ansichten und Blätter enden über der Timer-Leiste, nichts scrollt darunter */
body.ftOn .overlay,body.ftOn .sheet-bg{bottom:calc(64px + env(safe-area-inset-bottom,0px))}
@media (prefers-reduced-motion:reduce){#ftimer.ftBlink .ftpill{animation:none;background:var(--red)}}`;document.head.appendChild(st);
  const d=document.createElement("div");d.id="ftimer";d.hidden=true;d.setAttribute("aria-label","Freier Timer @ Joschy");document.body.appendChild(d);
  {const mo=new MutationObserver(ftTick);mo.observe(document.body,{subtree:true,attributes:true,attributeFilter:["hidden"]});mo.observe($("#sheet"),{childList:true})}document.addEventListener("visibilitychange",()=>{if(!document.hidden)ftTick()});window.addEventListener("resize",()=>ftRender());
  /* Android: läuft kein Training, meldet der Timer sein Ende über die vorhandene Benachrichtigung (wie der Pausen-Timer) */
  /* Android: der freie Timer meldet sein Ende über die vorhandene Benachrichtigung (wie der Pausen-Timer), auch während eines Trainings:
     es gewinnt das frühere Ende (Pause/Haltung/Runde des Trainings oder freier Timer); danach meldet sich wieder das Training */
  const _ns=nativeState;nativeState=function(force){const A=nat();const r=ftS().run;
    if(A&&r&&!r.paused&&!r.fired){const oe=ftOtherEnd();if(oe==null||r.end<=oe){const tr=S.session?"Kraft-Training":S.yrun?"Yoga":S.frun?"Kampf-Einheit":"";
      const o={active:true,pip:false,notif:S.settings.notif!==false,jai:false,sound:S.settings.sound!==false,start:r.end-r.dur*1000,phase:"rest",endTime:r.end,title:"Timer · "+mmss(r.dur),text:tr?"Freier Timer · "+tr+" läuft":"Freier Timer läuft",alert:"Timer abgelaufen",endSeq:[],ftimer:true};
      const j=JSON.stringify(o);if(!force&&j===nativeState._last)return;nativeState._last=j;window.__natLog&&window.__natLog.push(o);try{A.trainingState(j)}catch(e){hgErr("Trainings-Benachrichtigung",e)}return}}
    return _ns(force)};
  document.addEventListener("visibilitychange",()=>{if(document.hidden&&ftS().run)nativeState(true)});
  const r=ftS().run;if(r&&!r.paused&&!r.fired&&Date.now()>=r.end){r.fired=true;save()}/* beim Neustart abgelaufen: nur noch kurz anzeigen */
  if(r&&r.fired){setTimeout(()=>{const T=ftS();if(T.run&&T.run.fired){T.run=null;save();ftRender()}},4000)}
  setTimeout(ftRender,0)}



