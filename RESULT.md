# RESULT: pinfast-d-86478969-p5

head=864789692a92710e1d7e80c06456803e7eb9661e
main=771c3df73733c612609bb6238f1ded5aebdfcc47
shard=5/5
state=partial
written=4
survivors=0

68 site(s): 4 killed, 64 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 7 min on 4 workers.

pinned   custom_components/heatpump_optimizer/lockstep.py:162 BOOLOP -- killed by tests/debug_collect.py: one committed solve records exactly one issued forecast with its source, step, staleness, length and the raw pre-transform weather; with no 
pinned   custom_components/heatpump_optimizer/lockstep.py:180 RETURN_DEL -- killed by tests/debug_collect.py: one committed solve records exactly one issued forecast with its source, step, staleness, length and the raw pre-transform weather; with no 
pinned   custom_components/heatpump_optimizer/zone_solver.py:421 RETURN_DEL -- killed by tests/debug_collect.py: one committed solve records exactly one issued forecast with its source, step, staleness, length and the raw pre-transform weather; with no 
pinned   custom_components/heatpump_optimizer/zone_solver.py:434 RETURN_DEL -- killed by tests/debug_collect.py: one committed solve records exactly one issued forecast with its source, step, staleness, length and the raw pre-transform weather; with no 
OPEN custom_components/heatpump_optimizer/arbiter_record.py:176 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 27 
OPEN custom_components/heatpump_optimizer/away.py:407 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/batchmath.py:73 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/comfort_floor.py:15 CONST -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:359 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:379 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:394 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:411 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:438 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/disinfection.py:263 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/drift.py:108 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 35 
OPEN custom_components/heatpump_optimizer/entry_config.py:186 BOOLOP -- table's own verdict: killed by tests/wood_advisor.py; crash: {'tests/wood_advisor.py': "TypeError: heatpump_optimizer.entry_config.EntryConfig() got multiple values for keyword argument 'raw'", 'tests/block_duty.py': "TypeError: heatpump_optimizer.entry_config.EntryConfig() got multiple values for keyword argument 'raw'"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/external_heat.py:185 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/fabric_learning.py:167 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/fabric_learning.py:596 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/heat_curve.py:275 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/heat_curve.py:623 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/heat_price.py:71 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/inputs.py:1510 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/inputs.py:1601 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/learner_progress.py:268 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/lockstep.py:83 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/lockstep.py:213 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/manual_plan.py:299 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/off_restore.py:267 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/optimizer.py:411 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:1112 RETURN_DEL -- table's own verdict: killed by tests/plan_view.py; crash: {'tests/plan_view.py': "AttributeError: 'NoneType' object has no attribute 'room_temperature'"}; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/optimizer.py:1305 RETURN_DEL -- table's own verdict: killed by tests/plan_view.py; crash: {'tests/plan_view.py': "TypeError: unsupported operand type(s) for /: 'NoneType' and 'float'"}; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/optimizer.py:1365 CONST -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:1764 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:1986 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/optimizer.py:2050 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:2211 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:2211 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:3674 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:3695 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:3857 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:5025 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/optimizer.py:5305 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:5773 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:5890 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/plan_rows.py:44 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 24 
OPEN custom_components/heatpump_optimizer/published_plan.py:101 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/published_plan.py:191 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/pump_schedule.py:98 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/quiet_windows.py:408 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/quiet_windows.py:436 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/sensor.py:2029 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 18 
OPEN custom_components/heatpump_optimizer/store.py:1358 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/sysid.py:410 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/sysid.py:1968 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/thermal_model.py:643 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/thermal_model.py:697 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/thermal_model.py:959 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/thermal_model.py:959 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/thermal_model.py:2343 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/thermal_model.py:2348 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/thermal_model.py:4298 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:33 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 31 
OPEN custom_components/heatpump_optimizer/zone_solver.py:141 RETURN_DEL -- table's own verdict: killed by tests/features_cycle.py; crash: {'tests/features_cycle.py': "AttributeError: 'NoneType' object has no attribute 'get'"}; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:196 RETURN_DEL -- table's own verdict: killed by tests/features_cycle.py; crash: {'tests/features_cycle.py': 'TypeError: dataclasses.replace() argument after ** must be a mapping, not NoneType'}; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:304 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:378 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:461 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
UNCHANGED RUN RED tests/typing_ruler.py: errors did not grow  [recorded 0, measured 1 (+1)]; by_code[misc] did not grow  [recorded 0, measured 1 (+1)]; the pinned census passed under HPO_TYPING_PYTHON  [/opt/hpo/venv-ha/bin/python exited 1; 

still running: custom_components/heatpump_optimizer/arbiter_record.py:176 RETURN_DEL tests/block_duty.py for 0 min; null tests/guard_pins.py for 0 min; custom_components/heatpump_optimizer/heat_price.py:71 RETURN_DEL tests/guard_pins.py for 0 min; custom_components/heatpump_optimizer/learner_progress.py:268 RETURN_DEL tests/guard_pins.py for 0 min

ENDED: the script was ended from outside
VERDICT: INCOMPLETE (stopped 2026-12-25T05:22:20Z: The pass moves to a repaired head: claim the next job from the queue (pinfast-d-a1980d59-q5 takes your place). Publish what you have first.)
