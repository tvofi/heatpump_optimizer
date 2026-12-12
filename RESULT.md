head=9e1adb08f66c1661562a488c3a244f275340dee5
target=9e1adb08f66c1661562a488c3a244f275340dee5
main=a05a8c1eae0d214f8e4150e3877e0d80a27054c9
merged-tree=685ad692bef4ecb71d0a457ccc7ac39bf79c1896
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out. (ALL TEST SCRIPTS PASSED)
selftests rc=0 selftest_scope.py select --base <merge-base>: MODE: SCOPED -- 85 step(s) run; all 85 steps (incl. the detached prepr/beatd/open-pr/pr-args/update-pr via launch) rc 0
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

owed-reds (print only, rc 0): arch-score/arch-score, budget-raise-gate, codeql x3, gate, governance/env-matrix, policy-docs, wave-script, hassfest, pr-contract, tests/arch-instrument, briefs, browser, closure-scope, closures, coverage, coverage-ratchet, fast (3.14), mutation, typing, validate-hacs.
Note: merged worktree is HEAD (9e1adb08, itself a "ci: merge main") plus origin/main a05a8c1e.
