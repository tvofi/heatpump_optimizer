#!/bin/bash
# Helper: runs `tools/pr/prepr.sh --self-test` of the current tree into $1 and stops it once the budget-raise rows are
# printed (the last rows that execute a tools/policy program, prepr.sh:2861); the later ~400 rows drive tools/pr itself.
# Exit 1 when a FAIL row was printed, 0 when none, 3 when the cutoff row never came.
M='both reds are owed'
setsid bash tools/pr/prepr.sh --self-test >"$1" 2>&1 </dev/null & p=$!
while kill -0 $p 2>/dev/null && ! grep -q "$M" "$1"; do sleep 1; done
kill -- -$p 2>/dev/null; wait $p 2>/dev/null
grep -q "$M" "$1" || exit 3
! grep -q '^  FAIL' "$1"
