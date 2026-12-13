#!/bin/bash
# usage: mutant_driver.sh <name> <file> <python-literal-old> <python-literal-new>
# applies one exact replacement (must match once) in a fresh worktree at the head, runs features_model.py
set -u
H=9ab696b61328496cbb209f7e0d8e518fb92ad02f
name=$1; f=$2; old=$3; new=$4
W=$HOME/mwt-$name
git -C /home/user/heatpump_optimizer worktree add --detach -f $W $H >/dev/null 2>&1
cd $W
python3 - "$f" "$old" "$new" <<'PY' || { echo "$name APPLY-FAILED"; exit 1; }
import sys
f,o,n=sys.argv[1:4]
s=open(f).read()
assert s.count(o)==1, s.count(o)
open(f,'w').write(s.replace(o,n))
PY
PYTHONPATH=tests/hastub timeout 600 python3 tests/features_model.py > $HOME/ev/mut_$name.log 2>&1; rc=$?
fails=$(grep -E "^\s+FAIL" $HOME/ev/mut_$name.log | cut -c1-140)
if [ $rc -ne 0 ]; then echo "$name KILLED rc=$rc"; echo "$fails"; else echo "$name SURVIVED rc=0"; fi
cd /; git -C /home/user/heatpump_optimizer worktree remove -f $W
