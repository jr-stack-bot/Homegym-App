#!/bin/bash
# Homegym @ Joschy – Tests t17g–t73 einzeln mit python3 -I gegen einen Build-Ordner.
#   OUTD=<ordner mit index.html + jai/>  LOGD=<log-ordner, absoluter Pfad>  ONLY="t28 t48"  tools/run_tests.sh
# Kennwort für die Extras-Tests nur über die Umgebung (HOMEGYM_EXTRAS_PW), nie im Klartext hier.
# 3.25 (C5): FAIL-Zeilen werden als "^FAIL " gezählt – die Zusammenfassungszeile "FAILS: 0" zählt nicht mehr mit.
A=${LOGD:-/tmp/homegym-tests}; mkdir -p "$A"; cd "$(dirname "$0")/.."; rm -f "$A/sum.txt"
for f in tests/t17g.py tests/t17ui.py tests/t19.py tests/t20.py tests/t21.py tests/t22.py tests/t23.py tests/t24.py tests/t25.py tests/t26.py tests/t27.py tests/t28.py tests/t29.py tests/t30.py tests/t32.py tests/t35.py tests/t36.py tests/t37.py tests/t38.py tests/t39.py tests/t40.py tests/t41.py tests/t42.py tests/t43.py tests/t44.py tests/t45.py tests/t46.py tests/t47.py tests/t48.py tests/t49.py tests/t50.py tests/t51.py tests/t52.py tests/t53.py tests/t54.py tests/t55.py tests/t56.py tests/t57.py tests/t58.py tests/t59.py tests/t60.py tests/t61.py tests/t62.py tests/t63.py tests/t64.py tests/t65.py tests/t66.py tests/t67.py tests/t68.py tests/t69.py tests/t70.py tests/t71.py tests/t72.py tests/t73.py; do t=$(basename $f .py)
  [ -f "$f" ] || continue
  [ -n "$ONLY" ] && ! echo " $ONLY " | grep -q " $t " && continue
  s=$(date +%s); HOMEGYM_SHOTS=${SHOTS:-/tmp/homegym-shots-$t/} HOMEGYM_OUT=$(realpath "${OUTD:-out}") timeout 1500 python3 -I $f > "$A/log_$t.txt" 2>&1; rc=$?
  echo "$t rc=$rc FAIL=$(grep -c '^FAIL ' "$A/log_$t.txt") $(( $(date +%s)-s ))s" >> "$A/sum.txt"; done
echo DONE >> "$A/sum.txt"
