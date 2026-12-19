#!/usr/bin/env bash
# Runs gate/retake.py over the sampled keys in reverse keys.tsv order (db9b59ec first), skipping a key whose
# gates/<key>.json is already on refs/heads/handoff-wip/r11-d3-judge-retake (the other seat runs forward),
# and commits and pushes each result fast-forward before the next.
# Usage: bash dev/audit/rounds/round11/D3/judge-retake/gate/chain.sh <worktree at the baseline>
set -u
TREE=$1
REF=refs/heads/handoff-wip/r11-d3-judge-retake
D=dev/audit/rounds/round11/D3/judge-retake
cd "$(git rev-parse --show-toplevel)"
KEYS="db9b59ec36304943 $(cut -f2 $D/keys.tsv | tac | tr '\n' ' ')"
sync() { git fetch -q origin $REF && git rebase -q FETCH_HEAD; }
for k in $KEYS; do
  sync || { echo "CHAIN sync failed before $k"; exit 2; }
  if [ -e "$D/gates/$k.json" ]; then echo "CHAIN skip $k (on the ref)"; continue; fi
  python3 $D/gate/retake.py --tree "$TREE" run --key "$k" || { echo "CHAIN driver refused $k"; exit 3; }
  git add "$D/gates/$k.json" "$D/gates/$k.log"
  v=$(python3 -c "import json;print(json.load(open('$D/gates/$k.json'))['verdict'])")
  git commit -q -m "audit(r11): D3 judge re-take -- gate $k $v (retake.py, green null)"
  for i in 1 2 3 4; do sync && git push -q origin HEAD:$REF && break; sleep $((i*8)); done
  echo "CHAIN done $k $v $(git rev-parse --short HEAD)"
done
echo "CHAIN finished"
