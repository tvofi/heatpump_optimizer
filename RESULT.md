head=40689c631895d5795e6582d373d98bfbef7f9adf
target=HEAD
main=9c732e5dc2d94d094e68fb9669f5ffa3a85e2f2e
merged-tree=cae368a17c985ec07274adde80930fc2b85c3147
run.sh rc=0 MODE: SCOPED -- 31 script(s) run, 10 scoped out.
selftests rc=0 (82 of 82 selected steps rc=0 after rerun; policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes (not part of the verdict):
- Merge: origin/main (9c732e5d) already an ancestor of HEAD; "Already up to date", no conflict; merged tree equals HEAD tree.
- run.sh: 33 test script(s) PASSED, 9 scoped out and not run (its own summary line). The FAIL lines in its log are negative-test arms the suites expect (e.g. a3:roster, a4:bridged); the run's exit code is 0.
- owed-reds (print only) rc=0.
- First pass: prepr, open-pr, pr-args, beatd, update-pr rc=1. Environment failure in my runner, not the PR: those steps source $RUNNER_TEMP/bg/lib.sh, which the `launch` step writes only once selftest-scope.txt lists the chosen ids. Seeded that file, re-ran `launch`, then the five steps: all rc=0 (prepr 607 passed, pr_args 307 checks).
  First-pass logs:
--- prepr (first pass, superseded): /home/user/ciproxy-logs/steps/prepr.sh: line 1: /home/user/ciproxy-runner-temp/bg/lib.sh: No such file or directory
--- open-pr (first pass, superseded): /home/user/ciproxy-logs/steps/open-pr.sh: line 2: /home/user/ciproxy-runner-temp/bg/lib.sh: No such file or directory
--- pr-args (first pass, superseded): /home/user/ciproxy-logs/steps/pr-args.sh: line 2: /home/user/ciproxy-runner-temp/bg/lib.sh: No such file or directory
--- beatd (first pass, superseded): /home/user/ciproxy-logs/steps/beatd.sh: line 2: /home/user/ciproxy-runner-temp/bg/lib.sh: No such file or directory
--- update-pr (first pass, superseded): /home/user/ciproxy-logs/steps/update-pr.sh: line 2: /home/user/ciproxy-runner-temp/bg/lib.sh: No such file or directory
TOKENS input_tokens=128 output_tokens=29818 cache_creation_input_tokens=97692 cache_read_input_tokens=6899195 turns=64
METER started=2026-12-13T05:29:01Z finished=2026-12-13T06:40:41Z wall_s=4300 logs_bytes=2745164 model=claude-haiku-5-5
