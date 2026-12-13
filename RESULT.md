head=a7a566c4ebbff11c139cc8dc15d5e85da292334b
target=HEAD
main=2c6ade6f92050c113e04bef97750dab70f43a447
merged-tree=9c8ba89d8dc24319916193d932183a1e1ea536ff
run.sh rc=0 MODE: SCOPED -- 38 script(s) run, 3 scoped out.
selftests rc=0 82 of 82 step(s) (final rc 0 each): policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only; 22 owed-red check names listed, not acted on)
VERDICT: PASS
Notes (env, not a bent check):
- run.sh: 61 harness detail lines begin with FAIL (a3:, a4:, a5:, a6:, a8:, a9:, a10:, a11:, a12:, a13:, a16:, hb:positive_control, hb:changed_save); run.sh exited 0 and its verdict is the exit code. Not triaged line by line here.
- selftests first pass: 54 of 82 failed with `tee: /opt/hpo/runner-temp/...: No such file or directory` because RUNNER_TEMP was unset in this seat (/opt/hpo/runner-temp absent). Re-run of the same step text with RUNNER_TEMP set to a scratch dir: all 54 rc 0. The five waiters (prepr, open-pr, pr-args, beatd, update-pr) and unread needed the launch step run first with a scope file of the 82 ids; launch rc 0, waiters rc 0, bg_unread: 5 started, 0 unread.
- The 54 failing first-pass logs are the first-pass runs; the rerun logs are in the seat scratch dir, not committed.
TOKENS input_tokens=174 output_tokens=35951 cache_creation_input_tokens=102210 cache_read_input_tokens=8960744 turns=87
METER started=2026-12-13T07:30:45Z finished=2026-12-13T09:04:32Z wall_s=5627 logs_bytes=3421304 model=claude-haiku-5-5
