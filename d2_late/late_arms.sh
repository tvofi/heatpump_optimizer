#!/bin/bash
# bash d2_late/late_arms.sh PART [PYTHON], PART rows|cycles-combi|cycles-own|due: each on a box of its own. Is the latest-charge plan needed, and how hard may it charge?
# Trees: v11.2.0, the head, the head without the plan (off), the head with one rule for how hard a hot-water charge runs (level).
set -uo pipefail
J=$(cd "$(dirname "$0")" && pwd); PART=$1; PY=${2:-python3}; W=$(mktemp -d); O="$J/out"; mkdir -p "$O"; export PYTHONDONTWRITEBYTECODE=1
for t in "main ab7f45c2ad693af71ac60614e56cfc76a5e91581" "head ca2af75a9dacc7068d1746f81383be35eba31db9" "off b1b5665b39f96cc8fcdfcf3981c3bea065384117" "level 92f1b57b1671f4860a41ec7e230a80a2967c2f50"; do
  mkdir -p "$W/${t%% *}"; git archive "${t#* }" custom_components tests | tar x -C "$W/${t%% *}" || exit 1
done
case $PART in
rows) "$PY" -W ignore "$J/rows.py" "$W/main" rows-main S 2 || exit 1  # its other rows are in out/ already, from an earlier box
      for t in head off level; do "$PY" -W ignore "$J/rows.py" "$W/$t" "rows-$t" TIXS 2 || exit 1; done
      { for t in head off level; do "$PY" "$J/abltab.py" "$O" rows-main "rows-$t"; done; for t in off level; do "$PY" "$J/abltab.py" "$O" rows-head "rows-$t"; done; } 2>&1 | tee "$O/rows.txt";;
cycles-combi|cycles-own) K=${PART#cycles-}; SEPV=; [ $K = own ] && SEPV=1
      for t in main head off level; do SEP=$SEPV "$PY" -W ignore "$J/cyc.py" "$W/$t" "$K-$t" 3 || exit 1; done
      { for t in head off level; do "$PY" "$J/cyctab.py" "$O" "$K-main" "$K-$t"; done; for t in off level; do "$PY" "$J/cyctab.py" "$O" "$K-head" "$K-$t"; done; } 2>&1 | tee "$O/cycles-$K.txt";;
due) { for t in main head off level; do "$PY" -W ignore "$J/due.py" "$W/$t" "$t" || exit 1; done; } 2>&1 | tee "$O/due.txt"
     for t in main head off level; do "$PY" -W ignore "$J/cyc.py" "$W/$t" "null-$t" 3 N || exit 1; done
     { for t in head off level; do "$PY" "$J/cyctab.py" "$O" null-main "null-$t"; done; for t in off level; do "$PY" "$J/cyctab.py" "$O" null-head "null-$t"; done; } 2>&1 | tee "$O/null.txt";;
esac
