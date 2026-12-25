#!/bin/bash
# bash d12_no_worse/run.sh HEAD PART/OF [PYTHON] [MAIN]: is any house worse on HEAD than on MAIN? One box solves the rows of
# its part (rows.json 1116: 51 combi houses, the generality matrix, every install of plant_cells.py; extra.json 120 day features;
# ROWS=combi.json the 580 of both that heat a combi store, ROWS=other.json the 677 that do not) four times on each tree,
# one process per core, plays every plan on both trees' plants and compares them on one yardstick. out-PART holds
# compare.txt, figures.jsonl (every row) and listed.jsonl (both plans of each listed row).
set -u
H=$1; PART=${2%/*}; OF=${2#*/}; PY=${3:-python3}; MAIN=${4:-dc1c212439389e7d4ab7e29e49026b847fb2b64c}; ROWS=${ROWS:-rows.json}
J=$(cd "$(dirname "$0")" && pwd); W=$(mktemp -d); OUT=$J/out-$PART; mkdir -p "$W/out" "$OUT"; export PYTHONDONTWRITEBYTECODE=1
for t in "main $MAIN" "head $H"; do
  name=${t%% *}; mkdir -p "$W/$name"; git archive "${t#* }" custom_components tests | tar x -C "$W/$name" || exit 1
done
N=${CORES:-$(nproc)}; echo "cores $N $(uname -m) head $H main $MAIN part $PART of $OF"; grep -m1 'model name' /proc/cpuinfo 2>/dev/null
KEPT=${KEPT:-}  # a directory with side.sh's plans*.jsonl.gz and after*.jsonl.gz of MAIN: its first plan of each row is solved again as a check, the rest is read
[ -n "$KEPT" ] && "$PY" "$J/kept.py" list "$J/$KEPT" > "$W/once.json"
for name in main head; do
  [ -n "$KEPT" ] && [ $name = main ] && export ONCE="$W/once.json" || unset ONCE
  for k in $(seq 0 $((N - 1))); do "$PY" "$J/solve.py" run "$W/$name" "$J/$ROWS" "$W/out/$name.$k.jsonl" "$((PART + OF * k))/$((OF * N))" & done
  wait; echo "$name solved: $(cat "$W/out/$name".*.jsonl | wc -l) lines, $SECONDS s"
done
if [ -n "$KEPT" ]; then
  zcat "$J/$KEPT"/after*.jsonl.gz > "$W/after-main.jsonl"
  "$PY" "$J/kept.py" "$W/out" "$J/$KEPT" "$J/$ROWS" "$PART/$OF" | tee "$OUT/kept.txt"; [ "${PIPESTATUS[0]}" = 0 ] || { rm -rf "$W"; exit 1; }
fi
for name in main head; do "$PY" "$J/solve.py" play "$W/$name" "$W/out/$name.*.jsonl.calls" "$W/out/[mh]*.jsonl" "$W/out/on-$name.jsonl" & done; wait
"$PY" "$J/compare.py" "$W/out" "$OUT" 2>&1 | tee "$OUT/compare.txt"
R=${PIPESTATUS[0]}
for name in main head; do echo "THE LISTED ROWS WITH THE END HEAT PAID FOR, the day after solved by $name:"
  AFTER="$W/after-$name.jsonl" "$PY" "$J/solve.py" next "$W/$name" "$W/out/$name.*.jsonl.calls" "$W/out/[mh]*.jsonl" "$OUT/listed.json" "$J/$ROWS" 2>&1; done | tee -a "$OUT/compare.txt"
"$PY" "$J/tally.py" "$OUT" "$J/$ROWS" "$PART/$OF" | tee -a "$OUT/compare.txt"; T=${PIPESTATUS[0]}  # every row, one verdict, and the sum
for name in main head; do cat "$W"/out/$name.*.jsonl | gzip -9 > "$OUT/$name-plans.jsonl.gz"; done; for name in main head; do gzip -9 < "$W/after-$name.jsonl" > "$OUT/after-$name.jsonl.gz"; done
rm -rf "$W"; [ "$R" = 0 ] && [ "$T" = 0 ]
