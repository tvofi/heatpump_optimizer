# RESULT: pinfast-d-e3b938e0-q4

head=e3b938e01499be09e4bebc33bf644d9935a432bc
main=771c3df73733c612609bb6238f1ded5aebdfcc47
shard=4/5
state=partial
written=53
survivors=0

70 site(s): 54 killed, 16 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 43 min on 4 workers.

pinned   custom_components/heatpump_optimizer/arbiter_record.py:170 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/away.py:404 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-fabric b2837799 900 s meter spacing is weighted; R11-D3-PINS-fabric 25fb4eaf factor-0 window never guards; R11-D3-PINS-actuation
pinned   custom_components/heatpump_optimizer/batchmath.py:73 CMP_BOUND -- killed by tests/features_actuation.py: recovery with the return in the plan buys less at the 10x price than one band for the whole plan, and the room is at the configured floor at
pinned   custom_components/heatpump_optimizer/comfort_band.py:121 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/dhw_charges.py:376 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 7da9151a off-pinned lead window bought ahead; R11-D3-PINS-solver 84eb14f4 lead window holds the charge; R11-D3-PINS-solve
pinned   custom_components/heatpump_optimizer/dhw_charges.py:424 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/disinfection.py:261 GUARD_OFF -- killed by tests/features_dhw.py: a lost disinfection switch that reads on again takes its repair down (control, switch.al_new configured, restarted=False): on is turned off,
pinned   custom_components/heatpump_optimizer/drift.py:108 BOOLOP -- killed by tests/guard_pins.py: R11-SEAM-cycle-reporting-p2 ac6bedc7 active override publishes manual_plan; R11-D3-PINS-inputs 349b2e11 stale wood probe warns once; R11-D3-
pinned   custom_components/heatpump_optimizer/entry_config.py:474 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/external_heat.py:188 CMP_BOUND -- killed by tests/features_inputs.py: pump_idle: a meter at the idle draw is off and above it on, then the frequency class, then a commanded draw is on; nothing measured and noth
pinned   custom_components/heatpump_optimizer/fabric_learning.py:487 GUARD_OFF -- killed by tests/features_model.py: one group's configured loss doubled: at full evidence every group keeps the loss it measured
pinned   custom_components/heatpump_optimizer/fabric_learning.py:591 GUARD_OFF -- killed by tests/features_surface.py: fabric: the re-anchor is None below its gate, zeroes evidence a later basis voids, and resets with the count
pinned   custom_components/heatpump_optimizer/heat_curve.py:463 GUARD_OFF -- killed by tests/features_actuation.py: the cooling hand-back: each armed space writer restored once to its baseline, the supply switch untouched, nothing at the next cooling pass,
pinned   custom_components/heatpump_optimizer/heat_curve.py:665 GUARD_OFF -- killed by tests/features_actuation.py: a persistent curve write whose step ends while its record is saved sends nothing, stores the record before it again and stays owed; null: wi
pinned   custom_components/heatpump_optimizer/heat_price.py:47 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/inputs.py:1508 GUARD_OFF -- killed by tests/features_inputs.py: R11-D12-no-indoor-house: one real input read writes the house to the room and the upper floor; the climate entity's flag stays the indoor th
pinned   custom_components/heatpump_optimizer/inputs.py:1575 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/learner_progress.py:281 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/lockstep.py:57 GUARD_OFF -- killed by tests/debug_collect.py: one committed solve records exactly one issued forecast with its source, step, staleness, length and the raw pre-transform weather; with no 
pinned   custom_components/heatpump_optimizer/lockstep.py:107 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver runs side by side share a batch and nothing else
pinned   custom_components/heatpump_optimizer/lockstep.py:176 GUARD_OFF -- killed by tests/debug_collect.py: one committed solve records exactly one issued forecast with its source, step, staleness, length and the raw pre-transform weather; with no 
pinned   custom_components/heatpump_optimizer/lockstep.py:199 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/manual_plan.py:299 BOOLOP -- killed by tests/manual_plan.py: fixed_mode_manual_pins: comfort and boost honour space pinned off above floor without stale release; fixed_mode_manual_pins: comfort serves 
pinned   custom_components/heatpump_optimizer/off_restore.py:271 GUARD_OFF -- killed by tests/features_actuation.py: the circulation restore returns each pump to the state it read before the first write (a pump the user had off stays off); a legacy baseline
pinned   custom_components/heatpump_optimizer/off_restore.py:464 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:1139 BOOLOP -- killed by tests/guard_pins.py: R11-MUTPIN-optimizer d9b2b8a5 hold candidate 1e-9 better is not adopted
pinned   custom_components/heatpump_optimizer/optimizer.py:1305 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:1435 RETURN_DEL -- killed by tests/plan_view.py: - next_slot_start does not follow the plan's own first slot: {('opens', True): None, ('opens', False): None, ('late', True): None, ('late', 
pinned   custom_components/heatpump_optimizer/optimizer.py:1986 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:2067 RETURN_DEL -- killed by tests/guard_pins.py: R11-D3-PINS-solver deb28126 0.1 kW steps not logged active; R11-D3-PINS-solver 4e5a67b9 0.1 kW steps not planned heating hours; R11-D3-PINS-
pinned   custom_components/heatpump_optimizer/optimizer.py:3422 GUARD_OFF -- killed by tests/features_surface.py: fired masonry heater plans strictly less pump electricity than release-removed; payload view exists only when configured; baseline excludes 
pinned   custom_components/heatpump_optimizer/optimizer.py:3638 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:3866 CLAMP_DROP -- killed by tests/guard_pins.py: R11-D3-PINS-solver 68ef00f4 manual plan repaired at most three rounds; R11-D3-PINS-solver both solve paths commit every end; R11-D3-PINS-sol
pinned   custom_components/heatpump_optimizer/optimizer.py:3866 CLAMP_DROP -- killed by tests/guard_pins.py: R11-D3-PINS-solver 68ef00f4 manual plan repaired at most three rounds; R11-D3-PINS-solver both solve paths commit every end; R11-D3-PINS-sol
pinned   custom_components/heatpump_optimizer/optimizer.py:5025 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:5305 CMP_BOUND -- killed by tests/guard_pins.py: R11-D3-PINS-solver 56de38e4 1e-9 kW refusal not tightened
pinned   custom_components/heatpump_optimizer/optimizer.py:5773 GUARD_OFF -- killed by tests/guard_pins.py: R11-MUTPIN-optimizer 45535842 1e-6 kW surplus publishes no series
pinned   custom_components/heatpump_optimizer/price_tiles.py:239 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/published_plan.py:139 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/pump_schedule.py:95 CMP_BOUND -- killed by tests/features_actuation.py: a house without groups and one with three each have a floor for every heated zone, a standing loss and a cut-off threshold; with three group
pinned   custom_components/heatpump_optimizer/pump_schedule.py:132 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-actuation srr-holiday rails read the holiday setback floor; R11-D3-PINS-actuation srr-away rails read the away setback floor; R1
pinned   custom_components/heatpump_optimizer/quiet_windows.py:247 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/running_signal.py:105 RETURN_DEL -- killed by tests/features_inputs.py: the coordinator hands the detector the frequency sensor's class: 0 Hz off, 60 Hz on, else unknown
pinned   custom_components/heatpump_optimizer/settings_index.py:216 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/thermal_model.py:651 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/thermal_model.py:695 GUARD_OFF -- killed by tests/guard_pins.py: a zero or sub-microsecond step keeps the buffer-ceiling cap finite and below the ceiling (D3-wave-c5e678a5d1812e40)
pinned   custom_components/heatpump_optimizer/thermal_model.py:956 GUARD_OFF -- killed by tests/block_duty.py: a charge limit below the entity's minimum writes the entity's minimum, never a value it refuses; with no charge under way the planner drops 
pinned   custom_components/heatpump_optimizer/thermal_model.py:2355 GUARD_OFF -- killed by tests/features_dhw.py: a disinfection cycle that comes due takes a combi store with a limit of 50 C to 60 C and holds it there for the 20 minutes that credit it, w
pinned   custom_components/heatpump_optimizer/zone_solver.py:325 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:374 CLAMP_DROP -- killed by tests/backtest.py: shoulder season: nothing cheaper is also comfortable
pinned   custom_components/heatpump_optimizer/zone_solver.py:387 GUARD_OFF -- killed by tests/debug_collect.py: one committed solve records exactly one issued forecast with its source, step, staleness, length and the raw pre-transform weather; with no 
pinned   custom_components/heatpump_optimizer/zone_solver.py:486 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:528 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:549 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/dhw_charges.py:46 CONST -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 20 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:435 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 31 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:445 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 31 
OPEN custom_components/heatpump_optimizer/optimizer.py:1109 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 31 
OPEN custom_components/heatpump_optimizer/optimizer.py:1741 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:2196 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 31 
OPEN custom_components/heatpump_optimizer/optimizer.py:5881 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 31 
OPEN custom_components/heatpump_optimizer/optimizer.py:6199 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/plan_rows.py:70 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 24 
OPEN custom_components/heatpump_optimizer/sysid.py:293 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/sysid.py:455 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/thermal_model.py:704 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/thermal_model.py:2210 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/thermal_model.py:2294 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_learning.py:352 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/zone_solver.py:312 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 

still running: custom_components/heatpump_optimizer/dhw_charges.py:445 RETURN_DEL tests/features_inputs.py for 2 min; custom_components/heatpump_optimizer/dhw_charges.py:435 GUARD_OFF tests/features_inputs.py for 1 min; custom_components/heatpump_optimizer/dhw_charges.py:46 CONST tests/features_inputs.py for 1 min; custom_components/heatpump_optimizer/optimizer.py:1109 CMP_BOUND tests/features_model.py for 0 min
VERDICT: INCOMPLETE
