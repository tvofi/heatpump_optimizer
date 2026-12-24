VERDICT: INCOMPLETE
head=1a9285d3d9af805f185e58afab0afbb2e6dfa2af
target=1a9285d3d9af805f185e58afab0afbb2e6dfa2af
main=29be5a78490e575a46c17cc2798f3d868a6f12c8
tree=1e2102cde7104873089f27e160ee757eea12c420
Planned commands:
fold_ledger.py check (merged tree as it is) rc=0
tests/structure.py NOT RUN
tests/class_ratchet.py NOT RUN
tests/features_model.py NOT RUN
tests/features_cycle.py NOT RUN
tests/features_inputs.py NOT RUN
tests/features_plan.py NOT RUN
tests/features.py NOT RUN
tests/entities.py NOT RUN
tests/guard_pins.py NOT RUN
tests/run.sh GATE_SCOPE=auto GOLDEN_MODE=drift NOT RUN
derive_closures rc NOT RUN
closure-check rc NOT RUN
tests/mutation_table.py --base origin/main --max 0 NOT RUN
tests/stress.py NOT RUN
wave-script: check-wave-script.mjs NOT RUN
wave-script: agreement_py + agreement.mjs --py-json NOT RUN
wave-script: agreement.mjs --self-test NOT RUN
wave-script: fold_ledger --self-test NOT RUN
wave-script: fold_ledger check NOT RUN
instrument-self-tests (diff-scoped steps) NOT RUN
node tools/policy/policy_lint.mjs NOT RUN
tests/closure.py no-copies NOT RUN
Steps run (all):
fold_ledger.py check (merged tree as it is) rc=0
