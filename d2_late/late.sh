#!/bin/bash
# bash d2_late/late.sh PART [PYTHON], PART low|rows|cycles|due|code: each on a box of its own. Trees: main, the code before the changes (d636bcd7), the head,
# the disinfection group, and the head joined with it.
set -u
J=$(cd "$(dirname "$0")" && pwd); PART=$1; PY=${2:-python3}; W=$(mktemp -d); O="$J/out"; mkdir -p "$O"; export PYTHONDONTWRITEBYTECODE=1
for t in "main ab7f45c2ad693af71ac60614e56cfc76a5e91581" "old d636bcd7f13c142bc393c34a5f111fd8f45c24b4" "head 9fc652573ba16ca11cef3fb368500e4e538530d0" "with adc05bd88624d4e9d86f4012f8f5abaad72af029" "group 2a6d5846fddaf71f6361e6d1a7b8c54ed9c9e455"; do
  mkdir -p "$W/${t%% *}"; git archive "${t#* }" custom_components tests | tar x -C "$W/${t%% *}" || exit 1
done
case $PART in
low) for only in "lower floor straight" "winter_cold, bath" "shoulder, bath 0.1, behind"; do for v in 0 1 2 3; do for t in main old head with; do
       n="${only//[ ,.]/-}"; echo "### $only, $t, price set $v"
       PRICES=$v ONLY="$only" "$PY" -W ignore "$J/cond.py" "$W/$t" "$O/$n-$t-$v.jsonl" "$t" 100 $([ $t = main ] || echo "$O/$n-main-$v.jsonl") || exit 1
     done; done; done 2>&1 | tee "$O/low.txt";;
rows) for t in main old head; do "$PY" -W ignore "$J/rows.py" "$W/$t" "rows-$t" TIX 2 || exit 1; done
      { "$PY" "$J/abltab.py" "$O" rows-main rows-head; "$PY" "$J/abltab.py" "$O" rows-old rows-head; "$PY" "$J/bits.py" "$O" rows-old rows-head; } 2>&1 | tee "$O/rows.txt";;
cycles) for t in main old head; do "$PY" -W ignore "$J/cyc.py" "$W/$t" "combi-$t" 3 || exit 1; SEP=1 "$PY" -W ignore "$J/cyc.py" "$W/$t" "own-$t" 3 || exit 1; done
      for k in own combi; do for t in old head; do "$PY" "$J/cyctab.py" "$O" "$k-main" "$k-$t"; done; "$PY" "$J/cyctab.py" "$O" "$k-old" "$k-head"; done 2>&1 | tee "$O/cycles.txt";;
parts) "$PY" -W ignore "$J/cyc.py" "$W/head" p-head 2 || exit 1
       for a in n1 n3 n4 n5 noflux; do cp -R "$W/head" "$W/$a"; "$PY" "$J/abl.py" "$W/$a" "$a" && "$PY" -W ignore "$J/cyc.py" "$W/$a" "p-$a" 2 || exit 1; echo "##### without $a"; "$PY" "$J/cyctab.py" "$O" p-head "p-$a"; done 2>&1 | tee "$O/parts.txt";;
due) for t in main group old head with; do "$PY" -W ignore "$J/due.py" "$W/$t" "$t" || exit 1; done 2>&1 | tee "$O/due.txt";;
code) bash "$J/suite.sh" "$PY"; bash "$J/golden.sh" d636bcd7f13c142bc393c34a5f111fd8f45c24b4 "$PY";;
esac
