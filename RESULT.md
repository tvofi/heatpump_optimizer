# RESULT: pinfast-d-86a1a305-z4

head=86a1a3054b96dc21b381faa8eed9b2cb17489507
main=4c8394524d74a8aa1228baface554ea3921ca99e
shard=4/7
state=partial
written=11
survivors=0

22 site(s): 11 killed, 11 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 14 min on 4 workers.

pinned   custom_components/heatpump_optimizer/lockstep.py:86 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/lockstep.py:199 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/lockstep.py:208 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/sysid.py:412 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/sysid.py:1968 BOOLOP -- killed by tests/guard_pins.py: R11-D3-PINS-sysid b4f7503c one-state UA half-width main path (D3-wave-b4f7503c6959449d); R11-D3-PINS-sysid f6016f6a one-state UA half-width 
pinned   custom_components/heatpump_optimizer/thermal_model.py:695 GUARD_OFF -- killed by tests/guard_pins.py: a zero or sub-microsecond step keeps the buffer-ceiling cap finite and below the ceiling (D3-wave-c5e678a5d1812e40)
pinned   custom_components/heatpump_optimizer/zone_solver.py:121 GUARD_OFF -- killed by tests/features_actuation.py: a house without groups and one with three each have a floor for every heated zone, a standing loss and a cut-off threshold
pinned   custom_components/heatpump_optimizer/zone_solver.py:202 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:394 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:528 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_solver.py:549 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/dhw_charges.py:371 CMP_BOUND -- table's own verdict: SKIP-TIMED-OUT; crash: none; time limit: ['tests/manual_plan.py']; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:390 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:433 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:92 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:170 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:211 GUARD_OFF -- table's own verdict: killed by tests/features_cycle.py; crash: {'tests/features_cycle.py': "NameError: name 'gone' is not defined. Did you mean: 'Zone'?", 'tests/features_surface.py': "NameError: name 'gone' is not defined. Did you mean: 'Zone'?"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:239 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_solver.py:304 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:374 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/zone_solver.py:485 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/zone_solver.py:485 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
UNCHANGED RUN RED tests/features_inputs.py: combi recount (solve): the published fraction is heat_energy's rule over the space flux the last hot-water build was handed, the settled one, bitwise -- and that day's first round and its sign-flipped
UNCHANGED RUN RED tests/features_model.py: D2-s2-04 null: with no outlet entered the tank passes 55 C, bit for bit the walk of one it never reaches

still running: custom_components/heatpump_optimizer/dhw_charges.py:371 CMP_BOUND tests/guard_pins.py for 2 min; custom_components/heatpump_optimizer/zone_solver.py:374 CLAMP_DROP tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/zone_solver.py:485 CLAMP_DROP tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/zone_solver.py:211 GUARD_OFF tests/features_actuation.py for 0 min
VERDICT: INCOMPLETE
