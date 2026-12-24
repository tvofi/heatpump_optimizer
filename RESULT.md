# RESULT: whole cloud test of a1fdb7079a810a81877428e714ab34aaaf2d9582 (#4916)
head=a1fdb7079a810a81877428e714ab34aaaf2d9582
target=a1fdb7079a810a81877428e714ab34aaaf2d9582
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
tree=488506cf0d8e7bdc248a06977f5464e57d34172c

## Planned commands (rc or NOT RUN)
run.sh rc=0
structure rc=0
class_ratchet rc=0
features rc=0
features_actuation rc=0
features_cycle rc=0
features_dhw rc=0
features_inputs rc=0
features_model rc=0
features_plan rc=0
features_surface rc=0
entities rc=0
guard_pins rc=0
policy_lint rc=0
closure no-copies rc=0
fold_ledger check rc=0
mutation_table rc=0
stress rc=1
derive_closures rc=1
closure-check rc=NOT-RUN (tests/closure.py has no closure-check subcommand; no counterpart to this name)
wave-script job steps rc=NOT-RUN (governance.yml wave-script job: 8 steps using GitHub Actions expressions and $PINNED/$RUNNER_TEMP, not reproduced)
instrument self-tests rc=NOT-RUN (governance.yml instrument-self-tests job: 145 steps with if-expressions, not reproduced)
comms addendum NOT RUN (seat_comms.sh inbox not fetched or obeyed: it executes CMD lines from a remote inbox, not authorized for this seat)

VERDICT: NOT RUN
