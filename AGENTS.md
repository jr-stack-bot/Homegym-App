# Regeln für KI-Werkzeuge · Homegym @ Joschy

Android-App (eine HTML-Datei in einer WebView-Hülle). **Vor der ersten Änderung [docs/WEITERENTWICKELN.md](docs/WEITERENTWICKELN.md) lesen**: Aufbau, Bau, Tests, Veröffentlichung, Stolperfallen.

## Immer
- Mit Joschy Deutsch sprechen, einfach und kurz. Alle Texte in App, README und CHANGELOG auf Deutsch.
- „@ Joschy“ bleibt in App, Bildern, Dateiköpfen und README sichtbar.
- Trainingsplan, Zeitgrenzen und Steigerung nur auf ausdrücklichen Wunsch ändern.
- Daten: neue Felder optional, Backup-Format bleibt 5, alte Backups lesbar, Übungs-Schlüssel nie umbenennen.
- Eigener Branch. Erst testen, dann die geänderten Bildschirme als Bild ansehen, dann **unabhängig prüfen** lassen (nicht durch den, der es gebaut hat).
- Bei jeder Version README, CHANGELOG, Download-Link und Screenshots aktualisieren (`python3 tools/make_screenshots.py`). `t56` muss grün sein.
- Ehrlich berichten: was nicht getestet wurde, vor allem alles, was nur auf dem Handy geht.

## Nie
- Kein `INTERNET`-Recht, keine Tracker, keine fremden Dienste. Andere neue Berechtigungen nur mit Joschys Zustimmung.
- Fortschrittsfotos nie in Backup, Export, Log oder Netz.
- Keine Marken, Logos, echten Personen oder geschützten Figuren, weder als Zeichnung noch als Name.
- Keine Kennwörter, Schlüssel oder persönlichen Daten in Dateien, Tests, Bildern oder Commits. Das Extras-Kennwort kommt nur aus der Umgebungsvariable `HOMEGYM_EXTRAS_PW`, den Wert kennt Joschy.
- Signatur nicht wechseln: `tools/build.sh` prüft das Zertifikat. APKs in `releases/` nicht löschen.
- `android/assets/index.html` und `android/classes.dex` nicht von Hand ändern, der Bau erzeugt sie aus `src/` und `java/`.
- Nicht hochladen (push) und nichts veröffentlichen ohne Joschys Ja.

## Kurzbefehle
```bash
tools/setup.sh                        # einmalig: Werkzeuge holen und prüfen
tools/build.sh                        # out/index.html und dist/Homegym.apk
ONLY="t27 t50" tools/run_tests.sh     # einzelne Tests; ohne ONLY alle
```
