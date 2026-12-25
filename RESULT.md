# RESULT: pinfast-d-86478969-p2

head=864789692a92710e1d7e80c06456803e7eb9661e
main=771c3df73733c612609bb6238f1ded5aebdfcc47
shard=2/5
state=partial
written=24
survivors=0

67 site(s): 24 killed, 43 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 10 min on 4 workers.

pinned   custom_components/heatpump_optimizer/comfort_band.py:121 BOOLOP -- killed by tests/config_flow_steps.py: clearing solar_radiation_entity sticks once the manager validates the post; the same clear without the schema call clears solar_radiation_en
pinned   custom_components/heatpump_optimizer/comfort_floor.py:46 RETURN_DEL -- killed by tests/edge.py: room lift TypeError: cannot unpack non-iterable NoneType object; room lift named TypeError: cannot unpack non-iterable NoneType object
pinned   custom_components/heatpump_optimizer/external_heat.py:184 GUARD_OFF -- killed by tests/features_inputs.py: an observation built without the refusal flags refuses nothing (both default False), and a rise exactly at min_rise_c_per_h (1.5) is still e
pinned   custom_components/heatpump_optimizer/heat_price.py:49 RETURN_DEL -- killed by tests/guard_pins.py: R11-D3-PINS-solver 1721e50b released hot-water step reported; R11-MUTPIN-optimizer 1a5e5be6 zero house COP priced finitely; R11-MUTPIN-optim
pinned   custom_components/heatpump_optimizer/heat_price.py:61 RETURN_DEL -- killed by tests/guard_pins.py: R11-D3-PINS-solver 1721e50b released hot-water step reported; R11-MUTPIN-optimizer ac159d7b 0.1 kW floor blocks are not planned hours; R11-M
pinned   custom_components/heatpump_optimizer/inputs.py:1591 GUARD_OFF -- killed by tests/features_inputs.py: MODE_ENTITY fee unavailable/stale returns None for fee, price, and view; _input_health tracks the slot; rules mode and live 0.40 remain fini
pinned   custom_components/heatpump_optimizer/lockstep.py:125 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 1e3d6835 GIL yield between starts
pinned   custom_components/heatpump_optimizer/lockstep.py:162 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver runs side by side leave no thread behind
pinned   custom_components/heatpump_optimizer/lockstep.py:196 BOOLOP -- killed by tests/guard_pins.py: R11-D3-PINS-solver the law holds from the first refused end on; R11-D3-PINS-solver 1e3d6835 GIL yield between starts
pinned   custom_components/heatpump_optimizer/lockstep.py:208 RETURN_DEL -- killed by tests/guard_pins.py: R11-D3-PINS-solver the law holds from the first refused end on
pinned   custom_components/heatpump_optimizer/off_restore.py:462 BOOLOP -- killed by tests/features_cycle.py: #4398 (D16-k1-1): a cycle failing in its reads under the update-failure hold, the plan stale, returns the supply switch to on and the freque
pinned   custom_components/heatpump_optimizer/optimizer.py:994 GUARD_OFF -- killed by tests/edge.py: two-tank nulls KeyError: 'lower_floor_temperature'
pinned   custom_components/heatpump_optimizer/optimizer.py:1126 RETURN_DEL -- killed by tests/guard_pins.py: R11-D3-PINS-solver 68ef00f4 manual plan repaired at most three rounds; R11-D3-PINS-solver both solve paths commit every end; R11-D3-PINS-sol
pinned   custom_components/heatpump_optimizer/optimizer.py:1835 RETURN_DEL -- killed by tests/plan_view.py: - next_slot_start does not follow the plan's own first slot: {('opens', True): None, ('opens', False): None, ('late', True): None, ('late', 
pinned   custom_components/heatpump_optimizer/optimizer.py:2078 RETURN_DEL -- killed by tests/guard_pins.py: R11-D3-PINS-solver 3652dbb5 space at headroom tolerance edge is pinned; R11-D3-PINS-solver b1926550 1e-6 kW hot water is not contention; R11
pinned   custom_components/heatpump_optimizer/optimizer.py:2171 RETURN_DEL -- killed by tests/guard_pins.py: R11-D3-PINS-solver 56de38e4 1e-9 kW refusal not tightened; R11-D3-PINS-solver df066a5f cap 1e-9 above new cap kept; R11-D3-PINS-solver bbcde
pinned   custom_components/heatpump_optimizer/optimizer.py:3712 GUARD_OFF -- killed by tests/edge.py: [room lift named] room_floor 0 with the lift, 0 on the margins alone, 0 unlifted; plan equal True
pinned   custom_components/heatpump_optimizer/optimizer.py:5384 CMP_BOUND -- killed by tests/guard_pins.py: R11-MUTPIN-optimizer 60d71c27 short floors hold their last
pinned   custom_components/heatpump_optimizer/optimizer.py:5598 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 68ef00f4 manual plan repaired at most three rounds; R11-D3-PINS-solver both solve paths commit every end; R11-D3-PINS-sol
pinned   custom_components/heatpump_optimizer/published_plan.py:96 GUARD_OFF -- killed by tests/guard_pins.py: R11-SEAM-cycle-reporting-p2 3304e65b zero-step result publishes empty plans
pinned   custom_components/heatpump_optimizer/published_plan.py:164 RETURN_DEL -- killed by tests/guard_pins.py: R11-SEAM-cycle-reporting-p2 4498461f valve hold schedule in the space plan
pinned   custom_components/heatpump_optimizer/quiet_windows.py:247 BOOLOP -- killed by tests/features_inputs.py: a whole day is no window the registers hold: the next one that is stands, and a row of it alone is not enforced
pinned   custom_components/heatpump_optimizer/thermal_model.py:959 RETURN_DEL -- killed by tests/block_duty.py: a combi store at or under the potable limit runs no cycle: a booked or held step writes the everyday set-point, unless the cycle is forced (
pinned   custom_components/heatpump_optimizer/zone_solver.py:486 RETURN_DEL -- killed by tests/debug_collect.py: one committed solve records exactly one issued forecast with its source, step, staleness, length and the raw pre-transform weather; with no 
OPEN custom_components/heatpump_optimizer/arbiter_record.py:151 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 27 
OPEN custom_components/heatpump_optimizer/away.py:451 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/batchmath.py:76 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:371 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:394 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:414 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:434 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/disinfection.py:93 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/disinfection.py:273 RETURN_DEL -- table's own verdict: killed by tests/guard_pins.py; crash: {'tests/guard_pins.py': "TypeError: 'NoneType' object is not iterable"}; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 27 
OPEN custom_components/heatpump_optimizer/duty_switch.py:666 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/external_heat.py:460 RETURN_DEL -- table's own verdict: killed by tests/features_inputs.py; crash: {'tests/features_inputs.py': 'TypeError: cannot unpack non-iterable NoneType object'}; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 27 
OPEN custom_components/heatpump_optimizer/fabric_learning.py:186 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/fd_gradient.py:37 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/heat_curve.py:296 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/learner_progress.py:263 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/learner_progress.py:338 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 23 
OPEN custom_components/heatpump_optimizer/off_restore.py:269 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/optimizer.py:400 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/optimizer.py:1336 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:3422 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:3587 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/optimizer.py:5054 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/optimizer.py:5888 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:6184 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/plan_rows.py:30 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 24 
OPEN custom_components/heatpump_optimizer/pump_schedule.py:132 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 27 
OPEN custom_components/heatpump_optimizer/room_history.py:353 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/sensor.py:1070 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 18 
OPEN custom_components/heatpump_optimizer/store.py:1346 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 27 
OPEN custom_components/heatpump_optimizer/sysid.py:1971 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/tariff.py:867 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/tariff.py:867 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/thermal_model.py:698 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/thermal_model.py:705 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/thermal_model.py:2188 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/thermal_model.py:2210 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/thermal_model.py:2294 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:155 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:312 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:374 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:503 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:528 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:540 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
UNCHANGED RUN RED tests/typing_ruler.py: errors did not grow  [recorded 0, measured 1 (+1)]; by_code[misc] did not grow  [recorded 0, measured 1 (+1)]; the pinned census passed under HPO_TYPING_PYTHON  [/opt/hpo/venv-ha/bin/python exited 1; 

still running: custom_components/heatpump_optimizer/arbiter_record.py:151 GUARD_OFF tests/features_actuation.py for 1 min; null tests/features_actuation.py for 1 min; custom_components/heatpump_optimizer/external_heat.py:460 RETURN_DEL tests/config_flow_steps.py for 0 min; custom_components/heatpump_optimizer/disinfection.py:273 RETURN_DEL tests/features_actuation.py for 0 min

ENDED: STOP from the inbox
VERDICT: INCOMPLETE
