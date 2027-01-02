# Homegym weiterentwickeln

Diese Anleitung ist für zwei Leser: **Teil 1** für Joschy, ohne Technik. **Teil 2** für die Person oder KI, die an der App weiterarbeitet.
Stand: Version 3.41 (versionCode 56). @ Joschy

- [Teil 1: Für Joschy](#teil-1-für-joschy)
  - [Einer neuen KI den Auftrag geben](#einer-neuen-ki-den-auftrag-geben) · [Neue Version installieren](#neue-version-installieren) · [Zurück zu einer alten Version](#zurück-zu-einer-alten-version)
- [Teil 2: Technik](#teil-2-technik)
  - [Bauen](#bauen-schritt-für-schritt) · [Signatur](#signatur-nie-ändern) · [Aufbau](#aufbau) · [Daten und Backup](#daten-und-backup) · [Trainingsplan](#trainingsplan-und-feste-regeln) · [Brücke](#brücke-zwischen-javascript-und-android) · [Figuren](#zeichen-engine-der-figuren) · [Stimme JAI](#stimme-jai) · [Tests](#tests) · [Neue Version herausgeben](#neue-version-herausgeben) · [Stolperfallen](#stolperfallen)

---

# Teil 1: Für Joschy

## Einer neuen KI den Auftrag geben

Nimm ein KI-Werkzeug, das **selbst Programme ausführen und in dein GitHub-Repo schreiben** kann (oft „Agent“ oder „Coding“ genannt). Ein reiner Chat kann den Code lesen und Tipps geben, aber keine App bauen.

Diesen Text als erste Nachricht kopieren und nur die letzte Zeile ändern:

```text
Du entwickelst meine Android-App „Homegym“ weiter.
Repo: https://github.com/jr-stack-bot/homegym-app

Lies zuerst ganz: AGENTS.md und docs/WEITERENTWICKELN.md. Halte dich an die Regeln dort.
Die wichtigsten:
- Sprich Deutsch mit mir, einfach und kurz. Alle Texte in der App sind Deutsch.
- „@ Joschy“ bleibt überall sichtbar.
- Kein Internetzugriff in der App. Fotos kommen nie ins Backup.
- Keine fremden Marken, Logos oder geschützten Figuren.
- Mein Trainingsplan und meine Gewichte ändern sich nur, wenn ich es ausdrücklich sage.
- Alte Backups müssen lesbar bleiben.
- Die neue APK muss dasselbe Zertifikat haben wie bisher, sonst kann ich sie nicht installieren.

Ablauf:
1. Sag mir kurz, was du vorhast. Frag nur, wenn die Entscheidung wirklich bei mir liegt.
2. Arbeite auf einem eigenen Branch und baue die App nach der Anleitung.
3. Lass die Tests laufen und sieh dir die geänderten Bildschirme als Bild an.
4. Lass das Ergebnis unabhängig prüfen (zweiter Durchgang oder zweiter Agent, der die Arbeit nicht gemacht hat).
5. Neue Versionsnummer, CHANGELOG, README und Screenshots aktualisieren, APK nach releases/ legen.
6. Erst wenn ich „ja“ sage: nach GitHub hochladen. Danach gib mir den Download-Link.
Sag ehrlich, was du nicht testen konntest.

Mein Wunsch: … hier hinschreiben, was anders werden soll …
```

**Das Kennwort der Extras** brauchen nur zwei Tests. Gib es nur ein, wenn die KI dafür eine geheime Umgebungsvariable (`HOMEGYM_EXTRAS_PW`) anbietet, sonst lass die zwei Tests weg. Es darf nie in einer Datei im Repo stehen.

## Neue Version installieren

1. **Vorher sichern:** Homegym → Einstellungen → Datensicherung → Backup erstellen. Am besten die Datei auch woanders ablegen.
2. Am Handy die [Startseite des Repos](https://github.com/jr-stack-bot/homegym-app) öffnen und **App herunterladen** antippen.
3. Datei öffnen, falls gefragt „unbekannte Quelle“ erlauben, **Aktualisieren** antippen. Deine Daten bleiben erhalten.

**Nicht vorher deinstallieren**, sonst sind die Daten auf dem Handy weg.

Meldet Android „App nicht installiert“ oder „Paket steht in Konflikt“, wurde die APK mit einem falschen Schlüssel signiert. Dann nicht deinstallieren, sondern der KI sagen: „Das Zertifikat stimmt nicht, lies den Abschnitt Signatur.“

## Zurück zu einer alten Version

Alle Versionen liegen im Ordner [`releases/`](../releases/). Android erlaubt aber **keinen Schritt zurück über die installierte App**. Es geht nur so:

1. **Backup erstellen** und prüfen, dass die Datei wirklich da ist (Dateimanager), am besten zusätzlich auf einem anderen Gerät.
2. **Fortschrittsfotos extra sichern**, zum Beispiel als Bildschirmfoto. Sie sind absichtlich in keinem Backup und beim Deinstallieren **unwiderruflich weg**.
3. Homegym deinstallieren.
4. Die alte APK aus `releases/` laden (Datei antippen, dann „Download raw file“) und installieren.
5. Beim ersten Start das Backup wiederherstellen. Erinnerungen, Widget, Backup-Ordner und Pulsmesser neu einrichten.

Eine ältere Version kennt neuere Funktionen nicht und lässt deren Daten beim Einlesen weg. Hebe die Backup-Datei deshalb auf, bis du wieder auf der neuen Version bist. Geprüft ist der Weg zwischen 3.41, 3.40, 3.39, 3.38, 3.37, 3.36, 3.35, 3.34, 3.33, 3.31, 3.30 und 3.29.

Leichter ist oft: der KI sagen „Mach die Änderung X rückgängig und gib mir eine neue Version“. Dann bleibt alles installiert.

---

# Teil 2: Technik

Homegym ist eine **einzige HTML-Datei** (`index.html`, JavaScript ohne Framework) in einer kleinen Android-Hülle (Java, WebView). Kein Gradle, kein Android Studio: `apktool` packt die App, `tools/build.sh` macht alles in einem Befehl.

## Bauen Schritt für Schritt

Ausprobiert mit einem frischen Klon unter Ubuntu 24.04 mit OpenJDK 21 und Python 3.13; der Bau braucht danach kein Internet mehr.

```bash
# 1. Grundlagen (Ubuntu/Debian)
sudo apt install -y git curl python3 python3-venv openjdk-21-jdk-headless

# 2. Repo holen (wegen der alten APKs in releases/ groß, --depth 1 spart viel)
git clone --depth 1 https://github.com/jr-stack-bot/homegym-app.git
cd homegym-app

# 3. Werkzeuge und Schriften holen, jede Datei wird per SHA-256 geprüft
tools/setup.sh

# 4. Bauen
tools/build.sh          # -> out/index.html und dist/Homegym.apk
```

`tools/setup.sh` legt alles nach `tools/.cache/` (nicht im Git):

| Werkzeug | Version | Quelle |
|---|---|---|
| apktool | 2.9.3 | github.com/iBotPeaches/Apktool |
| uber-apk-signer | 1.3.0 | github.com/patrickfav/uber-apk-signer |
| dex2jar (enthält `dx`) | 2.4 | github.com/pxb1988/dex2jar |
| android.jar | API 34 | github.com/Sable/android-platforms, fester Commit |
| Schriften `@fontsource/…` | 5.3.0 | registry.npmjs.org |

Prüfsummen und genaue Adressen stehen im Skript. Verschwindet eine Quelle, die Datei von woanders holen: Entscheidend ist die Prüfsumme. `android.jar` gibt es auch im offiziellen Android SDK (`platforms;android-34`); sie kann eine andere Prüfsumme haben, dann per `ANDROID_JAR=/pfad/android.jar tools/build.sh` angeben. Die anderen Pfade gehen genauso (`APKTOOL_JAR`, `SIGNER_JAR`, `D2J_DIR`, `FONTS_DIR`).

Was `build.sh` tut: HTML zusammensetzen → nach `android/assets/` kopieren → Java kompilieren → `android/classes.dex` → apktool → signieren → Zertifikat prüfen. `android/assets/index.html` und `android/classes.dex` sind also **erzeugt, aber versioniert**: nie von Hand ändern, nach dem Bau mit committen.

Zwei Bauten desselben Standes sind inhaltlich gleich, die APK-Datei selbst hat wegen Zeitstempeln und Signatur trotzdem eine andere Prüfsumme.

**Nur die Oberfläche ansehen**, ohne Java: `tools/setup.sh fonts`, dann

```bash
mkdir -p out && python3 tools/build_html.py out/index.html && cp -r android/assets/jai out/
python3 -m http.server 8000 -d out     # http://localhost:8000/index.html?nosplash=1
```

`?nosplash=1` überspringt die Start-Animation.

## Signatur: nie ändern

Android installiert ein Update nur, wenn es **dasselbe Zertifikat** hat wie die installierte App. Homegym wird mit dem Debug-Schlüssel signiert, der im uber-apk-signer 1.3.0 eingebaut ist. Alle bisherigen APKs haben dieses Zertifikat:

```text
SHA-256: 1e08a903aef9c3a721510b64ec764d01d3d094eb954161b62544ea8f187b5953
```

`build.sh` nimmt diesen Schlüssel ausdrücklich und bricht ab, wenn das Ergebnis ein anderes Zertifikat hat. Prüfen kann man jede APK selbst:

```bash
java -jar tools/.cache/uber-signer.jar -y -a dist/Homegym.apk \
  --verifySha256 1e08a903aef9c3a721510b64ec764d01d3d094eb954161b62544ea8f187b5953
```

Richtig ist „signature verified“ und Rückgabewert 0. Bei „hash check failed“ die APK nicht verteilen.

- Android Studio, Gradle oder ein anderes Signier-Werkzeug nehmen einen **anderen** Schlüssel. Wer umsteigt, muss die `debug.keystore` aus der JAR weiterverwenden (`unzip uber-signer.jar debug.keystore`, Alias `androiddebugkey`, Kennwörter `android`).
- Dieser Schlüssel ist öffentlich, jeder könnte damit signieren. Für eine privat verteilte App ist das vertretbar, für einen App-Store nicht. APKs deshalb nur aus dem eigenen Repo installieren.
- Ein Wechsel auf einen eigenen Schlüssel heißt: Backup, deinstallieren, neu installieren. Nur mit Joschys Zustimmung.

## Aufbau

| Ordner | Inhalt |
|---|---|
| `src/` | die ganze App, siehe unten |
| `java/de/joschy/homegym/` | Android-Hülle |
| `android/` | apktool-Projekt: Manifest, `apktool.yml` (Versionsnummer), Ressourcen, `assets/`, `classes.dex` |
| `jai/` | Liste und Werkzeuge der Sprachaufnahmen |
| `tests/` | Tests, `tests/fixtures/` eingefrorene alte Stände zum Vergleichen |
| `tools/` | Bau, Tests, Bilder |
| `docs/` | Bilder der README, diese Anleitung |
| `releases/` | alle APKs. **Nicht löschen**: viele Tests vergleichen mit alten Versionen |

### Module in `src/` und ihre Reihenfolge

`tools/build_html.py` setzt die Dateien an Markern in `app.html` ein. Die Reihenfolge ist wichtig, weil spätere Module Funktionen früherer **umhüllen** (alte Funktion merken, neue mit gleichem Namen setzen):

| Marker | Datei | Inhalt |
|---|---|---|
| `/*FONTS*/`, `<!--ICON-->` | Schriften, `icon.svg` | eingebettet |
| | `app.html` | Oberfläche, Zustand, Übungen, Zeichen-Engine, Training, Verlauf, Einstellungen, Backup, Designs, Intro |
| `/*PROGRAM*/` | `program.js` | Trainingsplan |
| `/*YOGA*/` | `yoga.js` | Yoga und Dehnen |
| `/*HANG*/` | `hang.js` | Griffkraft und Hängen |
| `/*KRAFT*/` | `kraft.js` | weitere Kraftübungen, Rotation der Nebenübungen |
| `/*COSTUME*/` | `costume.js` | Extras: Kostüme und Riege |
| `/*WARM*/` | `warm.js` | Aufwärmübungen |
| `/*FIGHT*/` | `fight.js` | Kampfübungen, Kampf-Einheit, freier Timer |
| `/*DAILY*/` | `daily.js` | Morgen-Check, Ampel, leichte Woche, Erinnerungen, Alltag, Export |
| `/*PLUS*/` | `plus.js` | Widget, Kraftziele, Monatsbericht, Fotos, Kalender, eigenes Tempo |
| `/*LINK*/` | `link.js` | automatisches Backup, Schlaf und Puls, Live-Puls |
| `/*COACH*/` | `coach.js` | Sonntags-Rückblick, Hilfe bei Stillstand, Hänge-Ziel |
| `/*MINI*/` | `mini.js` | Training minimieren |
| `/*ZEIT*/` | `zeit.js` | Zeitwahl vor dem Start: 30/45/60 Minuten oder Alles |
| `/*HAKEN*/` | `haken.js` | tägliche Häkchen: eigene Liste, Erinnerung, Wochenübersicht |
| `/*GRUPPEN*/` | `gruppen.js` | Einstellungen in einklappbaren Gruppen (ab 3.34), Sprünge mit `setGo("#karte")` oder `data-setgo` im Text |
| `/*KOERPER3D*/` | `koerper3d.js` | 3D-Modell des Körpers samt Gelenken und Gewichten, erzeugt von `tools/koerper_mesh.py`, nicht von Hand ändern |
| `/*KOERPER*/` | `koerper.js` | Muskelkarte (ab 3.39): Verlauf → Muskeln, dazu die Karte „Das hast du trainiert“ im Fertig-Bildschirm, nur Anzeige |
| `/*BEWEGUNG*/` | `bewegung.js` | Bewegung der 3D-Figur: Skelett, Haltungen, Übungen (`BW_L`), Ablauf. Neue Übung = ein Eintrag dort |
| `/*UEBUNG3D*/` | `uebung3d.js` | 3D-Figur bei jeder Übung (ab 3.40): liest dieselben Haltungen wie die gezeichnete Figur (`AN`), stellt Füße und Hände auf, baut die Geräte. Besonderheiten einzelner Übungen stehen in `U3_X`. Seit 3.41 rechnet `u3KoGen` je Übung einen Plan (Arme und Beine weichen dem Körper aus, Gelenke bleiben in menschlichen Grenzen), beim Zeichnen in kleinen Stücken (`u3KoTeil`). `u3Kette` setzt Glieder nach dem Mischen wieder an, `u3Rand` begrenzt zum Schluss Handgelenk und Boden. `t72` misst Grenzen, Durchdringung und Zittern. Leuchtende Muskeln bei Yoga, Aufwärmen und Kampf kommen aus der Angabe `z` der Übung (`u3Mus`, Wörter in `U3_ZM`). Schalter `S.settings.f3` (0 = Standard) |
| `/*K3*/` | `k3.js` | 3D-Figur (ab 3.39): Startseite und Fertig-Bildschirm, WebGL, eine gemeinsame Zeichenfläche |
| `/*LOOK*/` | `look.js` | Aussehen (ab 3.38): Figur auf der Startseite, Symbole, Kartentiefe. Das Stylesheet hängt am Ende von `<body>`, weil das Grund-CSS auch dort steht und sonst gewinnt |
| danach | `app.html`, Abschnitt BOOT | Migrationen und Start (`dlyBoot`, `plusBoot`, `linkBoot`, `coachBoot`, `miniBoot`) |

Der Kopfkommentar jeder Datei beschreibt Daten und Regeln des Moduls, vor Änderungen lesen. Ein **neues Modul** kommt als eigene Datei mit eigenem Marker nach `/*GRUPPEN*/` und vor `/*KOERPER3D*/`, dazu drei Zeilen in `build_html.py` und ein `…Boot()` im Abschnitt BOOT.

Nützlich zum Suchen in `app.html`: Abschnitte beginnen mit `/* ================= NAME`.

### Java

`MainActivity` (WebView, Bild-in-Bild, Dateiauswahl, Lauter-Taste) · `Bridge` · `TimerService` (Pausen-Timer im Hintergrund) · `Reminder`, `BootReceiver` (Erinnerungen) · `WidgetProvider`, `WidgetAction` · `ExportProvider` (Teilen) · `Photos` · `LinkBridge` mit `AutoBackup`, `Health`, `HeartRate` · `LinkLogic` (reine Rechenlogik, ohne Android testbar) · `KeepFile` (Spiegeldatei des Datenstands, ohne Android testbar) · `HealthInfoActivity`.

Java wird mit `--release 8` übersetzt und darf **keine Lambdas** enthalten, sonst scheitert `dx` für Android 7 (minSdk 24). Neuere Android-Funktionen immer mit Prüfung der Android-Version.

## Daten und Backup

Alles liegt als ein JSON-Objekt `S` in `localStorage` unter **`homegym.v1`**. `load()` liest, `save()` schreibt. Ein unlesbarer Stand wird als `homegym.v1.defekt` aufgehoben, der Stand vor dem Entfernen kaputter Einträge als `homegym.v1.teile`, ein beim Start unterlegener Stand als `homegym.v1.alt`. Kopien werden nie überschrieben (die nächste bekommt eine Nummer).

**Spiegeldatei (ab 3.34):** Die WebView schreibt localStorage verzögert auf die Platte, bei großen Ständen um Minuten. Deshalb gibt `save()` jeden Stand zusätzlich an `KeepFile.java` (`noBackupFilesDir/stand.txt`). `S.sv` ist die laufende Nummer: Beim Start entscheidet `kpPick`: Die höhere Nummer gewinnt, aber nie ein leerer oder deutlich ärmerer Stand, außer er ist Absicht (`S.svx`, gesetzt von „Alles löschen“, beim Einspielen und von `kpWant`, wenn in der laufenden App mehr als die Hälfte weggeräumt wird). Lässt sich localStorage nicht lesen, startet die App nicht, sondern zeigt den Notbildschirm. Alles, was den Stand ersetzt oder löscht, muss beide Orte bedienen (`kpTop`, `kpDrop`, `kpFlush`). Ohne die Brücke gibt es weder Datei noch `S.sv`; im Backup stehen `sv`, `svx`, `svd` nie. Bricht der Start mit einem Fehler ab, erscheint der Notbildschirm (erstes Skript in `app.html`, unabhängig vom Rest).

| Feld | Inhalt |
|---|---|
| `settings`, `profile` | Einstellungen; Name, Geräte, vorhandene Gewichte |
| `history[]` | Trainings: `date, plan, week, dur, log[]`; je Übung `ex, sets[{w,r,done}], eff` (Anstrengung), `z` (Ziel), `n` (geplante Sätze, ab 3.32), `tn` (Sätze im vollen Plan, wenn wegen der Zeit gekürzt); `tb` gewählte Minuten, `tc` Weggelassenes (ab 3.33) |
| `prog` | Planposition: Block, erledigte Tage, Zyklus |
| `session` | laufendes Training (`min:1` = minimiert). Nach dem Tauschen je Übung `pl` = die geplante Übung mit ihren Sätzen (ab 3.35, `plOf`/`plKeep`/`plBack`), nie im Verlauf. `off` = Liste `[von, bis]` der Lücken über 1 h ohne Satz (ab 3.36, zählen nicht zur Dauer) |
| `yoga`, `yrun` · `fight`, `frun` · `hang` | Yoga, Kampf, Hängen: Verlauf und laufende Einheit |
| `daily` | Morgen-Checks je Tag, Einstellungen dazu |
| `body`, `meas`, `protein` | Körpergewicht, Maße, Eiweiß |
| `plus`, `link`, `coach` | Daten der gleichnamigen Module |
| `hk` | tägliche Häkchen: Liste, Häkchen je Tag, Erinnerung. Fehlt, solange nichts eingerichtet ist |
| `rr`, `plat` | eigene Wiederholungsbereiche, Stillstand |
| `extras`, `riege` | Kostüme und Charaktere |
| `bkLast`, `bkSnooze`, `plan327` | letztes Backup, Merker einer Umstellung |

**Nicht** in `S`, sondern nur nativ: Fotos (`noBackupFilesDir/fotos`), Spiegeldatei, Backup-Ordner, Pulsmesser, Widget-Warteliste.

**Backup-Format 5** (`BK_VER`): `{app:"homegym", kind:"backup", v:5, appVer, key, created, by, state:S}`. Regeln:

1. Neue Felder sind immer **optional**. Format bleibt 5; eine höhere Zahl macht Backups für ältere Versionen unlesbar.
2. Jedes Modul hat eine tolerante Prüf-Funktion (`dlyNorm`, `plusNorm`, `coNorm` …, zentral `sanitize3`). Kaputtes fällt weg, der Verlauf nie. Zweimal anwenden ergibt dasselbe.
3. Beim Einlesen fliegen Übungen heraus, deren Schlüssel es nicht gibt. **Übungs-Schlüssel deshalb nie umbenennen oder löschen.**
4. Tests spielen alte Backups ein und lesen neue in alten Versionen.

## Trainingsplan und feste Regeln

Der Plan steht in `src/program.js`: 4 Blöcke × 3 Tage = 12 Einheiten, je Übung `[Schlüssel, Sätze, von, bis]`. Er läuft nach **erledigten Einheiten** weiter, nicht nach Kalender.

Diese Regeln hat Joschy festgelegt. Nur auf seinen ausdrücklichen Wunsch ändern:

| Tag | Hauptübung | Muskeln |
|---|---|---|
| **A** Drücken | Bankdrücken (Block 2: mit Pause) | Brust, Schultern, Trizeps |
| **B** Ziehen | Kreuzheben | Rücken, Bizeps, Beine hinten |
| **C** Beine | Kniebeuge (Block 2: mit Pause) | Beine vorn, Waden, Rumpf |

- **Hauptübungen bleiben fest**, nur Nebenübungen wechseln (jeder zweite Zyklus, `kraft.js`).
- **Pausen** (ab 3.36, Joschys Wunsch): mindestens **2 Minuten** nach jedem Satz (`REST_MIN`, `restOf`). Pause geht vor Zeitgrenze: Übungen und Sätze bleiben, die Einheit dauert 65 bis 75 min. Kürzung und Zeitgrenze rechnen darum weiter mit dem alten Ansatz (`planRest` in `estSecs`), Anzeige, Kalender und Zeitwahl mit der echten Dauer (`estReal`).
- **Zeitgrenze** (Rechenwert für die Kürzung, siehe Pausen) inklusive Aufwärmen, Komplett-Version: A und C höchstens **59 min**, B höchstens **62 min** (`fhLimit`, `FH_DAYLIM`). Ist es länger, kürzt `fitHour` Sätze von Nebenübungen. Am B-Tag bleiben 4 Sätze Curls und 2 Sätze Hip Thrust geschützt (`FH_KEEP`), zuerst gibt das Rudern nach.
- **Bis zum Muskelversagen** ist die Regel. Ausnahme **Technikbruch**: Kreuzheben und schwere Kniebeuge ohne Sicherung enden, wenn die Technik nachlässt (`TECH_BREAK`), mit Hinweis im Training.
- **Block 4** = Block 3 mit rund 60 % Gewicht (leichte Woche). Leichte Einheiten zählen bei der Steigerung nicht als Rückschritt.
- **Steigerung** (`suggest`): Maßstab sind die Sätze, die letztes Mal geplant waren (`setsNeed`; bei der Zeitwahl die gekürzten). Erst Wiederholungen, dann Gewicht, gerundet auf Scheiben und Hanteln, die im Profil stehen. „Hart“ blockiert sie nicht, wenn alle Sätze oben im Ziel sind. Stehen heute weniger Sätze an, ändert das nichts am Maßstab. Ausgelassene Sätze gelten als nicht geschafft.
- **Ampel, Coach und leichte Woche schlagen nur vor.** Ohne Joschys Tipp ändert sich nichts. Auf der Startseite steht höchstens ein Vorschlag.
- Yoga und Kampf-Einheit sind Zusatz und ändern den Kraftplan nicht.

`t21`, `t27`, `t30`, `t32`, `t37`, `t40`, `t41` und `t50` prüfen diese Regeln. Werden sie rot, ist fast immer die Änderung falsch, nicht der Test.

## Brücke zwischen JavaScript und Android

- **JavaScript → Java:** `window.Android` (`Bridge.java`: Vibration, Timer-Zustand `trainingState`, Systemleisten, Backup, Teilen, Erinnerungen, Widget, Fotos) und `window.AndroidLink` (`LinkBridge.java`: `bk…` Auto-Backup, `hc…` Health Connect, `hr…` Pulsmesser).
- **Java → JavaScript:** `appResume`, `appBack`, `appPip`, `hgVolKey`, `hgWidgetSync`, `hgBackupSaved`, `hgBackupLoaded`, `hgPhotoAdded`, `hgShareFailed`, `hgLink(art, objekt)`.

Im Browser und in Tests fehlen beide Objekte. Jeder Aufruf muss deshalb prüfen, ob es die Funktion gibt, sonst bricht die App dort ab. Die Tests nutzen nachgebaute Brücken (gute Vorlagen: `t20`, `t51`, `t54`).

**Widget-Gläser** zählen genau einmal: Das Widget sammelt nummerierte Tipps, die App übernimmt nur höhere Nummern als `S.plus.wg.s`, speichert und bestätigt, erst dann löscht das Widget. Diese Reihenfolge nicht ändern.

**Berechtigungen** stehen im Manifest. Verboten ist `INTERNET`, unnötig sind `CAMERA` und Speicher (Kamera und Galerie laufen über Android-Dialoge). Tests zählen die Berechtigungen; eine neue braucht einen guten Grund und Joschys Zustimmung.

## Zeichen-Engine der Figuren

Die Figuren sind keine Videos, sondern werden auf ein Canvas gezeichnet.

- `EX[schlüssel]` ist die Übung (Name, Geräte, Muskeln, Hinweise), `AN[schlüssel]` ihre Bewegung. Zusätze haben Vorsilben: `y_` Yoga, `w_` Aufwärmen, `f_` Kampf.
- Eine Bewegung besteht aus zwei Haltungen `A` und `B` mit **Winkeln in Grad** (`torso, thigh, shin, upper, fore`, zweites Bein/Arm mit `2`), optional Zwischenposen `K`/`K2`. `anchor` ist der feste Punkt (Fuß, Hüfte, Hand), `eq` die Geräte, `tempo` = [hin, halten, zurück, halten] in Sekunden, `ph` die Beschriftung.
- Ablauf: `attachAnim` meldet ein Canvas an → `loop` → `animPose` rechnet die Gelenke → `drawFig` zeichnet (ohne Kostüm `drawFig0`). `boundsOf` bestimmt den Ausschnitt.
- Die Schleife läuft nur, wenn eine Figur sichtbar ist, und mit höchstens rund 60 Bildern/s (Akku). Tempo hängt nur an der Zeit.
- Die Start-Animation ist davon getrennt: SVG aus `icon.svg` mit `splashRun`, `splashRoom` und `splSquat`.

**Bewegung ändern:** `t29` vergleicht alle Gelenke mit dem eingefrorenen Stand in `tests/fixtures/`. Unbeabsichtigte Abweichungen beheben. Nur bei gewollten Änderungen nach Sichtprüfung neu einfrieren (`tests/fixtures/README.txt`). Immer Mann **und** Frau ansehen, Anfang, Mitte und Ende.

## Stimme JAI

Die Ansagen sind 871 fertige MP3-Dateien in `android/assets/jai/<id>.mp3`. Die App reiht sie aneinander, etwa Zahl + „Kilo“. Namen: `ex_…` Kraft, `yoga_…`, `warm_…`, `fight_…`, `num_…` Zahlen, `riege_…`.

- `jai/manifest.json` enthält zu jeder ID den Text und die Aufnahme-Gruppe. `JAI_IDS` in `app.html` listet die vorhandenen Clips; für die Gruppen `neu321` und `riege322` trägt der Bau sie automatisch ein, sobald die Datei da ist.
- **Fehlt ein Clip, bleibt JAI an der Stelle still**, die App läuft weiter. `t36` verlangt aber für jede Kraftübung und Yoga-Haltung einen Namens-Clip und wird sonst rot.
- **Neuer Clip:** aufnehmen oder erzeugen, `jai/split.py` schneidet Sammelaufnahmen, `jai/fx_apply.py` legt den Effekt darüber (braucht `ffmpeg` und das Python-Paket `numpy`). Format: MP3, 44,1 kHz, mono, 64 kbit/s, rund −16 LUFS. Datei ablegen, Eintrag im Manifest, ID in `JAI_IDS`.
- Die Stimme ist künstlich entworfen und bildet keine reale Person nach. Das soll so bleiben. Zugangsdaten für Sprachdienste gehören nie ins Repo.

## Tests

```bash
python3 -m venv ~/hg-venv && . ~/hg-venv/bin/activate
pip install playwright==1.63.0 pillow fonttools   # mit dieser Version getestet
playwright install --with-deps chromium

tools/build.sh                                  # Tests prüfen out/
tools/run_tests.sh                              # alle, rund 35 Minuten
ONLY="t27 t50" tools/run_tests.sh               # einzelne
cat /tmp/homegym-tests/sum.txt                  # Ergebnis, daneben ein Log je Test
```

Grün heißt `rc=0 FAIL=0`. Eine virtuelle Umgebung ist nötig, weil die Tests mit `python3 -I` laufen und Pakete aus `pip install --user` dann nicht gefunden werden. Was welcher Test prüft, steht in der README unter „Tests“ und im Kopf jeder Datei.

- **`t35` und `t46`** lesen das Extras-Kennwort aus der Umgebungsvariable `HOMEGYM_EXTRAS_PW`. Den Wert kennt Joschy. Nie in Dateien, Logs oder Commits schreiben; ohne ihn die beiden Tests auslassen und das im Bericht sagen.
- **Nie zwei Testläufe gleichzeitig:** Die Tests nutzen feste Ports.
- **Empfindlich bei Last** sind die Tests mit Zeitmessung: `t26`, `t28`, `t29`, `t36`, `t37`, `t39`, `t43`, `t52`, `t53`. Schlägt einer fehl, auf ruhigem Rechner allein wiederholen und mit dem Stand davor vergleichen. Grenzen nicht aufweichen.
- **`t47`** kann zwischen 23 und 24 Uhr scheitern (Tageswechsel).
- Ein neuer Test bekommt eigene Ports, einen Eintrag in `tools/run_tests.sh` und in der README-Liste.

Kein Test ersetzt das Handy. Widget, Kamera, Benachrichtigungen, Health Connect, Bluetooth und Akku lassen sich nur dort prüfen. Das im Bericht offen sagen und Joschy eine kurze Prüfliste geben.

## Bilder der README

```bash
python3 tools/make_screenshots.py            # alle Bilder, rund 5–15 Minuten
python3 tools/make_screenshots.py --grafik   # nur Knopf, Badges, Icons, Schaubild
python3 tools/make_screenshots.py satz pause # einzelne Motive zur Probe, ändert docs/ nicht
```

Das Skript nutzt **nur erfundene Daten**, ein festes Datum und Port 9300. Gestaltung liegt in `tools/docs_art.py`. Jedes neue Bild ansehen: nichts abgeschnitten, keine echten Daten.

## Neue Version herausgeben

1. Eigener Branch, Änderung, passende Tests.
2. **Versionsnummer** an allen Stellen: `APP_VER` in `src/app.html`; `versionName` und `versionCode` (**immer +1**) in `android/apktool.yml`; die Versionsprüfungen in den Tests (`grep -n "3\.41\|'56'" tests/*.py`; nur Prüfzeilen ändern, keine historischen Kommentare). Versionen sind **Text**: 3.10 kommt nach 3.9.
3. `CHANGELOG.md`: oben neuer Abschnitt `## Version X.YZ` und Sprungmarke in der Liste. Einfach und ehrlich schreiben.
4. `tools/build.sh`, dann `cp dist/Homegym.apk releases/Homegym-X.YZ.apk`.
5. `README.md`: Versionsnummer, Download-Link, alt-Text des Knopfs, Versionsliste, Zahlen.
6. `python3 tools/make_screenshots.py`, Bilder ansehen.
7. Alle Tests. `t56` prüft, ob README, Bilder, Link und Zahlen zusammenpassen.
8. **Unabhängige Abnahme:** jemand anderes (zweiter Agent) prüft Änderung, APK, Bilder und Texte.
9. Prüfen, dass die APK genau den Stand enthält: `unzip -p releases/Homegym-X.YZ.apk assets/index.html | cmp - android/assets/index.html`. Danach darf sich `src/` nicht mehr ändern, sonst neu bauen.
10. Mit Joschys Zustimmung nach `main` und hochladen. Der Download-Link gilt sofort. Zum Schluss den Link einmal ausprobieren.

## Stolperfallen

**Bau und APK**
- Eine `debug.keystore` neben der Signier-JAR verdrängt den eingebauten Schlüssel. `build.sh` verhindert das; wer von Hand signiert, prüft das Zertifikat.
- `arsc`, `png` und `mp3` müssen unkomprimiert bleiben (`doNotCompress` in `apktool.yml`), sonst drohen Installationsfehler oder stumme Ansagen.
- targetSdk bleibt 34. Ab 35 verlangt Android Umbauten an Systemleisten und Zurück-Taste.

**Code**
- Module umhüllen Funktionen und suchen feste Element-IDs (`#nextCard`, `#doneSet`, `#clock` …). Wird etwas umbenannt, fehlt oft nur still eine Anzeige. Vorher mit `grep` in **allen** Modulen suchen.
- **Bildschirm anlassen** (ab 3.37): nur `wakeWant()` in `mini.js` entscheidet, gemeldet über `Bridge.keepOn`. Eine neue Trainings-Ansicht dort eintragen, sonst geht mitten im Training das Licht aus. Der Wechsel wird bei `hidden`, neuem Blatt und `nativeState()` bemerkt; ändert sich nur der Inhalt (wie beim Hängen), selbst `wakeSync()` aufrufen.
- **Bewegungen** (ab 3.37): Ellbogen mit `bend:-1` beugen (gespiegelt, also `flip`: `+1`), in Anfang und Ende gleich, sonst klappt der Arm um. Ohne Angabe gilt bei `handAt`/`handTo` `+1`, das ist fast immer falsch. Beine müssen auch **zwischen** Anfang und Ende neben der Bank bleiben (Zwischenposen in `K`). Berichtigungen stehen in `moves337()`, `t67` prüft beides.
- `S.session`, `yrun`, `frun` überleben einen Neustart. Neue Abläufe auch mitten im Training und nach dem Neuladen prüfen.
- „Heute“ ist heikel: Ein Training, das bis 03:59 endet, zählt zum Vortag, dazu Zeitumstellung und Mitternacht. Die Datums-Helfer (`todayKey`, `dkShift`) benutzen, nicht selbst rechnen.
- Von Hand geänderte Werte gehen vor. Den Schlaf vom Band darf die App nur nachtragen, solange Joschy ihn nicht geändert hat.
- `save()` schreibt alles. Pro Tipp nur einmal speichern. Sonderzeichen in großen Texten machten es doppelt so langsam, deshalb kodiert `coach.js` sie.
- Keine Timer oder Zeichenschleifen laufen lassen, die niemand sieht.
- Fehler nicht verschlucken, sondern mit `hgErr("Wo", e)` festhalten. Sie stehen dann unten in den Einstellungen.

**Oberfläche**
- Prüfen bei **360×640, 360×780 und 412×915**. „Training starten“ soll ohne Scrollen erreichbar sein, Schrift mindestens 12 px, Tippflächen 44 px.
- Alle 8 Designs ansehen, auch das helle „Tag“. Dunkle Geräte vor dunklem Grund waren mehrfach unsichtbar (Bank, Kiste).
- Bei Figuren zählt die Reihenfolge der Ebenen: Nichts darf vor Stange, Scheiben oder Körper liegen, was dahinter gehört. Im Intro macht die Figur Kniebeugen. Mit der Langhantel wird nie gehüpft.
- Eine Figur nie nur an einem Standbild beurteilen, sondern an vielen Zeitpunkten.

**Zusammenarbeit**
- Der Plan-Vergleich mit alten Versionen ist streng. Neue Übungen gehören auf Nebenplätze oder in die Bibliothek.
- Nichts in Kommentare, Tests oder Bilder schreiben, was nur auf Joschys echten Daten beruht. Das Repo ist öffentlich.
