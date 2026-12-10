head=d7e88db84b081d6fe2aa29afe8cf1a3f14d8c4d3
main=d7892d1cd28c67321a1a51682a55765ad5fde7b4
merged-tree=ac82172a39771e35a2f2ce1fb86dd046379e1d25
run.sh rc=0 MODE: SCOPED -- 29 script(s) run, 11 scoped out. (31 TEST SCRIPT(S) PASSED; 10 SCOPED OUT)
selftests rc=0 81 scoped instrument-self-tests steps (selftest_scope.py select --base origin/main --head HEAD, MODE: SCOPED -- 81 step(s) run), each rc 0, replayed locally from governance.yml's instrument-self-tests job
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

merge_train owed-reds rc=0 (print only):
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

Notes: run.log contains FAIL-prefixed lines from the self-tests' negative controls; run.sh rc=0 and it reports all scripts passed. selftests replay skipped the strace/drift steps (no SELFTEST_TRACE).
