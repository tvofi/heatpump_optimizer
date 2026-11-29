# usage: blocks.sh <worktree>   -> prints results
cd $1; export PYTHONPATH=tests/hastub
PL=$HOME/plant-$(basename $1).py
[ -s $PL ] || bash $HOME/mkprelude.sh $1 $PL >/dev/null
P="exec(open('$PL').read())"
run() { echo "=== $1"; shift; timeout 1500 python3 tools/audit/seat/features_block.py "$@" 2>&1 | grep -E "^ *FAIL|PASSED|FAILED|Traceback|Error:" | head -40; }
run "CA (plant..B14)" "# R11-SEAM-actuation-release (ADR-004" "# ---- B14 (D7-s1-05)"
run BG --prelude "$P" "# ---- R11-SEAM-actuation-writes B" "# ---- The round-3 design (design/R11-OUTSIDE-SELF-SETTING-PUMP"
echo "=== features_plan.py"; timeout 1500 python3 tests/features_plan.py 2>&1 | grep -E "^ *FAIL|PASSED|FAILED|Traceback|Error:" | head -20
run G5 --prelude "exec(open('$HOME/prelude-G5.py').read())" "# #1067 W1067-G5: the pump's own disinfection switch" "# The mode block is read live, on the same cycle"
run SA --prelude "exec(open('$HOME/prelude-SA.py').read())" "# --- #2261: a delivered-heat counter, the mode dwell and one attribution --------" "# --- the other direction, and the null controls (our commit on the adopted one)"
