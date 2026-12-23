head=5f34c4dd35ed13869f174331deaf0b61a053b0e5
target=5f34c4dd35ed13869f174331deaf0b61a053b0e5
main=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
merged-tree=bcaac74c23e30ed61c180ff8b52a9b64214663d2
run.sh rc=0 MODE: SCOPED -- 35 script(s) run, 9 scoped out.
selftests rc=0 launch policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants unread
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes
- The merge of main was a no-op (head already contained 733cc7fc). At report time main had moved to 0f2e930cbddc3760ee70303740ea849630bfac27; that newer main was not tested.
- run.sh tail: 37 TEST SCRIPT(S) PASSED; 8 SCOPED OUT AND NOT RUN. No script failed. stress.py passed first time in run.sh's alone phase, after the self-tests had finished; no re-run was needed.
- run.log holds "FAIL a3:*" lines. They are the planted negative arms of the A3 checks' own test, each followed by an ok line; none is a script failure.
- Self-tests: MODE: SCOPED, 83 steps selected, plus launch and unread; run from a twin worktree at the same commit, because policy-lint-mutants writes into its checkout while the gate reads one. regret-oracle's PY was the seat's python3, not setup-python's.
- brief_lint: a first run was killed (rc=124) by this seat's own 230 s limit under load; the unlimited re-run gave rc=0, reported above.
- owed-reds rc=0 (record only), printed:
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

Mutation pins (inbox NOTE 1), each run of tests/features_surface.py, the script both ledger rows name:
- control, unmutated: rc=0
- process_plant.py _add_sources GUARD_OFF bca84bf0 (if False:): RED, rc=1, 3 of 846 checks failed
- process_plant.py wood_tank_volume_l RETURN_DEL 9db42b4b (pass): RED, rc=1, by an uncaught TypeError in topology.py render_text_summary (None formatted), not by a named check

TOKENS input_tokens=86 output_tokens=21736 cache_creation_input_tokens=143455 cache_read_input_tokens=3710210 turns=44
METER started=2026-12-23T08:37:13Z finished=2026-12-23T10:21:48Z wall_s=6275 logs_bytes=25433457 model=withheld
