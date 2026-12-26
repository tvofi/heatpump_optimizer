#!/bin/bash
# jobs.sh OUT JOBS: lives of "TREE HOUSE ARM START SEED SET OVER"; trees t/main and t/r3f beside this file
J=$(cd "$(dirname "$0")" && pwd); export J OUT=$J/$1; : > "$OUT.err"; : > "$OUT.jsonl"; : > "$OUT.settings"; export HOURS=${HOURS:-36} WARM=${WARM:-48} PYTHONDONTWRITEBYTECODE=1
one() { h=$(mktemp); o=$(mktemp); python3 -c 'import json,sys; json.dump(json.load(open(sys.argv[1]))[int(sys.argv[2])], open(sys.argv[3],"w"))' "$J/houses.json" "$2" "$h"
 EVERY=${8:-30} SIDE=$1 SPIKE_SET=$6 SPIKE_OVER=${7:-0} PYTHONPATH=$J/t/$1/tests/hastub python3 -W ignore "$J/live.py" "$J/t/$1" "$h" "$o" "$3" "$4" "$5" >"$o.out" 2>>"$OUT.err" && cat "$o" >> "$OUT.jsonl" || echo "FAILED $*" >> "$OUT.err"
 grep "^SETTINGS" "$o.out" | sed "s/^/$1 $2 $3 $4 $5: /" >> "$OUT.settings"; rm -f "$h" "$o" "$o.out"; }
export -f one; xargs -L 1 -P 4 bash -c 'one "$@"' _ < "$2"; echo "$(wc -l < "$OUT.jsonl") lives of $(wc -l < "$2")"
