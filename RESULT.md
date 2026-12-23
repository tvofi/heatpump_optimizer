head=bc7a794f6e0d47b29be54d0de6f8d6f1a351cb35
target=HEAD
main=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
merged-tree=ed4183867ffbbee0a4570a5262ada45ccbd90b03
run.sh rc=0 MODE: SCOPED -- 42 script(s) run, 2 scoped out.
selftests rc=0 policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

## Pins (inbox NOTE 1): tests/mutation_table.py --anchor ... --scripts tests/features.py
- away.py:interpret_presence RETURN_DEL 398a9ff7: rc=0; PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified;killed by tests/features.py: custom_components/heatpump_optimizer/away.py:207 RETURN_DEL
- away.py:interpret_presence RETURN_DEL 6b3eacab: rc=0; PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified;killed by tests/features.py: custom_components/heatpump_optimizer/away.py:199 RETURN_DEL
- entry_config.py:_OneOf.__call__ BOOLOP 8e80de60: rc=0; PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified;killed by tests/features.py: custom_components/heatpump_optimizer/entry_config.py:121 BOOLOP
- wood_fuel.py:wood_fuel_ready CMP_BOUND dbe3e11c: rc=0; PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified;killed by tests/features.py: custom_components/heatpump_optimizer/wood_fuel.py:187 CMP_BOUND

## Notes
- run.sh: 44 TEST SCRIPT(S) PASSED; 1 SCOPED OUT AND NOT RUN; tests/ha_contract.py scoped out. FAIL lines: none.
- The PR's live head moved to adf2db0b147970d1f116adc1bac6a37097b08635 while this seat ran (a descendant of the tested head; first-parent commits since: github-actions[bot]|ci: merge main). It was bc7a794f6e0d47b29be54d0de6f8d6f1a351cb35 at step 1; this verdict covers only bc7a794f6e0d47b29be54d0de6f8d6f1a351cb35.
- main is the PR's merge base, so the merge was a no-op and the merged tree is HEAD's.
- The gate, the self-tests and the lints ran in three worktrees of the same commit, partly at the same time. tests/stress.py passed in the gate while two pin runs shared the box, so it was not re-run alone.
- The first brief_lint run hit this seat's own 220 s cap (rc 124) and was discarded; the rc above is the uncapped re-run.
- owed-reds (record only) rc=0:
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
- METER's model field is withheld: this seat's session rules bar a model id from anything pushed.

TOKENS input_tokens=136 output_tokens=55270 cache_creation_input_tokens=257342 cache_read_input_tokens=5920604 turns=72
METER started=2026-12-23T08:43:21Z finished=2026-12-23T11:44:06Z wall_s=10845 logs_bytes=3066982 model=withheld
