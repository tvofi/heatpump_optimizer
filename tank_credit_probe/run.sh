#!/bin/bash
# bash tank_credit_probe/run.sh HEAD [PYTHON] -- the group's standing set: 20 cells and 31 combi houses on four trees side by side, one per
# core: base 00adb22c (the time bar), before (batch D without the work limit), head, and proof (head with nothing reused and every tank
# walk run to the end, which must buy and plan the same). Then the cells twice more for the time. Seconds, builds, steps, evaluations.
H=$1; PY=${2:-python3}; J=$(cd "$(dirname "$0")" && pwd); W=$(mktemp -d); mkdir -p "$W/out"; export PYTHONDONTWRITEBYTECODE=1
for t in "base 00adb22ce8" "before 72bbd506fb82a6de13ddf0c3c8f19e3e35a40bc1" "head $H"; do
  set -- $t; mkdir -p "$W/$1"; git archive "$2" custom_components tests | tar x -C "$W/$1" || exit 1
done
nproc; uname -m; grep -m1 'model name' /proc/cpuinfo
"$PY" "$J/count.py" "$W/head" all "$W/out/proof.1.jsonl" full &
for t in base before head; do "$PY" "$J/count.py" "$W/$t" all "$W/out/$t.1.jsonl" & done; wait
for r in 2 3; do for t in base before head; do "$PY" "$J/count.py" "$W/$t" cells "$W/out/$t.$r.jsonl" & done; wait; done
"$PY" "$J/compare.py" "$W/out"; rc=$?
"$PY" -c 'import json,sys; r=[json.loads(l) for l in open(sys.argv[1])]; print("head, clock seconds, longest first:", ", ".join("%s %d %.1f (cpu %.1f)" % (d["set"], d["i"], d["wall"], d["cpu"]) for d in sorted(r, key=lambda d: -d["wall"])[:12]))' "$W/out/head.1.jsonl"
exit $rc
