#!/bin/bash
# rows.sh <tree> <tag> <labels...>: trace the labels one after the other
t=$1; tag=$2; shift 2; cd "$HOME/w/$t" && python3 "$HOME/res/harness/trace_runs.py" "$HOME/res/$tag.json" "$@" > "$HOME/res/$tag.log" 2>&1; touch "$HOME/done-$tag"
