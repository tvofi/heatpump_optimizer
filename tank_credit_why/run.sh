#!/bin/bash
# bash tank_credit_why/run.sh HEAD [PYTHON]: base 00adb22c, before 72bbd506 and head; four processes at a time
H=$1; PY=${2:-python3}; J=$(cd "$(dirname "$0")" && pwd); W=$(mktemp -d); mkdir -p "$W/out"; export PYTHONDONTWRITEBYTECODE=1
while read -r n c; do mkdir -p "$W/$n"; git archive "$c" custom_components tests | tar x -C "$W/$n" || exit 1; done <<T
base 00adb22ce8
before 72bbd506fb82a6de13ddf0c3c8f19e3e35a40bc1
head $H
T
{
  for w in 0.5 1 1.5 2 2.5 3 1e9; do for h in 3 6 7 17 18 22 27; do echo "head $h $w 0"; done; done
  for h in 3 17 22 27 16 24; do echo "base $h 0 0"; done
  for h in 16 24; do for t in base before head; do for n in 1e-12 1e-10 1e-9 1e-7 1e-6 -1e-9 -1e-7 -1e-6; do echo "$t $h 1.5 $n"; done; done; echo "head $h 1.5 0"; echo "before $h 1.5 0"; done
  for h in 3 17 22 27; do for n in 1e-9 1e-7 -1e-9 -1e-7; do echo "head $h 1.5 $n"; echo "head $h 1e9 $n"; echo "base $h 0 $n"; done; done
} > "$W/list"
export PY J W
one() { "$PY" "$J/why.py" "$W/$1" "$2" "$3" "$W/out/$1.$2.$3.$4.jsonl" "$4" || echo "FAILED $1 $2 $3 $4"; }
export -f one
xargs -P 4 -L 1 bash -c 'one "$@"' x < "$W/list"
"$PY" "$J/read.py" "$W/out"
