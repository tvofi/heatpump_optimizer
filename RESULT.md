head=6ca319baea0f518493b35bff689ccec5170bcead
target=6ca319baea0f518493b35bff689ccec5170bcead
main=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
merged-tree=69efed0ae3b6e548c30c5473d96598ef37f8e293
run.sh rc=0 MODE: SCOPED -- 7 script(s) run, 37 scoped out.
selftests rc=0 137 steps, FULL: scope launch selftest-scope-mutants fragment-check lane-skip-decision probe-bridge plan-public outside-intake bottleneck-alert scorecard toolchain replay_draws round-metrics token-ledger session-yield plant-recall finder-overlap policy-lint-mutants owner-only-launcher leak-detectors owner-only-channel corpus-mirror field-coverage day-chart comment-poster record-predicate-sweep push-script-decisions loop-ledger app-approval merge-main-bot app-push figure-block dependabot-merge-decision dependency-graph-census superseded-run-canceller app-verdict-poster budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host sweep-template orchestrator-tick selftest-wiring review-strength-enumerator critical-path-and-flow body-patch regret-oracle verdict-bus ci-watcher cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner owed-line-reader topic-grammar detached-launcher delivery-row-writer failure-log-reader features-block mutant-driver handoff-push handover-prompt pr-merger moved-path-reader plan-table gantt-drift plan-page dispatch-cap ci-priority open-driver seat-gen proof-watcher ref-pruner round-closeout programme-pulse record-row-generator gh-read-run resume-renderer review-packet review-carry roster-editor roster-ops-mutation-harness stamp-round-close-mutation ledger-mutation-harness mandate-guard-mutation-harness roster-library roster-sync-reconciler twin-run-reader seat-venv-recipe gh-call-log-shim cloud-setup-profile state-doc-writer outside-contract self-tests-outside-seat heartbeat-andon beat-job-rows selftest-absorb tick-loop offline-spy agy-local-ports throwaway-git-helper merge-train head-readiness carry-check-and-the hooks-setup figure-check figure-census pin-rule github-rest-client ci-prelude train-launcher gate-predicate ci-shards code-scanning-alert-lister gate-sweep sweep-driver ruleset-cut-over-instrument survivor-list ci-probe-instrument code-scanning-wait gantt-and-verdict-audit local-alert-lister alert-lister-mutants selftest-scope ci-predictor open-pr pr-args beatd update-pr prepr unread
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes:
- gate.log holds 58 indented `FAIL` lines. They sit in the output of tests/entities.py, which exited 0; the a3 block, read in full, is planted negative controls, each asserted by a following `ok ... fails ...` line.
- tests/stress.py was scoped out, so no leased alone-run was owed.
- Self-tests: launch ran first, one RUNNER_TEMP throughout, tracing off as on a pull request. To shorten the wall the other steps were drained by up to four workers, each in its own worktree of the same merged commit; the five waiters and the unread check ran last. The gate ran beside them in its own worktree. No step was re-run. GH_TOKEN was unset for them, as in the CI job.
- owed-reds (print only) rc=0:
    arch-score / arch-score
    budget-raise-gate / budget-raise-gate
    codeql / Analyze (actions)
    codeql / Analyze (javascript-typescript)
    codeql / Analyze (python)
    gate
    governance / env-matrix
    governance / policy-docs
    governance / wave-script
    hassfest / hassfest
    pr-contract / pr-contract
    tests / arch-instrument
    tests / briefs
    tests / browser
    tests / closure-scope
    tests / closures
    tests / coverage
    tests / coverage-ratchet
    tests / fast (3.14)
    tests / mutation
    tests / typing
    validate / validate-hacs

TOKENS input_tokens=43 output_tokens=15113 cache_creation_input_tokens=102352 cache_read_input_tokens=1923486 turns=23
METER started=2026-12-23T08:12:13Z finished=2026-12-23T08:49:44Z wall_s=2251 logs_bytes=1979948 model=omitted (this session's rules keep the model id out of pushed content)
