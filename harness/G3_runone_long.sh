#!/bin/bash
# usage: G3_runone.sh <outdir> <cmd...>  -- runs one self-test with 120s timeout, records rc/time
out=$1; shift
name=$(echo "$*" | grep -oE 'seat/[^ ]+' | head -1 | sed 's|seat/||;s|/|_|g')
s=$(date +%s)
timeout -k 5 900 "$@" > "$out/$name.log" 2>&1 </dev/null
rc=$?
echo "$name	rc=$rc	t=$(( $(date +%s)-s ))s" > "$out/$name.rc"
