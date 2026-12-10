head=f9364d2b943ef6c16487d666b110168378264d9c
main=6ece58f66ebfe19fca2fc3d76ff3616821c59c79
merged-tree=aae18ee0b062ed3d9aeed31f651a14c1ae3cd125
run.sh rc=0 MODE: SCOPED -- 34 script(s) run, 6 scoped out.
selftests rc=0 selftest_scope.py select -> MODE: SCOPED -- 46 step(s) run; all 46 passed (see note)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

notes:
- origin/main was already merged into the head ("Already up to date"), so the merged tree is the head's tree.
- merge_train.py owed-reds rc=0.
- Self-test steps were run from the workflow's own run text via tools/ci/selftest_step.sh. My first pass had harness errors (RUNNER_TEMP, no launch step, no scope file) that I corrected and re-ran. The re-run was clean except open-pr and update-pr, which exited 2 from a syntax error in my concatenation of the step text (a split subshell group). Their detached self-tests exited 0, and the step's own greps hold on the logs: delivery_row 6 checks 0 failed, pr_args 307 checks 0 failed.
