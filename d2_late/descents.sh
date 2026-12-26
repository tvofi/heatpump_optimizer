#!/bin/bash
# bash d2_late/descents.sh HEAD40 [PYTHON]: why one zone-group row takes six times its neighbour's time: every descent of both, on the head and on the code D2 is built on.
set -u
J=$(cd "$(dirname "$0")" && pwd); H=$1; PY=${2:-python3}; W=$(mktemp -d); O="$J/out"; mkdir -p "$O"; export PYTHONDONTWRITEBYTECODE=1
for t in "join 4a44a6f34277cbe03b5208247b718418bf136c6e" "head $H"; do
  mkdir -p "$W/${t%% *}"; git archive "${t#* }" custom_components tests | tar x -C "$W/${t%% *}" || exit 1
done
for t in head join; do "$PY" -W ignore "$J/descents.py" "$W/$t" "shoulder, bath 0.1, behind it" > "$O/descents-$t.txt" 2>&1 || exit 1; done
