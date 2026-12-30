#!/bin/bash
# sweep.sh <name> "<tree:variant ...>": every row of the stress sweep, one process per variant and row, four side by side; counts only
name=$1; export OUT="$HOME/res/$name"; mkdir -p "$OUT"; cd "$HOME/w/new"
python3 - 2>/dev/null <<'P' | sed -n 's/^LABEL //p' > "$OUT/labels"
import sys,os; sys.path[:0]=[os.path.abspath(p) for p in ("tests","tests/hastub","custom_components")]
import stress as S
for c in S.sweep_combinations(): print("LABEL",c["label"])
P
one() { t=${1%%:*}; v=${1##*:}; cd "$HOME/w/$t"; f=$(printf %s "$2" | tr '/ ' '__')
  VARIANT=$v python3 "$HOME/res/harness/trace_runs.py" "$OUT/$v--$f.json" "$2" > "$OUT/$v--$f.log" 2>&1; { printf '%s ' "$v"; grep ' obj ' "$OUT/$v--$f.log" || echo "FAILED $2"; } >> "$OUT/lines"; }
export -f one
while read -r l; do for tv in $2; do printf '%s\0%s\0' "$tv" "$l"; done; done < "$OUT/labels" | xargs -0 -P 4 -n 2 bash -c 'one "$0" "$1"'
touch "$HOME/done-$name"
