#!/bin/bash
# bash spread_probe/why.sh HEAD [PYTHON] -- is a solve repeatable: two houses at outlet 50 C and two that spread by 2 to 5 %, each asked nine times
# in a process, in three processes: as the machine gives threads, one thread, and four threads with another hash order.
H=$1; PY=${2:-python3}; J=$(cd "$(dirname "$0")" && pwd); W=$(mktemp -d); export PYTHONDONTWRITEBYTECODE=1
mkdir -p "$W/head" "$W/out"; git archive "$H" custom_components tests | tar x -C "$W/head" || exit 1
C=$(nproc 2>/dev/null || echo 2); echo "cores $C, head $H, $(grep -m1 'model name' /proc/cpuinfo 2>/dev/null)"
ROWS=("combi: 55 outlet 50 -8 flat" "combi: 55 outlet 50 6 flat" "combi: 55 two zones 6 flat" "combi: 55 buffer 50 6 flat")
i=0
for r in "${ROWS[@]}"; do for v in default one four; do
  case $v in default) E=(PYTHONHASHSEED=0);; one) E=(PYTHONHASHSEED=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1);; four) E=(PYTHONHASHSEED=2 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4);; esac
  env "${E[@]}" "$PY" -W ignore "$J/why.py" "$W/head" "$r" $v > "$W/out/$i" 2> "$W/out/$i.err" &
  i=$((i + 1)); [ $((i % C)) = 0 ] && wait
done; done; wait
for k in $(seq 0 $((i - 1))); do cat "$W/out/$k"; grep -h "Error" "$W/out/$k.err" | head -2; done
echo "WHY END solves $(cat "$W"/out/* | grep -c '^WHY combi') of $((9 * i))"
