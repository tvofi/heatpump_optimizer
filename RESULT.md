# ciproxy test-barriers r4 whole test, head 7ed69ac4
head=7ed69ac4560c43b224eb30004fe4e8be448f05da
target=7ed69ac4560c43b224eb30004fe4e8be448f05da
main=29be5a78490e575a46c17cc2798f3d868a6f12c8
tree=f439bdae81cbd375bf0f2b0b5389bfa23c390066
Steps, each with its rc:
run.sh rc=NOT-RUN
structure rc rc=NOT-RUN
class_ratchet rc rc=NOT-RUN
features rc rc=NOT-RUN
features_surface rc rc=NOT-RUN
features_dhw rc rc=NOT-RUN
features_actuation rc rc=NOT-RUN
features_cycle rc rc=NOT-RUN
features_inputs rc rc=NOT-RUN
features_model rc rc=NOT-RUN
features_plan rc rc=NOT-RUN
entities rc rc=NOT-RUN
guard_pins rc rc=NOT-RUN
policy_lint rc rc=NOT-RUN
closure no-copies rc rc=NOT-RUN
fold_ledger check (tree as it is) rc rc=NOT-RUN
mutation_table rc rc=NOT-RUN
stress rc rc=NOT-RUN
derive_closures rc rc=NOT-RUN
closure-check rc rc=NOT-RUN

not-run list: run.sh; structure rc; class_ratchet rc; features rc; features_surface rc; features_dhw rc; features_actuation rc; features_cycle rc; features_inputs rc; features_model rc; features_plan rc; entities rc; guard_pins rc; policy_lint rc; closure no-copies rc; fold_ledger check (tree as it is) rc; mutation_table rc; stress rc; derive_closures rc; closure-check rc

VERDICT: NOT RUN
