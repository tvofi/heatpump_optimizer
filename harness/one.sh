#!/bin/bash
# one.sh OUT TREE HOUSE DAY PRICE SEED: one life; a finished one is not run again
O=$1; shift; K=$(echo "$*" | tr ' +' '_p'); grep -qxF "$K" "$HOME/h/skip.txt" 2>/dev/null && exit 0; [ -s "$HOME/h/$O/$K.json" ] && exit 0; mkdir -p "$HOME/h/$O"
PYTHONPATH=$HOME/wt/$1/tests/hastub PYTHONDONTWRITEBYTECODE=1 python3 -W ignore "$HOME/h/life.py" "$HOME/wt/$1" "${@:2}" > "$HOME/h/$O/$K.tmp" 2> "$HOME/h/$O/$K.err" && mv "$HOME/h/$O/$K.tmp" "$HOME/h/$O/$K.json" && { rm -f "$HOME/h/$O/$K.err"; echo "ok $K $(date -u +%T)"; } || echo "FAILED $K"
