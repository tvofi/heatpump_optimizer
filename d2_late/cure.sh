#!/bin/bash
# bash d2_late/cure.sh [PYTHON]: the head and v11.2.0 over the 215 rows, on one box, each twice. Beside them, from an earlier box: the head without the latest charge (off).
set -uo pipefail
J=$(cd "$(dirname "$0")" && pwd); PY=${1:-python3}; W=$(mktemp -d); O="$J/out"; mkdir -p "$O"; export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for t in "cure 91f68a37227cf7dc7e883cef67c467bd95754395" "main ab7f45c2ad693af71ac60614e56cfc76a5e91581"; do
  mkdir -p "$W/${t%% *}"; git archive "${t#* }" custom_components tests | tar x -C "$W/${t%% *}" || exit 1
  "$PY" -W ignore "$J/rows.py" "$W/${t%% *}" "rows-${t%% *}" TIXS 2 || exit 1
done
{ "$PY" "$J/abltab.py" "$O" rows-main rows-cure; "$PY" "$J/abltab.py" "$O" rows-off rows-cure; } 2>&1 | tee "$O/rows.txt"
