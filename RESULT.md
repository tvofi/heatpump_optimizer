head=b0130248dd36a25dffe8029bed9ef701b1e9daa0
target=HEAD
main=884ac91c80b41cb9b7d40d73830bf97e43f94684
merged-tree=aa06ca295c84e4b5442fe4e1b8fb9f0f5ee06901
run.sh rc=0 MODE: SCOPED -- 32 script(s) run, 9 scoped out.
selftests rc=0 82 of 82 gated steps (+ launch): policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

## Notes
- Merge: origin/main 884ac91c merged into HEAD cleanly (drivers resolved the claim files; no conflict). Worktree ../ciproxy-4249-wt.
- run.sh: 34 test scripts passed, 8 scoped out (not run). Every 'FAIL a16:' line in the log is a negative-control arm of the nightly A16 judge; each is followed by its own verdict line and run.sh exited 0.
- Self-tests, environment: the first pass (cwd runner, RUNNER_TEMP unset) had 53 steps exit nonzero, all because they write under $RUNNER_TEMP (/opt/hpo/runner-temp, absent here) and the PR-tool waiters read the launch step's output, which needs the scope list. Reran all of them with RUNNER_TEMP set to the scratchpad, the scope list written to it, and the launch step run first. Every step then exited 0. Original and rerun logs are in the scratchpad st/ directory.
- owed-reds (print only): arch-score, budget-raise-gate, codeql (3 legs), gate, governance env-matrix/policy-docs/wave-script, hassfest, pr-contract, tests arch-instrument/briefs/browser/closure-scope/closures/coverage/coverage-ratchet/fast (3.14)/mutation/typing, validate-hacs.
- Gate lease ciproxy-4249 taken and released. Comms: seat_comms init and checkpoint run; heartbeat started in background.
- Nothing in the PR branch was changed; no PR was opened or commented on.

TOKENS input_tokens=178 output_tokens=34851 cache_creation_input_tokens=97792 cache_read_input_tokens=9250629 turns=89
METER started=2026-12-13T00:18:15Z finished=2026-12-13T02:04:59Z wall_s=6404 logs_bytes=3388140 model=claude-haiku-5-5
