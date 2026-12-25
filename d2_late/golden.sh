#!/bin/bash
# bash d2_late/golden.sh OTHER40 [PYTHON]: which golden fixtures and which cycle budget move between OTHER40 and this checkout. OTHER40 differs in one condition of the
# optimizer. env_drift.py's exit code is not a verdict here (its claims are for another base); its list of differing fixtures is what is read.
set -u
J=$(cd "$(dirname "$0")" && pwd); R=$1; PY=${2:-python3}; O="$J/out"; mkdir -p "$O"; cd "$(git rev-parse --show-toplevel)" || exit 1
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
( PYTHONPATH=tests/hastub "$PY" tests/env_drift.py --all "$R" > "$O/drift.txt" 2>&1; echo "env_drift rc=$?" >> "$O/golden.txt" ) &
( PYTHONPATH=tests/hastub:tests:custom_components "$PY" -W ignore tests/features_cycle.py > "$O/cycle-here.txt" 2>&1; echo "features_cycle here rc=$?" >> "$O/golden.txt"
  W=$(mktemp -d); git worktree add -q --detach "$W/o" "$R" && (cd "$W/o" && PYTHONPATH=tests/hastub:tests:custom_components "$PY" -W ignore tests/features_cycle.py > "$O/cycle-other.txt" 2>&1; echo "features_cycle other rc=$?" >> "$O/golden.txt"); git worktree remove --force "$W/o" ) &
wait
for f in cycle-here cycle-other; do grep -nE 'FAIL|Error' "$O/$f.txt" | cut -c1-600 > "$O/$f-fail.txt"; done
grep -E '^\s*(DIFF|drift|FAIL|CLAIM|moved)|differ' "$O/drift.txt" | cut -c1-300 | head -200 | tee -a "$O/golden.txt"
