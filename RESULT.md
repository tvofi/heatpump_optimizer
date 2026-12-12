head=6cf204ee32f3dd2fdaa6560c4ba55a9b97996f52
target=HEAD
main=cd983524fb22e34b93f3c1b56491194a10caefcb
merged-tree=60c8af990ba5b7d4fa67d0aed75a569c1094864f
run.sh rc=0 MODE: SCOPED -- 35 script(s) run, 6 scoped out.
selftests rc=0 84 steps run, 0 failed (the 82 selected ids plus launch and unread): policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Nonzero rc: none, so no log tails are attached.

Notes on the run (harness, not verdict-changing):
- Merged worktree: the PR head 6cf204ee was merged with origin/main cd983524 (merge commit 097fd841); no conflicts. The PR head was unchanged at pull time (LIVE = HEAD), so TESTED=HEAD.
- run.sh: the 61 lines matching FAIL in its log are planted-failure arms of the checks (each is followed by an ok line confirming the checker refused it). The script result is "37 TEST SCRIPT(S) PASSED; 5 SCOPED OUT".
- Self-tests: the job's steps were run in declared order with the workflow's if-conditions evaluated locally. uses: steps (setup-node, setup-python) were not run. For regret-oracle, PY was set to python3 in place of the setup-python output. A first self-test attempt had a harness bug (the scope file was not written, so detached runs never started; job-level SELFTEST_TRACE overrode the untraced setting). Its failures (prepr, open-pr, pr-args, beatd, update-pr rc=1; regret-oracle rc=127) are superseded by the clean second run above and are not part of this verdict.
- The model identifier is withheld from this artifact per session policy.

METER started=2026-12-12T20:58:50Z finished=2026-12-12T23:05:32Z wall_s=7602 logs_bytes=3511837 model=withheld
