#!/bin/bash
# bash cycle_probe/cycle.sh HEAD [PYTHON] [MAIN] [BEFORE] -- a disinfection cycle that is due, planned again every half hour, in 24 houses: combi stores with
# limits of 50, 55, 60 and 70 C, separate tanks at 50 and 55, one and two zones, -8 and +6 C. Main, batch D before the repair, and HEAD, one process a core.
H=$1; PY=${2:-python3}; MAIN=${3:-0e6d4a5b3dc46736cc1c44fd2aa97953acb7012c}; BEFORE=${4:-58c359c2c7e6d084a8fdeeeca18c93850b226031}
J=$(cd "$(dirname "$0")" && pwd); W=$(mktemp -d); mkdir -p "$W/out"; export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
unpack() { mkdir -p "$W/$1"; git archive "$2" custom_components tests | tar x -C "$W/$1"; }
export TREES=${TREES:-main head}
unpack main "$MAIN" && unpack before "$BEFORE" && unpack head "$H" || exit 1
C=$(nproc 2>/dev/null || echo 2)
for t in $TREES; do for k in $(seq 0 23); do echo "$t $k"; done; done | xargs -P "$C" -L 1 bash -c 'PART=$4/24 "$0" -W ignore "$1/cycle_check.py" "$2/$3" > "$2/out/$3.$4" 2>&1' "$PY" "$J" "$W"
"$PY" - "$W/out" <<'EOF'
import json, os, sys
trees = os.environ["TREES"].split()
rows = {}
for t in trees:
    for k in range(24):
        for line in open(f"{sys.argv[1]}/{t}.{k}"):
            if line.startswith("{"):
                d = json.loads(line); rows.setdefault(d["house"], {})[t] = d
            elif not line.startswith("CYCLE"):
                print(t, k, line.rstrip()[:200])
print(f"house | completed (hold of 20 minutes at 59.5 C) after h: {', '.join(trees)} | 59 C first read after h | longest hold, minutes | hottest | plans made")
bad = 0
for name, r in rows.items():
    show = lambda key: ", ".join(str(r[t][key]) if t in r else "missing" for t in trees)
    m, h = r.get("main", {}).get("hold_full_after_h"), r.get("head", {}).get("hold_full_after_h")
    verdict = "NOT COMPLETED" if h is None else "later than main" if m is not None and h > m else "ok"
    bad += verdict != "ok"
    print(f"{name} | {show('hold_full_after_h')} | {show('read_59_after_h')} | {show('longest_hold_min')} | {show('hottest')} | {show('plans')} | {verdict}")
print("CYCLE TABLE END houses", len(rows), "complete rows", sum(len(r) == len(trees) for r in rows.values()), "not ok", bad)
EOF
