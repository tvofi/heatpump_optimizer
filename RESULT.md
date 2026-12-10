head=6970ff14c744c6c1053981f9838e6f3b0fd1cb9a
main=d7892d1cd28c67321a1a51682a55765ad5fde7b4
merged-tree=709f64de9b0f16e6cb6cbc1af05efa7bc8e95d59
run.sh rc=0 MODE: SCOPED -- 4 script(s) run, 36 scoped out.
selftests rc=0 80 steps selected by selftest_scope.py select (MODE: SCOPED -- 81 step(s) run, incl. the policy-lint-mutants..train-launcher/ci-*/prepr/open-pr/pr-args/beatd/update-pr/selftest-scope steps) plus launch and unread, run via tools/ci/selftest_step.sh as governance.yml's job does; all rc 0 (DONE []). Not run: strace/drift (push-only) and the regret-oracle-python setup step.
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS
Notes: merge-base used for GOLDEN_REF=12c3eaaad88b7e2aff3611950c2d1221aa88ada9; merge_train.py owed-reds rc=0. The "FAIL a3:..." lines in run.log are the roster test's own negative-control output, not gate failures (run.sh rc=0, 7 scripts passed).
