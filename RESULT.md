# RESULT: pinfast-outside-a86ca348-s1

head=a86ca3485b557c5c097cf50e41b0989271b1a872
main=659aa761a9d82437857193287e2270798c9fe431
shard=1/2
state=partial
written=11
survivors=0

13 site(s): 11 killed, 2 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 55 min on 4 workers.

pinned   custom_components/heatpump_optimizer/comfort_floor.py:41 CLAMP_DROP -- killed by tests/features.py: a floor above the ceiling is clamped, not left to squeeze the band shut
pinned   custom_components/heatpump_optimizer/optimizer.py:5076 RETURN_DEL -- killed by tests/features_surface.py: simulate_plan with wood slots (50.0 l, no wood fuel configured) is refused as simulate_plan_wood_fuel_not_ready (#3798)
pinned   custom_components/heatpump_optimizer/optimizer.py:5629 RETURN_DEL -- killed by tests/features_surface.py: simulate_plan with wood slots (50.0 l, no wood fuel configured) is refused as simulate_plan_wood_fuel_not_ready (#3798)
pinned   custom_components/heatpump_optimizer/slot_drivers.py:157 GUARD_OFF -- killed by tests/features_surface.py: a pump mode that makes no hot water is on the hot-water plan sensor and in its own notice, and names no room
pinned   custom_components/heatpump_optimizer/slot_drivers.py:166 CLAMP_DROP -- killed by tests/features_surface.py: a hot-water run is for the tank: its floor row leads, with the tank's own minimum
pinned   custom_components/heatpump_optimizer/slot_drivers.py:189 CMP_BOUND -- killed by tests/features_surface.py: the run is taken out whole and once; the floor it is for is the step it adds most to, at that step's end, not the coldest; a run no minimum 
pinned   custom_components/heatpump_optimizer/slot_drivers.py:190 RETURN_DEL -- killed by tests/features_surface.py: simulate_plan with wood slots (50.0 l, no wood fuel configured) is refused as simulate_plan_wood_fuel_not_ready (#3798)
pinned   custom_components/heatpump_optimizer/slot_drivers.py:207 RETURN_DEL -- killed by tests/features_surface.py: its rows are the objective's terms, one per zone for the minimum, largest first: the upper zone's minimum leads to running, the energy point
pinned   custom_components/heatpump_optimizer/slot_drivers.py:243 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver b143b01c mode normal band; R11-D3-PINS-solver a581fead mode pre_heat band; R11-D3-PINS-solver f3126cd4 one-step plan read
pinned   custom_components/heatpump_optimizer/slot_drivers.py:247 BOOLOP -- killed by tests/features_surface.py: a step both circuits run on carries both accounts; an idle one carries its reason alone, and a run's own ends bound it
pinned   custom_components/heatpump_optimizer/slot_drivers.py:247 GUARD_OFF -- killed by tests/features_surface.py: the reported house heats at the dearest price for a floor it is above now: the reason is the later floor, and it names the upper zone, its m
OPEN custom_components/heatpump_optimizer/slot_drivers.py:195 GUARD_OFF -- table's own verdict: killed by tests/features_surface.py; crash: {'tests/features_surface.py': "AttributeError: 'NoneType' object has no attribute 'steps'", 'tests/features_model.py': "AttributeError: 'NoneType' object has no attribute 'steps'"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 18 
OPEN custom_components/heatpump_optimizer/slot_drivers.py:207 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 27 

still running: custom_components/heatpump_optimizer/slot_drivers.py:207 CMP_BOUND tests/features_plan.py for 13 min; custom_components/heatpump_optimizer/slot_drivers.py:195 GUARD_OFF tests/features_plan.py for 12 min; null tests/boost_drift_replay.py for 2 min; custom_components/heatpump_optimizer/slot_drivers.py:207 CMP_BOUND tests/boost_drift_replay.py for 2 min
VERDICT: INCOMPLETE
