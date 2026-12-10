head=47716580f6949e16833c3daa252e4b06087a4b84
target=47716580f6949e16833c3daa252e4b06087a4b84
main=187d6b2cd1452ae5ebdc946817aab4b64d195fdd
merged-tree=752bcc2d7667842d5229cee76548900f203266e8
run.sh rc=0 MODE: SCOPED -- 4 script(s) run, 37 scoped out.
selftests rc=0 selftest_scope.py select (base origin/main): MODE: SCOPED -- 46 step(s) run; all 46 selected steps plus launch/unread ran, FAILS []
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes: run.sh log's "FAIL a3:*" lines are planted negatives inside passing self-tests (script rc 0). regret-oracle step ran with PY=python3 (no setup-python). owed-reds (print only):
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
