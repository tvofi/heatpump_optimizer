head=1becd12853fab29a3861abaa8b0d94a049e9e6c0
target=1becd12853fab29a3861abaa8b0d94a049e9e6c0
main=3fe682eb283976047bcb9c9900f2a87886bb389a
merged-tree=a2598d433eff8aa56896026a5f9cfbc4b5238de3
run.sh rc=0 MODE: SCOPED -- 19 script(s) run, 22 scoped out.
selftests rc=0 selftest_scope.py select --base main: SCOPED -- 82 step(s) run; all gated steps in governance.yml instrument-self-tests emulated in order via selftest_step.sh (84 steps; nonzero: [])
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes: merge of origin/main was "Already up to date" (branch contains main). FAIL lines in run.log (a3:roster etc.) are planted-fixture self-test output; run.sh rc=0. run.sh footer reads "21 TEST SCRIPT(S) PASSED; 21 SCOPED OUT" against the MODE line's 19/22.

owed-reds (print only):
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
