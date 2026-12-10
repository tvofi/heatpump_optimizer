head=fd7849c7fef8493e7181c2afc2b6aabf3ecdae79
main=cb2072352a6ec1632474f33f0fc38860b1055dea
merged-tree=91ae337d586c74b7a29fa9e20d9b53dd6b4f39e9
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out. (GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=567768ae66dd11deac53cfcc967a913ff7ab7dda)
selftests rc=0 selftest_scope.py select --base origin/main --head HEAD gave MODE: FULL (a gate file changed: tools/ci/selftest_closures.json): every gated step of governance.yml instrument-self-tests, replayed in order without strace; steps 132-136 (prepr, open-pr, pr-args, beatd, update-pr) and the unread check were rerun after a seat-side scope-file fault of the replay and passed
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

owed-reds (print only) rc=0:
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
