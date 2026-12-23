M=d92805c868dc0cd558f0b95c643a9781fc9f41a7; H=190613f13790103c17a1e381d8a72182d31d7c07; A=ae205e49721efe502dc137b727f16b492d27b752
cc=custom_components/heatpump_optimizer
m(){ git merge-tree --write-tree --name-only $1 $2 2>/dev/null; }
echo "main=$M head=$H rebuilt=$A; trees from git merge-tree --write-tree"
for x in "4871 bf91b888b9cf0fd508528229fe339a2011979c9f" "4859 654748c7c7f4f5d7505f96dd6a3e541aeef0e191"; do set -- $x; P=$2
 T=$(m $M $P|head -1)
 git diff $M $T -- $cc | grep -E '^\+[^+]' | grep -vE '^\+\s*(#.*)?$' | cut -c2- | sort -u > $HOME/own
 # what this PR adds alone, and how much of it survives in each order, over the production tree's distinct code lines
 for hd in $H $A; do
  T1=$(m $M $hd|head -1); C1=$(git commit-tree $T1 -p $M -p $hd -m s)
  R1=$(m $C1 $P); t1=$(echo "$R1"|head -1); n1=$(m $C1 $P >/dev/null; echo $?)
  C2=$(git commit-tree $T -p $M -p $P -m s); R2=$(m $C2 $hd); t2=$(echo "$R2"|head -1); m $C2 $hd >/dev/null; n2=$?; m $C1 $P >/dev/null; n1=$?
  for r in "after-4854 $t1 $n1" "before-4854 $t2 $n2"; do set -- $r
   git ls-tree -r --name-only $2 -- $cc | grep '\.py$\|\.json$' | while read f; do git show $2:$f; done | sort -u > $HOME/all
   echo "#${x%% *} landed $1, #4854 head ${hd:0:10}: conflict-exit=$3, of $(wc -l <$HOME/own) production lines it adds $(comm -23 $HOME/own $HOME/all|wc -l) are absent afterwards"
  done
 done
done
