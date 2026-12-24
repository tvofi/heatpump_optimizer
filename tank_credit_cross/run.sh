#!/bin/bash
# bash tank_credit_cross/run.sh HEAD [PYTHON]: what the base ships for houses 16 and 24, judged by the head; a few minutes
PY=${2:-python3}; J=$(cd "$(dirname "$0")" && pwd); W=$(mktemp -d); export PYTHONDONTWRITEBYTECODE=1
for t in "base 00adb22ce8" "head $1"; do n=${t% *}; mkdir -p "$W/$n"; git archive "${t#* }" custom_components tests | tar x -C "$W/$n" || exit 1; done
rc=0
for h in 16 24; do for n in 0 1e-9 -1e-7; do "$PY" "$J/cross.py" dump "$W/base" $h $n "$W/$h.$n.json" && "$PY" "$J/cross.py" judge "$W/head" $h $n "$W/$h.$n.json" || { rc=1; echo "FAILED $h $n"; }; done; done
exit $rc
