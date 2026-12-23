head=d7bd2488e2c120f28673ec6a77ea4eaccef149d7
target=d7bd2488e2c120f28673ec6a77ea4eaccef149d7
main=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
merged-tree=4ec8a6f70e86d514089a748a6199780b6360a01c
run.sh rc=0 MODE: SCOPED -- 38 script(s) run, 6 scoped out.
selftests rc=0 policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants 
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes:
- run.sh and the quick checks ran in one merged worktree; the self-tests ran beside them in a second worktree at the same merge commit, so the gate's file rewrites could not reach them.
- GOLDEN_REF was `git merge-base origin/main HEAD` evaluated in the merged worktree, which is MAIN itself (the PR head's own merge base is 7aaeca63f4714c93fc586e68efb0b3bde8ec762a).
- Self-tests: 83 selected of the job's gated steps, replayed in job order after `scope` and `launch`, then `unread`. regret-oracle used a fresh Python 3.14 venv, as CI's own set-up interpreter does.
- METER model is withheld: this session's rules forbid model identifiers in anything pushed.

## owed-reds (print only) rc=0
```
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
```
TOKENS input_tokens=58 output_tokens=14012 cache_creation_input_tokens=99897 cache_read_input_tokens=3087791 turns=30
METER started=2026-12-23T08:23:59Z finished=2026-12-23T09:56:39Z wall_s=5560 logs_bytes=3037088 model=withheld
