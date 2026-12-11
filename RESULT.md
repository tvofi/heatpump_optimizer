head=c473240c6d177cc8b06591258427b2c63a450148
target=c473240c6d177cc8b06591258427b2c63a450148
main=fdb191b008458b883db67c305ad4d21565e58e38
merged-tree=dafd2b2e96d607e130e76e4abd48ed12f4f9197c
run.sh rc=1 MODE: SCOPED -- 38 script(s) run, 3 scoped out.
selftests rc=0 82 steps selected by tools/ci/selftest_scope.py select (+launch, unread); 84 run, 0 failed (own runner mirroring governance.yml's instrument-self-tests, untraced)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

(origin/main was already contained in the head: merge was "Already up to date"; owed-reds rc=0, printed only.)

Two scripts failed, "2 TEST SCRIPT(S) FAILED":

1. python3 tests/entities.py (4 of 3073 checks) -- the freeze on tests/features.py:
  FAIL tests/features.py keeps the freeze ... [lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate]
  and three null controls that fail on the same message (seam home, copy, copy-aliases).
  The PR leaves features.py one line over its recorded budget.

2. python3 tests/stress.py (655s):
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [90.4 s of solver CPU vs 1.7 s of reference CPU = 52.88x, over the 52.44x budget]
  This is a timing ratio 0.8% over budget on a cloud box; it may be machine noise, not established either way. Not re-run.

Other FAIL-prefixed lines in the entities section (a3/a4/a5/a8/a9/hb/a10, a16:debug_*) are expected negative-control output; the script's own summary counted 4 failures.
