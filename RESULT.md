# RESULT: pinfast-c-5ea352d5-f2

head=5ea352d5243b89cec7eb167b090b9b2e8453c80e
main=459a8346896673f7eb0c73476d1fce1da76ff1b0
shard=2/7
state=partial
written=17
survivors=0

19 site(s): 17 killed, 2 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 11 min on 4 workers.

pinned   custom_components/heatpump_optimizer/accuracy.py:807 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/coordinator.py:2692 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/coordinator.py:5330 GUARD_OFF -- killed by tests/features_model.py: the house learner takes a residual inside the shared 1 K gate and refuses one outside it on either side; the lower floor reads learned from 
pinned   custom_components/heatpump_optimizer/coordinator.py:9041 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-fabric 0c99189b duty window of 3 intervals observed; R11-D3-PINS-fabric df697cc0 duty window of a quarter interval observed
pinned   custom_components/heatpump_optimizer/dhw_charges.py:134 CLAMP_DROP -- killed by tests/features_model.py: displaced space heat is re-bought within 6 h either side, both ends included, else at the dearest step near
pinned   custom_components/heatpump_optimizer/dhw_charges.py:297 GUARD_OFF -- killed by tests/features_model.py: the store program lets other threads in every 8th of its 96 steps, without sleeping
pinned   custom_components/heatpump_optimizer/dhw_planner.py:1023 GUARD_OFF -- killed by tests/features_model.py: a house with hot water and a derate is heated: the arms rank at the hot water as planned, the published tank reads both legs
pinned   custom_components/heatpump_optimizer/duty_legs.py:411 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/external_heat.py:312 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/fabric_learning.py:334 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/fabric_learning.py:404 CMP_BOUND -- killed by tests/features_model.py: #4667: fold_joint_heat_loss_and_gains recovers both true UA scale (1.25) and genuine internal gains (0.80 kW)
pinned   custom_components/heatpump_optimizer/fabric_learning.py:411 GUARD_OFF -- killed by tests/features_model.py: a stored gains profile loads where it holds 24 numbers, each at least 0; an absent or short one keeps the profile held, an unreadable one le
pinned   custom_components/heatpump_optimizer/inputs.py:279 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:751 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/sysid.py:137 GUARD_OFF -- killed by tests/features_model.py: ... a defrost window of an experiment's half-hour cycle, and the configured one that closes at its start, teach the derate; null control, a 
pinned   custom_components/heatpump_optimizer/sysid.py:1664 BOOLOP -- killed by tests/features_actuation.py: an armed sweep's hold is the cycle's own: a cycle nothing stood down clears an earlier hold while the hour is wrong, and at 03:00 names the 
pinned   custom_components/heatpump_optimizer/sysid.py:2716 CMP_BOUND -- killed by tests/features_model.py: ... a fit is metered where every heating sample was, the relax's zero needing no meter; one estimated sample leaves it unmetered, a faint on
OPEN custom_components/heatpump_optimizer/duty_switch.py:802 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/zone_learning.py:55 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 27 

still running: custom_components/heatpump_optimizer/zone_learning.py:55 CLAMP_DROP tests/features_model.py for 1 min; custom_components/heatpump_optimizer/zone_learning.py:55 CLAMP_DROP tests/finite_boundary.py for 1 min
VERDICT: INCOMPLETE
