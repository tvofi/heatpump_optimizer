# RESULT: pinfast-c-5ea352d5-a3

head=5ea352d5243b89cec7eb167b090b9b2e8453c80e
main=459a8346896673f7eb0c73476d1fce1da76ff1b0
shard=3/3
state=partial
written=32
survivors=0

45 site(s): 33 killed, 12 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 91 min on 4 workers.

pinned   custom_components/heatpump_optimizer/diagnosis.py:71 GUARD_OFF -- killed by tests/features_surface.py: the diagnosis reads the first group, where the indoor sensor is, not the house's mean
pinned   custom_components/heatpump_optimizer/ledger.py:303 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/ledger.py:359 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/ledger.py:783 CMP_BOUND -- killed by tests/features_surface.py: exactly 1e-6 kWh bought is energy, not a residue
pinned   custom_components/heatpump_optimizer/ledger.py:905 GUARD_OFF -- killed by tests/features_surface.py: spot 1.0, surplus 1.0: cost, lines, contracts, reasons and savings take the cover, the score day does not; spot 1.0, surplus 0.0: cost, line
pinned   custom_components/heatpump_optimizer/optimizer.py:6535 CLAMP_DROP -- killed by tests/features_model.py: flat-price 2z unvalved: a warmer start still held at the end is not debited
pinned   custom_components/heatpump_optimizer/optimizer.py:6535 CLAMP_DROP -- killed by tests/features_model.py: flat-price 2z unvalved: a warmer start still held at the end is not debited
pinned   custom_components/heatpump_optimizer/plan_slots.py:56 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/process_plant.py:139 GUARD_OFF -- killed by tests/features_surface.py: R11-OWNER-SETUP-PROCESS-VIEW P1-a: every cell's plant is distinct and complete, each pipe a drawn edge (997 cells); R11-OWNER-SETUP-PROCESS-
pinned   custom_components/heatpump_optimizer/process_plant.py:356 CMP_BOUND -- killed by tests/features_surface.py: R11-OWNER-SETUP-PROCESS-VIEW P1: each layout's pipe graph names its valve kind, ports and Ts as drawn; one group hangs straight on the tank,
pinned   custom_components/heatpump_optimizer/scenario_offer.py:502 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/scenario_savings.py:619 GUARD_OFF -- killed by tests/features_surface.py: half cover: the hourly month equals the live one
pinned   custom_components/heatpump_optimizer/slab_seed.py:128 GUARD_OFF -- killed by tests/features_surface.py: a kept slab estimate relaxes toward the groups that have a slab, at their slabs' own rate, and with no slab among them toward the room
pinned   custom_components/heatpump_optimizer/slot_drivers.py:101 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/thermal_model.py:271 CLAMP_DROP -- killed by tests/features_surface.py: a group's masses take the floor every other mass takes, and a direct group no slab
pinned   custom_components/heatpump_optimizer/thermal_model.py:421 GUARD_OFF -- killed by tests/guard_pins.py: a wood-coil install captions the hot-water tank
pinned   custom_components/heatpump_optimizer/thermal_model.py:639 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/thermal_model.py:658 GUARD_OFF -- killed by tests/features_surface.py: the groups' losses with the learned ratios are the house's
pinned   custom_components/heatpump_optimizer/thermal_model.py:2116 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/thermal_model.py:3205 GUARD_OFF -- killed by tests/features_surface.py: three groups' flow target is their curve in calm air, and the plain house's where a circuit goes around the valve
pinned   custom_components/heatpump_optimizer/thermal_model.py:3921 RETURN_DEL -- killed by tests/features_surface.py: a schedule run alone factors its steps once, as a batch does
pinned   custom_components/heatpump_optimizer/topology.py:939 GUARD_OFF -- killed by tests/features_surface.py: three groups are drawn as three zones on the feeder's one supply and one return tee, each with its own emitter, with no floor beside them; o
pinned   custom_components/heatpump_optimizer/valve_store.py:98 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/valve_store.py:381 GUARD_OFF -- killed by tests/features_surface.py: three groups draw at most each circuit's own conductance over its own zone at the curve; a group with no emitter may stand hotter than the f
pinned   custom_components/heatpump_optimizer/valve_store.py:635 GUARD_OFF -- killed by tests/features_surface.py: groups lay the plant out: two tanks behind a valve, one without a wood tank, none without a valve, and a group around the valve keeps the wo
pinned   custom_components/heatpump_optimizer/valve_store.py:1027 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-mutant-survivors 4f3bbbac unbacked tanks deliver nothing
pinned   custom_components/heatpump_optimizer/valve_store.py:1225 CLAMP_DROP -- killed by tests/features_surface.py: a tank capped under the curve settles the groups under its cap, colder than the curve would; a circuit whose zone settles at the water's own
pinned   custom_components/heatpump_optimizer/valve_store.py:1234 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/valve_store.py:1272 CLAMP_DROP -- killed by tests/features_surface.py: a 50 Wh/K room behind 0.5 kW/K climbs to its 45 °C flow and never past it; taken in one sub-step it passes 60 °C; a circuit heats its slab o
pinned   custom_components/heatpump_optimizer/zone_physics.py:112 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_physics.py:130 GUARD_OFF -- killed by tests/features_surface.py: the sub-steps are the tanks' draw plus the joined tanks' g x (1/C_buf + 1/C_wood), over the step
pinned   custom_components/heatpump_optimizer/zone_physics.py:134 CLAMP_DROP -- killed by tests/features_surface.py: a 50 Wh/K room behind 0.5 kW/K climbs to its 45 °C flow and never past it; taken in one sub-step it passes 60 °C
pinned   custom_components/heatpump_optimizer/zone_physics.py:177 CLAMP_DROP -- killed by tests/features_surface.py: four groups on two joined tanks: the wood tank gives wood_share of the draw above the coldest circuit, the pump's flow carries the coupling 
OPEN custom_components/heatpump_optimizer/process_plant.py:222 CMP_BOUND -- table's own verdict: killed by tests/features_surface.py; crash: {'tests/features_surface.py': 'IndexError AT THE MUTATED LINE, to be read: IndexError: list index out of range'}; time limit: none; cannot judge: ['tests/entities.py']; not run: 27 
OPEN custom_components/heatpump_optimizer/valve_store.py:905 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 31 
OPEN custom_components/heatpump_optimizer/valve_store.py:937 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/valve_store.py:1023 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/valve_store.py:1023 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/valve_store.py:1270 RETURN_DEL -- table's own verdict: killed by tests/features_surface.py; crash: {'tests/features_surface.py': 'TypeError: cannot accumulate on a scalar'}; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/valve_store.py:1273 CLAMP_DROP -- table's own verdict: killed by tests/features_model.py; crash: {'tests/features_model.py': 'TypeError: cannot accumulate on a scalar', 'tests/features_surface.py': 'TypeError: cannot accumulate on a scalar'}; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_groups.py:417 RETURN_DEL -- table's own verdict: killed by tests/features_surface.py; crash: {'tests/features_surface.py': "TypeError: '<=' not supported between instances of 'NoneType' and 'float'", 'tests/features_model.py': "TypeError: 'NoneType' object is not subscriptable"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 31 
OPEN custom_components/heatpump_optimizer/zone_groups.py:463 CLAMP_DROP -- table's own verdict: killed by tests/features_surface.py; crash: {'tests/features_surface.py': 'IndexError AT THE MUTATED LINE, to be read: IndexError: index 1 is out of bounds for axis 2 with size 1'}; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_physics.py:216 GUARD_OFF -- table's own verdict: killed by tests/features_model.py; crash: {'tests/features_model.py': 'TypeError: cannot unpack non-iterable NoneType object', 'tests/features_surface.py': 'TypeError: cannot unpack non-iterable NoneType object'}; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_physics.py:246 GUARD_OFF -- table's own verdict: killed by tests/features_model.py; crash: {'tests/features_model.py': 'ZeroDivisionError: division by zero', 'tests/features_surface.py': "TypeError: unsupported operand type(s) for -: 'float' and 'NoneType'"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_physics.py:273 GUARD_OFF -- table's own verdict: killed by tests/features_model.py; crash: {'tests/features_model.py': 'IndexError: too many indices for array: array is 0-dimensional, but 1 were indexed', 'tests/features_surface.py': 'IndexError: too many indices for array: array is 0-dimensional, but 1 were indexed'}; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 

still running: custom_components/heatpump_optimizer/process_plant.py:222 CMP_BOUND tests/features.py for 26 min; base tests/features.py for 26 min; custom_components/heatpump_optimizer/valve_store.py:905 CLAMP_DROP tests/features.py for 21 min; custom_components/heatpump_optimizer/valve_store.py:937 CMP_BOUND tests/features.py for 21 min

ENDED: STOP from the inbox
VERDICT: INCOMPLETE
