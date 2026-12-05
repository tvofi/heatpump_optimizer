#!/bin/bash
# usage: mut-driver.sh <head> <name> <old> <new> <outdir>   (name "unmutated" with old=new="" runs the head as is)
set -u
head=$1; name=$2; old=$3; new=$4; out=$5
d=$(mktemp -d)/mut-$name; git -C /home/user/heatpump_optimizer worktree add -q --detach $d $head
if [ "$name" != unmutated ]; then
python3 - "$d/tools/audit/seat/merge_train.py" "$old" "$new" <<'PY'
import sys; p,o,n=sys.argv[1:]; s=open(p).read(); assert s.count(o)==1,(o,s.count(o)); open(p,'w').write(s.replace(o,n))
PY
fi
cd $d && timeout 1200 python3 tools/audit/seat/merge_train.py --self-test > $out/mut-$name.log 2>&1; rc=$?
{ echo "HEAD $head"; echo "MUTANT $name: '$old' -> '$new'"; echo "rc=$rc"; grep -E "^FAIL|checks, " $out/mut-$name.log; } > $out/mut-$name.txt
git -C /home/user/heatpump_optimizer worktree remove --force $d
