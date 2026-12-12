head=ee1f4a5ee894e51138e9ff032dee5eaa4f9a22e2
target=HEAD
main=dc0facbae733e874449a7733d8f349964c8c68a0
merged-tree=bf58ce928fb66be79675b3860380c19a33e91d2e
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out. (GATE_SCOPE=auto; the diff touches .github/workflows/tests.yml; ALL TEST SCRIPTS PASSED, 3641s; the FAIL lines in its log are negative-control output inside passing scripts)
selftests rc=0 selftest_scope.py select --base merge-base chose 85 steps (diff touches a gate file); ran those plus launch and unread in CI order via selftest_step.sh: 87 steps, 0 failed
structure rc=0
policy_lint rc=0 brief_lint rc=0
merge_train owed-reds rc=0 (print only)
note: origin/main was already an ancestor of HEAD (merge was "Already up to date").
VERDICT: PASS
