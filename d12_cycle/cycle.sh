#!/bin/bash
# bash d12_cycle/cycle.sh HEAD PART/OF [PYTHON] [MAIN]: does a due disinfection cycle reach 60 C and hold it on HEAD wherever it does on
# MAIN? 110 houses (houses.json; HOUSES=cold.json the 14 cold ones), every kind of store, one zone and two, replanned each half hour; one process per core. out-PART holds
# main.jsonl and head.jsonl (every house, its store's temperatures) and compare.txt. MAIN=none solves HEAD alone.
set -u
H=$1; PART=${2%/*}; OF=${2#*/}; PY=${3:-python3}; MAIN=${4:-dc1c212439389e7d4ab7e29e49026b847fb2b64c}
J=$(cd "$(dirname "$0")" && pwd); W=$(mktemp -d); OUT=$J/out-$PART; mkdir -p "$OUT"; N=${CORES:-$(nproc)}
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
echo "cores $N $(uname -m) head $H main $MAIN part $PART of $OF"
for t in "head $H" "main $MAIN"; do
  name=${t%% *}; [ "${t#* }" = none ] && continue
  mkdir -p "$W/$name"; git archive "${t#* }" custom_components tests | tar x -C "$W/$name" || exit 1
  for k in $(seq 0 $((N - 1))); do "$PY" -W ignore "$J/cycle.py" run "$W/$name" "$J/${HOUSES:-houses.json}" "$W/$name.$k.jsonl" "$((PART + OF * k))/$((OF * N))" & done; wait
  cat "$W/$name".*.jsonl > "$OUT/$name.jsonl"; echo "$name solved: $(wc -l < "$OUT/$name.jsonl") houses, $SECONDS s"
done
T=0; if [ "$MAIN" = none ]; then
  want=$("$PY" -c "import json, sys; k, of = map(int, sys.argv[2].split('/')); print(len([0 for r in json.load(open(sys.argv[1])) for _ in range(4 if 'out' in r[2] else 1)][k::of]))" "$J/${HOUSES:-houses.json}" "$PART/$OF")
  [ "$(wc -l < "$OUT/head.jsonl" | tr -d ' ')" = "$want" ] || { echo "NOT WHOLE: want $want lives"; T=1; }
else
  "$PY" "$J/cycle.py" compare "$OUT/main.jsonl" "$OUT/head.jsonl" "$J/${HOUSES:-houses.json}" "$PART/$OF" | tee "$OUT/compare.txt"; T=${PIPESTATUS[0]}
fi
 rm -rf "$W"; exit "$T"
