#!/bin/bash
# queue.sh <list> <out folder> <tree>: every line of the list as one loop.py run, four at a time
export T=$3 O=$2 H=$(dirname "$(readlink -f "$0")"); mkdir -p "$O"
one(){ IFS='|' read -r n r a c <<< "$1"; cd "$T"; RULE=$r PYTHONPATH=tests:tests/hastub python3 "$H/loop.py" $a "$c" > "$O/$n" 2>&1; echo "$n $(grep -h ^CASE "$O/$n" | sed 's/.*| //')"; }
export -f one
xargs -d '\n' -P "${P:-4}" -I{} bash -c 'one "$1"' _ {} < "$1"
