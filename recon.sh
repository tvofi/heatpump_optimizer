#!/bin/bash
# recon.sh: (A) each pinned head merged alone into the base, (B) the heads in order, clean ones kept, (C) every pair of raw heads. Names of conflicting files only; nothing is checked out.
set -u; R=$REPO; F=$F; cd $R
export GIT_AUTHOR_NAME=hpo-fixer GIT_COMMITTER_NAME=hpo-fixer GIT_AUTHOR_EMAIL=70032254+tvofi@users.noreply.github.com GIT_COMMITTER_EMAIL=70032254+tvofi@users.noreply.github.com
H=$F/log/heads.tsv; BASE=$(awk -F'\t' '$1=="BASE"{print $3}' $H)
sha(){ awk -F'\t' -v g="$1" '$1==g{print $3}' $H; }
echo "== A: alone into base $BASE" > $F/out/A.txt
while read g; do s=$(sha $g); o=$(git merge-tree --write-tree --name-only --no-messages $BASE $s); rc=$?
  if [ $rc = 0 ]; then echo "CLEAN $g"; else echo "CONFLICT $g: $(echo "$o" | tail -n +2 | tr '\n' ' ')"; fi; done < $F/log/order.txt >> $F/out/A.txt
echo "== B: in order, clean ones kept" > $F/out/B.txt; acc=$BASE
while read g; do s=$(sha $g); o=$(git merge-tree --write-tree --name-only --no-messages $acc $s); rc=$?
  if [ $rc = 0 ]; then acc=$(git commit-tree $(echo "$o" | head -1) -p $acc -p $s -m "trial join: $g"); echo "CLEAN $g"; else echo "CONFLICT $g: $(echo "$o" | tail -n +2 | tr '\n' ' ')"; fi; done < $F/log/order.txt >> $F/out/B.txt
echo "acc $acc" >> $F/out/B.txt
echo "== C: pairs of raw heads" > $F/out/C.txt
mapfile -t G < $F/log/order.txt
for ((i=0;i<${#G[@]};i++)); do for ((j=i+1;j<${#G[@]};j++)); do a=$(sha ${G[i]}); b=$(sha ${G[j]})
  if git merge-base --is-ancestor $a $b; then echo "STACKED ${G[j]} contains ${G[i]}"; continue; fi
  if git merge-base --is-ancestor $b $a; then echo "STACKED ${G[i]} contains ${G[j]}"; continue; fi
  o=$(git merge-tree --write-tree --name-only --no-messages $a $b); rc=$?
  [ $rc = 0 ] || echo "PAIR ${G[i]} x ${G[j]}: $(echo "$o" | tail -n +2 | tr '\n' ' ')"
done; done >> $F/out/C.txt
echo done >> $F/out/C.txt
