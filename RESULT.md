# RESULT: pinfast-d-86478969-p4

head=864789692a92710e1d7e80c06456803e7eb9661e
main=771c3df73733c612609bb6238f1ded5aebdfcc47
shard=4/5
state=partial
written=23
survivors=0

66 site(s): 23 killed, 43 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 7 min on 4 workers.

pinned   custom_components/heatpump_optimizer/away.py:404 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-fabric b2837799 900 s meter spacing is weighted; R11-D3-PINS-fabric 25fb4eaf factor-0 window never guards; R11-D3-PINS-actuation
pinned   custom_components/heatpump_optimizer/comfort_band.py:121 RETURN_DEL -- killed by tests/config_flow_steps.py: a modulation floor above the ceiling is min_power_above_max; the thermal page refuses the same inverted power pair
pinned   custom_components/heatpump_optimizer/dhw_charges.py:376 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 7da9151a off-pinned lead window bought ahead; R11-D3-PINS-solver 84eb14f4 lead window holds the charge; R11-D3-PINS-solve
pinned   custom_components/heatpump_optimizer/dhw_charges.py:424 RETURN_DEL -- killed by tests/guard_pins.py: R11-MUTPIN-optimizer d9b2b8a5 hold candidate 1e-9 better is not adopted
pinned   custom_components/heatpump_optimizer/drift.py:108 BOOLOP -- killed by tests/guard_pins.py: R11-SEAM-cycle-reporting-p2 ac6bedc7 active override publishes manual_plan; R11-D3-PINS-inputs 349b2e11 stale wood probe warns once; R11-D3-
pinned   custom_components/heatpump_optimizer/heat_price.py:47 RETURN_DEL -- killed by tests/guard_pins.py: R11-D3-PINS-solver 1721e50b released hot-water step reported; R11-MUTPIN-optimizer 1a5e5be6 zero house COP priced finitely; R11-MUTPIN-optim
pinned   custom_components/heatpump_optimizer/learner_progress.py:281 RETURN_DEL -- killed by tests/guard_pins.py: R11-SEAM-cycle-reporting-p2 ac6bedc7 active override publishes manual_plan
pinned   custom_components/heatpump_optimizer/lockstep.py:57 GUARD_OFF -- killed by tests/debug_collect.py: one committed solve records exactly one issued forecast with its source, step, staleness, length and the raw pre-transform weather; with no 
pinned   custom_components/heatpump_optimizer/lockstep.py:107 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver runs side by side share a batch and nothing else
pinned   custom_components/heatpump_optimizer/lockstep.py:176 GUARD_OFF -- killed by tests/debug_collect.py: one committed solve records exactly one issued forecast with its source, step, staleness, length and the raw pre-transform weather; with no 
pinned   custom_components/heatpump_optimizer/lockstep.py:199 RETURN_DEL -- killed by tests/debug_collect.py: one committed solve records exactly one issued forecast with its source, step, staleness, length and the raw pre-transform weather; with no 
pinned   custom_components/heatpump_optimizer/manual_plan.py:299 BOOLOP -- killed by tests/manual_plan.py: fixed_mode_manual_pins: comfort and boost honour space pinned off above floor without stale release; fixed_mode_manual_pins: comfort serves 
pinned   custom_components/heatpump_optimizer/optimizer.py:1139 GUARD_OFF -- killed by tests/guard_pins.py: R11-MUTPIN-optimizer d9b2b8a5 hold candidate 1e-9 better is not adopted
pinned   custom_components/heatpump_optimizer/optimizer.py:3682 CLAMP_DROP -- killed by tests/guard_pins.py: R11-MUTPIN-optimizer 1a5e5be6 zero house COP priced finitely
pinned   custom_components/heatpump_optimizer/optimizer.py:5023 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 68ef00f4 manual plan repaired at most three rounds; R11-D3-PINS-solver c40e66fc charge ceiling floored at the flow refere
pinned   custom_components/heatpump_optimizer/optimizer.py:5128 CLAMP_DROP -- killed by tests/guard_pins.py: R11-D3-mutant-survivors dd84d80c an empty floor-bound set breaches by 0
pinned   custom_components/heatpump_optimizer/optimizer.py:5268 CMP_BOUND -- killed by tests/guard_pins.py: R11-D3-PINS-solver 00298af0 no hold step, no hold schedule; R11-D3-PINS-solver ad01ae06 flat prices, no hold schedule; R11-MUTPIN-optimizer 
pinned   custom_components/heatpump_optimizer/published_plan.py:100 BOOLOP -- killed by tests/guard_pins.py: R11-SEAM-cycle-reporting-p2 4498461f valve hold schedule in the space plan
pinned   custom_components/heatpump_optimizer/published_plan.py:207 CLAMP_DROP -- killed by tests/guard_pins.py: R11-D3-PINS-solver a66e1077 required now is the ready level in a window; R11-MUTPIN-optimizer 8d062eb9 demand window requires the ready targ
pinned   custom_components/heatpump_optimizer/thermal_model.py:632 RETURN_DEL -- killed by tests/guard_pins.py: R11-D3-PINS-actuation srr-holiday rails read the holiday setback floor; R11-D3-PINS-actuation srr-away rails read the away setback floor; R1
pinned   custom_components/heatpump_optimizer/thermal_model.py:2188 RETURN_DEL -- killed by tests/block_duty.py: a combi store at or under the potable limit runs no cycle: a booked or held step writes the everyday set-point, unless the cycle is forced (
pinned   custom_components/heatpump_optimizer/zone_solver.py:306 RETURN_DEL -- killed by tests/debug_collect.py: one committed solve records exactly one issued forecast with its source, step, staleness, length and the raw pre-transform weather; with no 
pinned   custom_components/heatpump_optimizer/zone_solver.py:460 CLAMP_DROP -- killed by tests/validate.py: [2zone winter, no DHW] savings -1380.5725341837967% out of range
OPEN custom_components/heatpump_optimizer/arbiter_record.py:170 RETURN_DEL -- table's own verdict: killed by tests/guard_pins.py; crash: {'tests/guard_pins.py': "TypeError: '>' not supported between instances of 'NoneType' and 'int'"}; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 27 
OPEN custom_components/heatpump_optimizer/batchmath.py:73 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:46 CONST -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:435 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:445 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/disinfection.py:261 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/entry_config.py:474 RETURN_DEL -- table's own verdict: killed by tests/wood_advisor.py; crash: {'tests/wood_advisor.py': "TypeError: argument of type 'NoneType' is not a container or iterable", 'tests/block_duty.py': "AttributeError: 'NoneType' object has no attribute 'pump_duty_mode'", 'tests/guard_pins.py': "AttributeError: 'NoneType' object has no attribute 'mixing_valve_target'", 'tests/debug_collect.py': "AttributeError: 'NoneType' object has no attribute 'heat_curve_target_kind'"}; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/external_heat.py:188 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/fabric_learning.py:487 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/fabric_learning.py:591 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/heat_curve.py:463 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/heat_curve.py:665 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/inputs.py:1508 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/inputs.py:1575 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/off_restore.py:271 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/off_restore.py:464 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/optimizer.py:314 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/optimizer.py:405 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/optimizer.py:413 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:1109 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:1303 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:1748 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/optimizer.py:3422 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:3859 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:6425 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/plan_rows.py:50 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 24 
OPEN custom_components/heatpump_optimizer/pump_schedule.py:93 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 25 
OPEN custom_components/heatpump_optimizer/quiet_windows.py:340 RETURN_DEL -- table's own verdict: killed by tests/guard_pins.py; crash: {'tests/guard_pins.py': "TypeError: '<' not supported between instances of 'datetime.datetime' and 'NoneType'"}; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 27 
OPEN custom_components/heatpump_optimizer/quiet_windows.py:442 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/sensor.py:1294 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 20 
OPEN custom_components/heatpump_optimizer/store.py:1355 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/sysid.py:305 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/sysid.py:455 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/thermal_model.py:698 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/thermal_model.py:956 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/thermal_model.py:2336 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/thermal_model.py:4284 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/topology.py:1269 RETURN_DEL -- table's own verdict: killed by tests/guard_pins.py; crash: {'tests/guard_pins.py': "TypeError: 'NoneType' object is not iterable"}; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/zone_solver.py:202 RETURN_DEL -- table's own verdict: killed by tests/features_cycle.py; crash: {'tests/features_cycle.py': "AttributeError: 'NoneType' object has no attribute 'zone_bands'"}; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:242 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:359 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:394 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:519 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
UNCHANGED RUN RED tests/typing_ruler.py: errors did not grow  [recorded 0, measured 1 (+1)]; by_code[misc] did not grow  [recorded 0, measured 1 (+1)]; the pinned census passed under HPO_TYPING_PYTHON  [/opt/hpo/venv-ha/bin/python exited 1; 

still running: custom_components/heatpump_optimizer/external_heat.py:188 CMP_BOUND tests/features_inputs.py for 0 min; custom_components/heatpump_optimizer/inputs.py:1508 GUARD_OFF tests/features_inputs.py for 0 min; custom_components/heatpump_optimizer/inputs.py:1575 RETURN_DEL tests/features_inputs.py for 0 min; null tests/features_inputs.py for 0 min

ENDED: the script was ended from outside
VERDICT: INCOMPLETE (stopped 2026-12-25T05:22:04Z: The pass moves to a repaired head: claim the next job from the queue (pinfast-d-a1980d59-q4 takes your place). Publish what you have first.)
