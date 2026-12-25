#!/bin/bash
# bash d12_cycle/side.sh TREE NAME PART/OF [PYTHON] [KEPT]: ONE tree's side of the disinfection table, everything kept, so that a later head needs no
# second solve of main. NAME is main or head. OF must divide 96. Its part of: the 96 houses of all.json lived for 32 h around a due cycle at four prices
# (cost.py live), the 14 cold houses at four prices until the cycle holds (cycle.py run), and the ordinary rows of again, nolimit and bits.json at four
# prices (solve.py run). out-NAME-PART holds lives, cold and plans-*.jsonl.gz, tree.sha, tool.sha and side.txt, whose last line is COMPLETE or NOT COMPLETE.
# FIRST a trial: four hours of one house, whose walk in one go must stay within 0.1 K of the store it was lived with. Else TRIAL FAILED and exit 1.
# KEPT: the folder with main's out-main-PART of the same PART/OF, given for the head: then both sides are priced on both plants and compared.
# EXIT 0 complete (and nothing worse or different), 2 a house is worse or a row differs, 1 not whole.
set -u
T=$(git rev-parse "$1"); NAME=$2; PART=${3%/*}; OF=${3#*/}; PY=${4:-python3}; KEPT=${5:-}
J=$(cd "$(dirname "$0")" && pwd); D=$J/../d12_no_worse; [ -d "$D" ] || D=$J/../d12; W=$(mktemp -d); OUT=$J/out-$NAME-$PART; rm -rf "$OUT"; mkdir -p "$OUT"; N=${CORES:-$(nproc)}
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
SETS=${SETS:-again nolimit bits}; HOUSES=${HOUSES:-all.json}; COLD=${COLD:-cold.json}
echo "$T" > "$OUT/tree.sha"; { sed '/^if what == "rows":/,$d' "$D/solve.py"; cat "$J/cost.py" "$J/cycle.py" "$J/$HOUSES" "$J/$COLD"; } | git hash-object --stdin > "$OUT/tool.sha"  # what solves and lives, not the yardstick
unpack() { mkdir -p "$W/$1"; git archive "$2" custom_components tests | tar x -C "$W/$1" || exit 1; }
unpack "$NAME" "$T"
cores() { for k in $(seq 0 $((N - 1))); do "$@" "$k" & done; wait; }
live() { "$PY" -W ignore "$J/cost.py" live "$NAME" "$W/$NAME" "$J/$HOUSES" "$W/lives.$1.jsonl" "$((PART + OF * $1))/$((OF * N))"; }
cold() { "$PY" -W ignore "$J/cycle.py" run "$W/$NAME" "$J/$COLD" "$W/cold.$1.jsonl" "$((PART + OF * $1))/$((OF * N))"; }
rows() { "$PY" "$D/solve.py" run "$W/$1" "$2" "$W/$3.$4.jsonl" "$5/$6"; }
{
echo "cores $N $(uname -m) $NAME $T part $PART of $OF tool $(cat "$OUT/tool.sha")"
if [ -n "$KEPT" ]; then
  # 5c2bbc2b solves and lives alike; it did not write the rooms' minimum per step
  K=$KEPT/out-main-$PART; [ "$(cat "$K/tool.sha")" = "$(cat "$OUT/tool.sha")" ] || [ "$(cat "$K/tool.sha")" = 5c2bbc2bf7295d76c5f7a7d03a6604ddd6e241f5 ] || { echo "STOPPED: main's side was made by another tool"; echo "NOT COMPLETE"; exit 1; }
fi
PLANS=8 "$PY" -W ignore "$J/cost.py" live "$NAME" "$W/$NAME" "$J/$HOUSES" "$W/t.jsonl" "$PART/100000"
PLANS=8 "$PY" -W ignore "$J/cost.py" price "$NAME" "$W/$NAME" "$J/$HOUSES" "$W/tp.jsonl" "$W/t.jsonl" 2>/dev/null
"$PY" -c "import json, sys
d = [json.loads(x) for x in open(sys.argv[1])]
bad = len(d) != 1 or 'error' in d[0]
print('TRIAL FAILED' if bad else 'TRIAL CLEAN', d)
sys.exit(bad)" "$W/tp.jsonl" || { echo "NOT COMPLETE"; exit 1; }
echo "trial done, $SECONDS s"
for s in $SETS; do
  for k in $(seq 0 $((N - 1))); do rows "$NAME" "$D/$s.json" "plans-$s" "$k" "$((PART + OF * k))" "$((OF * N))" & done; wait
  cat "$W/plans-$s".*.jsonl | gzip -9 > "$OUT/plans-$s.jsonl.gz"; echo "$s: $SECONDS s"
done
cores cold; cat "$W"/cold.*.jsonl | gzip -9 > "$OUT/cold.jsonl.gz"; echo "cold houses: $SECONDS s"
cores live; cat "$W"/lives.*.jsonl | gzip -9 > "$OUT/lives.jsonl.gz"; echo "lives: $SECONDS s"
"$PY" "$J/side.py" whole "$OUT" "$D" "$J/$HOUSES" "$J/$COLD" "$PART/$OF" $SETS; R=$?
if [ -n "$KEPT" ] && [ "$R" = 0 ]; then
  unpack main "$(cat "$K/tree.sha")"
  "$PY" "$J/side.py" differ "$K" "$OUT" "$D" "$W/again-here.json" $SETS  # the kept rows were solved on another machine: a row that differs is solved for main here too
  for k in $(seq 0 $((N - 1))); do rows main "$W/again-here.json" here "$k" "$k" "$N" & done; wait
  cat "$W"/here.*.jsonl | gzip -9 > "$OUT/main-here.jsonl.gz"; "$PY" "$J/side.py" bits "$K" "$OUT" "$W/again-here.json" $SETS | tee "$OUT/bits.txt"; B=${PIPESTATUS[0]}
  for s in main head; do d=$OUT; [ "$s" = main ] && d=$K; gzip -dc "$d/cold.jsonl.gz" > "$W/cold-$s.jsonl"; gzip -dc "$d/lives.jsonl.gz" > "$W/on-$s.lives"; done
  "$PY" "$J/cycle.py" compare "$W/cold-main.jsonl" "$W/cold-head.jsonl" "$J/$COLD" "$PART/$OF" | tee "$OUT/cold.txt"; C=${PIPESTATUS[0]}
  for s in main head; do for k in $(seq 0 $((N / 2 > 0 ? N / 2 - 1 : 0))); do  # the houses of this part shared out over the cores
    "$PY" "$J/side.py" share "$W/on-main.lives" "$W/on-head.lives" "$k/$((N / 2 > 0 ? N / 2 : 1))" "$W/share-$s.$k.jsonl"
    "$PY" -W ignore "$J/cost.py" price "$s" "$W/$s" "$J/$HOUSES" "$W/priced-$s.$k.jsonl" "$W/share-$s.$k.jsonl" 2>/dev/null & done; done; wait
  cat "$W"/priced-*.jsonl > "$OUT/priced.jsonl"; "$PY" "$J/cost.py" table "$J/$HOUSES" "$PART/$OF" "$OUT/priced.jsonl" | tee "$OUT/table.txt"; L=${PIPESTATUS[0]}
  gzip -9f "$OUT/priced.jsonl"; echo "compared: bits $B, cold $C, lives $L, $SECONDS s"
  for x in "$B" "$C" "$L"; do [ "$x" = 0 ] || { [ "$R" = 1 ] || R=$x; }; done
fi
[ "$R" = 1 ] && echo "NOT COMPLETE" || echo "COMPLETE"
echo "$R" > "$W/rc"
} 2>&1 | tee "$OUT/side.txt"
R=$(cat "$W/rc" 2>/dev/null || echo 1); rm -rf "$W"; exit "$R"
