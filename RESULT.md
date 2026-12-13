head=db4c8c6ffa8d763f12c9871a87c9eb0aba245133
target=HEAD
main=5c7dbfa97ddc23cdb91d9c6f0ade8e4ba96013e3
merged-tree=416bd508e194d3150e9829068411bfa581e011bf
run.sh rc=0 MODE: SCOPED -- 38 script(s) run, 3 scoped out.
selftests rc=0 82 step(s) of the instrument-self-tests job (selftest_scope select --base origin/main --head HEAD): policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes (not part of the verdict lines):
- run.sh: 40 test script(s) PASSED; 2 scoped out and not run (tests/arch_score.py, tests/ha_contract.py); tests/layout.py ran as run_always. Its log contains 73 lines with the text FAIL; these are negative-control rows printed inside scripts that passed (the script verdicts and rc=0 are the gate's own). Log: ~/ciproxy-logs/runsh.log.
- selftests: the first pass ran 84 entries and 55 returned non-zero for harness reasons, not code reasons: RUNNER_TEMP was unset (session-yield, figure-block, budget-raise-gate and about 40 others print "self-test: N passed, 0 failed" and then fail the job's own grep, which needs $RUNNER_TEMP), the ${{ steps.regret-oracle-python.outputs.python-path }} expression is unevaluated outside Actions (rc=127), and the five steps that read the detached launch step (prepr, open-pr, pr-args, beatd, update-pr) needed the launch step to run first with selftest-scope.txt present. With RUNNER_TEMP set, the expression replaced by python3, and launch run first, all 82 returned rc=0. Logs: ~/ciproxy-logs/st/*.log, *.retry.log, *.bg.log. Step runs were a local approximation of the CI job (no strace, no GitHub env beyond RUNNER_TEMP/GITHUB_WORKSPACE/CI); the rc values are the step run blocks' exit codes.
- structure: STRUCTURE RATCHET PASSED. policy_lint: 0 error(s) across 58 policy file(s). brief_lint: 0 error(s), 0 warning(s).
- owed-reds (printed for the record, rc=0): ~/ciproxy-logs/owed_reds.log.
- closure no-copies: no test file defines a symbol production also defines.
- Gate lease: taken under label ciproxy-4175-db4c8c6f and released after the run.
- No file in the PR was changed, no push to the PR branch, no comment on the PR, no PR opened.
TOKENS input_tokens=210 output_tokens=39873 cache_creation_input_tokens=112661 cache_read_input_tokens=11395197 turns=105
METER started=2026-12-13T10:28:58Z finished=2026-12-13T11:48:00Z wall_s=4742 logs_bytes=3424795 model=claude-haiku-5-5
