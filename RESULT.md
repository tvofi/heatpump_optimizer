head=163be34235d00ae3e787e25e39095bef9ee7a1bc
target=HEAD
main=2c6ade6f92050c113e04bef97750dab70f43a447
merged-tree=0f1cdcdfc57a35a7e17ec25d54a45c1f3b058d94
run.sh rc=0 MODE: SCOPED -- 35 script(s) run, 6 scoped out.
selftests rc=0 (82 of 82 selected steps exit 0 on the final pass) policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants 
structure rc=0
policy_lint rc=0 brief_lint rc=0 owed-reds rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes:
- Merge: origin/main (2c6ade6f) was already merged into the branch (commit 01e2c054, by hpo-fixer), so the merge was a no-op and the merged tree equals HEAD's tree. No conflicts.
- Gate (3a): ran with GATE_SCOPE=auto GOLDEN_MODE=drift; 37 scripts passed, 5 scoped out, 0 real failures. The log holds 61 lines starting "  FAIL", all in self-test negative-control rows paired with ok rows (e.g. a3:roster, a4:bridged); the suite's own summary is "37 TEST SCRIPT(S) PASSED".
- Gate lease: the 30-minute lease expired once mid-run; re-taken under the same label (no run was refused).
- Self-tests (3b): the first pass gave 55 non-zero exits that were environment, not code: (a) /opt/hpo/runner-temp did not exist (tee and bg paths), (b) GitHub ${{ }} expressions were not evaluated (regret-oracle, exit 127), (c) the five waiter steps (prepr, beatd, open-pr, pr-args, update-pr) need the "launch" starter step to write bg/lib.sh. Fixes, none to the code: created /opt/hpo/runner-temp; wrote its selftest-scope.txt from select's output; reran all 82 (second pass: 6 non-zero, the waiters, then regret-oracle with PY unset). Third pass ran launch plus those 6 steps; all exit 0.
- Brief lint and policy lint: rc 0 on the merged tree.
- Structure ratchet: "STRUCTURE RATCHET PASSED".

TOKENS input_tokens=176 output_tokens=36818 cache_creation_input_tokens=99023 cache_read_input_tokens=8915879 turns=88
METER started=2026-12-13T07:45:45Z finished=2026-12-13T09:51:27Z wall_s=7542 logs_bytes=3674571 model=claude-haiku-5-5
