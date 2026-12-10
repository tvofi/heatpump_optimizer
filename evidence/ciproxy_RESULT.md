head=35c993fb6ba19da673cac0ebcde53411136c8e0b
main=3fe682eb283976047bcb9c9900f2a87886bb389a
merged-tree=c90014848f820ed00617499b116a83c6e62c2b89
run.sh rc=0 MODE: SCOPED -- 35 script(s) run, 6 scoped out.
selftests rc=0 selftest_scope.py select: SCOPED -- 46 step(s) run (plus launch, unread): policy-lint-mutants fragment-check probe-bridge owner-only-launcher owner-only-channel field-coverage push-script-decisions app-push app-approval dependency-graph-census verdict-bus budget-raise-gate codeql-leg-scope temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-relay record-row-generator review-packet roster-library seat-venv-recipe gh-call-log-shim outside-contract tick-loop selftest-absorb hooks-setup throwaway-git-helper merge-train pin-rule ci-prelude ci-shards survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants 
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes: merge of origin/main into the head was "Already up to date". merge_train.py owed-reds printed (rc 0): tests / coverage-ratchet, tests / fast (3.14), tests / mutation, tests / typing, validate / validate-hacs (tail of its output).
Self-tests were run by a driver (extracts governance.yml steps, runs each via tools/ci/selftest_step.sh with SELFTEST_TRACE empty); a first pass had driver errors (no scope file, PY unset), the second pass was clean: FAILED [].
