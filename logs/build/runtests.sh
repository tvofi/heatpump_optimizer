#!/bin/bash
# runtests.sh <tree> <log dir> [script ...]: each test script once, sequential; prints script, exit, seconds, FAIL lines
T=$1; L=$2; shift 2; mkdir -p "$L"; cd "$T" || exit 2; export PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
: > "$L/summary.txt"
for s in "$@"; do t0=$(date +%s); timeout 1500 python3 tests/$s.py > "$L/$s.log" 2>&1; rc=$?
 echo "$s rc=$rc s=$(( $(date +%s)-t0 )) ok=$(grep -cE '^ *(ok|PASS)' "$L/$s.log") fail=$(grep -cE '^ *(FAIL|not ok)|^Traceback' "$L/$s.log")" >> "$L/summary.txt"; done; cat "$L/summary.txt"
