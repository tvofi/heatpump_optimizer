# RESULT: pinfast-d-86a1a305-z5

head=86a1a3054b96dc21b381faa8eed9b2cb17489507
main=4c8394524d74a8aa1228baface554ea3921ca99e
shard=5/7
state=partial
written=8
survivors=0

22 site(s): 8 killed, 14 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 14 min on 4 workers.

pinned   custom_components/heatpump_optimizer/lockstep.py:162 BOOLOP -- killed by tests/debug_collect.py: one committed solve records exactly one issued forecast with its source, step, staleness, length and the raw pre-transform weather; with no 
pinned   custom_components/heatpump_optimizer/lockstep.py:178 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 9aa50bd3 no usable starting point
pinned   custom_components/heatpump_optimizer/thermal_model.py:698 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:191 GUARD_OFF -- killed by tests/features_actuation.py: a house without groups and one with three each have a floor for every heated zone, a standing loss and a cut-off threshold
pinned   custom_components/heatpump_optimizer/zone_solver.py:242 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:359 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:374 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:486 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/dhw_charges.py:375 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:394 RETURN_DEL -- table's own verdict: killed by tests/features_dhw.py; crash: {'tests/features_dhw.py': "AttributeError: 'NoneType' object has no attribute 'status'"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:431 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/lockstep.py:71 GUARD_OFF -- table's own verdict: SKIP-TIMED-OUT; crash: none; time limit: ['tests/guard_pins.py']; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/sysid.py:1971 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/thermal_model.py:704 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:83 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:83 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:90 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:134 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:137 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:169 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:220 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:276 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 27 
UNCHANGED RUN RED tests/features_inputs.py: combi recount (solve): the published fraction is heat_energy's rule over the space flux the last hot-water build was handed, the settled one, bitwise -- and that day's first round and its sign-flipped
UNCHANGED RUN RED tests/features_model.py: D2-s2-04 null: with no outlet entered the tank passes 55 C, bit for bit the walk of one it never reaches

still running: custom_components/heatpump_optimizer/dhw_charges.py:375 CMP_BOUND tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/thermal_model.py:704 BOOLOP tests/features_surface.py for 0 min; custom_components/heatpump_optimizer/lockstep.py:71 GUARD_OFF tests/features_surface.py for 0 min; custom_components/heatpump_optimizer/zone_solver.py:83 CLAMP_DROP tests/features_surface.py for 0 min
VERDICT: INCOMPLETE
