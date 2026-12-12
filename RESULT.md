head=a80bf2eb6b787150b546aeb0893dd16795a9f206
target=a80bf2eb6b787150b546aeb0893dd16795a9f206
main=edae518476f1ae787407ca818df01437cad956bb
merged-tree=3b05ec84090d87b79f9058fad94ad05cc8788d9c
run.sh rc=0 MODE: SCOPED -- 35 script(s) run, 6 scoped out. (37 TEST SCRIPT(S) PASSED; 5 SCOPED OUT AND NOT RUN)
selftests rc=0 50 steps selected by selftest_scope.py select (policy-lint-mutants .. selftest-scope-mutants), run via tools/ci/selftest_step.sh with launch/unread; all rc 0. regret-oracle ran with PY=venv-ci python3 (its regret-oracle-python step was not selected)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes: merge_train.py owed-reds rc=0 (owed: tests / mutation, tests / typing, validate / validate-hacs). FAIL lines in run.log are self-test fixture output (a3:*), not failures; run.sh rc 0.
