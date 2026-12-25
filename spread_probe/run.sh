#!/bin/bash
# bash spread_probe/run.sh BEFORE HEAD PART/OF [PYTHON] -- 28 combi rows and the coil rows, each solved four times (as given, every price one
# millionth up, one millionth down, every start temperature one thousandth of a degree up) on both trees; only every OF-th row from PART.
B=$1; H=$2; P=${3%/*}; N=${3#*/}; PY=${4:-python3}; J=$(cd "$(dirname "$0")" && pwd); W=$(mktemp -d); mkdir -p "$W/out"; export PYTHONDONTWRITEBYTECODE=1
unpack() { mkdir -p "$W/$1"; git archive "$2" custom_components tests | tar x -C "$W/$1"; }
unpack before "$B" && unpack head "$H" || exit 1
C=$(nproc 2>/dev/null || echo 2); M=$(( C / 2 > 0 ? C / 2 : 1 )); echo "cores $C, before $B, head $H, part $P/$N"
for k in $(seq 0 $((M - 1))); do for t in before head; do
  "$PY" "$J/spread.py" run "$W/$t" "$J/coil.json" "$W/out/$t.$k.jsonl" "$((P + N * k))/$((N * M))" 2> "$W/out/$t.$k.err" &
done; done; wait
"$PY" "$J/spread.py" show "$W/out"
[ -n "$ONLY" ] && "$PY" "$J/each.py" "$W/out"
grep -h "Error" "$W"/out/*.err | sort | uniq -c | head -5
echo "SPREAD END solves $(cat "$W"/out/before.*.jsonl | wc -l) $(cat "$W"/out/head.*.jsonl | wc -l)"
