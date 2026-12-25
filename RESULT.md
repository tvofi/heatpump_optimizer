# RESULT: pinfast-d-08b1aaa7-o3

head=08b1aaa7bb02231ebb80d170d7d24c2d55de8c42
main=4c8394524d74a8aa1228baface554ea3921ca99e
shard=3/6
state=partial
written=14
survivors=0

26 site(s): 16 killed, 10 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 32 min on 4 workers.

pinned   custom_components/heatpump_optimizer/optimizer.py:400 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:1139 BOOLOP -- killed by tests/guard_pins.py: R11-MUTPIN-optimizer d9b2b8a5 hold candidate 1e-9 better is not adopted
pinned   custom_components/heatpump_optimizer/optimizer.py:1365 CONST -- killed by tests/backtest.py: storage pays where the spread is wide, beyond any arm asymmetry
pinned   custom_components/heatpump_optimizer/optimizer.py:1435 RETURN_DEL -- killed by tests/plan_view.py: - next_slot_start does not follow the plan's own first slot: {('opens', True): None, ('opens', False): None, ('late', True): None, ('late', 
pinned   custom_components/heatpump_optimizer/optimizer.py:1741 GUARD_OFF -- killed by tests/features_model.py: a summer solve with starts over the ceiling takes the evaluations, plan and objective it takes with no ceiling law, and more under the law t
pinned   custom_components/heatpump_optimizer/optimizer.py:2054 RETURN_DEL -- killed by tests/guard_pins.py: R11-D3-PINS-solver deb28126 0.1 kW steps not logged active; R11-D3-PINS-solver 4e5a67b9 0.1 kW steps not planned heating hours; R11-D3-PINS-
pinned   custom_components/heatpump_optimizer/optimizer.py:2171 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:2189 CMP_BOUND -- killed by tests/features_dhw.py: the hot-water charge is cut at each step over the limit in turn, by the heat over it, off under the pump's lowest draw, and not up to a disi
pinned   custom_components/heatpump_optimizer/optimizer.py:3716 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:3866 CLAMP_DROP -- killed by tests/guard_pins.py: R11-D3-PINS-solver 68ef00f4 manual plan repaired at most three rounds; R11-D3-PINS-solver both solve paths commit every end; R11-D3-PINS-sol
pinned   custom_components/heatpump_optimizer/optimizer.py:3866 CLAMP_DROP -- killed by tests/guard_pins.py: R11-D3-PINS-solver 68ef00f4 manual plan repaired at most three rounds; R11-D3-PINS-solver both solve paths commit every end; R11-D3-PINS-sol
pinned   custom_components/heatpump_optimizer/optimizer.py:5603 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:5773 GUARD_OFF -- killed by tests/guard_pins.py: R11-MUTPIN-optimizer 45535842 1e-6 kW surplus publishes no series
pinned   custom_components/heatpump_optimizer/optimizer.py:6199 GUARD_OFF -- killed by tests/features_model.py: flat-price 1z valved: the settlement prices a tank charge at the COP of each kelvin it spans
pinned   custom_components/heatpump_optimizer/optimizer.py:6425 GUARD_OFF -- killed by tests/features_model.py: flat-price 1z valved (carnot=True): stored heat is credited near the COP it was charged at
pinned   custom_components/heatpump_optimizer/published_plan.py:144 GUARD_OFF -- killed by tests/guard_pins.py: R11-SEAM-cycle-reporting-p2 3304e65b zero-step result publishes empty plans
OPEN custom_components/heatpump_optimizer/optimizer.py:1108 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 20 
OPEN custom_components/heatpump_optimizer/optimizer.py:1121 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 31 
OPEN custom_components/heatpump_optimizer/optimizer.py:1986 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:2061 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 23 
OPEN custom_components/heatpump_optimizer/optimizer.py:2189 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/optimizer.py:2189 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/optimizer.py:3423 CLAMP_DROP -- table's own verdict: killed by tests/features_model.py; crash: {'tests/features_model.py': "AttributeError: 'float' object has no attribute 'tolist'", 'tests/features_surface.py': "TypeError: object of type 'float' has no len()"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/optimizer.py:5904 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/published_plan.py:127 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/published_plan.py:176 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 27 

still running: custom_components/heatpump_optimizer/optimizer.py:5904 GUARD_OFF tests/features_model.py for 1 min; custom_components/heatpump_optimizer/optimizer.py:2189 CMP_BOUND tests/features_inputs.py for 1 min; custom_components/heatpump_optimizer/published_plan.py:127 CMP_BOUND tests/features_model.py for 1 min; custom_components/heatpump_optimizer/published_plan.py:176 GUARD_OFF tests/features_model.py for 0 min
VERDICT: INCOMPLETE
