# trees.sh PREFIX FROM TO: private worktrees of the baseline, stripped like the seat's others, plus a temp dir each
set -e
export HOME=@ROOT@
cd @ROOT@/repo
for k in $(seq $2 $3); do
  w=@TREES@/$1$k
  mkdir -p @TREES@/$1tmp$k
  [ -d $w ] && continue
  git worktree add -q --detach $w 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
  git -C $w commit -q --allow-empty -m "round 13 seat base"
  (cd $w && xargs -0 rm -f < @TREES@/deleted)
done
