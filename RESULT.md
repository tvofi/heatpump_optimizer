head=9c0110ab69ecb5f657052ddf3ba25730fa66d69c
target=9c0110ab69ecb5f657052ddf3ba25730fa66d69c
main=1a856f0080e725383b6bbf7d7285839aa7bb9e7b
merged-tree=783567cfb53f095e4d20cad3ae1d062b4dabf669
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=0 selftest_scope.py select selected 85 steps (MODE: SCOPED -- 85 step(s) run); ran each selected step's run: text plus the unconditional/!cancelled() steps via selftest_step.sh, 87 steps total, all rc 0 (local runner, not act)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes: merge of origin/main into the PR head was clean. owed-reds rc=0; run.sh log contains FAIL lines from self-test negative fixtures, overall rc 0.
owed-reds output:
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
