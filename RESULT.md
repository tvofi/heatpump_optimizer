# RESULT: pinfast-d-e3b938e0-q1

head=e3b938e01499be09e4bebc33bf644d9935a432bc
main=771c3df73733c612609bb6238f1ded5aebdfcc47
shard=1/5
state=partial
written=57
survivors=0

72 site(s): 59 killed, 13 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 47 min on 4 workers.

pinned   custom_components/heatpump_optimizer/arbiter_record.py:152 BOOLOP -- killed by tests/features_actuation.py: a switch is written once its restore is armed, with what it read kept for the return; until then it waits and nothing is kept; D16-s3-05: ev
pinned   custom_components/heatpump_optimizer/arbiter_record.py:266 GUARD_OFF -- killed by tests/features_actuation.py: D16-s3-05 controls: a reload keeps the hold, an install with no window is never written, and the rest hand back
pinned   custom_components/heatpump_optimizer/batchmath.py:74 CLAMP_DROP -- killed by tests/edge.py: two-tank nulls ValueError: cannot reshape array of size 1 into shape (2,96)
pinned   custom_components/heatpump_optimizer/batchmath.py:76 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/dhw_charges.py:361 RETURN_DEL -- killed by tests/guard_pins.py: R11-D3-PINS-solver deb28126 0.1 kW steps not logged active; R11-D3-PINS-solver 4e5a67b9 0.1 kW steps not planned heating hours; R11-D3-PINS-
pinned   custom_components/heatpump_optimizer/dhw_charges.py:390 GUARD_OFF -- killed by tests/features_plan.py: combi store at 0 C: the published plan is the candidate least under its hot-water requirement (null: unpriced, the hold candidate further un
pinned   custom_components/heatpump_optimizer/dhw_planner.py:714 GUARD_OFF -- killed by tests/features_dhw.py: a disinfection cycle that comes due takes a combi store with a limit of 50 C to 60 C and holds it there for the 20 minutes that credit it, w
pinned   custom_components/heatpump_optimizer/disinfection.py:243 GUARD_OFF -- killed by tests/guard_pins.py: R12-SEAM-kernel-time disinfection release boundary
pinned   custom_components/heatpump_optimizer/drift.py:108 RETURN_DEL -- killed by tests/features_inputs.py: a clock set back by 1 min, 1 h or a day makes the plan stale no later than a steady clock does; null: a stamp in the past, at the clock, or 
pinned   custom_components/heatpump_optimizer/entry_config.py:187 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/external_heat.py:186 GUARD_OFF -- killed by tests/features_inputs.py: the frequency sensor answers where no meter does, the meter wins over it, and a commanded draw reads as running; pump_idle: a meter at the i
pinned   custom_components/heatpump_optimizer/fabric_learning.py:182 GUARD_OFF -- killed by tests/features_surface.py: rooms that call apart: every ratio within 0.05 and the level within 0.04 after four days, on radiators, slabs and both; eight groups: every 
pinned   custom_components/heatpump_optimizer/fabric_learning.py:609 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/heat_curve.py:275 GUARD_OFF -- killed by tests/features_actuation.py: every row of the matrix: the space writers write outside cooling and not in it (mode Cool and Cool + DHW), the null control rows (Heating, A
pinned   custom_components/heatpump_optimizer/heat_price.py:39 CLAMP_DROP -- killed by tests/guard_pins.py: R11-MUTPIN-optimizer a8295e2d zero buffer COP priced finitely
pinned   custom_components/heatpump_optimizer/heat_price.py:60 CLAMP_DROP -- killed by tests/features_model.py: flat-price 1z valved: the settlement prices a tank charge at the COP of each kelvin it spans
pinned   custom_components/heatpump_optimizer/heat_price.py:60 CLAMP_DROP -- killed by tests/guard_pins.py: R11-MUTPIN-optimizer ac159d7b 0.1 kW floor blocks are not planned hours; R11-MUTPIN-optimizer 24899d07 0.1 kW floor blocks are not pre-heat 
pinned   custom_components/heatpump_optimizer/inputs.py:1593 GUARD_OFF -- killed by tests/features_inputs.py: each unavailable secondary input is a published problem, the first dead forecast entity and the boiler's flag with it (D6-s4-01/unavailable-
pinned   custom_components/heatpump_optimizer/learner_progress.py:263 CMP_BOUND -- killed by tests/features_model.py: a group exactly at the least difference to outdoors is warm enough, and the aperture has its count at the last of 30 samples and not one bef
pinned   custom_components/heatpump_optimizer/learner_progress.py:325 CMP_BOUND -- killed by tests/features_model.py: a group exactly at the least difference to outdoors is warm enough, and the aperture has its count at the last of 30 samples and not one bef
pinned   custom_components/heatpump_optimizer/lockstep.py:86 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/lockstep.py:143 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver runs side by side leave no thread behind
pinned   custom_components/heatpump_optimizer/lockstep.py:193 BOOLOP -- killed by tests/guard_pins.py: R11-D3-PINS-solver 1e3d6835 GIL yield between starts
pinned   custom_components/heatpump_optimizer/lockstep.py:213 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/off_restore.py:275 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:400 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:411 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 68ef00f4 manual plan repaired at most three rounds; R11-D3-PINS-solver both solve paths commit every end; R11-D3-PINS-sol
pinned   custom_components/heatpump_optimizer/optimizer.py:1112 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:2050 GUARD_OFF -- killed by tests/features_dhw.py: with no disinfection cycle due neither side of the pump charges a combi store over the user's limit, hot water that would coast through an i
pinned   custom_components/heatpump_optimizer/optimizer.py:2197 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:2211 CLAMP_DROP -- killed by tests/features_dhw.py: a combi store's plan that fills the store to its limit pays for no heat the full store refuses; the heat a full combi store refuses comes of
pinned   custom_components/heatpump_optimizer/optimizer.py:2211 CLAMP_DROP -- killed by tests/features_dhw.py: small radiators that need 47.8 C water keep the rooms as warm under a hot-water limit of 40, 45 or 50 C as without one (0.37, 0.26 and 0.10 
pinned   custom_components/heatpump_optimizer/optimizer.py:3674 GUARD_OFF -- killed by tests/guard_pins.py: R11-MUTPIN-optimizer a8295e2d zero buffer COP priced finitely
pinned   custom_components/heatpump_optimizer/optimizer.py:3697 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:3712 GUARD_OFF -- killed by tests/edge.py: [room lift named] room_floor 0 with the lift, 0 on the margins alone, 0 unlifted; plan equal True
pinned   custom_components/heatpump_optimizer/optimizer.py:3857 GUARD_OFF -- killed by tests/features_model.py: flat-price 2z unvalved: a warmer start still held at the end is not debited
pinned   custom_components/heatpump_optimizer/optimizer.py:5193 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:5268 CMP_BOUND -- killed by tests/guard_pins.py: R11-D3-PINS-solver 00298af0 no hold step, no hold schedule; R11-D3-PINS-solver ad01ae06 flat prices, no hold schedule; R11-MUTPIN-optimizer 
pinned   custom_components/heatpump_optimizer/optimizer.py:5598 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 68ef00f4 manual plan repaired at most three rounds; R11-D3-PINS-solver both solve paths commit every end; R11-D3-PINS-sol
pinned   custom_components/heatpump_optimizer/optimizer.py:5902 GUARD_OFF -- killed by tests/features_dhw.py: a combi store's plan that fills the store to its limit pays for no heat the full store refuses
pinned   custom_components/heatpump_optimizer/published_plan.py:101 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/published_plan.py:191 CMP_BOUND -- killed by tests/guard_pins.py: R11-D3-PINS-solver 4e5a67b9 0.1 kW steps not planned heating hours; R11-D3-PINS-solver ed5e3ec5 0.1 kW steps count no pre-heat; R11-MUTPIN-o
pinned   custom_components/heatpump_optimizer/pump_schedule.py:98 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-actuation srr-holiday rails read the holiday setback floor; R11-D3-PINS-actuation srr-away rails read the away setback floor; R1
pinned   custom_components/heatpump_optimizer/quiet_windows.py:408 BOOLOP -- killed by tests/features_inputs.py: a pump outside silent mode, one whose silent flag is unread and one on standby leave the configured 0.9 x 4 kW; a silent running pump's draw
pinned   custom_components/heatpump_optimizer/quiet_windows.py:436 GUARD_OFF -- killed by tests/features_inputs.py: a pump outside silent mode, one whose silent flag is unread and one on standby leave the configured 0.9 x 4 kW; a silent running pump's draw
pinned   custom_components/heatpump_optimizer/sensor.py:2029 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/store.py:1358 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/sysid.py:410 CLAMP_DROP -- killed by tests/features_actuation.py: the sweep's comfort bound, both sides: on the leaky house at -5 degC five levels at the band top fit 0.8 K but five with no heat do not, so 
pinned   custom_components/heatpump_optimizer/sysid.py:1968 BOOLOP -- killed by tests/guard_pins.py: R11-D3-PINS-sysid b4f7503c one-state UA half-width main path (D3-wave-b4f7503c6959449d); R11-D3-PINS-sysid f6016f6a one-state UA half-width 
pinned   custom_components/heatpump_optimizer/thermal_model.py:632 BOOLOP -- killed by tests/guard_pins.py: R11-D3-PINS-actuation 9b72b944 breached zone floor outranks the guard
pinned   custom_components/heatpump_optimizer/thermal_model.py:705 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/thermal_model.py:2358 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/topology.py:1269 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:141 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:196 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:242 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:306 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:434 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:460 CLAMP_DROP -- killed by tests/validate.py: [2zone winter, no DHW] savings -1380.5725341837967% out of range
OPEN custom_components/heatpump_optimizer/comfort_floor.py:46 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:372 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 22 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:422 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/notifier.py:131 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 16 
OPEN custom_components/heatpump_optimizer/optimizer.py:1764 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/optimizer.py:1905 CONST -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 14 
OPEN custom_components/heatpump_optimizer/optimizer.py:2193 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 31 
OPEN custom_components/heatpump_optimizer/plan_rows.py:44 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 24 
OPEN custom_components/heatpump_optimizer/thermal_model.py:695 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 23 
OPEN custom_components/heatpump_optimizer/thermal_model.py:2188 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/thermal_model.py:2336 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/zone_solver.py:170 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:519 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 

still running: custom_components/heatpump_optimizer/dhw_charges.py:422 BOOLOP tests/features_plan.py for 7 min; custom_components/heatpump_optimizer/plan_rows.py:44 GUARD_OFF tests/features_plan.py for 7 min; base tests/features.py for 3 min; null tests/features.py for 0 min

ENDED: the script was ended from outside
VERDICT: INCOMPLETE (stopped 2026-12-25T06:19:35Z: What you have left is covered elsewhere. Publish what you have, then claim the next job from the queue.)
