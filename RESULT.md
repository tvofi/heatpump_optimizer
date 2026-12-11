head=827d375d3b8419c80f4ea7c24422488846b2aaa0
target=e7255d0938a5da4247dfbf68d000b67a3b06e790
main=e6591256e96d350973bd435bed1cd99465754a54
merged-tree=8caecf9ca170a6b661c7c1a556224b0713d8b5fd
run.sh rc=0 
selftests rc=0 82 steps selected by tools/ci/selftest_scope.py select --base origin/main (MODE: SCOPED -- 82 step(s) run), each run via selftest_step.sh from governance.yml's instrument-self-tests job; all rc 0
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes: TESTED=LIVE (827d375d, a github-actions[bot] "ci: merge main" on top of the target); origin/main was already contained, so the merge was a no-op. owed-reds rc=0:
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
