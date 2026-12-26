#!/bin/bash
# bash d12_no_worse/many.sh MAIN "NAME HEAD;NAME HEAD..." [PYTHON]: run.sh for each head against one MAIN whose plans are solved once. ROWS as run.sh.
set -u
J=$(cd "$(dirname "$0")" && pwd); M=$(git rev-parse "$1"); PY=${3:-python3}; K=$J/kept-main; mkdir -p "$K"; echo "$M" > "$K/main.sha"; first=1
tr ";" "\n" <<< "$2" | grep . | while read -r name head; do
  echo "=== $name $head"
  if [ $first = 1 ]; then bash "$J/run.sh" "$head" 0/1 "$PY" "$M" < /dev/null; cp "$J/out-0/main-plans.jsonl.gz" "$K/plans.jsonl.gz"; first=0
  else KEPT=kept-main bash "$J/run.sh" "$head" 0/1 "$PY" "$M" < /dev/null; fi
  echo "=== $name rc $?"; rm -rf "$J/out-$name"; mv "$J/out-0" "$J/out-$name"
done
