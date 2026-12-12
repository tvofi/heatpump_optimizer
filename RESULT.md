head=bbcb35e003a013a22cbc5801651ad7766ac2d50d
target=bbcb35e003a013a22cbc5801651ad7766ac2d50d
main=dc0facbae733e874449a7733d8f349964c8c68a0
merged-tree=6ec606e133e59e2f57604ffe5b52815ec8672ace
run.sh rc=0 MODE: SCOPED -- 31 script(s) run, 10 scoped out.
selftests rc=0 the 46 steps tools/ci/selftest_scope.py selects for this diff (see note)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes:
- LIVE == HEAD; origin/main is already an ancestor, so the merge was "Already up to date" (merged tree = head tree).
- owed-reds (print only) rc=0.
- Self-tests were run by a local runner executing governance.yml's instrument-self-tests step texts. The first run of the prepr step (bg self-test) returned rc=2 (607 checks: 2 FAIL, "6d predicts ADDED UNPINNED ..."), while run concurrently with the gate under my runner's env. Re-run unmodified, in a plain environment, on this same tree: tests/audit prepr.sh --self-test rc=0, 607 passed, 0 failed; origin/main also 607/0. So the 2 FAILs were environment/load induced in my first run, not reproduced.
- The five bg steps (prepr, open-pr, pr-args, beatd, update-pr) first failed only because my runner had not written selftest-scope.txt; rerun with it: open-pr, pr-args, beatd, update-pr rc=0.
- gate FAIL lines in run.log are expected negative fixtures; run.sh rc=0.
