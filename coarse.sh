#!/bin/bash
# coarse.sh: from the hand-joined head, merge the heads that are left by rule alone; what no rule resolves takes the incoming side, unread.
# For counting (budgets, imports, which files clash), never for reading: out/coarse.txt says where it guessed.
set -u; F=$F; W=$F/wt2; H=$F/log/heads.tsv; PY=python3
export GIT_AUTHOR_NAME=hpo-fixer GIT_COMMITTER_NAME=hpo-fixer GIT_AUTHOR_EMAIL=70032254+tvofi@users.noreply.github.com GIT_COMMITTER_EMAIL=70032254+tvofi@users.noreply.github.com
cd $REPO; [ -d $W ] || git worktree add -q --detach $W $(cat $F/out/J15); cd $W; git merge --abort 2>/dev/null; git reset -q --hard $(cat $F/out/J15); : > $F/out/coarse.txt
while read g; do
  s=$(awk -F'\t' -v g="$g" '$1==g{print $3}' $H); git merge-base --is-ancestor $s HEAD && continue
  if git -c merge.conflictstyle=zdiff3 merge --no-ff --no-edit -m "coarse trial join: $g at ${s:0:11}" $s > $F/out/coarse-merge-$g.log 2>&1; then echo "CLEAN $g"; continue; fi
  u=$(git diff --name-only --diff-filter=U); echo "CONFLICT $g: $(echo $u)"
  for f in $u; do
    if [ -f "$f" ] && grep -q -E '^(<<<<<<<|>>>>>>>) ' "$f"; then
      COARSE=1 $PY $F/log/resolve.py $g "$f" >> $F/out/coarse.txt 2>&1
      grep -q -E '^(<<<<<<<|>>>>>>>) ' "$f" && git checkout --theirs -- "$f" && echo "$g $f WHOLE-FILE the incoming side" >> $F/out/coarse.txt
    else
      git checkout --theirs -- "$f" 2>/dev/null || git rm -q -f -- "$f" 2>/dev/null; echo "$g $f ONE-SIDED (deleted or added on one side): the incoming side" >> $F/out/coarse.txt
    fi
  done
  for f in $u; do git add -A -- "$f" 2>/dev/null || git rm -q --cached -- "$f" 2>/dev/null; done; git commit -q --no-edit || { echo "FAILED $g"; exit 1; }
  echo "COARSE $g"
done < $F/log/order.txt
echo "COARSE-JOINED $(git rev-parse HEAD)"; git rev-parse HEAD > $F/out/J22
$PY tests/structure.py > $F/out/structure-22-coarse.txt 2>&1; echo "structure rc=$?"
