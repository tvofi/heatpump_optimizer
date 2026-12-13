head=9e8881ea3bc775c7548edc6f4dfa770d3fe1da7f
target=HEAD
main=8938c1bc223d61509b662a87c15188e9ba3813ff
merged-tree=116fc445292021c595946ce24f0392ead40b155b
run.sh rc=0 MODE: SCOPED -- 36 script(s) run, 5 scoped out.
selftests rc=0 82 step(s) all rc 0 (27 first pass; 50 rerun after RUNNER_TEMP provisioned; 5 bg waiters + launch rerun): SCOPED policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

NOTES (environment, not check failures):
- First self-test pass: 55 of 82 steps rc=1 because ambient RUNNER_TEMP=/opt/hpo/runner-temp does not exist on this runner (tee and bg/lib.sh writes failed; hooks-setup's own self-test reported 74 checks, 0 failed). Reran those 55 with RUNNER_TEMP=/root/ciproxy-runner-temp (created). 50 passed; 5 waiters (prepr open-pr pr-args beatd update-pr) needed the launch step, rerun with selftest-scope.txt written from the select output. All then rc 0.
- regret-oracle: PY env held an unexpanded ${{ }} expression under the driver; PY left unset (the step's own replay path), python3 3.14.7.
- Gate: 38 scripts ok, 0 FAIL status lines; 4 scoped out (arch_score, frontend, ha_contract, open_meteo); layout.py ran (run_always).
- owed-reds (print only) rc=0.

TOKENS input_tokens=140 output_tokens=36160 cache_creation_input_tokens=101390 cache_read_input_tokens=6991501 turns=70
METER started=2026-12-13T03:37:39Z finished=2026-12-13T05:04:57Z wall_s=5238 logs_bytes=3384382 model=withheld-per-session-policy
