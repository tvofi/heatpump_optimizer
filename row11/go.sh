#!/bin/bash
# bash row11/go.sh [PYTHON]: matrix row 11, eight price draws, on batch D's members one after another, oldest first
set -u
J=$(cd "$(dirname "$0")" && pwd); export J PY=${1:-python3} W=$(mktemp -d); mkdir -p "$J/out"; export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; grep -m1 'model name' /proc/cpuinfo
one() { mkdir -p "$W/$1"; git archive "$1" custom_components tests | tar x -C "$W/$1" || exit 1; (cd "$J" && KEYS="row 11" "$PY" -W ignore part.py "$W/$1" "${1:0:8}" X 8 > "$W/$1.txt" 2>&1); echo "${1:0:8} rc $?"; }
export -f one
xargs -P 4 -n 1 bash -c 'one "$0"' < "$J/members.txt"
"$PY" - "$J" <<'E' | tee "$J/table.txt"
import json, sys
J = sys.argv[1]
for m in open(J + "/members.txt").read().split():
    try: R = [json.loads(l) for l in open(f"{J}/out/{m[:8]}.jsonl")]
    except OSError: print(m[:8], "no result"); continue
    print(m[:8], "under", [r["under"] for r in R], "price", [r["price"] for r in R], "bill", [r["bill"] for r in R])
E
