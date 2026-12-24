#!/bin/bash
# bash tank_credit_stops/run.sh HEAD [PYTHON]: every row at 3.8 and without a limit, four at a time; the rounds where the two part
PY=${2:-python3}; J=$(cd "$(dirname "$0")" && pwd); W=$(mktemp -d); mkdir -p "$W/head" "$W/out"; export PYTHONDONTWRITEBYTECODE=1 PY J W
git archive "$1" custom_components tests | tar x -C "$W/head" || exit 1
one() { "$PY" "$J/whyv.py" "$W/head" "$1" "$2" "$W/out/$1.$2.jsonl" || echo "FAILED $1 $2"; }
export -f one
for r in $(seq 0 31) $(seq -f 'c%g' 0 19); do echo "$r 3.8"; echo "$r 1e9"; done | xargs -P 4 -L 1 bash -c 'one "$@"' x
for f in "$W"/out/*.3.8.jsonl; do "$PY" "$J/part.py" "$f" "${f%.3.8.jsonl}.1e9.jsonl"; done
for f in "$W"/out/*.jsonl; do "$PY" "$J/vr.py" "$f"; done
