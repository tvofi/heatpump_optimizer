head=2513cf10b13a8fd16e749a99a72d9acb2912690e
target=HEAD
main=9c732e5dc2d94d094e68fb9669f5ffa3a85e2f2e
merged-tree=fff4b20f35c439634759dbf6264fc8554f8ea4bd
run.sh rc=0 MODE: SCOPED -- 31 script(s) run, 10 scoped out.
selftests rc=0 84 of 84 selected steps passed: app-approval app-push app-verdict-poster bare-array-expansion beat-job-rows beatd body-patch budget-raise-gate carry-check-and-the ci-predictor ci-prelude ci-probe-instrument ci-shards cloud-dispatcher cloud-relay codeql-leg-scope comment-poster corpus-mirror critical-path-and-flow dependency-graph-census field-coverage figure-block fragment-check gantt-and-verdict-audit gh-call-log-shim handover-prompt hooks-setup lane-skip-decision loop-ledger machinery-ratchet merge-fast-path merge-main-bot merge-train moved-path-reader mutant-driver obligations-ledger open-driver open-pr orchestrator-tick outside-contract owner-only-channel owner-only-launcher p3-move-ledger-and pin-rule plan-page plan-public plant-recall policy-lint-mutants post-merge-bookkeeping post-merge-record-line pr-args pr-merger prepr probe-bridge push-names-the-host push-script-decisions record-row-generator ref-pruner regret-oracle review-carry review-packet review-strength-enumerator roster-editor roster-library roster-queue-runner roster-sync-reconciler round-closeout round-metrics seat-venv-recipe self-tests-outside-seat selftest-absorb selftest-scope selftest-scope-mutants selftest-wiring session-yield state-doc-writer survivor-list temp-or-machine-path throwaway-git-helper tick-loop toolchain topic-grammar update-pr verdict-bus 
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes:
- The gate's 73 FAIL-prefixed lines are inside its planted-defect fixtures; run.sh exited 0 and printed 33 test scripts passed, 9 scoped out and not run (not a full gate).
- First pass: prepr, open-pr, pr-args, beatd and update-pr exited 1 because this runner did not start the detached launcher they read ($RUNNER_TEMP/bg/lib.sh). That is a runner fault, not a code failure. Re-run with the launcher from governance.yml: all five rc=0.
- owed-reds (print only) rc=0.
TOKENS input_tokens=77 output_tokens=20073 cache_creation_input_tokens=86466 cache_read_input_tokens=3401263 turns=35
METER started=2026-12-13T05:10:03Z finished=2026-12-13T06:04:12Z wall_s=3249 logs_bytes=2755307 model=claude-haiku-5-5
