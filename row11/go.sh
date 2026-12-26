#!/bin/bash
# bash row11/go.sh [PYTHON]: matrix row 11, eight price draws, five trees
set -u
J=$(cd "$(dirname "$0")" && pwd); PY=${1:-python3}; W=$(mktemp -d); mkdir -p "$J/out"; export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; grep -m1 'model name' /proc/cpuinfo
one() { mkdir -p "$W/$1"; git archive "$2" custom_components tests | tar x -C "$W/$1" || exit 1; (cd "$J" && KEYS="row 11" "$PY" -W ignore part.py "$W/$1" "$1" X 8 > "$W/$1.txt" 2>&1); echo "$1 rc $?"; }
one v11.2.0 ab7f45c2ad693af71ac60614e56cfc76a5e91581 & one before c952c444326b355e0e8d3c8029b8d69978c029e3 & one nzone 8c4cc0581d0bd9021b9b268486b02cac3d4bedee & one after 7d56e142ed1eede075662b3d722d5e32974c5243 & wait
one joinb 24cfe160e6850aa6213e76ff8e1c03743f873e92
"$PY" - "$J/out" <<'E' | tee "$J/table.txt"
import json, sys
for t in ("v11.2.0", "before", "nzone", "after", "joinb"):
    for l in open(f"{sys.argv[1]}/{t}.jsonl"):
        r = json.loads(l)
        print(t, r["v"], "under", r["under"], "over", r["over"], "missed", r["missed"], "bill", r["bill"], "price", r["price"], r["plan"])
E
