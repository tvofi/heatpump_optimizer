#!/bin/bash
# usage: mut.sh <name> <old> <new> <outdir>
set -u
name=$1; old=$2; new=$3; out=$4
d=/tmp/mut-$name; rm -rf $d; git -C /home/user/heatpump_optimizer worktree add -q --detach $d 14c1a0713f64da37cd68525c1dbd6a13e470028b
python3 - "$d/tools/audit/seat/merge_train.py" "$old" "$new" <<'PY'
import sys; p,o,n=sys.argv[1:]; s=open(p).read(); assert s.count(o)==1,(o,s.count(o)); open(p,'w').write(s.replace(o,n))
PY
cd $d && timeout 1200 python3 tools/audit/seat/merge_train.py --self-test > $out/mut-$name.log 2>&1; rc=$?
{ echo "MUTANT $name: '$old' -> '$new'"; echo "rc=$rc"; grep -E "^FAIL|checks, " $out/mut-$name.log; } > $out/mut-$name.txt
git -C /home/user/heatpump_optimizer worktree remove --force $d
