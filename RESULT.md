# RESULT: pinfast-d-e3b938e0-q3

head=e3b938e01499be09e4bebc33bf644d9935a432bc
main=771c3df73733c612609bb6238f1ded5aebdfcc47
shard=3/5
state=partial
written=54
survivors=0

75 site(s): 56 killed, 19 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 47 min on 4 workers.

pinned   custom_components/heatpump_optimizer/arbiter_record.py:153 GUARD_OFF -- killed by tests/features_actuation.py: a switch is written once its restore is armed, with what it read kept for the return; until then it waits and nothing is kept; ruling B: sta
pinned   custom_components/heatpump_optimizer/away.py:440 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/batchmath.py:75 CLAMP_DROP -- killed by tests/features_model.py: a rounded corner is the hinge outside its width, w/8 above it at the bound, its slope continuous; width 0 is the hinge bit for bit
pinned   custom_components/heatpump_optimizer/comfort_band.py:121 CMP_BOUND -- killed by tests/config_flow_steps.py: R11-LATE-P1-OPTIONS: a stored floor equal to the ceiling is not refused
pinned   custom_components/heatpump_optimizer/disinfection.py:93 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/disinfection.py:261 BOOLOP -- killed by tests/features_dhw.py: recover owns again only a switch that reads on, and that once; one still unread stays lost
pinned   custom_components/heatpump_optimizer/duty_switch.py:666 RETURN_DEL -- killed by tests/features_inputs.py: the weekly snapshot takes no learner that stands in for an unread record; null: it takes one that was read
pinned   custom_components/heatpump_optimizer/external_heat.py:188 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/external_heat.py:417 GUARD_OFF -- killed by tests/features_inputs.py: row 9: an inferred fire held active and then fading carries one no-mix line per update, never a pile; an unknown pump is no evidence against
pinned   custom_components/heatpump_optimizer/heat_curve.py:463 BOOLOP -- killed by tests/features_actuation.py: a held heat-curve write that raises answers False and records nothing written; a refused one sends nothing; D16-s2-01: the same in each of t
pinned   custom_components/heatpump_optimizer/heat_curve.py:684 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/inputs.py:1573 GUARD_OFF -- killed by tests/features_inputs.py: every failure mode falls back cleanly: 1440-min boundary (r2b), missing, unavailable, state-only, no/unknown unit, lone period, past-only, a
pinned   custom_components/heatpump_optimizer/inputs.py:1596 GUARD_OFF -- killed by tests/features_inputs.py: each unavailable secondary input is a published problem, the first dead forecast entity and the boiler's flag with it (D6-s4-01/unavailable-
pinned   custom_components/heatpump_optimizer/legionella.py:548 GUARD_OFF -- killed by tests/features_dhw.py: a lost disinfection switch that reads off again takes its repair down (control, switch.al_new configured, restarted=False): on is turned off
pinned   custom_components/heatpump_optimizer/lockstep.py:123 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 1e3d6835 GIL yield between starts
pinned   custom_components/heatpump_optimizer/lockstep.py:164 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/lockstep.py:178 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 9aa50bd3 no usable starting point
pinned   custom_components/heatpump_optimizer/lockstep.py:193 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 1e3d6835 GIL yield between starts
pinned   custom_components/heatpump_optimizer/off_restore.py:269 GUARD_OFF -- killed by tests/features_actuation.py: #4411: with 40 armed, the row is sent at the switch-on; a pump that drops that write gets it again within the minute ticks, with no refused-
pinned   custom_components/heatpump_optimizer/off_restore.py:462 GUARD_OFF -- killed by tests/features_actuation.py: D16-s3-03: a circulation pump whose entity was cleared from the settings is returned to its prior state, and commanded afresh once configure
pinned   custom_components/heatpump_optimizer/optimizer.py:405 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:994 GUARD_OFF -- killed by tests/edge.py: two-tank nulls KeyError: 'lower_floor_temperature'
pinned   custom_components/heatpump_optimizer/optimizer.py:1109 BOOLOP -- killed by tests/guard_pins.py: R11-MUTPIN-optimizer d9b2b8a5 hold candidate 1e-9 better is not adopted
pinned   custom_components/heatpump_optimizer/optimizer.py:1303 GUARD_OFF -- killed by tests/features_model.py: two-floor held state: steady where one circuit is capped or idle
pinned   custom_components/heatpump_optimizer/optimizer.py:1336 GUARD_OFF -- killed by tests/features_model.py: the reference thermostat buys a buffer's loss above its room only: half a kelvin up costs 0.5 UA, below it nothing
pinned   custom_components/heatpump_optimizer/optimizer.py:1835 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:2078 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:2171 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:3422 CMP_BOUND -- killed by tests/features_model.py: the horizon's room heat is padded with zero rows to the horizon, cut to it, however many its columns; None when all-zero or not a table
pinned   custom_components/heatpump_optimizer/optimizer.py:3587 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:5023 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 68ef00f4 manual plan repaired at most three rounds; R11-D3-PINS-solver c40e66fc charge ceiling floored at the flow refere
pinned   custom_components/heatpump_optimizer/optimizer.py:5054 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:5773 CMP_BOUND -- killed by tests/guard_pins.py: R11-MUTPIN-optimizer 45535842 1e-6 kW surplus publishes no series
pinned   custom_components/heatpump_optimizer/optimizer.py:5904 GUARD_OFF -- killed by tests/features_dhw.py: a combi store's plan that fills the store to its limit pays for no heat the full store refuses
pinned   custom_components/heatpump_optimizer/optimizer.py:6184 GUARD_OFF -- killed by tests/features_model.py: flat-price 1z valved: the settlement prices a tank charge at the COP of each kelvin it spans
pinned   custom_components/heatpump_optimizer/published_plan.py:96 GUARD_OFF -- killed by tests/guard_pins.py: R11-SEAM-cycle-reporting-p2 3304e65b zero-step result publishes empty plans
pinned   custom_components/heatpump_optimizer/published_plan.py:164 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/pump_schedule.py:132 CMP_BOUND -- killed by tests/features_actuation.py: with three groups the power guard, the space pump and a comfort pin each see the group under its own floor; a cold store no emitter heats as
pinned   custom_components/heatpump_optimizer/quiet_windows.py:247 BOOLOP -- killed by tests/features_inputs.py: a whole day is no window the registers hold: the next one that is stands, and a row of it alone is not enforced
pinned   custom_components/heatpump_optimizer/room_history.py:353 GUARD_OFF -- killed by tests/features_model.py: the groups' report asks each group's rooms what the room report asks one room: separable, its twin named, always calling, no action, no hist
pinned   custom_components/heatpump_optimizer/sensor.py:1070 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/store.py:1346 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/sysid.py:1971 GUARD_OFF -- killed by tests/features_model.py: the fit is refused by name on several groups; a probe is not, and one group is fitted as one zone
pinned   custom_components/heatpump_optimizer/thermal_model.py:643 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/thermal_model.py:697 CLAMP_DROP -- killed by tests/features_dhw.py: where the emitters need water over the user's limit the pump's space heat goes to that and no further, never over the pump's outlet or the b
pinned   custom_components/heatpump_optimizer/thermal_model.py:959 CLAMP_DROP -- killed by tests/features_dhw.py: a combi store whose limit of 50 C lies under the 51.2 C that 45 C at the tap takes is charged to that and no further, and serves every windo
pinned   custom_components/heatpump_optimizer/thermal_model.py:959 CLAMP_DROP -- killed by tests/features_dhw.py: the pump's space heat stops a combi store at the user's limit, or at the pump's outlet or the buffer's maximum where that is lower; other he
pinned   custom_components/heatpump_optimizer/thermal_model.py:1939 CLAMP_DROP -- killed by tests/features_dhw.py: without a cycle a combi store stops, and the pump is asked to stop, at the user's limit or at what the tap minimum takes of the store where 
pinned   custom_components/heatpump_optimizer/thermal_model.py:2355 CMP_BOUND -- killed by tests/features_dhw.py: a combi store's plan that fills the store to its limit pays for no heat the full store refuses
pinned   custom_components/heatpump_optimizer/thermal_model.py:2363 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_learning.py:404 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:155 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:220 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:382 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:525 GUARD_OFF -- killed by tests/debug_collect.py: one committed solve records exactly one issued forecast with its source, step, staleness, length and the raw pre-transform weather; with no 
pinned   custom_components/heatpump_optimizer/zone_solver.py:540 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/dhw_charges.py:41 CONST -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 14 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:375 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 23 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:422 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:437 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:445 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/fabric_learning.py:580 GUARD_OFF -- table's own verdict: killed by tests/features_surface.py; crash: {'tests/features_surface.py': 'TypeError: Value after * must be an iterable, not NoneType', 'tests/features_model.py': 'TypeError: Value after * must be an iterable, not NoneType', 'tests/features_actuation.py': 'TypeError: Value after * must be an iterable, not NoneType', 'tests/finite_boundary.py': 'TypeError: Value after * must be an iterable, not NoneType'}; time limit: none; cannot judge: ['tests/entities.py']; not run: 25 
OPEN custom_components/heatpump_optimizer/heat_price.py:45 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 27 
OPEN custom_components/heatpump_optimizer/learner_progress.py:277 GUARD_OFF -- table's own verdict: killed by tests/features_model.py; crash: {'tests/features_model.py': "KeyError: 'zone_g1'"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 26 
OPEN custom_components/heatpump_optimizer/optimizer.py:2181 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/optimizer.py:2181 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/optimizer.py:6427 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 25 
OPEN custom_components/heatpump_optimizer/plan_rows.py:30 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 24 
OPEN custom_components/heatpump_optimizer/tariff.py:867 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/tariff.py:867 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/thermal_model.py:2355 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/thermal_model.py:2355 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:485 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 24 
OPEN custom_components/heatpump_optimizer/zone_solver.py:485 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 25 
OPEN custom_components/heatpump_optimizer/zone_solver.py:503 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 

still running: custom_components/heatpump_optimizer/thermal_model.py:2355 CMP_BOUND tests/features_surface.py for 2 min; custom_components/heatpump_optimizer/thermal_model.py:2355 CMP_BOUND tests/features_surface.py for 2 min; custom_components/heatpump_optimizer/optimizer.py:6427 GUARD_OFF tests/features_inputs.py for 1 min; custom_components/heatpump_optimizer/zone_solver.py:485 CLAMP_DROP tests/validate.py for 0 min

ENDED: the script was ended from outside
VERDICT: INCOMPLETE (stopped 2026-12-25T06:21:49Z: What you have left is covered elsewhere. Publish what you have, then claim the next job from the queue.)
