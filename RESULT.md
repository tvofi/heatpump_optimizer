head=97e3709816a2374a95dd9c900c0fd28e4a9afab0
target=97e3709816a2374a95dd9c900c0fd28e4a9afab0
main=fdb191b008458b883db67c305ad4d21565e58e38
merged-tree=1a435a9a66f997d2d4b2f72ee71794aa4e5b4542
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out. (reason: tests/closure.py changes the gate itself, so every closure is suspect)
selftests rc=0 82 steps selected by selftest_scope.py select --base origin/main --head <target>, run via 'record --step ...' (0 failed, 0 broken trace)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

## run.sh failure: tests/entities.py (4 of 3073 ENTITY CHECKS FAILED)
FAIL tests/features.py keeps the freeze: ... [lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate]
plus 3 dependent null-control FAILs ('seam home', 'copy', 'copy, aliases') carrying the same lines message.
Note: origin/main (fdb191b0), the PR target and the merged tree all hold features.py=106245 lines and budget lines=106244, so this red is identical on main and not introduced by the PR diff (not re-run on bare main).
Other lines in run.log containing FAIL are null-control fixtures printed inside passing checks. Only FAILED line: '[06:51:13] FAILED python3 tests/entities.py (1205s)'. run.sh tail: '1 TEST SCRIPT(S) FAILED'.

## owed-reds (print only)
arch-score / arch-score
budget-raise-gate / budget-raise-gate
codeql / Analyze (actions)
codeql / Analyze (javascript-typescript)
codeql / Analyze (python)
gate
governance / env-matrix
governance / policy-docs
governance / wave-script
hassfest / hassfest
pr-contract / pr-contract
tests / arch-instrument
tests / briefs
tests / browser
tests / closure-scope
tests / closures
tests / coverage
tests / coverage-ratchet
tests / fast (3.14)
tests / mutation
tests / typing
validate / validate-hacs
