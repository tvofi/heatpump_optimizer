#!/bin/bash
# join.sh: merge the pinned heads (log/heads.tsv) in order (log/order.txt) into the throwaway worktree. Same-place insertions
# keep both sides (resolve.py); anything else stops the run for a hand resolution, after which the run is started again.
set -u; F=$F; W=$F/wt; cd $W; H=$F/log/heads.tsv; PY=python3
export GIT_AUTHOR_NAME=hpo-fixer GIT_COMMITTER_NAME=hpo-fixer GIT_AUTHOR_EMAIL=70032254+tvofi@users.noreply.github.com GIT_COMMITTER_EMAIL=70032254+tvofi@users.noreply.github.com
rm -f $F/out/STOP $F/out/JOINED
git rev-parse -q --verify MERGE_HEAD > /dev/null && { echo "a merge is open: finish it first"; echo open > $F/out/STOP; exit 1; }
while read g; do
  s=$(awk -F'\t' -v g="$g" '$1==g{print $3}' $H)
  git merge-base --is-ancestor $s HEAD && { echo "HAVE $g"; continue; }
  echo "MERGE $g ${s:0:11} $(date -u +%T)"
  if git -c merge.conflictstyle=zdiff3 merge --no-ff --no-edit -m "trial join: $g at ${s:0:11}" $s > $F/out/merge-$g.log 2>&1; then echo "CLEAN $g"; continue; fi
  u=$(git diff --name-only --diff-filter=U)
  [ -n "$u" ] || { echo "FAILED $g"; tail -5 $F/out/merge-$g.log; echo "$g" > $F/out/STOP; exit 1; }
  echo "CONFLICT $g: $(echo $u)"
  $PY $F/log/resolve.py $g $u >> $F/out/resolutions.txt 2>&1
  left=$(for f in $u; do [ -f "$f" ] || { echo "$f"; continue; }; grep -l -E '^(<<<<<<<|>>>>>>>) ' "$f"; done)
  dd=$(git ls-files -u | awk '{n[$4]++} END{for(f in n) if(n[f]<2) print f}')
  if [ -z "$left$dd" ]; then git add -- $u && git commit -q --no-edit && echo "AUTO $g"; else echo "STOP $g: $(echo $left $dd)"; echo "$g" > $F/out/STOP; exit 1; fi
done < $F/log/order.txt
echo "JOINED $(git rev-parse HEAD)"; touch $F/out/JOINED
