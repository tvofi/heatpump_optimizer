# RESULT: pinfast-d-86a1a305-z2

head=86a1a3054b96dc21b381faa8eed9b2cb17489507
main=4c8394524d74a8aa1228baface554ea3921ca99e
shard=2/7
state=partial
written=10
survivors=0

22 site(s): 10 killed, 12 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 17 min on 4 workers.

pinned   custom_components/heatpump_optimizer/dhw_charges.py:361 RETURN_DEL -- killed by tests/guard_pins.py: R11-D3-PINS-solver deb28126 0.1 kW steps not logged active; R11-D3-PINS-solver 4e5a67b9 0.1 kW steps not planned heating hours; R11-D3-PINS-
pinned   custom_components/heatpump_optimizer/lockstep.py:57 GUARD_OFF -- killed by tests/debug_collect.py: one committed solve records exactly one issued forecast with its source, step, staleness, length and the raw pre-transform weather; with no 
pinned   custom_components/heatpump_optimizer/lockstep.py:196 BOOLOP -- killed by tests/guard_pins.py: R11-D3-PINS-solver the law holds from the first refused end on; R11-D3-PINS-solver 1e3d6835 GIL yield between starts
pinned   custom_components/heatpump_optimizer/lockstep.py:213 BOOLOP -- killed by tests/guard_pins.py: R11-D3-PINS-solver the law holds from the first refused end on; R11-D3-PINS-solver 92e6a72a all solves failed raises
pinned   custom_components/heatpump_optimizer/sysid.py:305 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/thermal_model.py:651 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/thermal_model.py:698 CLAMP_DROP -- killed by tests/features_dhw.py: the pump's space heat stops a combi store at the user's limit, or at the pump's outlet or the buffer's maximum where that is lower; other he
pinned   custom_components/heatpump_optimizer/zone_solver.py:155 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:187 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:461 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/dhw_charges.py:46 CONST -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 21 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:410 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/sysid.py:455 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 27 
OPEN custom_components/heatpump_optimizer/zone_solver.py:91 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:116 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:116 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:127 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:241 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:302 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 26 
OPEN custom_components/heatpump_optimizer/zone_solver.py:378 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 26 
OPEN custom_components/heatpump_optimizer/zone_solver.py:392 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:414 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 26 
UNCHANGED RUN RED tests/features_inputs.py: combi recount (solve): the published fraction is heat_energy's rule over the space flux the last hot-water build was handed, the settled one, bitwise -- and that day's first round and its sign-flipped
UNCHANGED RUN RED tests/features_model.py: D2-s2-04 null: with no outlet entered the tank passes 55 C, bit for bit the walk of one it never reaches

still running: custom_components/heatpump_optimizer/zone_solver.py:302 GUARD_OFF tests/features_dhw.py for 1 min; custom_components/heatpump_optimizer/zone_solver.py:378 GUARD_OFF tests/features_dhw.py for 1 min; custom_components/heatpump_optimizer/zone_solver.py:414 GUARD_OFF tests/features_actuation.py for 0 min; custom_components/heatpump_optimizer/dhw_charges.py:46 CONST tests/finite_boundary.py for 0 min
VERDICT: INCOMPLETE
