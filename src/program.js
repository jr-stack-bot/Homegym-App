/* split: push-pull-legs · Homegym 3.27 @ Joschy
   3.27 (B5, von Joschy freigegeben): feste Hauptübung je Tag – A Bankdrücken, B Kreuzheben, C Kniebeuge –, Variante und Wiederholungsbereich
   wechseln je Block (schwer · Pause · Volumen), Nebenübungen rotieren weiter. Muskelgruppen getrennt: A Brust/Schultern/Trizeps,
   B Rücken/Bizeps/Beine hinten, C Beine vorn/Waden/Rumpf. Je B-Tag ein zusätzlicher Curl-Satz (Wunsch: dickere Oberarme).
   3.27b (Joschy: „Beides, bis ca. 62 min“): B-Tag mit Rudern 4 und Hip Thrust 2 zusätzlich zu Curl 4; Zeitgrenze nur für B 62 min (FH_LIMIT in app.html).
   Block 4 = leichte Woche: genau die Einheiten von Block 3 mit ca. 60 % (keine Block-4-eigenen Übungen mehr).
   Kreuzheben und schwere Kniebeuge: letzter Satz nur bis zum Technikbruch (Hinweis TECH_BREAK in app.html), alles andere bis zum Muskelversagen. */
/* 4-week cycle. items: [key, sets, lo, hi]; fin: finisher */
const PROGRAM=[
 {theme:"Grundkraft · schwer",days:[
   {key:"A",name:"Drücken · Bankdrücken schwer",items:[["bench",4,5,8],["ohpdb",3,8,12],["feetpush",3,8,15],["lateral",3,12,15],["facepull",2,12,15],["pushdown",3,10,15]],fin:["boxing",3,45,60]},
   {key:"B",name:"Ziehen · Kreuzheben & Klimmzüge",items:[["deadlift",3,5,6],["pullup",4,5,8],["chestrow",4,8,12],["hipthrust",2,8,12],["curl",4,10,12],["hammer",2,10,12]],fin:["farmer",3,40,60]},
   {key:"C",name:"Beine · Kniebeuge schwer",items:[["squat",4,5,8],["revlunge",3,8,12],["calf",4,12,15],["plank",3,30,45],["kneeraise",3,10,15]],fin:["run",4,30,45]}]},
 {theme:"Pause & Kontrolle",days:[
   {key:"A",name:"Drücken · Pause-Bankdrücken",items:[["benchpause",4,6,8],["ohp",3,6,8],["pushup",3,10,15],["lateral",3,12,15],["facepull",2,12,15],["skull",3,10,12]],fin:["boxing",3,45,60]},
   {key:"B",name:"Ziehen · Kreuzheben & Chin-ups",items:[["deadlift",3,6,8],["chinup",4,6,8],["dbrow",4,8,12],["hipthrust",2,8,12],["bbcurl",4,8,12],["hammer",2,10,12]],fin:["run",4,30,45]},
   {key:"C",name:"Beine · Pausen-Kniebeuge",items:[["pausesquat",4,5,6],["bss",3,8,10],["calf",4,12,15],["deadbug",3,8,10],["legraise",3,8,12]],fin:["run",4,30,45]}]},
 {theme:"Volumen",days:[
   {key:"A",name:"Drücken · Bankdrücken Volumen",items:[["bench",4,8,10],["incline",3,8,10],["arnold",3,8,12],["lateral",3,12,15],["ohext",3,10,12],["facepull",2,12,15]],fin:["run",4,30,45]},
   {key:"B",name:"Ziehen · Kreuzheben & Rudern",items:[["deadlift",3,5,6],["pullup",4,5,8],["invrow",4,8,12],["hipthrust",2,8,12],["curl",4,10,12],["hammer",2,10,12]],fin:["farmer",3,40,60]},
   {key:"C",name:"Beine · Kniebeuge Volumen",items:[["squat",4,8,10],["lunge",3,8,12],["stepup",3,8,12],["calf",3,12,15],["crunch",3,12,15],["birddog",2,8,10]],fin:["run",4,30,45]}]}
];
/* Block 4 = Block 3 (gleiche Übungen, Sätze und Ziele); die leichte Woche (ca. 60 %) setzt dlAuto in daily.js um. Eigene Kopie, damit nichts Block 3 verändert. */
PROGRAM.push({theme:"Block 3 wiederholt",days:PROGRAM[2].days.map(d=>({...d,items:d.items.map(x=>x.slice()),fin:d.fin.slice()}))});
