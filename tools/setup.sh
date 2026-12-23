#!/usr/bin/env bash
# Homegym @ Joschy – holt alle Bau-Werkzeuge und Schriften nach tools/.cache und prüft jede Datei per SHA-256.
#
#   tools/setup.sh          # Werkzeuge + Schriften (ca. 75 MB, einmalig; vorhandene, geprüfte Dateien bleiben)
#   tools/setup.sh fonts    # nur die Schriften (reicht für index.html, Tests und Bilder)
#
# Braucht: curl, tar, python3, sha256sum. Für den Bau danach zusätzlich ein JDK (17 oder 21).
# Stimmt eine Prüfsumme nicht, bricht das Skript ab und behält die Datei nicht.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
CACHE="${HOMEGYM_CACHE:-$REPO/tools/.cache}"
mkdir -p "$CACHE"; cd "$CACHE"
for c in curl tar python3 sha256sum; do command -v "$c" >/dev/null || { echo "FEHLT: $c" >&2; exit 1; }; done

ok() { [ -f "$1" ] && echo "$2  $1" | sha256sum -c --status -; }
get() { # Datei, SHA-256, Adresse
  if ok "$1" "$2"; then echo "ok       $1"; return; fi
  echo "lade     $1"; curl -fsSL --retry 3 -o "$1.teil" "$3"
  ok "$1.teil" "$2" || { echo "FALSCHE PRÜFSUMME: $1 von $3" >&2; rm -f "$1.teil"; exit 1; }
  mv "$1.teil" "$1"; echo "geprüft  $1"
}

font() { # Paket, SHA-256
  local d="fontsource-$1-5.3.0"
  get "$d.tgz" "$2" "https://registry.npmjs.org/@fontsource/$1/-/$1-5.3.0.tgz"
  [ -d "$d/package/files" ] || { mkdir -p "$d"; tar xzf "$d.tgz" -C "$d"; }
}
font rajdhani        67d0bab8711edbefcb4a3f96f3ed7cd911c92063ab44b3b58317bed531f62154
font orbitron        a9b5e98a3421cd897d7bc0c1d8683579d07191e03090913381daebbbe735f492
font instrument-sans 644c478cc196c540f713d5f280d2e0964b7c1a0e4615b97c1a7d29d74c974a68
[ "${1:-}" = "fonts" ] && { echo "Schriften liegen in $CACHE"; exit 0; }

get apktool.jar 7956eb04194300ce0d0a84ad18771eebc94b89fb8d1ddcce8ea4c056818646f4 \
  https://github.com/iBotPeaches/Apktool/releases/download/v2.9.3/apktool_2.9.3.jar
get uber-signer.jar e1299fd6fcf4da527dd53735b56127e8ea922a321128123b9c32d619bba1d835 \
  https://github.com/patrickfav/uber-apk-signer/releases/download/v1.3.0/uber-apk-signer-1.3.0.jar
get dex-tools-v2.4.zip ee7c45eb3c1d2474a6145d8d447e651a736a22d9664b6d3d3be5a5a817dda23a \
  https://github.com/pxb1988/dex2jar/releases/download/v2.4/dex-tools-v2.4.zip
# fester Stand (Commit) des Repos, damit die Prüfsumme gültig bleibt
get android-34.jar 6cea1df3efb77103ac3e2beb9bf4718964b0e0869ab16d39d29d5cbae1c147ad \
  https://raw.githubusercontent.com/Sable/android-platforms/1e98db1a199e8f7f85541af26bfc27019501b132/android-34/android.jar
if [ ! -f dex-tools-v2.4/d2j-jar2dex.sh ]; then
  python3 -c 'import sys,zipfile; zipfile.ZipFile(sys.argv[1]).extractall(".")' dex-tools-v2.4.zip
  chmod +x dex-tools-v2.4/*.sh
fi
echo "Werkzeuge liegen in $CACHE. Weiter mit: tools/build.sh"
