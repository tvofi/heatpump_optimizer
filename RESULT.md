head=782feace5062c415d74a3e4b1ed3addad3333781
target=782feace5062c415d74a3e4b1ed3addad3333781
main=3fe682eb283976047bcb9c9900f2a87886bb389a
merged-tree=6a6430f6ce853291e5915ac08f76a76f913e9646
run.sh rc=0 MODE: SCOPED -- 30 script(s) run, 11 scoped out. (32 test script(s) passed, 10 scoped out; FAIL lines in the log are the suite's own planted-defect self-test output)
selftests rc=0 selftest_scope.py select: 82 step(s) run (SCOPED), executed as 85 workflow steps incl. scope/launch/unread, none nonzero
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes: merge of origin/main (3fe682eb) into the head was a no-op (already up to date). Self-tests were run by an ad-hoc driver over governance.yml's selected steps (no strace/drift, which are push-only). merge_train.py owed-reds (print only): arch-score / arch-score budget-raise-gate / budget-raise-gate codeql / Analyze (actions) codeql / Analyze (javascript-typescript) codeql / Analyze (python) gate governance / env-matrix governance / policy-docs governance / wave-script hassfest / hassfest pr-contract / pr-contract tests / arch-instrument tests / briefs tests / browser tests / closure-scope tests / closures tests / coverage tests / coverage-ratchet tests / fast (3.14) tests / mutation tests / typing validate / validate-hacs 
