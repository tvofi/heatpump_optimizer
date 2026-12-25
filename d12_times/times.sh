#!/bin/bash
# bash d12_times/times.sh HEAD [PYTHON] [MAIN] [BEFORE] [ROUNDS] [K/N]: the work of a combi house's solve on main, on the head before the
# user's store limit, on the head whose repair runs every round, and on HEAD; one house at a time, so that the seconds compare. out/ holds one file per tree and table.txt.
set -u
H=$1; PY=${2:-python3}; MAIN=${3:-0e6d4a5b}; BEFORE=${4:-6664c6cbdda3778e01beb44e56353c5b0ec9466f}; ROUNDS=${5:-ff48499e211bcdceb74b88ad853ea7b642af016c}; PART=${6:-0/1}
J=$(cd "$(dirname "$0")" && pwd); W=$(mktemp -d); mkdir -p "$J/out"; export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for t in "main $MAIN" "before $BEFORE" "rounds $ROUNDS" "head $H"; do
  name=${t%% *}; mkdir -p "$W/$name"; git archive "${t#* }" custom_components tests | tar x -C "$W/$name" || exit 1
  "$PY" -W ignore "$J/times.py" "$W/$name" "$J/out/$name.jsonl" "$PART" || exit 1
  echo "$name $(git rev-parse "${t#* }") done, $SECONDS s"
done
grep -m1 'model name' /proc/cpuinfo 2>/dev/null
"$PY" - "$J/out" <<'EOF' | tee "$J/out/table.txt"
import json
import sys
T = {n: [json.loads(x) for x in open(f"{sys.argv[1]}/{n}.jsonl")] for n in ("main", "before", "rounds", "head")}
KEYS = ("rows", "walks", "builds")
print("rows = plans the space search evaluated. limit zones air | " + " | ".join(f"{k}: main, before, rounds, head" for k in KEYS) + " | seconds | objective | missed hot water, priced | store top | times main, plans evaluated")
for m, b, e, h in zip(*T.values()):
    three = (m, b, e, h)
    line = f"{h['limit']:.0f} {h['zones']} {h['air']:+.0f} | "
    if any("error" in x for x in three):
        print(line + "; ".join(x.get("error", "solved") for x in three))
        continue
    show = lambda k: ", ".join(str(x[k]) for x in three)
    print(line + " | ".join(show(k) for k in KEYS) + f" | {show('cpu')} | {show('objective')} | {show('miss')} | {show('top')} | {h['rows'] / max(m['rows'], 1):.1f}"
          + (" | plan as before" if h["plan"] == b["plan"] else "") + (" | plan as rounds" if h["plan"] == e["plan"] else " | PLAN NOT AS ROUNDS"))
for n, rows in T.items():
    ok = [r for r in rows if "error" not in r]
    print(n, "houses", len(ok), {k: [sum(r[k] for r in ok), max(r[k] for r in ok)] for k in (*KEYS, "cpu") if ok}, "(sum, most)")
EOF
 rm -rf "$W"
