head=ed6ec9e0bbe4e46ee38c4f7f46e939fed38ad141
target=HEAD
main=06ec32cd4eb813ca492a43e1ff22a73c467993b7
merged-tree=500a72202ab0cde425322723b931350ffd57ff38
run.sh rc=0 MODE: SCOPED -- 35 script(s) run, 6 scoped out.
selftests rc=0 82 script(s) run (selftest_scope select for this diff): app-approval app-push app-verdict-poster bare-array-expansion beatd body-patch budget-raise-gate carry-check-and-the ci-predictor ci-prelude ci-probe-instrument ci-shards cloud-dispatcher cloud-relay codeql-leg-scope comment-poster corpus-mirror critical-path-and-flow dependency-graph-census field-coverage figure-block fragment-check gantt-and-verdict-audit gh-call-log-shim handover-prompt hooks-setup lane-skip-decision loop-ledger machinery-ratchet merge-fast-path merge-main-bot merge-train moved-path-reader mutant-driver obligations-ledger open-driver open-pr orchestrator-tick outside-contract owner-only-channel owner-only-launcher p3-move-ledger-and pin-rule plan-page plan-public plant-recall policy-lint-mutants post-merge-bookkeeping post-merge-record-line pr-args pr-merger prepr probe-bridge push-names-the-host push-script-decisions record-row-generator ref-pruner regret-oracle review-carry review-packet review-strength-enumerator roster-editor roster-library roster-queue-runner roster-sync-reconciler round-closeout round-metrics seat-venv-recipe self-tests-outside-seat selftest-absorb selftest-scope selftest-scope-mutants session-yield state-doc-writer survivor-list temp-or-machine-path throwaway-git-helper tick-loop toolchain topic-grammar update-pr verdict-bus
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes (not part of the verdict lines):
- LIVE pull/4226/head == HEAD ed6ec9e0; TESTED=HEAD. Merged worktree: origin/main 06ec32cd merged into HEAD (clean, 20 files), merge commit 84e40cf2.
- run.sh: "37 TEST SCRIPT(S) PASSED". Scoped out by closure and NOT run: arch_score, frontend, ha_contract, md_tables.mjs, open_meteo. layout.py ran (run_always). Tracebacks in the log are negative-test output inside passing scripts.
- selftests: first pass ran the five waiter steps (prepr, beatd, open-pr, pr-args, update-pr) without their launch step; they failed rc=1 on a missing lib.sh. Re-run with launch first and each waiter's own run text: all rc=0. The 77 non-waiter self-tests passed in the first pass.
- owed-reds (print only, merge_train.py owed-reds rc=0):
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

METER started=2026-12-12T17:20:49Z finished=2026-12-12T19:32:11Z wall_s=7882 logs_bytes=3015039 model=withheld
