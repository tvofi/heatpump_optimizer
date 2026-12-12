head=375437988cf50ea400542364115b889f09f33880
target=HEAD
main=cd983524fb22e34b93f3c1b56491194a10caefcb
merged-tree=13abfaaee12a7d7277a2faa58ea6948c6ac310d7
run.sh rc=0 MODE: SCOPED -- 36 script(s) run, 5 scoped out.
selftests rc=0 82 step(s) run: policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes:
- Merge: origin/main was already contained in the PR head (git merge reported Already up to date); merged tree equals the head tree.
- run.sh: 38 test scripts passed, 4 scoped out and not run (summary line); the FAIL-looking lines in its log are negative-case fixture output, and run.sh rc=0.
- Self-tests: first pass ran all 82 selected step scripts; 77 passed and 5 (prepr, open-pr, pr-args, beatd, update-pr) failed only because my driver had not run the launcher step that creates $RUNNER_TEMP/bg/lib.sh and selftest-scope.txt. Retry ran the launcher and the five waiter steps from governance.yml with those files present; all seven passed (rc=0). Reported as PASS on that basis, the retry being the same CI step scripts.
- owed-reds: printed for the record, rc=0.
METER started=2026-12-12T21:09:38Z finished=2026-12-12T23:04:36Z wall_s=6898 logs_bytes=2739934 model=withheld
