# ciproxy result: PR #4784 at e8f6db47

head=e8f6db470ff34b8ac58833668230878272b0ac0b
target=HEAD
main=93a8170c3dcef67257f9d7cf7b89527f67badcf8
merged-tree=b02c8030ae95ea2c787de11d83664cba7f22f2d6
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=0 83 scripts (selected by tools/ci/selftest_scope.py select --base 93a8170c; 86 steps run incl. scope/launch/unread, 0 failed): policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants 
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes:
- HEAD equals the PR head (no HEAD-MOVED). origin/main was already an ancestor of HEAD, so the merge was a no-op; merged tree equals HEAD tree.
- Merge driver installed (env_drift.py --install-merge-driver); no conflict.
- run.sh ran with GATE_SCOPE=auto; the mode line is FULL because the diff touches tests/closure.py (gate itself).
- stress.py passed inside the run.sh pass (no re-run needed).
- Self-tests were driven by a local script that runs governance.yml's selected run blocks in order (scope, launch, gated steps, unread) with one RUNNER_TEMP. It ran concurrently with run.sh in the same worktree; timings are not CI timings.
- Nothing in the PR was changed, pushed to its branch, or commented on.

METER started=2026-12-20T21:38:05Z finished=2026-12-20T23:04:58Z wall_s=5213 logs_bytes=23693524 model=claude-haiku-5-5
