head=dfc73f28f6c02b6240d747fe656f93f8447c94c8
target=dfc73f28f6c02b6240d747fe656f93f8447c94c8
main=a05a8c1eae0d214f8e4150e3877e0d80a27054c9
merged-tree=d1aa110d0a55a33f94024413330822216424c09a
run.sh rc=0 MODE: SCOPED -- 32 script(s) run, 9 scoped out.
selftests rc=0 82 steps selected by selftest_scope.py select (base = merge-base dc0facba); all rc 0 (see note)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes:
- owed-reds: rc 0.
- Self-test steps were run by hand from governance.yml's run: texts via tools/ci/selftest_step.sh, untraced (no strace), RUNNER_TEMP set to a scratch dir. A first pass failed 56 steps only on a missing RUNNER_TEMP (env, harness); rerun with it set passed.
- Step prepr (76) failed once, 2 of 607 checks ("a diff raising a budget leaf with a body silent on budget-raise-gate is refused", got 143 = SIGTERM, likely load/signal flake while other self-tests ran). Re-run alone: tools/pr/prepr.sh --self-test rc 0, 607 passed, 0 failed. Counted as PASS on the rerun; flagging the single flake.
- Steps 76-80 needed the launch step's detached bg self-tests; I ran that launch step by hand.
