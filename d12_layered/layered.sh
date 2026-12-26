#!/bin/bash
# bash d12_layered/layered.sh "SIDE COMMIT;SIDE COMMIT..." [PYTHON]: the houses of synthetic.json with a layered store, lived two days under each tree's plans (live.py), one process per core.
# ARMS (each house's own; an arm ending in +kind lets a refused hot-water step heat the rooms' water), STARTS (0 6 12 18), NULLS (0: the starts lived again with moved prices), HOUSES (0 1 2 3 of 14), HOURS (48) as environment. out-layered/table.txt ends with COMPLETE when every life is in.
set -u
J=$(cd "$(dirname "$0")" && pwd); PY=${2:-python3}; W=$(mktemp -d); OUT=$J/out-layered; mkdir -p "$OUT"; N=${CORES:-$(nproc)}
rm -f "$OUT"/*; touch "$OUT/err.txt"
export PYTHONDONTWRITEBYTECODE=1
tr ";" "\n" <<< "$1" | grep . > "$W/sides"
while read -r side commit; do mkdir -p "$W/$side"; git archive "$commit" custom_components tests | tar x -C "$W/$side" || exit 1; done < "$W/sides"
one() { # SIDE HOUSE ARM START SEED
  "$PY" -c 'import json,sys; json.dump(json.load(open(sys.argv[1]))[int(sys.argv[2])], open(sys.argv[3],"w"))' "$J/synthetic.json" "$2" "$W/$1-$2-$3-$4-$5.house"
  case $3 in *+kind) export KIND=1;; *) unset KIND;; esac
  local L=live.py O=$W/$1-$2-$4-$5.out; case $1 in *-lateoff) L=live_late.py; export LATE=no;; *-scored) L=live_score.py; O=$OUT/score-$2-$4-$5.txt;; esac
  SIDE=$1 PYTHONPATH="$W/$1/tests/hastub" "$PY" -W ignore "$J/$L" "$W/$1" "$W/$1-$2-$3-$4-$5.house" "$W/$1-$2-$3-$4-$5.jsonl" "${3%+kind}" "$4" "$5" > "$O" 2>> "$OUT/err.txt" || echo "FAILED $*" >> "$OUT/err.txt"
}
export -f one; export J W OUT PY
while read -r side commit; do
  for h in ${HOUSES:-0 1 2 3}; do for a in ${ARMS:-$("$PY" -c "import json,sys; print(json.load(open(sys.argv[1]))[int(sys.argv[2])]['arms'])" "$J/synthetic.json" "$h")}; do for s in ${STARTS:-0 6 12 18}; do echo "$side $h $a $s 0"; done; for s in ${NULLS:-0}; do [ "$s" = none ] || echo "$side $h $a $s 1"; done; done; done
done < "$W/sides" > "$W/lives"
WANT=$(grep -c . "$W/lives"); export WANT
xargs -L 1 -P "$N" bash -c 'one "$@"' _ < "$W/lives"
cat "$W"/*.out 2>/dev/null | grep "^SETTINGS\|^START" | sort | uniq -c > "$OUT/settings.txt"; cat "$W"/*.jsonl > "$OUT/all.jsonl"; rm -rf "$W"
"$PY" "$J/table.py" "$OUT/all.jsonl" | tee "$OUT/table.txt"
grep -q ": COMPLETE" "$OUT/table.txt"
