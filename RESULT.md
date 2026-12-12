head=2ab0be808a60d89ad59d5c68b91e9296d198fcdf
target=2ab0be808a60d89ad59d5c68b91e9296d198fcdf
main=dc0facbae733e874449a7733d8f349964c8c68a0
merged-tree=7a1f0283d2d703454a8f6448e97e8b065ac8ae18
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out. (ALL TEST SCRIPTS PASSED)
selftests rc=0 selftest_scope.py select -> MODE: SCOPED -- 43 step(s) run; all 43 selected steps plus launch and unread run (45 scripts), every rc=0. regret-oracle ran with python3 (venv-ci) in place of CI's setup-python 3.14.
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes: merge of origin/main was a no-op (already up to date). owed-reds (print only): arch-score, budget-raise-gate, codeql x3, gate, governance/env-matrix, governance/policy-docs, tests/mutation, tests/typing, validate-hacs (list as printed, rc=0). run.log has two "FAIL hb:positive_control" lines (try 1 of 1) in a script that passed overall.
