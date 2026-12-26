# RESULT: pinfast-outside-a86ca348-s1

head=a86ca3485b557c5c097cf50e41b0989271b1a872
main=659aa761a9d82437857193287e2270798c9fe431
shard=1/2
state=partial
written=5
survivors=0

13 site(s): 5 killed, 8 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 8 min on 4 workers.

pinned   custom_components/heatpump_optimizer/optimizer.py:5076 RETURN_DEL -- killed by tests/features_surface.py: simulate_plan with wood slots (50.0 l, no wood fuel configured) is refused as simulate_plan_wood_fuel_not_ready (#3798)
pinned   custom_components/heatpump_optimizer/optimizer.py:5629 RETURN_DEL -- killed by tests/features_surface.py: simulate_plan with wood slots (50.0 l, no wood fuel configured) is refused as simulate_plan_wood_fuel_not_ready (#3798)
pinned   custom_components/heatpump_optimizer/slot_drivers.py:157 GUARD_OFF -- killed by tests/features_surface.py: a pump mode that makes no hot water is on the hot-water plan sensor and in its own notice, and names no room
pinned   custom_components/heatpump_optimizer/slot_drivers.py:166 CLAMP_DROP -- killed by tests/features_surface.py: a hot-water run is for the tank: its floor row leads, with the tank's own minimum
pinned   custom_components/heatpump_optimizer/slot_drivers.py:190 RETURN_DEL -- killed by tests/features_surface.py: simulate_plan with wood slots (50.0 l, no wood fuel configured) is refused as simulate_plan_wood_fuel_not_ready (#3798)
OPEN custom_components/heatpump_optimizer/comfort_floor.py:41 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 31 
OPEN custom_components/heatpump_optimizer/slot_drivers.py:189 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/slot_drivers.py:195 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/slot_drivers.py:207 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/slot_drivers.py:207 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/slot_drivers.py:243 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/slot_drivers.py:247 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/slot_drivers.py:247 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 

still running: custom_components/heatpump_optimizer/slot_drivers.py:189 CMP_BOUND tests/features_surface.py for 2 min; custom_components/heatpump_optimizer/slot_drivers.py:195 GUARD_OFF tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/slot_drivers.py:207 CMP_BOUND tests/features_surface.py for 0 min; custom_components/heatpump_optimizer/slot_drivers.py:207 RETURN_DEL tests/features_surface.py for 0 min
VERDICT: INCOMPLETE
