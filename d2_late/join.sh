#!/bin/bash
# bash d2_late/join.sh DIR : DIR/<part>/ holds d2_late/out of each box. Every part is listed; a missing part is no PASS. Then the rows tables.
set -uo pipefail
J=$(cd "$(dirname "$0")" && pwd); D=$1; PY=${2:-python3}; O=$(mktemp -d); bad=0
for p in low-a low-b rows-main rows-old rows-head cycles-combi cycles-own due code; do
  if grep -q '^VERDICT: PASS' "$D/$p/RESULT.md" 2>/dev/null; then echo "part $p PASS"; cp -R "$D/$p/d2_late/out/." "$O/" 2>/dev/null || cp -R "$D/$p/out/." "$O/"; else echo "part $p MISSING OR NOT PASS"; bad=1; fi
done
[ $bad = 0 ] || exit 1
"$PY" "$J/abltab.py" "$O" rows-main rows-head; "$PY" "$J/abltab.py" "$O" rows-old rows-head; "$PY" "$J/bits.py" "$O" rows-old rows-head
