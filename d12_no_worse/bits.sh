#!/bin/bash
# bash d12_no_worse/bits.sh HEAD BEFORE [PYTHON]: are HEAD's plans BEFORE's plans, in every published figure, in the houses of bits.json (none heats
# a combi store)? Every field solve.py run prints but the processor time, two price variants of each row and more; figures are kept to 7 decimals.
# out-bits/bits.txt ends with SAME or DIFFERENT and names each differing row and field. CONTROL: bits-control.json, combi rows that must differ.
set -u
SET=${SET:-bits}; if [ "$SET" = bits ]; then CONTROL=bits-control; else CONTROL=; fi  # SET=again: the rows of again.json, no control
H=$1; B=$2; PY=${3:-python3}; J=$(cd "$(dirname "$0")" && pwd); W=$(mktemp -d); OUT=$J/out-bits; mkdir -p "$OUT"; N=${CORES:-$(nproc)}
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for t in "before $B" "head $H"; do
  name=${t%% *}; mkdir -p "$W/$name"; git archive "${t#* }" custom_components tests | tar x -C "$W/$name" || exit 1
  for set in $SET $CONTROL; do
    for k in $(seq 0 $((N - 1))); do "$PY" "$J/solve.py" run "$W/$name" "$J/$set.json" "$W/$name-$set.$k.jsonl" "$k/$N" & done; wait
  done
  echo "$name solved, $SECONDS s"
done
ROWS_AT="$J" "$PY" - "$W" "$SET" $CONTROL <<'E' | tee "$OUT/bits.txt"
import glob, json, os, sys
def read(name, part):
    return {(d["set"], d["row"], d["variant"]): {k: v for k, v in d.items() if k != "cpu"} for p in glob.glob(f"{sys.argv[1]}/{name}-{part}.[0-9]*.jsonl") for d in map(json.loads, open(p))}
verdict = {}
for part in sys.argv[2:]:
    a, b = read("before", part), read("head", part)
    diff = {k: [f for f in a[k] if a[k][f] != b.get(k, {}).get(f)] for k in a if a[k] != b.get(k)}
    errors = sum("error" in d for d in (*a.values(), *b.values()))
    print(part, "solves", len(a), len(b), "errors", errors, "differ", len(diff))
    for k, f in sorted(diff.items())[:20]:
        print("  ", *k, f)
    verdict[part] = len(diff), errors, len(a) == len(b) == 4 * len(json.load(open(f"{os.environ['ROWS_AT']}/{part}.json")))  # every row that was given, four prices
ok = verdict[sys.argv[2]] == (0, 0, True)
if len(sys.argv) > 3:
    print("CONTROL", "SEES A CHANGE" if verdict[sys.argv[3]][0] else "SEES NOTHING, so the check above proves little")
print("SAME" if ok else "DIFFERENT")
E
rm -rf "$W"
