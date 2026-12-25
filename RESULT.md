# RESULT: pinfast-d-3f8ce4bf-dhw

head=3f8ce4bfef8f3d5d6df75428d7694d2882611710
main=4c8394524d74a8aa1228baface554ea3921ca99e
shard=1/1
state=partial
written=6
survivors=0

23 site(s): 6 killed, 17 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 79 min on 4 workers.

pinned   custom_components/heatpump_optimizer/dhw_charges.py:359 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver deb28126 0.1 kW steps not logged active; R11-D3-PINS-solver 4e5a67b9 0.1 kW steps not planned heating hours; R11-D3-PINS-
pinned   custom_components/heatpump_optimizer/dhw_charges.py:361 RETURN_DEL -- killed by tests/guard_pins.py: R11-D3-PINS-solver deb28126 0.1 kW steps not logged active; R11-D3-PINS-solver 4e5a67b9 0.1 kW steps not planned heating hours; R11-D3-PINS-
pinned   custom_components/heatpump_optimizer/dhw_charges.py:376 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 7da9151a off-pinned lead window bought ahead; R11-D3-PINS-solver 84eb14f4 lead window holds the charge; R11-D3-PINS-solve
pinned   custom_components/heatpump_optimizer/dhw_charges.py:379 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/dhw_charges.py:424 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/dhw_charges.py:438 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/dhw_charges.py:41 CONST -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/features.py']; not run: 10 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:46 CONST -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/features.py']; not run: 13 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:371 CMP_BOUND -- table's own verdict: SKIP-TIMED-OUT; crash: none; time limit: ['tests/guard_pins.py', 'tests/manual_plan.py', 'tests/features_model.py', 'tests/features_surface.py', 'tests/plan_view.py', 'tests/block_duty.py', 'tests/features_inputs.py', 'tests/features_actuation.py', 'tests/features_dhw.py', 'tests/edge.py', 'tests/validate.py']; cannot judge: ['tests/entities.py', 'tests/features.py']; not run: 22 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:372 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/features.py']; not run: 22 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:375 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 23 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:390 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:394 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:394 RETURN_DEL -- table's own verdict: killed by tests/features_model.py; crash: {'tests/features_model.py': "AttributeError: 'NoneType' object has no attribute 'status'", 'tests/features_inputs.py': "AttributeError: 'NoneType' object has no attribute 'status'", 'tests/features_dhw.py': "AttributeError: 'NoneType' object has no attribute 'status'"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:411 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:414 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 25 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:422 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:422 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:434 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:435 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:437 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:445 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:445 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
UNCHANGED RUN RED tests/features.py: AttributeError: 'types.SimpleNamespace' object has no attribute 'zone_shift_c'

still running: custom_components/heatpump_optimizer/dhw_charges.py:46 CONST tests/features_plan.py for 5 min; custom_components/heatpump_optimizer/dhw_charges.py:371 CMP_BOUND tests/features_plan.py for 1 min; custom_components/heatpump_optimizer/dhw_charges.py:372 CLAMP_DROP tests/features_plan.py for 1 min; custom_components/heatpump_optimizer/dhw_charges.py:375 CMP_BOUND tests/features_plan.py for 1 min
VERDICT: INCOMPLETE (stopped 2026-12-25T05:11:22Z: Your sites are taken over at a newer head. Publish what you have, then claim the next job from the queue.)
