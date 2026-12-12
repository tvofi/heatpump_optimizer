head=6cf204ee32f3dd2fdaa6560c4ba55a9b97996f52
target=HEAD
main=34f1196f9e2e5507311b30154e405ac13c212272
merged-tree=daaa6d7fc7d91cde01763ac68a74a8ab8db6f277
run.sh rc=0 MODE: SCOPED -- 35 script(s) run, 6 scoped out.
selftests rc=0 82 scripts: policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

NOTES (not part of the header):
- Gate (run.sh): '37 TEST SCRIPT(S) PASSED; 5 SCOPED OUT AND NOT RUN'. Scoped out: arch_score, frontend, ha_contract, md_tables, open_meteo. layout.py ran (run_always). No script-level failure. The gate log holds 61 '  FAIL ' rows and 12 'ok ... FAIL' rows; all sit inside passing scripts as negative-control output (e.g. ha_contract a3/a4/a5/a8/a9/a10, hb:changed_save), none is a script red.
- Self-tests: first pass ran all 82 with RUNNER_TEMP=/opt/hpo/runner-temp, which does not exist in this container (env failure: 54 steps exited 1 on that). Re-run with RUNNER_TEMP=/root/ci-4226-rt, the selftest-scope.txt file written from the selector's list (what the scope step writes), and the job's launch step run first. The five waiter steps (prepr, open-pr, pr-args, beatd, update-pr) then passed. Final: 82 of 82 exit 0.
- Checks were run as written; none was bent or skipped.
- owed-reds (print only): 22 red/owed entries listed in owed_reds.log.
METER started=2026-12-12T19:48:41Z finished=2026-12-12T21:08:59Z wall_s=4818 logs_bytes=3196281 model=withheld (see chat)
