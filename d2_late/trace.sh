#!/bin/bash
# bash d2_late/trace.sh HEAD40 [PYTHON]: rows whose bill the number of exchange rounds moves, every plan a solve ranks: main, the head, the head at twelve rounds.
set -u
J=$(cd "$(dirname "$0")" && pwd); H=$1; PY=${2:-python3}; W=$(mktemp -d); O="$J/out"; mkdir -p "$O"; export PYTHONDONTWRITEBYTECODE=1
for t in "main 381da76e7e8f303993c2fafa6b79775b8ae1e422" "head $H" "e12 $H"; do
  mkdir -p "$W/${t%% *}"; git archive "${t#* }" custom_components tests | tar x -C "$W/${t%% *}" || exit 1
done
"$PY" "$J/abl.py" "$W/e12" e12 || exit 1
for t in main head e12; do "$PY" -W ignore "$J/trace.py" "$W/$t" h8 c14 c19 h25 > "$O/trace-$t.txt" 2>&1 || exit 1; done
