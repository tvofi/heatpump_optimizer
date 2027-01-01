#!/usr/bin/env bash
# Measures: exit status and printed labels of every runnable script in the seat's cells (D5.M3 input).
# Command: bash dev/audit/rounds/round13/D5/s8/run_suites.sh <outdir> [only-regex]
# Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; one line per finished script; a finished script is skipped.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export PYTHONPATH=tests/hastub PYTHONDONTWRITEBYTECODE=1
export OUT=$1 PY=${PY:-python3}; mkdir -p "$OUT"; export HPO_PLANDATA=$OUT/plan.json
# The card suites read the plan payload tests/plan_view.py writes (tests/run.sh's order).
[ -s "$HPO_PLANDATA" ] || "$PY" tests/plan_view.py >"$OUT/plan_view.out" 2>&1
one() { f=$1; k=$(basename "$f"); [ -f "$OUT/$k.rc" ] && exit 0
  case $f in *.py) "$PY" "$f" >"$OUT/$k.out" 2>&1;; *.mjs) node "$f" >"$OUT/$k.out" 2>&1;; esac
  rc=$?; echo $rc >"$OUT/$k.rc"; echo "done $f rc=$rc lines=$(wc -l <"$OUT/$k.out")"; }
export -f one
# run.sh runs the whole suite and derive_closures.sh rewrites tests/closures.json: neither is a label printer.
grep -vE '\.sh$|round4' "$(dirname "$0")/cells.txt" | grep -E "${2:-.}" | xargs -P3 -I{} bash -c 'one {}'
