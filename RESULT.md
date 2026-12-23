head=b2b7a0e824469d50239a3add71bc1e3f8e76e557
target=HEAD
main=6502411cdb458605dea7a4404789603bb46815ff
merged-tree=7828a7925898405fb05cce5341c64e2da2208e70
run.sh rc=0 MODE: SCOPED -- 2 script(s) run, 42 scoped out.
selftests rc=0 49 scripts run (launch first): launch policy-lint-mutants fragment-check probe-bridge round-metrics owner-only-launcher owner-only-channel field-coverage push-script-decisions app-push app-approval merge-main-bot dependency-graph-census verdict-bus budget-raise-gate codeql-leg-scope temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick selftest-wiring review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat record-row-generator review-packet roster-library seat-venv-recipe gh-call-log-shim outside-contract tick-loop beat-job-rows selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train pin-rule ci-shards ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes (not part of the header lines):
- run.sh's own summary reads "5 TEST SCRIPT(S) PASSED; 41 SCOPED OUT AND NOT RUN" with rc=0; that differs from the MODE line above (2 script(s) run). Both are verbatim from the log; the reviewer should read the log.
- run.sh printed many lines beginning "FAIL" (a3:, a4:, a5:, a6:, a8:, a9:, a11:, a12:, a13:, hb:) inside its output; run.sh still exited 0. Not individually re-verified here.
- The five waiter steps (prepr, open-pr, pr-args, beatd, update-pr) first returned rc=1 in 0 s because this replay had not written $RUNNER_TEMP/selftest-scope.txt, which the launch step reads. That was a replay fault. The file was written, launch re-run, and the five waiters re-run: all rc=0 (prepr 1006 s, update-pr 170 s).
- Not run in this replay: tests/harness_headers.py time-bound path (no harness rc failure occurred, so it was not needed).
- Environment: python3 3.14.7; PYTHONPATH=tests/hastub; PREPR_SKIP_CODE/PREPR_SKIP_CLOSURES unset for self-tests; one RUNNER_TEMP per replay; gate lease taken as label ciproxy (run.sh started without HPO_GATE_LOCK_LABEL).


METER started=2026-12-23T11:36:39Z finished=2026-12-23T12:49:32Z wall_s=4373 logs_bytes=1154284 model=claude-haiku-5-5
TOKENS input_tokens=134 output_tokens=84330 cache_creation_input_tokens=438169 cache_read_input_tokens=4714389 turns=66
