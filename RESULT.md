head=c0e5aa428a873a5c3afc43f7987239bd734c16db
main=6ece58f66ebfe19fca2fc3d76ff3616821c59c79
merged-tree=569fc49629152b4bd841658ddb4ffb9e963999cf
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=0 51 selected steps (MODE: SCOPED -- 51 step(s) run) plus launch and unread, each run through tools/ci/selftest_step.sh; all 53 rc 0
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes: origin/main was already merged into the head ("Already up to date"), so the merged tree equals the head tree. run.sh ended "ALL TEST SCRIPTS PASSED" (3821s total); the FAIL lines in its log are the intentional negative cases of passing scripts. merge_train.py owed-reds rc=0 (print only).
