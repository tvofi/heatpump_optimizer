#!/bin/bash
cd "${1:-/home/user/wt}"
S=/tmp/claude-0/-home-user-heatpump-optimizer/165aca88-ae4f-5654-b1b1-db030647a477/scratchpad
export PYTHONPATH=tests/hastub
timeout 900 python3 tools/audit/seat/features_block.py --prelude "exec(open('$S/preG5.py').read())" "# #1067 W1067-G5: the pump's own disinfection switch" "# The mode block is read live, on the same cycle" > $S/last_G5.log 2>&1; a=$?
echo "G5 rc=$a $(grep -E 'BLOCK (PASSED|FAILED)|Traceback' $S/last_G5.log | tail -1)"
grep FAIL $S/last_G5.log | grep -v 'BLOCK FAILED' | cut -c1-200 | head -5
