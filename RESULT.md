head=ccb62e6461b2e6558677dbc89e9ab6ef50f9dd1a
target=HEAD
main=b6d3339453a3f6c1506da57cf74d2e717871498e
merged-tree=456556ffe4cd145965e733a40a363b17ef839f7e
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out. (ALL TEST SCRIPTS PASSED)
selftests rc=0 84 step(s) run, 0 failing: selftest_scope.py select --base origin/main --head HEAD chose 82 steps (MODE: SCOPED -- 82 step(s) run); the job's launch and unread steps ran with them. Steps: policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants launch unread
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes:
- owed-reds (print only, rc=0), last lines:
tests / coverage-ratchet
tests / fast (3.14)
tests / mutation
tests / typing
validate / validate-hacs
- run.sh: the FAIL-prefixed lines in its log are assertions inside fixtures of passing tests (exit 0), not script failures.
- Self-tests ran with SELFTEST_TRACE unset (not a push to main), so strace, drift and absorb did not run; the job runs them only on a push to main.
- Model id withheld from this pushed artifact per the system rule on identifiers in pushed artifacts.
METER started=2026-12-12T17:00:31Z finished=2026-12-12T17:56:52Z wall_s=3381 logs_bytes=2789918 model=not-recorded
