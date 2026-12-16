head=dfd5e05be5bce59dff1d836bc997bf2e67757324
target=HEAD
main=ed8258cbcfa9aec655f749244a0d218d11e0afd2
merged-tree=eb30e272e153b4daeffac0836ea030a413bd0b61
run.sh rc=0 MODE: SCOPED -- 35 script(s) run, 6 scoped out.
selftests rc=0 83 step(s): policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes (not verdict lines):
- owed-reds (print only) rc=0; it lists the open reds as recorded in /root/ciproxy-logs/owed_reds.log.
- run.sh: the log holds many "  FAIL" lines. Each belongs to a deliberate negative control inside a harness (for example "a6:list", "hb:positive_control"); each is followed by an "ok ... fails ..." line showing the harness detects that case. Every script's summary reads ALL ... PASSED, and run.sh exited 0. Not treated as failures.
- selftests, first pass: 5 steps (prepr, open-pr, pr-args, beatd, update-pr) exited 1 in 0 s with "bg/lib.sh: No such file" because the runner skipped CI's id-less 'launch' step, which writes that helper. Re-run by executing CI's launch step verbatim with RUNNER_TEMP set and selftest-scope.txt from the selection; all five then exited 0 (prepr 608 passed 0 failed; beatd 166 checks 0 failed; open-pr, pr-args, update-pr each 307 checks 0 failed). The 83-step count above includes them.
- Nonzero rc lines: none after the re-run, so no tails are attached.
- Comms: seat_comms.sh init, ckpt and inbox returned rc=0; the heartbeat loop was started in the background.

TOKENS input_tokens=436 output_tokens=58644 cache_creation_input_tokens=217309 cache_read_input_tokens=16459523 turns=217
METER started=2026-12-16T11:43:39Z finished=2026-12-16T13:46:24Z wall_s=7365 logs_bytes=2855271 model=claude-haiku-5-5
