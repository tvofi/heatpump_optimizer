#!/bin/bash
# bash d2_late/form.sh PART [PYTHON], PART one of suite due-0 due-1. head: the head; prior: the head before it; main: v11.2.0.
set -uo pipefail
J=$(cd "$(dirname "$0")" && pwd); PY=${2:-python3}; W=$(mktemp -d); O="$J/out"; mkdir -p "$O"; RC=0; export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
tree() { git worktree add -q --detach "$W/$1" "$2" || exit 1; }
tree head 87b3510eb6927ec748bb46a817869c41e98189b0; tree main ab7f45c2ad693af71ac60614e56cfc76a5e91581; tree prior bf246c6a573ff12f8b6a61006daf6d11ece947f5
one() { (cd "$W/$1" && PYTHONPATH=.:tests/hastub:tests:custom_components:tools/devices "$PY" -W ignore tests/$2.py) > "$O/$2-$1.txt" 2>&1; echo "$2 $1 rc $? FAIL lines $(grep -c '^  FAIL' "$O/$2-$1.txt")" | tee -a "$O/suite.txt"; }
case "$1" in
suite)  # whole scripts, each on its own tree, four at a time; a return code is a finding, not a failure of the box
  export -f one; export W O PY
  printf '%s\n' "head features_dhw" "head features_plan" "head features_model" "head features" "head features_inputs" "head generality_matrix" "head guard_pins" \
    "prior features_plan" "prior features_dhw" "prior generality_matrix" "main features_plan" "main features_dhw" "main generality_matrix" | xargs -P 4 -L 1 bash -c 'one "$0" "$1"'
  sort -o "$O/suite.txt" "$O/suite.txt"; grep -H '^  FAIL' "$O"/*.txt | cut -c1-900 | tee "$O/fails.txt"; tail -n 3 "$O"/features_plan-*.txt ;;
due-0|due-1)  # half of the rows with a combi store, a disinfection cycle due within 8 hours, from four starting temperatures of the store
  for t in main head; do for s in 30 40 45 50; do DUE=$s NTH="${1#due-}/2" "$PY" -W ignore "$J/part.py" "$W/$t" "$1-$t" TIS 1 || echo "FAILED $t $s" | tee -a "$O/failed.txt"; done; done
  "$PY" "$J/due.py" "$O" "$1-main" "$1-head" 2>&1 | tee "$O/$1.txt" ;;
*) echo "no such part: $1"; exit 2 ;;
esac
[ -s "$O/failed.txt" ] && RC=1
echo "form.sh $1 ends rc $RC"; exit $RC
