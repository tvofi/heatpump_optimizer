#!/bin/bash
# bash d2_late/cond2.sh HEAD40 [PYTHON]: the twelve zone-group rows of cond.py on main, on the head and on the head without the condition; main's plans, cut to one pump, walked on the head's plant.
set -u
J=$(cd "$(dirname "$0")" && pwd); H=$1; PY=${2:-python3}; W=$(mktemp -d); O="$J/out"; mkdir -p "$O"; export PYTHONDONTWRITEBYTECODE=1
for t in "main 381da76e7e8f303993c2fafa6b79775b8ae1e422" "head $H"; do
  mkdir -p "$W/${t%% *}"; git archive "${t#* }" custom_components tests | tar x -C "$W/${t%% *}" || exit 1
done
{ "$PY" -W ignore "$J/cond.py" "$W/main" "$O/cond2-main.jsonl" main 12 || exit 1
  "$PY" -W ignore "$J/cond.py" "$W/head" "$O/cond2-head.jsonl" head 12 "$O/cond2-main.jsonl" || exit 1
  "$PY" -W ignore "$J/cond.py" "$W/head" "$O/cond2-all.jsonl" all 12 "$O/cond2-main.jsonl" || exit 1
} 2>&1 | tee "$O/cond2.txt"; exit "${PIPESTATUS[0]}"
