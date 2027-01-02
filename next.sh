#!/bin/bash
# next.sh [seconds] [lines]: close the open merge if every conflict is resolved, start join.sh again, wait for its next stop, show it
F=$F; cd $F/wt; PY=python3
export GIT_AUTHOR_NAME=hpo-fixer GIT_COMMITTER_NAME=hpo-fixer GIT_AUTHOR_EMAIL=70032254+tvofi@users.noreply.github.com GIT_COMMITTER_EMAIL=70032254+tvofi@users.noreply.github.com
if git rev-parse -q --verify MERGE_HEAD > /dev/null; then
  u=$(git diff --name-only --diff-filter=U); left=$(for f in $u; do grep -l -E '^(<<<<<<<|>>>>>>>) ' "$f"; done)
  [ -z "$left" ] || { echo "still open: $left"; exit 1; }
  for f in $u; do case $f in *.py) $PY -c "import sys; compile(open(sys.argv[1]).read(), sys.argv[1], 'exec')" $f || exit 1;; *.json) $PY -c "import json,sys; json.load(open(sys.argv[1]))" $f || exit 1;; esac; done
  git add -- $u && git commit -q --no-edit && echo "HAND-CLOSED $(git log --format=%s -1)"
fi
n=$(wc -l < $F/out/resolutions.txt); rm -f $F/out/STOP $F/out/JOINED
nohup $F/log/join.sh >> $F/out/join.log 2>&1 &
for i in $(seq 1 ${1:-150}); do [ -e $F/out/STOP ] || [ -e $F/out/JOINED ] && break; sleep 1; done
tail -n 12 $F/out/join.log; echo "--- new resolution lines"; tail -n +$((n + 1)) $F/out/resolutions.txt | cut -c1-330
[ -e $F/out/STOP ] && { echo "--- open"; $PY $F/log/show.py 3 $(git diff --name-only --diff-filter=U) | head -${2:-260}; }
date -u +%T
