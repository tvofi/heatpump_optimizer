#!/bin/bash
# Inputs of own_gate.py and own_verdict.py. Run: bash fetch_inputs.sh <workdir holding refs.txt and prs/> <origin url>
# refs: commit objects (no trees) of every evidence ref family; main/: check runs of each window merge commit on main.
W=$1; U=$2; export W
(
 [ -d $W/ev.git ] || { git init -q --bare $W/ev.git; git -C $W/ev.git remote add origin "$U"; git -C $W/ev.git config remote.origin.promisor true; git -C $W/ev.git config remote.origin.partialclonefilter tree:0; }
 grep -E 'refs/(heads|tags)/' $W/refs.txt | cut -f2 | grep -E '/(probe|ciproxy|review|verdict|handoff|handoff-wip|r[0-9]+pre|proof|fix|batch|prework|study|inbox|wip-sync)([-/]|$)' | grep -v '\^{}' > $W/evrefs.txt
 split -l 1500 $W/evrefs.txt $W/evchunk.
 for c in $W/evchunk.*; do sed 's#^\(.*\)$#+\1:\1#' $c | git -C $W/ev.git fetch -q --no-tags --depth=1 --filter=tree:0 --stdin origin || echo "FETCH-FAIL $c"; done
 echo "refs $(git -C $W/ev.git for-each-ref | wc -l) of $(wc -l < $W/evrefs.txt)"
) &
python3 -c "
import json,glob,os
for f in glob.glob(os.environ['W']+'/prs/*.json'): print(json.load(open(f))['pr']['merge_commit_sha'])" | sort -u |
 xargs -P 6 -I{} sh -c '[ -s $W/main/{}.json ] || gh api "repos/tvofi/heatpump_optimizer/commits/{}/check-runs?per_page=100&filter=all" --jq "[.check_runs[]|{name,conclusion,status,started_at,completed_at}]" > $W/main/{}.json || echo MAIN-FAIL {}'
wait; echo "main $(find $W/main -size +3c | wc -l)"
