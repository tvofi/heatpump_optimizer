head=84a25b3f9e7f55a0d647a6b234c4d8ad287f0b12
main=975a8ee04d5b1af875da5977324c4a514c3180da
merged-tree=fc722eb74efcb72f031a30612b8850ced0a21e40
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out. (ALL TEST SCRIPTS PASSED; the FAIL lines in its log are in-test negative controls, not script failures)
selftests rc=0 selftest_scope.py select --base origin/main: SCOPED -- 51 step(s) run: policy-lint-mutants fragment-check lane-skip-decision probe-bridge owner-only-launcher owner-only-channel field-coverage push-script-decisions app-push app-approval dependency-graph-census verdict-bus budget-raise-gate codeql-leg-scope merge-fast-path temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick selftest-wiring critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-relay record-row-generator review-packet roster-library seat-venv-recipe gh-call-log-shim outside-contract tick-loop beat-job-rows selftest-absorb hooks-setup throwaway-git-helper merge-train pin-rule ci-prelude ci-shards gate-sweep survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants (run through tools/ci/selftest_step.sh from governance.yml run: texts; seven steps (prepr open-pr pr-args beatd update-pr regret-oracle self-tests-outside-seat) failed in my first pass for harness reasons -- the bg launcher's scope file and an unresolved PY expression were missing -- and all seven passed rc 0 on a corrected re-run)
structure rc=0
policy_lint rc=0 brief_lint rc=0
owed-reds rc=0 (print only)
VERDICT: PASS

Notes: merge of origin/main into the head was clean; merge-base 2ebc53eb34cc58fa336d21eba1bacce5fcd34176.
