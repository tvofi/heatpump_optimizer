head=59319d80f6c2b058768e0797a8f10dddb01f702e
target=59319d80f6c2b058768e0797a8f10dddb01f702e
main=3fe682eb283976047bcb9c9900f2a87886bb389a
merged-tree=b0f0e630ed9ce0edf89e90209a780b4e8abc2587
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=0 selftest_scope.py select --base origin/main selected 84 steps (82 gated + launch + unread); all 84 rc 0 (/tmp/st/results.txt)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes: merging origin/main was "Already up to date" (PR head already contains main). run.sh printed FAIL lines only inside test self-test fixtures; final line "ALL TEST SCRIPTS PASSED".
owed-reds (print only): arch-score / arch-score budget-raise-gate / budget-raise-gate codeql / Analyze (actions) codeql / Analyze (javascript-typescript) codeql / Analyze (python) gate governance / env-matrix governance / policy-docs governance / wave-script hassfest / hassfest pr-contract / pr-contract tests / arch-instrument tests / briefs tests / browser tests / closure-scope tests / closures tests / coverage tests / coverage-ratchet tests / fast (3.14) tests / mutation tests / typing validate / validate-hacs 
