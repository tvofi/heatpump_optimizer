
head=d731a13c80846eefca38470371d63e41a70608d5
main=381da76e7e8f303993c2fafa6b79775b8ae1e422
tree=ddf829b35e9a858365e590d44a31c9b767fc2cd2
scripts: 38 .py selected by closure.py select (44 selected, minus .mjs, entities.py, features.py, features_plan.py); --scripts-from scripts.txt
GOLDEN_REF=origin/main (set to 381da76e7e8f303993c2fafa6b79775b8ae1e422); strace strace -- version 6.8
Expected scripts, each by name:
arch_score.py rc=0 seconds=371
arch_score_head.py rc=0 seconds=210
assistant.py rc=0 seconds=4
backtest.py rc=0 seconds=118
block_duty.py rc=0 seconds=27
boost_drift_replay.py rc=0 seconds=280
boost_duration.py rc=0 seconds=2
class_ratchet.py rc=0 seconds=182
config_flow_steps.py rc=0 seconds=65
cycle_lane.py rc=0 seconds=243
debug_collect.py rc=0 seconds=5
deployment_shape.py rc=0 seconds=6
doc_claims.py rc=0 seconds=388
edge.py rc=0 seconds=98
env_drift.py rc=0 seconds=1
features_actuation.py rc=0 seconds=137
features_cycle.py rc=0 seconds=4
features_dhw.py rc=0 seconds=14
features_inputs.py rc=0 seconds=72
features_model.py rc=0 seconds=243
features_surface.py rc=0 seconds=102
finite_boundary.py rc=0 seconds=177
frontend.py rc=0 seconds=1
golden.py rc=0 seconds=1
guard_pins.py rc=0 seconds=17
ha_contract.py rc=0 seconds=1
harness_headers.py rc=0 seconds=267
layout.py rc=0 seconds=63
manual_plan.py rc=0 seconds=32
open_meteo.py rc=0 seconds=0
optimality.py rc=0 seconds=248
plan_view.py rc=0 seconds=3
solar_alignment.py rc=0 seconds=1
stress.py rc=0 seconds=1319
structure.py rc=0 seconds=84
typing_ruler.py rc=0 seconds=40
validate.py rc=0 seconds=39
wood_advisor.py rc=0 seconds=1
nonzero rc: none
derive_closures.sh rc=0 seconds=1430 (record-only, closures.json untouched)
host_probe rc=0; strace install rc=0
Records: ciproxy-tb15-clos-c/rec (76 files: <script>.json, <script>.out). Logs: ciproxy-tb15-clos-c/logs.
VERDICT: PART-PASS
