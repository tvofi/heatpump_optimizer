#!/bin/bash
# bash d12_no_worse/run.sh HEAD PART/OF [PYTHON] [MAIN]: is any house worse on HEAD than on MAIN? One box solves the rows of its part of
# ROWS (rows.json, extra.json; combi.json: those that heat a combi store, other.json: those that do not; again.json) four times on each tree, one process per
# core, plays every plan on both trees' plants, plans and plays the day after, and gives every row ONE word (rule.py, compare.py, tally.py).
# NEXT=all: the day after for every row. KEPT=DIR: main's plans from side.sh, with main.sha beside them. out-PART holds compare.txt (ends with the words and
# their sum), words.json, figures.jsonl, days-*.jsonl, listed.jsonl and all plans.
# EXIT 0: every row has a word and none is worse. 2: a row is worse, open or without a word. 1: the box is not whole.
set -u
H=$(git rev-parse "$1"); PART=${2%/*}; OF=${2#*/}; PY=${3:-python3}; MAIN=$(git rev-parse "${4:-dc1c212439389e7d4ab7e29e49026b847fb2b64c}"); ROWS=${ROWS:-rows.json}
J=$(cd "$(dirname "$0")" && pwd); W=$(mktemp -d); OUT=$J/out-$PART; rm -rf "$OUT"; mkdir -p "$W/out" "$OUT"; export PYTHONDONTWRITEBYTECODE=1
for t in "main $MAIN" "head $H"; do
  name=${t%% *}; mkdir -p "$W/$name"; git archive "${t#* }" custom_components tests | tar x -C "$W/$name" || exit 1
done
N=${CORES:-$(nproc)}; echo "cores $N $(uname -m) head $H main $MAIN part $PART of $OF"; grep -m1 'model name' /proc/cpuinfo 2>/dev/null
KEPT=${KEPT:-}
solve() {  # TREE ROWS TAG PART OF: one process per core
  local S=solve.py; [ -n "${OLD:-}" ] && [ "$1" = main ] && S=solve_old.py  # OLD=1: main without the coordinator's own additions
  for k in $(seq 0 $((N - 1))); do "$PY" "$J/$S" run "$W/$1" "$2" "$W/out/$1.$3$k.jsonl" "$(($4 + $5 * k))/$(($5 * N))" & done; wait
  echo "$1 solved: $(cat "$W/out/$1".*.jsonl | wc -l) lines, $SECONDS s"
}
play() { for name in main head; do "$PY" "$J/solve.py" play "$W/$name" "$W/out/$name.*.jsonl.calls" "$W/out/[mh]*.jsonl" "$W/out/on-$name.jsonl" & done; wait; }
if [ -n "$KEPT" ]; then
  [ "$(cat "$J/$KEPT/main.sha")" = "$MAIN" ] || { echo "STOPPED: the kept plans are of $(cat "$J/$KEPT/main.sha"), not of $MAIN"; exit 1; }
  "$PY" "$J/kept.py" list "$J/$KEPT" > "$W/once.json"; ONCE="$W/once.json" solve main "$J/$ROWS" "" "$PART" "$OF"
  "$PY" "$J/kept.py" "$W/out" "$J/$KEPT" "$J/$ROWS" "$PART/$OF" "$W/redo.json" | tee "$OUT/kept.txt"; [ "${PIPESTATUS[0]}" = 0 ] || exit 1
  [ "$(cat "$W/redo.json")" = "[]" ] || solve main "$W/redo.json" "redo" 0 1
else
  solve main "$J/$ROWS" "" "$PART" "$OF"
fi
solve head "$J/$ROWS" "" "$PART" "$OF"
play; "$PY" "$J/compare.py" "$W/out" "$OUT" "$J/$ROWS" "$PART/$OF" > "$OUT/compare.txt" 2>&1; R=$?
if [ "$(cat "$OUT/alone.json" 2>/dev/null)" != "[]" ] && [ -s "$OUT/alone.json" ]; then  # a hard point in one price alone: two more prices, both trees
  "$PY" -c "import json, sys; w = {tuple(k) for k in json.load(open(sys.argv[1]))}; json.dump([r for r in json.load(open(sys.argv[2])) if tuple(r[:2]) in w], open(sys.argv[3], 'w'))" "$OUT/alone.json" "$J/$ROWS" "$W/alone.json"
  mkdir -p "$W/calls"; for name in main head; do FROM=4 VARIANTS=6 solve $name "$W/alone.json" "more" 0 1; mv "$W/out/$name".more*.calls "$W/calls/"; done
  play; cp "$OUT/compare.txt" "$OUT/compare-four.txt"; "$PY" "$J/compare.py" "$W/out" "$OUT" "$J/$ROWS" "$PART/$OF" > "$OUT/compare.txt" 2>&1; R=$?
fi
cat "$OUT/compare.txt"
for name in main head; do
  for k in $(seq 0 $((N / 2 > 0 ? N / 2 - 1 : 0))); do
    "$PY" "$J/solve.py" next "$W/$name" "$W/out/$name.*.jsonl.calls" "$W/out/[mh]*.jsonl" "$OUT/listed.json" "$J/$ROWS" "$W/days-$name.$k.jsonl" "$k/$((N / 2 > 0 ? N / 2 : 1))" > "$W/days-$name.$k.txt" 2>&1 &
  done
done; wait
for name in main head; do echo "THE DAY AFTER, planned and priced by $name:"; cat "$W/days-$name".*.txt; cat "$W/days-$name".*.jsonl > "$OUT/days-$name.jsonl"; done | tee -a "$OUT/compare.txt"
"$PY" "$J/tally.py" "$OUT" "$J/$ROWS" "$PART/$OF" | tee -a "$OUT/compare.txt"; T=${PIPESTATUS[0]}
for name in main head; do cat "$W"/out/$name.*.jsonl | gzip -9 > "$OUT/$name-plans.jsonl.gz"; cat "$W/days-$name".*.jsonl.plans | gzip -9 > "$OUT/$name-days-plans.jsonl.gz"; done
rm -rf "$W"; [ "$R" = 0 ] || T=1; echo "EXIT $T" | tee -a "$OUT/compare.txt"; exit "$T"
