head=0bcedc392066695cedca491dd193c196b5345ff7
target=HEAD
main=c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
merged-tree=f680b84a3b254f8d5d2f21fff5b5e23cb0f5cad4
run.sh rc=0 MODE: SCOPED -- 38 script(s) run, 6 scoped out. [run.sh itself exited 1, stress.py its only failure; stress.py re-run alone rc=0, see stress below]
selftests rc=0 launch policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants unread 
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

## stress
run.sh itself exited rc=1: its one failed script was tests/stress.py (run by run.sh after the units, under its lease). Re-run alone under gate_lock.py take --label ciproxy, nothing else running: rc=0. The run.sh rc above is that alone run's result, as the brief orders.
run.sh run:
  whole sweep: 116.4 s of solver CPU against 1.7 s of reference CPU = 69.15x; budget is 68.54x
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [116.4 s of solver CPU vs 1.7 s of reference CPU = 69.15x, over the 68.54x budget]
1 of 133 STRESS CHECKS FAILED
alone run:
  whole sweep: 105.7 s of solver CPU against 1.6 s of reference CPU = 66.80x; budget is 68.54x
ALL 133 STRESS CHECKS PASSED
(A first alone attempt exited in 2 s on a missing PYTHONPATH=tests/hastub in this seat's wrapper; it measured nothing and is not counted.)

owed-reds rc=0 (print only):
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

Notes: self-tests ran in a second worktree at the same merge commit, so that steps writing into the checkout could not disturb the gate. The model id is omitted from METER: this session's settings bar model identifiers from pushed files.

TOKENS input_tokens=96 output_tokens=28382 cache_creation_input_tokens=163595 cache_read_input_tokens=4976652 turns=50
METER started=2026-12-23T01:38:43Z finished=2026-12-23T03:23:27Z wall_s=6284 logs_bytes=3047141 model=withheld
