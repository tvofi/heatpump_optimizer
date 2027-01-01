# on the second machine: everything of this seat in @SECOND@
set -e
D=@SECOND@
export HOME=$D/home TMPDIR=$D/tmp
mkdir -p $D/home $D/tmp $D/bin $D/work/claims $D/work/logs $D/work/ctrace $D/scr
cd $D
[ -d repo ] || git clone -q --shared --no-checkout @SECONDVENV@/repo repo
git -C repo config user.email @MAIL@
git -C repo config user.name hpo-fixer
B=9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
git -C repo update-ref refs/remotes/origin/main $B
for k in 0 1 2 3 4 5 6 7; do
  mkdir -p $D/tmp$k
  [ -d $D/w$k ] && continue
  git -C repo worktree add -q --detach $D/w$k $B
  git -C $D/w$k commit -q --allow-empty -m "round 13 seat base"
  (cd $D/w$k && xargs -0 rm -f < $D/work/deleted)
done
du -sh $D; free -g | head -2
