head=1b7b57fc874d6a7c388fac5bd3f759f9d5fd39ca
target=1b7b57fc874d6a7c388fac5bd3f759f9d5fd39ca
main=edae518476f1ae787407ca818df01437cad956bb
merged-tree=c458b266d8dc1fb2df2c8319d2b8ad709ae7997b
run.sh rc=0 MODE: SCOPED -- 35 script(s) run, 6 scoped out. (37 passed, 5 scoped out and not run)
selftests rc=0 selftest_scope.py select chose 82 steps (MODE: SCOPED -- 82 step(s) run); all 82 run plus launch/unread via the workflow's own step scripts through tools/ci/selftest_step.sh, SELFTEST_TRACE unset; the five detached ones (prepr, open-pr, pr-args, beatd, update-pr) passed
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes: merge_train.py owed-reds printed the list of owed reds (tests/closure-scope, closures, coverage, coverage-ratchet, fast (3.14), mutation, typing, validate-hacs among them). FAIL lines in run.log's a3/a4 sections are fixture lines from checks that exit 0.
