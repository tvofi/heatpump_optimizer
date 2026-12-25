#!/bin/bash
# bash d12_cycle/guarded.sh HEAD MAIN OTHER [PYTHON]: six houses lived with each tree's own guard in the loop (guarded.py), one process per core.
# OTHER is a third tree on its own, for the four rows whose limit is under the tap's need. out-guarded/table.txt ends with COMPLETE when all lives are in: 26, or LIVES="SIDE DUE_IN CYCLE HOURS ROW;..." in their place.
set -u
J=$(cd "$(dirname "$0")" && pwd); PY=${4:-python3}; W=$(mktemp -d); OUT=$J/out-guarded; mkdir -p "$OUT"; N=${CORES:-$(nproc)}
rm -f "$OUT"/*; touch "$OUT/err.txt"
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for t in "head $1" "main $2" "other $3"; do
  mkdir -p "$W/${t%% *}"; git archive "${t#* }" custom_components tests | tar x -C "$W/${t%% *}" || exit 1
done
one() { # SIDE DUE_IN CYCLE HOURS ROW
  DUE_IN=$2 CYCLE=$3 PYTHONPATH="$W/$1/tests/hastub" "$PY" -W ignore "$J/guarded.py" "$1" "$W/$1" "$J/guarded.json" "$W/$1-$2-$3-$5.jsonl" "$4" "#$5 " \
    > /dev/null 2>> "$OUT/err.txt" || echo "FAILED $*" >> "$OUT/err.txt"
}
export -f one; export J W OUT PY
for s in head main; do
  echo "$s 8 on 48 cold"; echo "$s 28 on 60 cold"; echo "$s 28 on 60 413"; echo "$s 8 on 48 853"
done > "$W/lives"
for s in head main other; do
  for r in 413 165 301 53; do echo "$s 8 on 48 $r"; done
  for r in 413 301; do echo "$s 8 off 48 $r"; done
done >> "$W/lives"
[ -z "${LIVES:-}" ] || tr ";" "\n" <<< "$LIVES" > "$W/lives"; WANT=$(grep -c . "$W/lives"); export WANT
xargs -L 1 -P "$N" bash -c 'one "$@"' _ < "$W/lives"
cat "$W"/*.jsonl > "$OUT/all.jsonl"; rm -rf "$W"
"$PY" "$J/guarded_table.py" "$OUT/all.jsonl" | tee "$OUT/table.txt"
grep -q ": COMPLETE" "$OUT/table.txt"
