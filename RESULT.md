# RESULT: pinfast-d-e3b938e0-q2

head=e3b938e01499be09e4bebc33bf644d9935a432bc
main=771c3df73733c612609bb6238f1ded5aebdfcc47
shard=2/5
state=partial
written=60
survivors=0

72 site(s): 61 killed, 11 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 47 min on 4 workers.

pinned   custom_components/heatpump_optimizer/arbiter_record.py:151 GUARD_OFF -- killed by tests/features_actuation.py: a switch is written once its restore is armed, with what it read kept for the return; until then it waits and nothing is kept; ruling B: sta
pinned   custom_components/heatpump_optimizer/away.py:451 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/batchmath.py:76 CLAMP_DROP -- killed by tests/features_model.py: a rounded corner is the hinge outside its width, w/8 above it at the bound, its slope continuous; width 0 is the hinge bit for bit
pinned   custom_components/heatpump_optimizer/comfort_band.py:121 BOOLOP -- killed by tests/config_flow_steps.py: clearing solar_radiation_entity sticks once the manager validates the post; the same clear without the schema call clears solar_radiation_en
pinned   custom_components/heatpump_optimizer/comfort_floor.py:46 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/disinfection.py:93 BOOLOP -- killed by tests/features_dhw.py: a stored lost record keeps its entity ids and drops the rest; a malformed one reads as none
pinned   custom_components/heatpump_optimizer/disinfection.py:273 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/duty_switch.py:666 BOOLOP -- killed by tests/features_inputs.py: the weekly snapshot takes no learner that stands in for an unread record; null: it takes one that was read
pinned   custom_components/heatpump_optimizer/external_heat.py:184 GUARD_OFF -- killed by tests/features_inputs.py: an observation built without the refusal flags refuses nothing (both default False), and a rise exactly at min_rise_c_per_h (1.5) is still e
pinned   custom_components/heatpump_optimizer/external_heat.py:460 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/fabric_learning.py:186 RETURN_DEL -- killed by tests/features_surface.py: rooms that call apart: every ratio within 0.05 and the level within 0.04 after four days, on radiators, slabs and both; eight groups: every 
pinned   custom_components/heatpump_optimizer/fd_gradient.py:37 GUARD_OFF -- killed by tests/features_surface.py: a descent is run once for one objective, start and bound arguments, each caller with an answer of its own; without a batch each time
pinned   custom_components/heatpump_optimizer/heat_curve.py:296 GUARD_OFF -- killed by tests/features_actuation.py: D16-s2-01: the same in each of the cycle's ten calls, and while any of its restores is saved; a release in any call, at a boundary or not, i
pinned   custom_components/heatpump_optimizer/heat_price.py:49 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/heat_price.py:61 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/inputs.py:1591 GUARD_OFF -- killed by tests/features_inputs.py: MODE_ENTITY fee unavailable/stale returns None for fee, price, and view; _input_health tracks the slot; rules mode and live 0.40 remain fini
pinned   custom_components/heatpump_optimizer/learner_progress.py:263 RETURN_DEL -- killed by tests/features_model.py: each group with a ratio has its own row: its count, frozen by what holds it back, waiting where it is cold; the lower floor is off
pinned   custom_components/heatpump_optimizer/learner_progress.py:338 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/lockstep.py:125 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 1e3d6835 GIL yield between starts
pinned   custom_components/heatpump_optimizer/lockstep.py:162 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver runs side by side leave no thread behind
pinned   custom_components/heatpump_optimizer/lockstep.py:196 BOOLOP -- killed by tests/guard_pins.py: R11-D3-PINS-solver the law holds from the first refused end on; R11-D3-PINS-solver 1e3d6835 GIL yield between starts
pinned   custom_components/heatpump_optimizer/lockstep.py:208 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/off_restore.py:269 BOOLOP -- killed by tests/features_actuation.py: D1-s2-08: a stored baseline that is not a number sends nothing: a pump that was off stays off; D1-s2-08: the dropped entry is named in the l
pinned   custom_components/heatpump_optimizer/off_restore.py:462 BOOLOP -- killed by tests/features_cycle.py: #4398 (D16-k1-1): a cycle failing in its reads under the update-failure hold, the plan stale, returns the supply switch to on and the freque
pinned   custom_components/heatpump_optimizer/optimizer.py:899 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:1126 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:1772 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:1842 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 92e6a72a all solves failed raises
pinned   custom_components/heatpump_optimizer/optimizer.py:2054 RETURN_DEL -- killed by tests/guard_pins.py: R11-D3-PINS-solver deb28126 0.1 kW steps not logged active; R11-D3-PINS-solver 4e5a67b9 0.1 kW steps not planned heating hours; R11-D3-PINS-
pinned   custom_components/heatpump_optimizer/optimizer.py:2189 CMP_BOUND -- killed by tests/features_dhw.py: the hot-water charge is cut at each step over the limit in turn, by the heat over it, off under the pump's lowest draw, and not up to a disi
pinned   custom_components/heatpump_optimizer/optimizer.py:2212 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:3422 BOOLOP -- killed by tests/features_model.py: the horizon's room heat is padded with zero rows to the horizon, cut to it, however many its columns; None when all-zero or not a table
pinned   custom_components/heatpump_optimizer/optimizer.py:3683 RETURN_DEL -- killed by tests/guard_pins.py: R11-MUTPIN-optimizer a8295e2d zero buffer COP priced finitely
pinned   custom_components/heatpump_optimizer/optimizer.py:3716 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:5044 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 68ef00f4 manual plan repaired at most three rounds; R11-D3-PINS-solver both solve paths commit every end; R11-D3-PINS-sol
pinned   custom_components/heatpump_optimizer/optimizer.py:5128 CLAMP_DROP -- killed by tests/guard_pins.py: R11-D3-mutant-survivors dd84d80c an empty floor-bound set breaches by 0
pinned   custom_components/heatpump_optimizer/optimizer.py:5603 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:5890 GUARD_OFF -- killed by tests/features_dhw.py: with no disinfection cycle due neither side of the pump charges a combi store over the user's limit, hot water that would coast through an i
pinned   custom_components/heatpump_optimizer/optimizer.py:6195 BOOLOP -- killed by tests/features_model.py: flat-price 1z valved: the settlement credits no fixed tank charge more than it cost (-10, 0, 7 C; 1, 2, 4 steps)
pinned   custom_components/heatpump_optimizer/optimizer.py:6425 GUARD_OFF -- killed by tests/features_model.py: flat-price 1z valved (carnot=True): stored heat is credited near the COP it was charged at
pinned   custom_components/heatpump_optimizer/plan_rows.py:21 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/published_plan.py:137 GUARD_OFF -- killed by tests/features_model.py: hybrid sensor and plan chart price a step's pump heat at one COP, so they name the same cheaper source on a step where the derate flips it (
pinned   custom_components/heatpump_optimizer/published_plan.py:144 GUARD_OFF -- killed by tests/guard_pins.py: R11-SEAM-cycle-reporting-p2 3304e65b zero-step result publishes empty plans
pinned   custom_components/heatpump_optimizer/pump_schedule.py:100 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/quiet_windows.py:275 GUARD_OFF -- killed by tests/features_inputs.py: a whole day is no window the registers hold: the next one that is stands, and a row of it alone is not enforced
pinned   custom_components/heatpump_optimizer/quiet_windows.py:408 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/store.py:1337 GUARD_OFF -- killed by tests/finite_boundary.py: a downgraded store keeps the newer release's document through its load and the next save, so reinstalling that release finds it intact; a bu
pinned   custom_components/heatpump_optimizer/sysid.py:412 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/sysid.py:1971 BOOLOP -- killed by tests/features_model.py: the fit is refused by name on several groups; a probe is not, and one group is fitted as one zone
pinned   custom_components/heatpump_optimizer/thermal_model.py:632 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/thermal_model.py:698 CLAMP_DROP -- killed by tests/features_dhw.py: the pump's space heat stops a combi store at the user's limit, or at the pump's outlet or the buffer's maximum where that is lower; other he
pinned   custom_components/heatpump_optimizer/thermal_model.py:2188 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/thermal_model.py:2343 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_learning.py:392 GUARD_OFF -- killed by tests/features_model.py: another thermometer in one group empties that group's ratio alone, at its loss before: the level re-anchors to the house's configured split 
pinned   custom_components/heatpump_optimizer/zone_solver.py:59 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:94 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:187 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:378 GUARD_OFF -- killed by tests/features_plan.py: a house of groups books what each group's air and slab gains: 3 kWh a kelvin of the one's air, 4 of its slab, 2 of the other's air
pinned   custom_components/heatpump_optimizer/zone_solver.py:421 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:461 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:500 CLAMP_DROP -- killed by tests/features_model.py: flat-price 1z unvalved (winter): savings ≈ 0 and accounting closes
OPEN custom_components/heatpump_optimizer/dhw_charges.py:371 CMP_BOUND -- table's own verdict: SKIP-TIMED-OUT; crash: none; time limit: ['tests/features_dhw.py', 'tests/guard_pins.py', 'tests/manual_plan.py', 'tests/features_model.py', 'tests/features_surface.py', 'tests/plan_view.py', 'tests/block_duty.py']; cannot judge: ['tests/entities.py']; not run: 27 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:394 RETURN_DEL -- table's own verdict: killed by tests/features_model.py; crash: {'tests/features_model.py': "AttributeError: 'NoneType' object has no attribute 'status'", 'tests/features_inputs.py': "AttributeError: 'NoneType' object has no attribute 'status'", 'tests/features_dhw.py': "AttributeError: 'NoneType' object has no attribute 'status'", 'tests/features_plan.py': "AttributeError: 'NoneType' object has no attribute 'status'"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:414 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 25 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:434 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/optimizer.py:414 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/optimizer.py:2189 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/optimizer.py:2189 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/sensor.py:1037 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 17 
OPEN custom_components/heatpump_optimizer/thermal_model.py:956 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 19 
OPEN custom_components/heatpump_optimizer/thermal_model.py:2363 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/zone_solver.py:304 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 

still running: custom_components/heatpump_optimizer/dhw_charges.py:414 GUARD_OFF tests/features_plan.py for 8 min; custom_components/heatpump_optimizer/dhw_charges.py:434 CMP_BOUND tests/features_plan.py for 2 min; base tests/features.py for 2 min; null tests/features.py for 1 min

ENDED: the script was ended from outside
VERDICT: INCOMPLETE (stopped 2026-12-25T06:19:51Z: What you have left is covered elsewhere. Publish what you have, then claim the next job from the queue.)
