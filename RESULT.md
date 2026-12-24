VERDICT: INCOMPLETE
head=5d8cfe4d2524a4cac31f143eb0a92b75d2f6cd40
target=5d8cfe4d2524a4cac31f143eb0a92b75d2f6cd40
main=0ad00ad3c490ca5b405179bdf6f703acc335f069
tree=02e6a2c22693e8771acb6f5b41d533dd20587f96
PLANNED COMMANDS (rc, or NOT RUN):
  python3 tests/structure.py rc=0
  python3 tests/class_ratchet.py rc=0
  python3 tests/features_model.py rc=0
  python3 tests/features_cycle.py rc=0
  python3 tests/features_inputs.py rc=0
  python3 tests/features_plan.py rc=0
  python3 tests/features.py rc=1
  python3 tests/entities.py rc=0
  python3 tests/guard_pins.py rc=0
  GATE_SCOPE=auto GOLDEN_MODE=drift ./tests/run.sh: NOT RUN
  derive_closures: NOT RUN
  closure-check: NOT RUN
  python3 tests/mutation_table.py --base origin/main --max 0: NOT RUN
  python3 tests/stress.py: NOT RUN
  wave: node check-wave-script.mjs: NOT RUN
  wave: agreement_py.py: NOT RUN
  wave: agreement.mjs --py-json: NOT RUN
  wave: agreement.mjs --self-test: NOT RUN
  wave: policy_lint_mutants.mjs: NOT RUN
  wave: fragments_sync.mjs --self-test: NOT RUN
  wave: fold_ledger.py --self-test: NOT RUN
  python3 -I tools/audit/fold_ledger.py check: NOT RUN
  node tools/policy/policy_lint.mjs: NOT RUN
  python3 tests/closure.py no-copies: NOT RUN
  instrument-self-tests (diff-scoped): NOT RUN
FAIL LINES:
FAIL python3 tests/features.py rc=1:   ok   a stored sample count of 0 or exactly 2**31 is kept; -1 and 2**31 + 1 are refused (D3-g12)  1 of 6487 FEATURE CHECKS FAILED 
NOTE: instrument-self-tests (diff-scoped) is NOT RUN here; its selection
  is a 140-step gated job, not replicated in this run.
