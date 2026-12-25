#!/bin/bash
# runprobes.sh <item> : null twice, patched once, restore
i=$1; O=A4/exp/e1; W=A4/wt; cd $W
p(){ PYTHONPATH=tests/hastub:$O:custom_components OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout 600 python3 $O/probe_$i.py 2>$O/probe_$i.$1.err > $O/probe_$i.$1.out || echo "$i $1 rc=$?"; }
p null1; p null2; python3 $O/apply.py $i $W && p patch; git checkout -q -- custom_components
cmp -s $O/probe_$i.null1.out $O/probe_$i.null2.out && echo "$i null moved: n" || echo "$i null moved: y"
echo "--- $i null"; cat $O/probe_$i.null1.out; echo "--- $i patch"; cat $O/probe_$i.patch.out; tail -4 $O/probe_$i.null1.err $O/probe_$i.patch.err | grep -v '^$' | head -30
