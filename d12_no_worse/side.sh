#!/bin/bash
# bash d12_no_worse/side.sh TREE PART/OF [PYTHON]: one tree's side alone, everything kept: the rows of again.json four times with every plan, and the cycle houses of d12_cycle with every half-hourly plan. d12_no_worse/out-side-PART holds plans.jsonl.gz, main.sha,
# cycle.jsonl.gz and side.txt. A later head is compared with these without solving this tree again.
set -u
T=$(git rev-parse "$1"); PART=${2%/*}; OF=${2#*/}; PY=${3:-python3}; ROWS=${ROWS:-again.json}
J=$(cd "$(dirname "$0")" && pwd); W=$(mktemp -d); OUT=$J/out-side-$PART; mkdir -p "$W/tree" "$W/out" "$OUT"; N=${CORES:-$(nproc)}
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
echo "$T" > "$OUT/main.sha"; git archive "$T" custom_components tests | tar x -C "$W/tree" || exit 1
{
echo "cores $N $(uname -m) tree $T part $PART of $OF"
for k in $(seq 0 $((N - 1))); do "$PY" -W ignore "$J/solve.py" run "$W/tree" "$J/$ROWS" "$W/out/main.$k.jsonl" "$((PART + OF * k))/$((OF * N))" & done; wait
cat "$W"/out/main.?.jsonl "$W"/out/main.??.jsonl 2>/dev/null | gzip -9 > "$OUT/plans.jsonl.gz"; echo "plans kept: $(zcat < "$OUT/plans.jsonl.gz" | wc -l), $SECONDS s"
bash "$J/../d12_cycle/cycle.sh" "$T" "$PART/$OF" "$PY" none
gzip -9 < "$J/../d12_cycle/out-$PART/head.jsonl" > "$OUT/cycle.jsonl.gz"
"$PY" - "$OUT" "$J/$ROWS" "$J/../d12_cycle/houses.json" "$PART" "$OF" <<'E'
import gzip, json, sys
out, rows, houses, part, of = *sys.argv[1:4], int(sys.argv[4]), int(sys.argv[5])
read = lambda n: [json.loads(x) for x in gzip.open(f"{out}/{n}.jsonl.gz", "rt")]
plans, cycle = read("plans"), read("cycle")
want, homes = len(json.load(open(rows))[part::of]), len([0 for r in json.load(open(houses)) for _ in range(4 if 'out' in r[2] else 1)][part::of])
bad = [(d["set"], d["row"], d["variant"], d.get("error") or d["status"]) for d in plans if "error" in d or d["status"].startswith("failed")]
over = {}
for d in plans:
    over.setdefault(f"{d['set']} {d['row']}", []).append(d.get("beyond", 0.0))
print("ROWS", len(over), "of", want, "| plans", len(plans), "of", 4 * want, "| failed", bad[:5])
print("PLANNED OVER THE PUMP'S MAXIMUM, kWh, least and most of the four:", {k[:60]: [round(min(v), 2), round(max(v), 2)] for k, v in sorted(over.items()) if max(v) > 0.05})
held = [d for d in cycle if d.get("held_at_h") is not None]
print("CYCLE HOUSES", len(cycle), "of", homes, "| completed", len(held), "| failed", [d["error"] for d in cycle if "error" in d][:3])
for d in cycle:
    if d.get("held_at_h") is None or d.get("over_the_pump_kwh"):
        print("  ", d["row"], "|", d.get("error") or f"held at {d['held_at_h']} h, top {d['top']}, lived plans asked for {d['over_the_pump_kwh']} kWh over the pump's maximum")
print("COMPLETE" if len(plans) == 4 * want and len(cycle) == homes and not bad else "NOT COMPLETE")
E
} 2>&1 | tee "$OUT/side.txt"
rm -rf "$W"
