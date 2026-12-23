head=dd42e81ccac9f774cf0dc654fcc17946874ed425
target=HEAD
main=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
merged-tree=a875bf5e8996f9f6e022d9319d75c11f95213a4a
run.sh rc=0 MODE: SCOPED -- 38 script(s) run, 6 scoped out.
selftests rc=0 launch policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants unread
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

== owed-reds rc=0 (for the record)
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
== notes
- Self-tests ran in three sibling worktrees at the same merged commit (same tree), each step from the root at its tracked path, one shared RUNNER_TEMP, `launch` first. They ran up to three at a time beside the gate, not in line as CI runs them; `unread` ran after the five waiters but before merge-train, selftest-scope-mutants and ci-predictor had ended.
- NOT CAUSED BY THIS PR (it changes nothing under tools/ or .github/): the step selftest-scope-mutants exits 0 but is vacuous for `scope` mutants on Python 3.14. tools/ci/selftest_scope_mutants.sh runs each through `exec(...)` into a plain dict, so the pool in selftest_scope.py cannot pickle `_fold_worker` (`it's not found as __main__._fold_worker`) and the self-test dies whatever the mutation: 51 PicklingError lines over 57 mutants. Null control, unmutated selftest_scope.py: run directly rc=0 (185 checks, 0 failed); through that same exec line rc=1.
- METER model is withheld: this seat's environment forbids a model identifier in anything pushed.
TOKENS input_tokens=102 output_tokens=32406 cache_creation_input_tokens=151878 cache_read_input_tokens=3959981 turns=52
METER started=2026-12-23T07:49:32Z finished=2026-12-23T09:18:28Z wall_s=5336 logs_bytes=3182497 model=withheld
