Testdaten für tests/t29.py (Homegym @ Joschy)

v30/index.html  eingefrorener Stand der Version 3.0, byte-gleich zu assets/index.html aus
                releases/Homegym-3.0.apk. t29 vergleicht die aktuelle Figur (out/index.html)
                mit diesem Stand: Gelenke und Griffpunkte müssen identisch bleiben, nur
                Körperform und Gesicht dürfen sich ändern.

Neu erzeugen:   unzip -p releases/Homegym-3.0.apk assets/index.html > tests/fixtures/v30/index.html
Anderer Ordner: Umgebungsvariable HOMEGYM_V30=<ordner mit index.html>

Testdaten für tests/t30.py

v31/index.html  eingefrorener Stand der Version 3.1, byte-gleich zu android/assets/index.html aus
                Commit 7f0aa3d (= assets/index.html aus releases/Homegym-3.1.apk). t30 spielt damit
                ein 3.1-Backup ein und prüft die Übernahme des Yoga-Fortschritts nach 3.2.

Neu erzeugen:   git show 7f0aa3d:android/assets/index.html > tests/fixtures/v31/index.html
Anderer Ordner: Umgebungsvariable HOMEGYM_V31=<ordner mit index.html>

Testdaten für tests/t32.py

v32/index.html  eingefrorener Stand der Version 3.2, byte-gleich zu android/assets/index.html aus
                Commit 7a3ce77 (= assets/index.html aus releases/Homegym-3.2.apk). t32 prüft damit, dass
                das Hang-/Griffkraft-Programm nur einen Block ergänzt: gleiche Übungen und Wiederholungsziele,
                Hauptübungen mit gleichen Sätzen. Den 3.1-Stand (v31) nutzt t32 für Migration und Backup.

Neu erzeugen:   git show 7a3ce77:android/assets/index.html > tests/fixtures/v32/index.html
                t35 (3.5) erzeugt damit ein echtes 3.2-Backup (ohne Feld extras) und spielt es in 3.5 ein.
Anderer Ordner: Umgebungsvariable HOMEGYM_V32=<ordner mit index.html>

Testdaten für tests/t30.py (3.4)

v33/index.html  eingefrorener Stand der Version 3.3, byte-gleich zu android/assets/index.html aus
                Commit b0555ef (= assets/index.html aus releases/Homegym-3.3.apk). t30 prüft damit für die
                Zyklen 1-8, dass die Hauptübungen nie weniger Sätze oder Wiederholungen haben als in 3.3
                und keine Einheit länger als 59 Minuten dauert.

Neu erzeugen:   git show b0555ef:android/assets/index.html > tests/fixtures/v33/index.html
Anderer Ordner: Umgebungsvariable HOMEGYM_V33=<ordner mit index.html>

Testdaten für tests/t29.py (3.20)

v320/index.html eingefrorener Referenzstand der Version 3.20 nach dem Feinschliff, byte-gleich zu
                assets/index.html aus releases/Homegym-3.20.apk. t29 vergleicht alle Gelenke und Griffpunkte
                aller 503 Animationen (Kraft, Yoga-Abläufe, Aufwärmen, Kampf, Hang; Mann und Frau, 5 Zeitpunkte, inkl. Kopf/Hals) mit
                diesem Stand; damit fallen künftige Pose-Fehler auch bei den seit 3.0 bewusst geänderten
                Bewegungen auf (ersetzt die breite Ausnahme über die Marke _m319). Wer eine Bewegung bewusst
                ändert, friert danach einen neuen Stand ein.

Neu erzeugen:   unzip -p releases/Homegym-3.20.apk assets/index.html > tests/fixtures/v320/index.html
Anderer Ordner: Umgebungsvariable HOMEGYM_V320=<ordner mit index.html>

Testdaten für tests/t29.py (3.21)

v321/index.html eingefrorener Stand nach Version 3.21 (Build von src auf Branch v321, vor dem Einfrieren
                lieferte t29 gegen v320 für alle 503 alten Animationen 0 Abweichungen). t29 vergleicht seit
                3.21 alle 624 Animationen mit diesem Stand. v320/index.html bleibt als älterer Stand liegen.
                Zur Auslieferung neu eingefroren (JAI-Clips aktiv, Tauschen erweitert; t29 vorher gegen den
                ersten v321-Stand 0 Abweichungen): byte-gleich zu assets/index.html aus releases/Homegym-3.21.apk.

Neu erzeugen:   unzip -p releases/Homegym-3.21.apk assets/index.html > tests/fixtures/v321/index.html
Anderer Ordner: Umgebungsvariable HOMEGYM_V321=<ordner mit index.html>

Testdaten für tests/t29.py (3.32)

v332/index.html eingefrorener Stand nach Version 3.32: berichtigte Bewegungen (Rudern im Rack, Drag Curls, Ellbogen bei der
                Kniebeuge, Ball-Klappmesser und weitere, Liste NEU332 in t29), nach Sichtprüfung bei Mann und Frau. t29 vergleicht
                alle Animationen mit diesem Stand und prüft zusätzlich, dass gegen v321 nur die genannten Bewegungen abweichen.
                Byte-gleich zu assets/index.html aus releases/Homegym-3.32.apk.

Neu erzeugen:   unzip -p releases/Homegym-3.32.apk assets/index.html > tests/fixtures/v332/index.html
Anderer Ordner: Umgebungsvariable HOMEGYM_V332=<ordner mit index.html>

Testdaten für tests/t29.py (3.34)

v334/index.html eingefrorener Stand zu Version 3.34, nach Sichtprüfung bei Mann und Frau: Bodendrücken (kbfloor, dbfloor, bbfloor) liegt
                auf der Matte, Holzhacker (woodchop) mit beiden Händen am Band; neu mit eigener Bewegung: bandcurl, bandpress, towelcurl,
                towelrow, doorrow. t29 prüft, dass gegen v332 nur diese vier abweichen (Liste NEU334).

Neu erzeugen:   python3 tools/build_html.py tests/fixtures/v334/index.html   (nur nach gewollten Änderungen und Sichtprüfung)
Anderer Ordner: Umgebungsvariable HOMEGYM_V334=<ordner mit index.html>

Testdaten für tests/t29.py (3.37)

v337/index.html eingefrorener Stand zu Version 3.37, nach Sichtprüfung bei Mann und Frau: Bewegungen berichtigt in moves337()
                (Beine nicht mehr durch Bank, Kasten und Stuhl, Ellbogen in natürlicher Richtung). t29 prüft, dass gegen v334
                genau diese Bewegungen abweichen (Liste NEU337).

Neu erzeugen:   python3 tools/build_html.py tests/fixtures/v337/index.html   (nur nach gewollten Änderungen und Sichtprüfung)
Anderer Ordner: Umgebungsvariable HOMEGYM_V337=<ordner mit index.html>
