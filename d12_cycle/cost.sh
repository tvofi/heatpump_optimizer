#!/bin/bash
# bash d12_cycle/cost.sh HEAD PART/OF [PYTHON] [MAIN]: what the 32 hours around a due disinfection cycle cost on HEAD and on MAIN in the
# four houses of missed.json, or in HOUSES=all.json (the 96 of houses.json with days of weather), one number per house (cost.py). OF must divide the number of houses.
# FIRST a short trial (4 hours, both trees, one house): the box goes on only if every life prices without an error and each tree's own life,
# walked in one go, stays within 0.1 K of the store it was lived with. Otherwise it ends with TRIAL FAILED, the reason, and exit 1.
# out-cost-PART holds trial.jsonl, main.jsonl and head.jsonl (every life), priced.jsonl (each on both trees' plants) and table.txt.
set -u
H=$1; PART=${2%/*}; OF=${2#*/}; PY=${3:-python3}; MAIN=${4:-88b4b39842505cf7c2b084d1c38ee3a5de9623ee}
J=$(cd "$(dirname "$0")" && pwd); W=$(mktemp -d); OUT=$J/out-cost-$PART; mkdir -p "$OUT"; N=${CORES:-$(nproc)}
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
echo "cores $N $(uname -m) head $H main $MAIN part $PART of $OF"
for t in "main $MAIN" "head $H"; do
  name=${t%% *}; mkdir -p "$W/$name"; git archive "${t#* }" custom_components tests | tar x -C "$W/$name" || exit 1
done

for name in main head; do PLANS=8 "$PY" -W ignore "$J/cost.py" live "$name" "$W/$name" "$J/${HOUSES:-missed.json}" "$W/t-$name.jsonl" "$PART/100000" & done; wait
for name in main head; do PLANS=8 "$PY" -W ignore "$J/cost.py" price "$name" "$W/$name" "$J/${HOUSES:-missed.json}" "$W/t-on-$name.jsonl" "$W/t-main.jsonl" "$W/t-head.jsonl" & done; wait
cat "$W"/t-on-*.jsonl > "$OUT/trial.jsonl"
"$PY" - "$OUT/trial.jsonl" <<'E' || { cat "$OUT/trial.jsonl"; rm -rf "$W"; exit 1; }
import json, sys
rows = [json.loads(line) for line in open(sys.argv[1])]
bad = [f"{r['by']} on {r['plant']}: {r['error']}" for r in rows if "error" in r]
bad += [f"{r['by']}: its own plant walks {r['apart']} K from its lived store" for r in rows if "error" not in r and r["by"] == r["plant"] and r["apart"] > 0.1]
if sorted((r["plant"], r["by"]) for r in rows) != [("head", "head"), ("head", "main"), ("main", "head"), ("main", "main")]:
    bad.append(f"want four priced lives, got {len(rows)}")
print("TRIAL FAILED: " + "; ".join(bad) if bad else "TRIAL CLEAN: " + ", ".join(f"{r['by']} on {r['plant']} {r['number']} ({r['apart']} K)" for r in rows))
sys.exit(1 if bad else 0)
E
echo "trial done, $SECONDS s"

for name in main head; do
  for k in $(seq 0 $((N - 1))); do "$PY" -W ignore "$J/cost.py" live "$name" "$W/$name" "$J/${HOUSES:-missed.json}" "$W/$name.$k.jsonl" "$((PART + OF * k))/$((OF * N))" & done; wait
  cat "$W/$name".*.jsonl > "$OUT/$name.jsonl"; echo "$name lived: $(wc -l < "$OUT/$name.jsonl") lives, $SECONDS s"
done
for name in main head; do "$PY" -W ignore "$J/cost.py" price "$name" "$W/$name" "$J/${HOUSES:-missed.json}" "$W/on-$name.jsonl" "$OUT/main.jsonl" "$OUT/head.jsonl" & done; wait
cat "$W"/on-*.jsonl > "$OUT/priced.jsonl"; echo "priced: $(wc -l < "$OUT/priced.jsonl") lines, $SECONDS s"
"$PY" "$J/cost.py" table "$J/${HOUSES:-missed.json}" "$PART/$OF" "$OUT/priced.jsonl" | tee "$OUT/table.txt"; T=${PIPESTATUS[0]}
rm -rf "$W"; exit "$T"
