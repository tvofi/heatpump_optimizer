head=7ed74a6f79430dd70320a05602a2d8526336c9c8
target=HEAD
main=a331d3f6988c0b5738ed975c3dce9c477e4c4af2
merged-tree=986d51cdbae311af06837ffc75547f80823fe0dd
run.sh rc=0 MODE: SCOPED -- 19 script(s) run, 22 scoped out.
selftests rc=0 82 of 82 selected steps (policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=1
VERDICT: FAIL

## Notes
- Merge: origin/main was already an ancestor of the PR head ("Already up to date"); the merged tree is the head tree.
- run.sh: 21 test scripts passed, 22 scoped out. The 54 "FAIL" lines in its log are the scripts' own negative-control rows ("ok ... fails a ..."); no script failed. hb:positive_control is a timing check that passed on retry (try 2 of 2) under host load.
- selftests: the 82 ids come from tools/ci/selftest_scope.py select (base = merge-base). Steps were run from governance.yml run: text with SELFTEST_TRACE unset. The launch step ran first; its five waiters (prepr, open-pr, pr-args, beatd, update-pr) failed in the first pass only because launch had not run, and passed in a second pass after it.
- closure-no-copies: COPY-CLAIMED tests/entities.py defines '_thermal_save', which is production's config_flow._thermal_save. This is the only failing check.

## closure-no-copies last 60 lines
COPY-CLAIMED: tests/entities.py defines '_thermal_save', which is production's config_flow._thermal_save

1 test-file symbol(s) share a name with production.
A test must import the production symbol, not re-implement
it: an assertion against a copy fails when the copy changes,
not when production does. See tests/README.md -- 'import the
real thing'.

TOKENS input_tokens=106 output_tokens=19197 cache_creation_input_tokens=83171 cache_read_input_tokens=5048416 turns=53
METER started=2026-12-13T08:04:10Z finished=2026-12-13T08:52:23Z wall_s=2893 logs_bytes=2532017 model=claude-haiku-5-5
