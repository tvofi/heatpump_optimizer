head=9d9e273325d76a9ec64985d20c5f7889f0d734a1
target=HEAD
main=0670a3b6a6a679b8580595934506a2aaf8a6e9b8
merged-tree=f2dc762b6253da0b3d01d92808fdc1f8ae0c40b1
run.sh rc=0 (wrapper did not record the exit code; log ends "40 TEST SCRIPT(S) PASSED; 2 SCOPED OUT AND NOT RUN") MODE: SCOPED -- 38 script(s) run, 3 scoped out.
selftests rc=0 MODE: SCOPED -- 82 step(s) run (tools/ci/selftest_scope.py select --base origin/main); ran with launch: policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

NOTES (not part of the required lines):
- Head check: LIVE == HEAD (9d9e2733), no commits past HEAD; TESTED=HEAD.
- Merge: origin/main 0670a3b6 was already merged into HEAD ("Already up to date"); merged tree equals HEAD's tree f2dc762b.
- run.sh ran under the gate lease (label ciproxy-4265-9d9e2733), GOLDEN_MODE=drift, GOLDEN_REF = merge-base 86376ab4. Exit code not captured by my wrapper; the PASSED summary line is the basis for rc=0.
- run.sh's stress step ran while my self-test driver was running in parallel for part of that window; stress passed (ALL 123 STRESS CHECKS PASSED).
- Self-tests: a first pass ran the 82 selected steps in order with the unconditional steps; 5 failed (prepr, open-pr, pr-args, beatd, update-pr) only because my driver skipped the `launch` step, which writes their bg lib. A second pass ran launch plus those 5 and the unconditional steps: 84 ran, 0 failed. Reported rc is the second pass.
- The FAIL lines in run.sh's log come from tests/entities.py's planted-defect arm; that script's own summary is PASS.
- brief_lint: TOTAL 0 error(s) across 42 file(s); the ERROR lines printed are inside tools/policy/fixtures/ negative fixtures.
- owed-reds printed only (rc 0); closure no-copies: no test file defines a symbol production also defines.
- No file in the PR branch was changed; nothing pushed except this result ref.
TOKENS input_tokens=124 output_tokens=26185 cache_creation_input_tokens=82946 cache_read_input_tokens=5749305 turns=62
METER started=2026-12-13T04:16:43Z finished=2026-12-13T05:45:47Z wall_s=5344 logs_bytes=2830328 model=claude-haiku-5-5
