head=bc888b2a3e65d4aa75610d114d4d296cabcc09f8
target=HEAD
main=ec99a2d6cf23aa24a81d8753db11a57144be346f
merged-tree=81484aab2344f652dc65fa32f135c612f0da1219
run.sh rc=0 MODE: SCOPED -- 38 script(s) run, 3 scoped out.
selftests rc=0 84 step(s) run (driver: tools/ci/selftest_scope.py select = 82 ids, plus scope and launch); all rc 0; selected ids: policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants 
structure rc=0
policy_lint rc=0 brief_lint rc=0
owed-reds rc=0 (print only)
VERDICT: PASS

Notes (no rc is nonzero, so no log tails):
- Gate: "40 TEST SCRIPT(S) PASSED; 2 SCOPED OUT AND NOT RUN" (tests/frontend.py, tests/open_meteo.py). Lines beginning "FAIL" in the run.sh log are negative-control fixture output inside passing scripts (a3:*, a4:*); the scripts exit 0.
- Selftests were run by a local driver that replays each selected governance.yml step's run: block untraced with the selector's ids; job-level env is kept, step env with ${{ }} expressions is dropped, uses: steps are not run. This is approximate, not a byte-for-byte CI run.
- brief_lint prints ERROR lines only from its own negative fixtures; the real tree reports "TOTAL: 0 error(s) across 41 file(s)".
- model=withheld (repository rule: no model identifiers in pushed artifacts).
TOKENS input_tokens=102 output_tokens=21477 cache_creation_input_tokens=74094 cache_read_input_tokens=4573175 turns=51
METER started=2026-12-12T23:05:13Z finished=2026-12-13T00:04:31Z wall_s=3558 logs_bytes=2814159 model=withheld
