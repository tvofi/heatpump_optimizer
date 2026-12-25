# RESULT: pinfast-c-5ea352d5-f2

head=5ea352d5243b89cec7eb167b090b9b2e8453c80e
main=459a8346896673f7eb0c73476d1fce1da76ff1b0
shard=2/7
state=partial
written=9
survivors=0

19 site(s): 9 killed, 10 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 7 min on 4 workers.

pinned   custom_components/heatpump_optimizer/accuracy.py:807 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/coordinator.py:2692 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/coordinator.py:9041 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-fabric 0c99189b duty window of 3 intervals observed; R11-D3-PINS-fabric df697cc0 duty window of a quarter interval observed
pinned   custom_components/heatpump_optimizer/duty_legs.py:411 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/external_heat.py:312 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/fabric_learning.py:334 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/inputs.py:279 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:751 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/sysid.py:1664 BOOLOP -- killed by tests/features_actuation.py: an armed sweep's hold is the cycle's own: a cycle nothing stood down clears an earlier hold while the hour is wrong, and at 03:00 names the 
OPEN custom_components/heatpump_optimizer/coordinator.py:5330 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 26 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:134 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 27 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:297 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/dhw_planner.py:1023 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 27 
OPEN custom_components/heatpump_optimizer/duty_switch.py:802 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/fabric_learning.py:404 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/fabric_learning.py:411 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/sysid.py:137 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 27 
OPEN custom_components/heatpump_optimizer/sysid.py:2716 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/zone_learning.py:55 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 27 

still running: custom_components/heatpump_optimizer/coordinator.py:5330 GUARD_OFF tests/features_model.py for 1 min; custom_components/heatpump_optimizer/dhw_charges.py:134 CLAMP_DROP tests/features_model.py for 0 min; custom_components/heatpump_optimizer/dhw_charges.py:297 GUARD_OFF tests/features_model.py for 0 min; custom_components/heatpump_optimizer/dhw_planner.py:1023 GUARD_OFF tests/features_model.py for 0 min
VERDICT: INCOMPLETE
