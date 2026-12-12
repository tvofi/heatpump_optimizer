head=2b1930a90cc5a34502cfbd9e812aa5ac54024f30
target=HEAD
main=34f1196f9e2e5507311b30154e405ac13c212272
merged-tree=cb1d709d39f2a688db4c0796fe39e90cbdfb5f42
run.sh rc=0 MODE: SCOPED -- 0 script(s) run, 41 scoped out.
selftests rc=0 46 steps (instrument-self-tests set for this diff): policy-lint-mutants fragment-check probe-bridge owner-only-launcher owner-only-channel field-coverage push-script-decisions app-push app-approval merge-main-bot dependency-graph-census verdict-bus budget-raise-gate codeql-leg-scope temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick selftest-wiring critical-path-and-flow body-patch regret-oracle self-tests-outside-seat record-row-generator review-packet roster-library seat-venv-recipe gh-call-log-shim outside-contract tick-loop beat-job-rows selftest-absorb hooks-setup throwaway-git-helper merge-train pin-rule ci-shards ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes:
- Gate (a): run.sh exit 0; no FAIL lines. Its MODE line is SCOPED (the 41 scoped-out scripts are listed as NOT RUN in its log).
- Self-tests (b): first pass ran all 46 steps; 41 passed, and 5 waiter steps (prepr, open-pr, pr-args, beatd, update-pr) failed rc=1 from a harness gap: my driver skipped the launch step, so lib.sh and the background self-tests never started. Re-run with launch and selftest-scope.txt set from the selection: launch rc=0, and all five waiters rc=0. Those are the results reported above.
- Setup: cloud-setup.sh --check OK; merge of origin/main into HEAD was already up to date (no conflicts).
- owed-reds (e), printed for the record:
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
METER started=2026-12-12T19:22:49Z finished=2026-12-12T20:16:44Z wall_s=3235 logs_bytes=885496 model=claude-haiku-5-5
