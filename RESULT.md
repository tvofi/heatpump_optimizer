head=5d8cfe4d2524a4cac31f143eb0a92b75d2f6cd40
target=5d8cfe4d2524a4cac31f143eb0a92b75d2f6cd40
main=0ad00ad3c490ca5b405179bdf6f703acc335f069
tree=02e6a2c22693e8771acb6f5b41d533dd20587f96
commands:
  tests/structure.py
  tests/class_ratchet.py
  tests/features_model.py
  tests/features_cycle.py
  tests/features_inputs.py
  tests/features_plan.py
  tests/features.py
  tests/entities.py
  tests/guard_pins.py
  run.sh-gate-auto
  closure-derive
  closure-check
  closure-no-copies
  mutation_table
  tests/stress.py
  wave-fold-ledger-check-merged-as-is
  wave-restore
  wave-branching
  wave-agreement
  wave-agreement-self-test
  wave-fold-ledger-self-test
  policy_lint
results:
tests/structure.py rc=0
tests/class_ratchet.py rc=0
tests/features_model.py rc=0
tests/features_cycle.py rc=0
tests/features_inputs.py rc=0
tests/features_plan.py rc=0
tests/features.py rc=1
FAIL tests/features.py: 1 of 6487 FEATURE CHECKS FAILED
tests/entities.py rc=0
tests/guard_pins.py rc=0
run.sh-gate-auto rc=1
FAIL run.sh-gate-auto: 1 TEST SCRIPT(S) FAILED
closure-derive rc=0
closure-check rc=0
closure-no-copies rc=0
mutation_table rc=1
FAIL mutation_table:     custom_components/heatpump_optimizer/away.py:64 CONST: MAX_RECOVERY_HOURS = 24.0
tests/stress.py rc=0
wave-fold-ledger-check-merged-as-is rc=0
wave-restore rc=0
wave-branching rc=0
wave-agreement rc=0
wave-agreement-self-test rc=0
wave-fold-ledger-self-test rc=0
policy_lint rc=0
selftest:tests_lane_skip.py_self-test rc=0
selftest:tools_audit_seat_probe_bridge.py_--self-test rc=0
selftest:-I_tools_audit_seat_plan_public.py rc=0
selftest:-I_tools_audit_seat_outside_intake.py rc=0
selftest:-I_tools_audit_seat_bottleneck_check.py rc=0
selftest:-I_tools_audit_seat_scorecard.py rc=0
selftest:-I_tools_audit_seat_toolchain.py rc=0
selftest:-I_tools_audit_seat_replay_draws.py rc=0
selftest:-I_tools_audit_seat_round_metrics.py rc=0
selftest:-I_tools_audit_seat_plant_recall.py rc=0
selftest:-I_tools_audit_seat_finder_overlap.py rc=0
selftest:-I_tools_audit_seat_owner_only.py rc=0
selftest:-I_tools_audit_seat_corpus_mirror.py rc=0
selftest:-I_tools_audit_leak_detectors.py rc=0
selftest:-I_tools_audit_seat_loop_ledger.py rc=0
selftest:tools_pr_merge_main_bot.py_--self-test rc=0
selftest:tools_audit_seat_bus.sh_--self-test rc=0
selftest:tools_audit_seat_train.sh_--self-test rc=0
selftest:-I_tools_audit_round6_D11_fix_codeowners_gap.py rc=2
FAIL selftest:-I_tools_audit_round6_D11_fix_codeowners_gap.py: python3: can't open file './tools/audit/round6/D11/fix/codeowners_gap.py': [Errno 2] No such file or directory
selftest:-I_tools_audit_seat_features_block.py rc=0
selftest:test_-f rc=0
selftest:tools_policy_policy_lint.mjs_--self-test rc=0
selftest:figure_lint rc=2
FAIL selftest:figure_lint: script not found in tree
selftest:figure_census rc=2
FAIL selftest:figure_census: script not found in tree
VERDICT: FAIL
