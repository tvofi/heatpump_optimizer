head=3576a09334635f82c076698e7246c9ea6204d696
target=HEAD
reproxy=1
main=cd983524fb22e34b93f3c1b56491194a10caefcb
merged-tree=e823500e6b236418babc8879a67500b039e71a4b
run.sh rc=0 MODE: SCOPED -- 37 script(s) run, 4 scoped out.
selftests rc=0 84 step(s) of tools/ci/selftest_scope.py select (scope and launch first; all 86 rc=0): policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall finder-overlap owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup throwaway-git-helper merge-train carry-check-and-the figure-check pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes (not part of the rc lines):
- Merged worktree = HEAD + origin/main (cd98352...). Merge clean, no unmerged paths; merge driver already installed.
- run.sh: the four FAIL-looking lines in its log (a3:roster, a3:orjson, a3:finite, a3:device_class_state_class, a3:no_constructor_defaults) are deliberate negative-control output; each is followed by an "ok ... fails when" line and the script passed. Final summary: "38 TEST SCRIPT(S) PASSED; 4 SCOPED OUT AND NOT RUN".
- Gate lease taken and released (label ciproxy-4251-3576a093).
- owed-reds (print-only): tests/typing, validate/validate-hacs.
- comms: seat_comms.sh init returned non-zero (resumed 718cf06aeb47); non-blocking per addendum step 7.
- Self-tests ran in a second worktree at the merged commit, in CI's order with the scope step's SELFTESTS set to the select list.
METER started=2026-12-12T20:31:36Z finished=2026-12-12T21:37:58Z wall_s=3982 logs_bytes=2914520 model=claude-haiku-5-5
