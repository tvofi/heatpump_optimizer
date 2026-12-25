#!/bin/bash
# bash d2_late/suite.sh [PYTHON]: the test scripts D2 can move, on this checkout, beside each other; each script's failures, and structure.py's figures here and at the code D2 is built on.
set -u
J=$(cd "$(dirname "$0")" && pwd); PY=${1:-python3}; O="$J/out"; mkdir -p "$O"; cd "$(git rev-parse --show-toplevel)" || exit 1
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub:tests:custom_components
one() { local s=$1 c; c=$(date +%s); "$PY" -W ignore "tests/$s.py" > "$O/suite-$s.log" 2>&1; echo "$s rc=$? $(( $(date +%s) - c )) s, $(grep -c '^ *ok' "$O/suite-$s.log") ok" >> "$O/suite.txt"
  { echo "#### $s"; grep -n -A3 -E 'FAIL|Traceback|Error' "$O/suite-$s.log" | cut -c1-900 | head -120; tail -15 "$O/suite-$s.log" | cut -c1-600; } > "$O/fail-$s.txt"; rm -f "$O/suite-$s.log"; }
export -f one; export PY O; : > "$O/suite.txt"
printf '%s\n' features features_plan features_model features_dhw generality_matrix features_cycle features_inputs optimality manual_plan structure | xargs -P "$(nproc)" -I{} bash -c 'one {}'
W=$(mktemp -d); git worktree add -q --detach "$W/base" 4a44a6f34277cbe03b5208247b718418bf136c6e && (cd "$W/base" && "$PY" tests/structure.py 2>&1 | tail -60 | cut -c1-400 > "$O/structure-base.txt"); git worktree remove --force "$W/base"
cat "$O/suite.txt"; ! grep -qv 'rc=0' "$O/suite.txt"
