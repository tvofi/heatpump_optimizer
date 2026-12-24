#!/usr/bin/env bash
# The R12-D0-CONTINUATION-GUARD group's stage per roster commit, collapsed to
# changes. Usage: r12_life.sh <roster ref> (run from the repository root).
P=dev/programme/rosters/wave-r11-groups.json
prev=
for c in $(git log --reverse --format=%H --since=2026-11-28T16:00 "$1" -- "$P"); do
  s=$(git show "${c}:${P}" | python3 -I -c '
import json,sys
d=json.load(sys.stdin)
g=[x for x in d["groups"] if x["group"]=="R12-D0-CONTINUATION-GUARD"]
print(g[0]["resume"]["stage"] if g else "-")')
  if [ "$s" != "$prev" ]; then echo "$s $(git log -1 --format='%h %cI %s' "$c")"; prev=$s; fi
done
