# RESULT: pinfast-c-5ea352d5-a1

head=5ea352d5243b89cec7eb167b090b9b2e8453c80e
main=459a8346896673f7eb0c73476d1fce1da76ff1b0
shard=1/3
state=partial
written=30
survivors=0

46 site(s): 33 killed, 13 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 28 min on 4 workers.

pinned   custom_components/heatpump_optimizer/flow_meter.py:254 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/ledger.py:230 GUARD_OFF -- killed by tests/guard_pins.py: R11-SEAM-cycle-reporting-p2 ab918806 zero-energy interval books no ledger line
pinned   custom_components/heatpump_optimizer/ledger.py:324 GUARD_OFF -- killed by tests/features_surface.py: a price step inside the interval weighs each price by its own minutes; quarter prices and a fee step each fold at their own minutes; the DST
pinned   custom_components/heatpump_optimizer/narrative.py:232 BOOLOP -- killed by tests/features_model.py: D6-s6-05 the narrative books only the covered kWh as solar, at the export price; the rest is scheduled
pinned   custom_components/heatpump_optimizer/optimizer.py:2480 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 2aff1f5c solar_surplus tie
pinned   custom_components/heatpump_optimizer/plan_slots.py:84 GUARD_OFF -- killed by tests/features_model.py: #4707 the hot-water heating cost is the hot-water plan's own total under partial surplus
pinned   custom_components/heatpump_optimizer/process_plant.py:220 GUARD_OFF -- killed by tests/features_surface.py: a room's own source is drawn in the group it names, in the second zone where it names the lower floor, else in the first
pinned   custom_components/heatpump_optimizer/process_plant.py:356 GUARD_OFF -- killed by tests/features_surface.py: R11-OWNER-SETUP-PROCESS-VIEW P1: each layout's pipe graph names its valve kind, ports and Ts as drawn; R12-OWNER-PROCESS-FLOW-OVERHAUL D-2 O
pinned   custom_components/heatpump_optimizer/pv.py:179 CMP_BOUND -- killed by tests/features_surface.py: an uncovered step's price is itself even where it is not finite
pinned   custom_components/heatpump_optimizer/scenario_offer.py:787 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/slot_drivers.py:47 CONST -- killed by tests/features_surface.py: a step stores heat only above 0.01 K of rise
pinned   custom_components/heatpump_optimizer/slot_drivers.py:63 CMP_BOUND -- killed by tests/features_surface.py: a surplus of 1e-6 kW or less makes no solar step
pinned   custom_components/heatpump_optimizer/slot_drivers.py:63 CMP_BOUND -- killed by tests/guard_pins.py: R11-D3-PINS-solver 2aff1f5c solar_surplus tie
pinned   custom_components/heatpump_optimizer/thermal_model.py:270 CLAMP_DROP -- killed by tests/features_surface.py: a group's masses take the floor every other mass takes, and a direct group no slab
pinned   custom_components/heatpump_optimizer/thermal_model.py:421 BOOLOP -- killed by tests/features_model.py: hybrid source: a hold under the curve lifts to the curve; a zone above the curve gets nothing from the store or the source in either valve l
pinned   custom_components/heatpump_optimizer/thermal_model.py:634 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/thermal_model.py:2093 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/thermal_model.py:3693 GUARD_OFF -- killed by tests/features_surface.py: each of the 384 setups: a schedule alone, stepped or run whole, is its row of a batch of nine, bit for bit
pinned   custom_components/heatpump_optimizer/topology.py:926 GUARD_OFF -- killed by tests/features_surface.py: slot names: the advisor and gap rows name each slot as the diagram does (72 rows); and each dropped or added axis moves the English text its
pinned   custom_components/heatpump_optimizer/topology.py:944 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/valve_store.py:630 BOOLOP -- killed by tests/features_model.py: hybrid source in the kernel, single- and two-zone: zero capacity is the source off bit for bit; an uncapped source books heat and warms the 
pinned   custom_components/heatpump_optimizer/valve_store.py:637 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/valve_store.py:818 GUARD_OFF -- killed by tests/features_model.py: no valve: the house meter is not read (the pump's heat is the emitters')
pinned   custom_components/heatpump_optimizer/valve_store.py:1038 GUARD_OFF -- killed by tests/features_model.py: two-zone valve batch twin at the store's floor: a store just above the coldest zone with the pump off gives the emitters nothing, bit for bi
pinned   custom_components/heatpump_optimizer/valve_store.py:1184 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/valve_store.py:1232 CMP_BOUND -- killed by tests/features_surface.py: a group with no emitter may stand hotter than the flow: only a fed one stops the valve's equilibrium
pinned   custom_components/heatpump_optimizer/valve_store.py:1232 CMP_BOUND -- killed by tests/features_surface.py: a circuit whose zone settles at the water's own temperature draws nothing: no equilibrium at the valve's top
pinned   custom_components/heatpump_optimizer/valve_store.py:1264 CLAMP_DROP -- killed by tests/features_surface.py: a second source tops every group's circuit up to its heat at the curve, store and source together
pinned   custom_components/heatpump_optimizer/zone_groups.py:390 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_physics.py:129 CLAMP_DROP -- killed by tests/features_surface.py: the lighter of the two tanks sets the draw's sub-steps, the wood tank too
pinned   custom_components/heatpump_optimizer/zone_physics.py:220 CLAMP_DROP -- killed by tests/features_surface.py: a room of 0.1 kWh/K twenty kelvin under the hottest flow takes 2 kW over an hour and refuses the rest
pinned   custom_components/heatpump_optimizer/zone_physics.py:227 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_physics.py:373 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/coordinator.py:9134 BOOLOP -- table's own verdict: killed by tests/features_inputs.py; crash: {'tests/features_inputs.py': "TypeError: unsupported operand type(s) for *: 'float' and 'NoneType'", 'tests/features_model.py': "TypeError: unsupported operand type(s) for *: 'float' and 'NoneType'", 'tests/features_surface.py': "TypeError: unsupported operand type(s) for *: 'NoneType' and 'float'", 'tests/features_dhw.py': "TypeError: unsupported operand type(s) for *: 'float' and 'NoneType'"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 24 
OPEN custom_components/heatpump_optimizer/ledger.py:1052 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/slab_seed.py:128 BOOLOP -- table's own verdict: killed by tests/features_surface.py; crash: {'tests/features_surface.py': "AttributeError AT THE MUTATED LINE, to be read: AttributeError: 'types.SimpleNamespace' object has no attribute 'zone_temperatures'. Did you mean: 'room_temperature'?", 'tests/features_inputs.py': "homeassistant.exceptions.ConfigEntryNotReady: Error updating data; technical detail: 'NoneType' object is not subscriptable"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 20 
OPEN custom_components/heatpump_optimizer/thermal_model.py:4059 GUARD_OFF -- table's own verdict: killed by tests/features_surface.py; crash: {'tests/features_surface.py': "KeyError: 'zone_air'"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 21 
OPEN custom_components/heatpump_optimizer/valve_store.py:902 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/valve_store.py:941 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/valve_store.py:1038 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/valve_store.py:1095 GUARD_OFF -- table's own verdict: killed by tests/features_model.py; crash: {'tests/features_model.py': "TypeError: unsupported operand type(s) for +: 'float' and 'NoneType'", 'tests/features_surface.py': "TypeError: unsupported operand type(s) for +: 'float' and 'NoneType'"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/valve_store.py:1262 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_groups.py:464 CMP_BOUND -- table's own verdict: killed by tests/features_surface.py; crash: {'tests/features_surface.py': 'FloatingPointError AT THE MUTATED LINE, to be read: FloatingPointError: invalid value encountered in divide'}; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_physics.py:127 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_physics.py:220 CLAMP_DROP -- table's own verdict: killed by tests/features_surface.py; crash: {'tests/features_surface.py': 'FloatingPointError AT THE MUTATED LINE, to be read: FloatingPointError: divide by zero encountered in divide'}; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_physics.py:276 GUARD_OFF -- table's own verdict: killed by tests/features_surface.py; crash: {'tests/features_surface.py': 'ValueError: operands could not be broadcast together with shapes (6,3) (6,2)'}; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 

still running: custom_components/heatpump_optimizer/valve_store.py:941 CLAMP_DROP tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/thermal_model.py:4059 GUARD_OFF tests/backtest.py for 1 min; custom_components/heatpump_optimizer/valve_store.py:1095 GUARD_OFF tests/edge.py for 0 min; custom_components/heatpump_optimizer/valve_store.py:1038 CMP_BOUND tests/features_surface.py for 0 min
VERDICT: INCOMPLETE
