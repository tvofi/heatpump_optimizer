#!/bin/bash
# bash units/go.sh K/N [PYTHON]: every N-th row from the K-th, one draw: money as it is (twice, the null), times 10, 0.1 and 0.01, and a power of two (x 1/64), that
# also with the krona inside the shortfall price in the same unit (one-64, one-10); then v11.2.0 as it is and x 1/64.
set -u
J=$(cd "$(dirname "$0")" && pwd); K=$1; PY=${2:-python3}; W=$(mktemp -d); mkdir -p "$J/out"; export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; grep -m1 'model name' /proc/cpuinfo
for t in "head 87b3510eb6927ec748bb46a817869c41e98189b0" "main ab7f45c2ad693af71ac60614e56cfc76a5e91581"; do set -- $t; mkdir "$W/$1"; git archive "$2" custom_components tests | tar x -C "$W/$1" || exit 1; done
r() { (cd "$J" && env NTH=$K $3 "$PY" -W ignore part.py "$W/$1" "$2-${K%/*}" TIXS 1 > "$W/$2.txt" 2>&1); echo "$2 rc $?"; }
r head u-1 DIV=1 & r head null DIV=1 & r head u-64 DIV=64 & r head one-64 "ONE=1 DIV=64" & wait
r head u-0.1 DIV=0.1 & r head u-10 DIV=10 & r head u-100 DIV=100 & r head one-10 "ONE=1 DIV=10" & wait
r main m-1 DIV=1 & r main m-64 DIV=64 & r main m-10 DIV=10 & wait
"$PY" "$J/sum.py" "$J/out" "${K%/*}" | tee "$J/table-${K%/*}.txt"
