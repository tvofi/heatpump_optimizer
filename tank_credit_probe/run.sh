#!/bin/bash
# bash tank_credit_probe/run.sh HEAD [PYTHON] -- 20 cells three times and 31 houses once, on three trees side by side, then the comparison.
# base 00adb22c is the time bar's tree, before 3bc41d87 the last head reviewed. Then the plan script of HEAD.
H=$1; PY=${2:-python3}; J=$(cd "$(dirname "$0")" && pwd); W=$(mktemp -d); mkdir -p "$W/out"; export PYTHONDONTWRITEBYTECODE=1
for t in "base 00adb22ce8" "before 3bc41d8795f8e2915d1b7391a74b34b5993dc996" "head $H"; do
  set -- $t; mkdir -p "$W/$1"; git archive "$2" custom_components tests | tar x -C "$W/$1" || exit 1
done
uname -m; grep -m1 'model name' /proc/cpuinfo
for r in 1 2 3; do for t in base before head; do "$PY" "$J/houses.py" "$W/$t" "$W/out/$t.$r.jsonl" cells & done; wait; done
for t in base before head; do "$PY" "$J/houses.py" "$W/$t" "$W/out/$t.h.jsonl" houses & done; wait
"$PY" "$J/compare.py" "$W/out"; rc=$?
cd "$W/head" && PYTHONPATH=tests/hastub "$PY" tests/features_plan.py > "$W/plan.txt" 2>&1; p=$?
echo "tests/features_plan.py rc $p ok $(grep -cE '^ *ok' "$W/plan.txt") fail $(grep -cE '^ *FAIL' "$W/plan.txt")"; grep -E '^ *FAIL' "$W/plan.txt" | cut -c1-900
[ $p -eq 0 ] || tail -12 "$W/plan.txt" | cut -c1-400
exit $((rc + p))
