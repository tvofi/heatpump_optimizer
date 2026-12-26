# RESULT: pinfast-outside-a86ca348-s2

head=a86ca3485b557c5c097cf50e41b0989271b1a872
main=659aa761a9d82437857193287e2270798c9fe431
shard=2/2
state=partial
written=10
survivors=0

13 site(s): 10 killed, 3 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 8 min on 4 workers.

pinned   custom_components/heatpump_optimizer/comfort_floor.py:42 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:5622 GUARD_OFF -- killed by tests/features_surface.py: simulate_plan with wood slots (50.0 l, no wood fuel configured) is refused as simulate_plan_wood_fuel_not_ready (#3798)
pinned   custom_components/heatpump_optimizer/slot_drivers.py:108 GUARD_OFF -- killed by tests/features_surface.py: a plan whose hot water owes nothing keeps its score; one that owes some prices it beside the objective
pinned   custom_components/heatpump_optimizer/slot_drivers.py:119 RETURN_DEL -- killed by tests/features_surface.py: simulate_plan with wood slots (50.0 l, no wood fuel configured) is refused as simulate_plan_wood_fuel_not_ready (#3798)
pinned   custom_components/heatpump_optimizer/slot_drivers.py:160 RETURN_DEL -- killed by tests/features_surface.py: the reported house heats at the dearest price for a floor it is above now: the reason is the later floor, and it names the upper zone, its m
pinned   custom_components/heatpump_optimizer/slot_drivers.py:180 GUARD_OFF -- killed by tests/features_surface.py: simulate_plan with wood slots (50.0 l, no wood fuel configured) is refused as simulate_plan_wood_fuel_not_ready (#3798)
pinned   custom_components/heatpump_optimizer/slot_drivers.py:189 BOOLOP -- killed by tests/features_surface.py: simulate_plan with wood slots (50.0 l, no wood fuel configured) is refused as simulate_plan_wood_fuel_not_ready (#3798)
pinned   custom_components/heatpump_optimizer/slot_drivers.py:198 BOOLOP -- killed by tests/features_surface.py: only a judged run's unexplained steps are named for the later floor, and none without one
pinned   custom_components/heatpump_optimizer/slot_drivers.py:205 GUARD_OFF -- killed by tests/features_surface.py: the shares are of all rows' magnitudes, signed; rows that all stand still read 0 and neutral
pinned   custom_components/heatpump_optimizer/slot_drivers.py:243 CMP_BOUND -- killed by tests/guard_pins.py: R11-D3-PINS-solver f3126cd4 one-step plan read early; R11-D3-PINS-solver f58c6d03 pre-horizon gap of one step
OPEN custom_components/heatpump_optimizer/slot_drivers.py:218 RETURN_DEL -- table's own verdict: killed by tests/features_surface.py; crash: {'tests/features_surface.py': "TypeError: 'NoneType' object is not subscriptable"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/slot_drivers.py:249 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/slot_drivers.py:252 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 

still running: custom_components/heatpump_optimizer/slot_drivers.py:249 GUARD_OFF tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/slot_drivers.py:218 RETURN_DEL tests/typing_ruler.py for 0 min; custom_components/heatpump_optimizer/slot_drivers.py:252 RETURN_DEL tests/features_surface.py for 0 min; custom_components/heatpump_optimizer/slot_drivers.py:218 RETURN_DEL tests/debug_collect.py for 0 min
VERDICT: INCOMPLETE
