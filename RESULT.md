head=2d9479b74e15db7a5bca0523d4694e53dc01b3b5
target=2d9479b74e15db7a5bca0523d4694e53dc01b3b5
main=29be5a78490e575a46c17cc2798f3d868a6f12c8
tree=1f4ccc3a923f58d0ec276c755fd4b583d6d0cf5e
planned commands (rc or NOT RUN):
  env_drift install-merge-driver: rc=0
  git merge origin/main: rc=0
  structure.py: rc=0
  class_ratchet.py: rc=0
  features_model.py: rc=0
  features_cycle.py: rc=0
  features_inputs.py: rc=0
  features_plan.py: rc=0
  features.py: NOT RUN
  entities.py: NOT RUN
  guard_pins.py: NOT RUN
  run.sh GATE_SCOPE=auto GOLDEN_MODE=drift: NOT RUN
  derive_closures rc: NOT RUN
  closure-check rc: NOT RUN
  mutation_table.py: NOT RUN
  stress.py: NOT RUN
  wave: check-wave-script.mjs: NOT RUN
  wave: agreement_py: NOT RUN
  wave: agreement.mjs --py-json: NOT RUN
  wave: agreement.mjs --self-test: NOT RUN
  wave: fold_ledger --self-test: NOT RUN
  wave: fold_ledger check: NOT RUN
  policy-docs: policy_lint --hooks: NOT RUN
  policy_lint.mjs: NOT RUN
  selftest: selftest_wiring: NOT RUN
  selftest: selftest_scope --self-test: NOT RUN
  selftest: alert_list_mutants --self-test: NOT RUN
  selftest: friction_issues --self-test: NOT RUN
  closure.py no-copies: NOT RUN
commands run:
env_drift install-merge-driver rc=0
git merge origin/main rc=0
structure.py rc=0
class_ratchet.py rc=0
features_model.py rc=0
features_cycle.py rc=0
features_inputs.py rc=0
features_plan.py rc=0
NOT all planned commands completed; the trap published the record as it stood
VERDICT: FAIL
