# RESULT: pinfast-c-5ea352d5-a2

head=5ea352d5243b89cec7eb167b090b9b2e8453c80e
main=459a8346896673f7eb0c73476d1fce1da76ff1b0
shard=2/3
state=partial
written=35
survivors=0

46 site(s): 37 killed, 9 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 79 min on 4 workers.

pinned   custom_components/heatpump_optimizer/coordinator.py:2827 BOOLOP -- killed by tests/features_inputs.py: MODE_ENTITY fee unavailable/stale returns None for fee, price, and view; _input_health tracks the slot; rules mode and live 0.40 remain fini
pinned   custom_components/heatpump_optimizer/ledger.py:232 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/ledger.py:698 GUARD_OFF -- killed by tests/features_surface.py: a month booked with wood reads the same row once wood is removed: its label, fuel, saving and calibration are its own record's; a month with
pinned   custom_components/heatpump_optimizer/ledger.py:911 GUARD_OFF -- killed by tests/features_surface.py: spot 1.0, surplus 3.0: cost, lines, contracts, reasons and savings take the cover, the score day does not; spot 1.0, surplus 1.0: cost, line
pinned   custom_components/heatpump_optimizer/ledger.py:1049 GUARD_OFF -- killed by tests/features_surface.py: spot 1.0, surplus 1.0: cost, lines, contracts, reasons and savings take the cover, the score day does not; spot 1.0, surplus 0.0: cost, line
pinned   custom_components/heatpump_optimizer/optimizer.py:6532 CLAMP_DROP -- killed by tests/features_model.py: flat-price 2z unvalved: a warmer start still held at the end is not debited
pinned   custom_components/heatpump_optimizer/optimizer.py:6532 CLAMP_DROP -- killed by tests/features_surface.py: the start gap of (-10.0, -10.0, 0.0, -3.0, 0.0) is -3.0
pinned   custom_components/heatpump_optimizer/plan_slots.py:33 CLAMP_DROP -- killed by tests/features_cycle.py: #4398: a cycle runs the hand-back exactly once, from its actuation where that ran and from the finally where the plan overlay raised before 
pinned   custom_components/heatpump_optimizer/process_plant.py:222 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/process_plant.py:356 BOOLOP -- killed by tests/features_surface.py: R11-OWNER-SETUP-PROCESS-VIEW P1: each layout's pipe graph names its valve kind, ports and Ts as drawn; one group hangs straight on the tank,
pinned   custom_components/heatpump_optimizer/pv.py:175 GUARD_OFF -- killed by tests/guard_pins.py: R11-SEAM-cycle-reporting-p2 ab918806 zero-energy interval books no ledger line
pinned   custom_components/heatpump_optimizer/scenario_savings.py:599 CMP_BOUND -- killed by tests/features_plan.py: no covered hour and nothing to spread books zero energy without dividing
pinned   custom_components/heatpump_optimizer/slab_seed.py:134 BOOLOP -- killed by tests/features_surface.py: slab_seed.kept(): a slab time constant under an hour restores inside it; a massless slab (tau 0) restores nothing; a kept slab estimate rela
pinned   custom_components/heatpump_optimizer/slot_drivers.py:99 CLAMP_DROP -- killed by tests/features_surface.py: harsher weather ahead is a rise over the larger of this step's need and the horizon's mean, warm steps needing 0
pinned   custom_components/heatpump_optimizer/thermal_model.py:410 GUARD_OFF -- killed by tests/features_surface.py: groups lay the plant out: two tanks behind a valve, one without a wood tank, none without a valve, and a group around the valve keeps the wo
pinned   custom_components/heatpump_optimizer/thermal_model.py:639 CMP_BOUND -- killed by tests/features_surface.py: groups lay the plant out: two tanks behind a valve, one without a wood tank, none without a valve, and a group around the valve keeps the wo
pinned   custom_components/heatpump_optimizer/thermal_model.py:3619 CLAMP_DROP -- killed by tests/features_model.py: hybrid source in the kernel, single- and two-zone: zero capacity is the source off bit for bit; an uncapped source books heat and warms the 
pinned   custom_components/heatpump_optimizer/thermal_model.py:3917 GUARD_OFF -- killed by tests/features_surface.py: a schedule run alone factors its steps once, as a batch does
pinned   custom_components/heatpump_optimizer/topology.py:942 RETURN_DEL -- killed by tests/features_surface.py: three groups are drawn as three zones on the feeder's one supply and one return tee, each with its own emitter, with no floor beside them; o
pinned   custom_components/heatpump_optimizer/topology.py:1046 GUARD_OFF -- killed by tests/features_surface.py: three groups are drawn as three zones on the feeder's one supply and one return tee, each with its own emitter, with no floor beside them
pinned   custom_components/heatpump_optimizer/valve_store.py:98 CMP_BOUND -- killed by tests/features_model.py: charging offset: 0.5 K charges at store + 0.5 with that spread; under it the store and the 5 K prior
pinned   custom_components/heatpump_optimizer/valve_store.py:637 BOOLOP -- killed by tests/features_model.py: hybrid source in the kernel, single- and two-zone: zero capacity is the source off bit for bit; an uncapped source books heat and warms the 
pinned   custom_components/heatpump_optimizer/valve_store.py:1122 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/valve_store.py:1203 GUARD_OFF -- killed by tests/features_surface.py: on the groups of a one-zone and of a two-floor house the losses, the valve's curve, its top draw and the house's totals are the older laws'
pinned   custom_components/heatpump_optimizer/valve_store.py:1232 GUARD_OFF -- killed by tests/features_surface.py: the two floors settle at the valve's top where the older solve puts them, and the zones with them; a circuit whose zone settles at the water
pinned   custom_components/heatpump_optimizer/valve_store.py:1271 CLAMP_DROP -- killed by tests/features_surface.py: two tanks under the curve supply the hotter one's water
pinned   custom_components/heatpump_optimizer/valve_store.py:1278 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:54 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:380 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:434 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_physics.py:123 GUARD_OFF -- killed by tests/features_surface.py: without a valve one step serves any house, however stiff; behind one a light room's own circuit counts; without a valve the one group half a
pinned   custom_components/heatpump_optimizer/zone_physics.py:135 CLAMP_DROP -- killed by tests/features_surface.py: a 50 Wh/K room behind 0.5 kW/K climbs to its 45 °C flow and never past it; taken in one sub-step it passes 60 °C; the sub-steps are the tank
pinned   custom_components/heatpump_optimizer/zone_physics.py:135 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_physics.py:221 GUARD_OFF -- killed by tests/features_surface.py: without a valve the one group half a kelvin under the hottest flow refuses its own excess and no other does; heat a meter read is refused no
pinned   custom_components/heatpump_optimizer/zone_physics.py:252 CLAMP_DROP -- killed by tests/features_surface.py: a full tank takes no more: each stands at its ceiling and books what it refused
pinned   custom_components/heatpump_optimizer/zone_physics.py:252 CLAMP_DROP -- killed by tests/features_surface.py: a wood fire under the tank's ceiling warms it by all the heat it does not give away
pinned   custom_components/heatpump_optimizer/zone_physics.py:278 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/process_plant.py:222 BOOLOP -- table's own verdict: killed by tests/features_surface.py; crash: {'tests/features_surface.py': 'IndexError AT THE MUTATED LINE, to be read: IndexError: list index out of range'}; time limit: none; cannot judge: ['tests/entities.py']; not run: 24 
OPEN custom_components/heatpump_optimizer/thermal_model.py:273 GUARD_OFF -- table's own verdict: killed by tests/features_model.py; crash: {'tests/features_model.py': 'numpy.linalg.LinAlgError: Last 2 dimensions of the array must be square', 'tests/features_surface.py': 'numpy.linalg.LinAlgError: Last 2 dimensions of the array must be square'}; time limit: none; cannot judge: ['tests/entities.py']; not run: 12 
OPEN custom_components/heatpump_optimizer/thermal_model.py:2113 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/thermal_model.py:4064 RETURN_DEL -- table's own verdict: killed by tests/features_surface.py; crash: {'tests/features_surface.py': "KeyError: 'zone_air'"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/valve_store.py:464 GUARD_OFF -- table's own verdict: killed by tests/features_surface.py; crash: {'tests/features_surface.py': "TypeError: 'NoneType' object is not subscriptable"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/valve_store.py:943 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/valve_store.py:988 GUARD_OFF -- table's own verdict: killed by tests/guard_pins.py; crash: {'tests/guard_pins.py': "TypeError: unsupported operand type(s) for *: 'NoneType' and 'float'"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 27 
OPEN custom_components/heatpump_optimizer/valve_store.py:1034 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/valve_store.py:1034 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 

still running: custom_components/heatpump_optimizer/thermal_model.py:2113 GUARD_OFF tests/features.py for 9 min; custom_components/heatpump_optimizer/thermal_model.py:4064 RETURN_DEL tests/features.py for 4 min; custom_components/heatpump_optimizer/valve_store.py:464 GUARD_OFF tests/features.py for 3 min; custom_components/heatpump_optimizer/thermal_model.py:273 GUARD_OFF tests/optimality.py for 1 min
VERDICT: INCOMPLETE
