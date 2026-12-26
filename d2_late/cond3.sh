#!/bin/bash
# bash d2_late/cond3.sh [PYTHON]: the twelve zone-group rows of cond.py on the code D2 is built on, whose plant knows the groups.
set -u
J=$(cd "$(dirname "$0")" && pwd); PY=${1:-python3}; W=$(mktemp -d); mkdir -p "$J/out"; export PYTHONDONTWRITEBYTECODE=1
git archive 4a44a6f34277cbe03b5208247b718418bf136c6e custom_components tests | tar x -C "$W" || exit 1
"$PY" -W ignore "$J/cond.py" "$W" "$J/out/cond3-join.jsonl" join 12 2>&1 | tee "$J/out/cond3.txt"; exit "${PIPESTATUS[0]}"
