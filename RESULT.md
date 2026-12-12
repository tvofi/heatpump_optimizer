head=2571f50fa14161b7f1ff883bd3b77bac89862014
target=HEAD
main=06ec32cd4eb813ca492a43e1ff22a73c467993b7
merged-tree=193bf95a3777d7da120af83fbe3ef7c16e75ca68
run.sh rc=0 MODE: SCOPED -- 32 script(s) run, 9 scoped out.
selftests rc=0 85 step(s) run: policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick selftest-wiring review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop beat-job-rows selftest-absorb hooks-setup throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gate-sweep gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes (not part of the verdict lines):
- Merged worktree at merge commit 693faa8899591cda3ff5e41329387dc91d960dbf (HEAD merged with origin/main 06ec32cd); merge clean, no conflicts.
- run.sh: 34 test script(s) passed; the FAIL lines in its log are planted-defect fixtures printed by the checkers, each followed by an ok line asserting the refusal. Gate rc=0.
- selftests: the five steps that wait on detached self-tests (prepr, open-pr, pr-args, beatd, update-pr) first returned 1 because the driver had not written the scope file the launch step reads; re-run after writing it, all returned 0, and unread returned 0. Only the re-run logs are counted.
- owed-reds (merge_train.py, print only) rc=0.
METER started=2026-12-12T18:03:45Z finished=2026-12-12T19:12:52Z wall_s=4147 logs_bytes=2749543 model=claude-haiku-5-5
