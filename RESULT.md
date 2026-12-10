head=78ad8f4d40fb12983db645ce1b3a071c8f56d74e
main=6ece58f66ebfe19fca2fc3d76ff3616821c59c79
merged-tree=6dbfc5f2b856d44b21eac87a0c1416b2e2ed2bfc
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=0 selftest-absorb hooks-setup throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gate-sweep gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants (20 steps selected by selftest_scope.py select; run through the workflow's own step text and selftest_step.sh)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes: merge of origin/main into the head was a no-op (already up to date). merge_train.py owed-reds rc=0 (print only). The FAIL lines in run.log are the negative-control prints of passing scripts; run.sh ended "ALL TEST SCRIPTS PASSED".
