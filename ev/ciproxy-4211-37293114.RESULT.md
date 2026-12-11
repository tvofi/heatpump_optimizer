head=37293114e6f9b5f1bdb9c39e5a074c34bc9862f3
main=3fe682eb283976047bcb9c9900f2a87886bb389a
merged-tree=80d87f1e126b6e79cd05b6b10927fd8a1aaa1904
run.sh rc=0 MODE: SCOPED -- 31 script(s) run, 10 scoped out.
selftests rc=0 43 steps selected by selftest_scope.py select --base origin/main, all ok (policy-lint-mutants fragment-check probe-bridge owner-only-launcher owner-only-channel field-coverage push-script-decisions app-push app-approval dependency-graph-census verdict-bus budget-raise-gate codeql-leg-scope temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick critical-path-and-flow body-patch regret-oracle self-tests-outside-seat record-row-generator review-packet roster-library seat-venv-recipe gh-call-log-shim outside-contract tick-loop selftest-absorb hooks-setup throwaway-git-helper merge-train pin-rule ci-shards ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes: run.sh log holds "FAIL a3:..." lines; they are planted negative controls inside passing scripts (run.sh rc 0, "33 TEST SCRIPT(S) PASSED"). The scope printed 43 steps; selftest_step.sh was not used (each step's run: text was executed under bash -eo pipefail with the detached self-tests started by the launch step's own text).
owed-reds (print only, rc=0): arch-score, budget-raise-gate, codeql (actions, javascript-typescript, python), ... (full list in the seat log).
