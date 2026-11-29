#!/bin/bash
# usage: mut.sh NAME FILE BLOCK(sk|t11) PYTHON-REPLACE-OLD PYTHON-REPLACE-NEW
cd $HOME/rev
export PYTHONPATH=tests/hastub:custom_components:tests
name=$1 file=$2 blk=$3
python3 - "$file" "$4" "$5" <<'PY' || { echo "$name APPLY-FAILED"; exit 9; }
import sys
f,o,n=sys.argv[1:]
s=open(f).read()
assert s.count(o)==1, s.count(o)
open(f,'w').write(s.replace(o,n))
PY
if [ $blk = sk ]; then S="# --- R11-OWNER-STEP-KICK: the step-start kick"; E="# --- R11-SEAM-learners: one freeze predicate"; else S="# T11, the design's frost-entry carry"; E="# A switch-on into a hold leads with the hold's mode"; fi
timeout 900 python3 tools/audit/seat/features_block.py --prelude "exec(open('$HOME/pre/$blk.py').read())" "$S" "$E" > $HOME/drv/$name.log 2>&1; rc=$?
git checkout -q -- "$file"
echo "$name rc=$rc $(grep -E '^FAIL|Error|PASSED|FAILED' $HOME/drv/$name.log | head -3 | tr '\n' ' ' | cut -c1-300)"
