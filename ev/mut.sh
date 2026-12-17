#!/bin/bash
# usage: mut.sh <name> <python-replace-script>
name=$1; M=$HOME/mut/$name; rm -rf $M; mkdir -p $M; cp -r $HOME/wt/tests $M/
python3 - "$M/tests/nightly_ha.py" <<PY
import sys; p=sys.argv[1]; s=open(p).read(); o=s
$2
assert s!=o, "mutant applied nothing"
open(p,"w").write(s)
PY
out=$(timeout 30 python3 $HOME/rvtools/slice.py $M 2>&1); rc=$?
echo "$name rc=$rc $( [ $rc = 0 ] && echo SURVIVED || echo KILLED ) :: $(echo "$out" | grep 'samples after' | cut -c1-400)"
