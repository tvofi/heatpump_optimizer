#!/bin/bash
# runs the PR's four blocks (C+A, B+G) and features_plan.py's span; prints one summary line each
cd "${1:-/home/user/wt}"
S=/tmp/claude-0/-home-user-heatpump-optimizer/165aca88-ae4f-5654-b1b1-db030647a477/scratchpad
export PYTHONPATH=tests/hastub
timeout 600 python3 tools/audit/seat/features_block.py --prelude "exec(open('$S/preCA.py').read())" "# R11-SEAM-actuation-release (ADR-004; D16 ruling tvofi 2026-11-15)" "# ---- B14 (D7-s1-05)" > $S/last_CA.log 2>&1; a=$?
timeout 600 python3 tools/audit/seat/features_block.py --prelude "exec(open('$S/preB.py').read())" "# ---- R11-SEAM-actuation-writes B" "# #2230 (R10 D2-s3-01" > $S/last_BG.log 2>&1; b=$?
timeout 600 python3 tests/features_plan.py > $S/last_plan.log 2>&1; c=$?
echo "CA rc=$a $(grep -E 'BLOCK (PASSED|FAILED)|Traceback|Error' $S/last_CA.log | tail -1)"
echo "BG rc=$b $(grep -E 'BLOCK (PASSED|FAILED)|Traceback|Error' $S/last_BG.log | tail -1)"
echo "plan rc=$c $(tail -1 $S/last_plan.log)"
grep -h FAIL $S/last_CA.log $S/last_BG.log $S/last_plan.log | grep -v 'BLOCK FAILED' | cut -c1-220 | head -8
