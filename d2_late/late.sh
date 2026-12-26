#!/bin/bash
# bash d2_late/late.sh PART [PYTHON], PART low|rows|cycles|due|code: each on a box of its own. Trees: main, the code before the changes (d636bcd7), the head,
# the disinfection group, and the head joined with it.
case $1 in low-a) SETS="0 1";; low-b) SETS="2 3";; rows-*) RT=${1#rows-};; cycles-*) CK=${1#cycles-};; esac
set -uo pipefail  # a run that fails inside a loop piped to tee fails the part
J=$(cd "$(dirname "$0")" && pwd); PART=$1; PY=${2:-python3}; W=$(mktemp -d); O="$J/out"; mkdir -p "$O"; export PYTHONDONTWRITEBYTECODE=1
for t in "main ab7f45c2ad693af71ac60614e56cfc76a5e91581" "old d636bcd7f13c142bc393c34a5f111fd8f45c24b4" "head ea04090baf0e5daf1ed5191b798da408c86ed946" "with 252ea13f5a71604337db4e8eb2edab894bbaf154" "group 2a6d5846fddaf71f6361e6d1a7b8c54ed9c9e455"; do
  mkdir -p "$W/${t%% *}"; git archive "${t#* }" custom_components tests | tar x -C "$W/${t%% *}" || exit 1
done
case $PART in
low-a|low-b) for only in "lower floor straight" "winter_cold, bath" "shoulder, bath 0.1, behind"; do for v in $SETS; do for t in main old head with; do
       n="${only//[ ,.]/-}"; echo "### $only, $t, price set $v"
       PRICES=$v ONLY="$only" "$PY" -W ignore "$J/cond.py" "$W/$t" "$O/$n-$t-$v.jsonl" "$t" 100 $([ $t = main ] || echo "$O/$n-main-$v.jsonl") || { echo "FAILED $only, $t, price set $v: exit $?"; exit 1; }
     done; done; done 2>&1 | tee "$O/low.txt";;
rows-main|rows-old|rows-head) "$PY" -W ignore "$J/rows.py" "$W/$RT" "rows-$RT" TIX 2 2>&1 | tee "$O/rows-$RT.log";;
cycles-combi|cycles-own) SEPV=; [ $CK = own ] && SEPV=1
      for t in main old head; do SEP=$SEPV "$PY" -W ignore "$J/cyc.py" "$W/$t" "$CK-$t" 3 || exit 1; done
      { for t in old head; do "$PY" "$J/cyctab.py" "$O" "$CK-main" "$CK-$t"; done; "$PY" "$J/cyctab.py" "$O" "$CK-old" "$CK-head"; } 2>&1 | tee "$O/cycles-$CK.txt";;
parts) for a in head noflux; do [ $a = head ] || { cp -R "$W/head" "$W/$a"; "$PY" "$J/abl.py" "$W/$a" "$a" || exit 1; }; "$PY" -W ignore "$J/cyc.py" "$W/$a" "p-$a" 2 || exit 1; done
       "$PY" "$J/cyctab.py" "$O" p-head p-noflux 2>&1 | tee "$O/parts.txt";;
due) for t in main group old head with; do "$PY" -W ignore "$J/due.py" "$W/$t" "$t" || exit 1; done 2>&1 | tee "$O/due.txt";;
code) bash "$J/golden.sh" d636bcd7f13c142bc393c34a5f111fd8f45c24b4 "$PY";;
esac
