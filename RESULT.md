# RESULT: pinfast-d-86a1a305-z1

head=86a1a3054b96dc21b381faa8eed9b2cb17489507
main=4c8394524d74a8aa1228baface554ea3921ca99e
shard=1/7
state=partial
written=10
survivors=0

21 site(s): 10 killed, 11 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 21 min on 4 workers.

pinned   custom_components/heatpump_optimizer/dhw_charges.py:359 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver deb28126 0.1 kW steps not logged active; R11-D3-PINS-solver 4e5a67b9 0.1 kW steps not planned heating hours; R11-D3-PINS-
pinned   custom_components/heatpump_optimizer/dhw_charges.py:420 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/lockstep.py:107 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver runs side by side share a batch and nothing else
pinned   custom_components/heatpump_optimizer/lockstep.py:164 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/lockstep.py:193 BOOLOP -- killed by tests/guard_pins.py: R11-D3-PINS-solver 1e3d6835 GIL yield between starts
pinned   custom_components/heatpump_optimizer/thermal_model.py:643 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:141 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:161 GUARD_OFF -- killed by tests/features_actuation.py: a house without groups and one with three each have a floor for every heated zone, a standing loss and a cut-off threshold; with three group
pinned   custom_components/heatpump_optimizer/zone_solver.py:182 GUARD_OFF -- killed by tests/features_actuation.py: a house without groups and one with three each have a floor for every heated zone, a standing loss and a cut-off threshold
pinned   custom_components/heatpump_optimizer/zone_solver.py:317 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/dhw_charges.py:41 CONST -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 21 
OPEN custom_components/heatpump_optimizer/lockstep.py:32 CONST -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 21 
OPEN custom_components/heatpump_optimizer/sysid.py:293 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/thermal_model.py:695 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 27 
OPEN custom_components/heatpump_optimizer/zone_solver.py:132 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:150 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 31 
OPEN custom_components/heatpump_optimizer/zone_solver.py:240 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:418 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 26 
OPEN custom_components/heatpump_optimizer/zone_solver.py:455 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:503 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/zone_solver.py:519 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
UNCHANGED RUN RED tests/features_inputs.py: combi recount (solve): the published fraction is heat_energy's rule over the space flux the last hot-water build was handed, the settled one, bitwise -- and that day's first round and its sign-flipped
UNCHANGED RUN RED tests/features_model.py: D2-s2-04 null: with no outlet entered the tank passes 55 C, bit for bit the walk of one it never reaches

still running: custom_components/heatpump_optimizer/thermal_model.py:695 BOOLOP tests/features_dhw.py for 2 min; custom_components/heatpump_optimizer/zone_solver.py:455 GUARD_OFF tests/features_actuation.py for 1 min; custom_components/heatpump_optimizer/zone_solver.py:418 GUARD_OFF tests/features_actuation.py for 1 min; custom_components/heatpump_optimizer/zone_solver.py:503 GUARD_OFF tests/features_surface.py for 0 min
VERDICT: INCOMPLETE
