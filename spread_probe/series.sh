#!/bin/bash
# bash spread_probe/series.sh HEAD PART/OF [PYTHON] -- the six forms of a coil's second series, on 40 synthetic coil houses and the coil rows, one process a core.
P=${2%/*}; N=${2#*/}; PY=${3:-python3}; J=$(cd "$(dirname "$0")" && pwd); W=$(mktemp -d); mkdir -p "$W/out" "$W/head"; export PYTHONDONTWRITEBYTECODE=1
git archive "$1" custom_components tests | tar x -C "$W/head" || exit 1
M=$(nproc 2>/dev/null || echo 2); echo "cores $M, head $1, part $P/$N"
for k in $(seq 0 $((M - 1))); do
  "$PY" "$J/series.py" run "$W/head" "$J/coil.json" "$W/out/series.$k.jsonl" "$((P + N * k))/$((N * M))" 2> "$W/out/$k.err" &
done; wait
"$PY" "$J/series.py" show "$W/out"
grep -h "Error" "$W"/out/*.err | sort | uniq -c | head -5
echo "SERIES END solves $(cat "$W"/out/series.*.jsonl | wc -l)"
