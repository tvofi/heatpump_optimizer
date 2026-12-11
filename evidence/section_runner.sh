#!/bin/bash
# runs features_plan.py header (1-52) + the R11-MUTPIN-silent-mode section through close, from the worktree
cd $HOME/wt
{ sed -n '1,52p' tests/features_plan.py; sed -n '4466,4513p' tests/features_plan.py; } > /tmp/_sec_run.py
PYTHONPATH=tests/hastub:tests timeout 200 python3 /tmp/_sec_run.py 2>&1 | grep -E "first guard|PASSED|FAILED|Error|rc" | tail -4
echo "rc=${PIPESTATUS[0]}"
