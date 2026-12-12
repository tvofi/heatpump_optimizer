head=5a2ef0c7425e58ae05d87b8e591127ca22b391b1
target=5a2ef0c7425e58ae05d87b8e591127ca22b391b1
main=dc0facbae733e874449a7733d8f349964c8c68a0
merged-tree=059591b1fe0d7d866ed4933c7b53ac34474615c5
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=0 selftest_scope.py select chose 86 steps (SCOPED), all run via the workflow's own step texts; open-pr and update-pr were rerun with their real wait text after my driver mis-built their first command (driver fault, not a tree fault)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes: the merge of origin/main into HEAD was "Already up to date". The "FAIL a3:..." lines in run.log are self-test fixture lines inside a run.sh that exited 0. merge_train.py owed-reds rc=0; it printed:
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
