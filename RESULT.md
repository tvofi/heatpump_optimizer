# RESULT: pinfast-d-86478969-p3

head=864789692a92710e1d7e80c06456803e7eb9661e
main=771c3df73733c612609bb6238f1ded5aebdfcc47
shard=3/5
state=partial
written=15
survivors=0

70 site(s): 15 killed, 55 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 6 min on 4 workers.

pinned   custom_components/heatpump_optimizer/lockstep.py:123 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 1e3d6835 GIL yield between starts
pinned   custom_components/heatpump_optimizer/lockstep.py:164 RETURN_DEL -- killed by tests/debug_collect.py: one committed solve records exactly one issued forecast with its source, step, staleness, length and the raw pre-transform weather; with no 
pinned   custom_components/heatpump_optimizer/lockstep.py:178 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 9aa50bd3 no usable starting point
pinned   custom_components/heatpump_optimizer/lockstep.py:193 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 1e3d6835 GIL yield between starts
pinned   custom_components/heatpump_optimizer/optimizer.py:899 RETURN_DEL -- killed by tests/guard_pins.py: R11-D3-PINS-solver 68ef00f4 manual plan repaired at most three rounds; R11-D3-PINS-solver both solve paths commit every end; R11-D3-PINS-sol
pinned   custom_components/heatpump_optimizer/optimizer.py:1109 BOOLOP -- killed by tests/guard_pins.py: R11-MUTPIN-optimizer d9b2b8a5 hold candidate 1e-9 better is not adopted
pinned   custom_components/heatpump_optimizer/optimizer.py:1139 BOOLOP -- killed by tests/guard_pins.py: R11-MUTPIN-optimizer d9b2b8a5 hold candidate 1e-9 better is not adopted
pinned   custom_components/heatpump_optimizer/optimizer.py:1435 RETURN_DEL -- killed by tests/plan_view.py: - next_slot_start does not follow the plan's own first slot: {('opens', True): None, ('opens', False): None, ('late', True): None, ('late', 
pinned   custom_components/heatpump_optimizer/optimizer.py:2067 RETURN_DEL -- killed by tests/guard_pins.py: R11-D3-PINS-solver deb28126 0.1 kW steps not logged active; R11-D3-PINS-solver 4e5a67b9 0.1 kW steps not planned heating hours; R11-D3-PINS-
pinned   custom_components/heatpump_optimizer/optimizer.py:3638 RETURN_DEL -- killed by tests/guard_pins.py: R11-D3-PINS-solver 68ef00f4 manual plan repaired at most three rounds; R11-D3-PINS-solver both solve paths commit every end; R11-D3-PINS-sol
pinned   custom_components/heatpump_optimizer/optimizer.py:3716 RETURN_DEL -- killed by tests/guard_pins.py: R11-D3-PINS-solver 68ef00f4 manual plan repaired at most three rounds; R11-D3-PINS-solver both solve paths commit every end; R11-D3-PINS-sol
pinned   custom_components/heatpump_optimizer/zone_solver.py:325 RETURN_DEL -- killed by tests/debug_collect.py: one committed solve records exactly one issued forecast with its source, step, staleness, length and the raw pre-transform weather; with no 
pinned   custom_components/heatpump_optimizer/zone_solver.py:374 RETURN_DEL -- killed by tests/debug_collect.py: one committed solve records exactly one issued forecast with its source, step, staleness, length and the raw pre-transform weather; with no 
pinned   custom_components/heatpump_optimizer/zone_solver.py:387 GUARD_OFF -- killed by tests/debug_collect.py: one committed solve records exactly one issued forecast with its source, step, staleness, length and the raw pre-transform weather; with no 
pinned   custom_components/heatpump_optimizer/zone_solver.py:520 RETURN_DEL -- killed by tests/debug_collect.py: one committed solve records exactly one issued forecast with its source, step, staleness, length and the raw pre-transform weather; with no 
OPEN custom_components/heatpump_optimizer/arbiter_record.py:153 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/away.py:440 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/batchmath.py:75 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/comfort_band.py:121 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:41 CONST -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:375 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:422 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:437 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:445 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/disinfection.py:93 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/disinfection.py:261 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/duty_switch.py:666 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/external_heat.py:188 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/external_heat.py:417 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/fabric_learning.py:580 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/heat_curve.py:463 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/heat_curve.py:684 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/heat_price.py:45 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/inputs.py:1573 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/inputs.py:1596 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/learner_progress.py:277 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/legionella.py:548 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/off_restore.py:269 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/off_restore.py:462 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/optimizer.py:1741 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:3422 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:3866 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:3866 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:5193 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/optimizer.py:5603 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/optimizer.py:5902 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:6199 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/plan_rows.py:70 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 24 
OPEN custom_components/heatpump_optimizer/price_tiles.py:239 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/published_plan.py:139 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/pump_schedule.py:95 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/pump_schedule.py:132 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/quiet_windows.py:247 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/running_signal.py:105 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 27 
OPEN custom_components/heatpump_optimizer/settings_index.py:216 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 20 
OPEN custom_components/heatpump_optimizer/sysid.py:293 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/sysid.py:455 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/thermal_model.py:632 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/thermal_model.py:695 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/thermal_model.py:705 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/thermal_model.py:2188 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/thermal_model.py:2211 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/thermal_model.py:2211 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/thermal_model.py:2294 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/thermal_model.py:4284 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/thermal_model.py:4284 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/thermal_model.py:4284 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:83 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:317 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:549 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
UNCHANGED RUN RED tests/typing_ruler.py: errors did not grow  [recorded 0, measured 1 (+1)]; by_code[misc] did not grow  [recorded 0, measured 1 (+1)]; the pinned census passed under HPO_TYPING_PYTHON  [/opt/hpo/venv-ha/bin/python exited 1; 

still running: custom_components/heatpump_optimizer/optimizer.py:3866 CLAMP_DROP tests/guard_pins.py for 0 min; custom_components/heatpump_optimizer/optimizer.py:3866 CLAMP_DROP tests/guard_pins.py for 0 min; custom_components/heatpump_optimizer/published_plan.py:139 RETURN_DEL tests/guard_pins.py for 0 min; custom_components/heatpump_optimizer/pump_schedule.py:132 GUARD_OFF tests/guard_pins.py for 0 min

ENDED: the script was ended from outside
VERDICT: INCOMPLETE (stopped 2026-12-25T05:21:49Z: The pass moves to a repaired head: claim the next job from the queue (pinfast-d-a1980d59-q3 takes your place). Publish what you have first.)
