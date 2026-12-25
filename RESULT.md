# RESULT: pinfast-c-5ea352d5-f1

head=5ea352d5243b89cec7eb167b090b9b2e8453c80e
main=459a8346896673f7eb0c73476d1fce1da76ff1b0
shard=1/7
state=partial
written=16
survivors=0

21 site(s): 18 killed, 3 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 10 min on 4 workers.

pinned   custom_components/heatpump_optimizer/accuracy.py:807 CMP_BOUND -- killed by tests/features_model.py: ... the accuracy pairing takes up to the longer of 2 h and 1.25 intervals, and no re-run minutes later
pinned   custom_components/heatpump_optimizer/accuracy.py:807 CMP_BOUND -- killed by tests/features_model.py: ... the accuracy pairing takes up to the longer of 2 h and 1.25 intervals, and no re-run minutes later
pinned   custom_components/heatpump_optimizer/const.py:1621 RETURN_DEL -- killed by tests/guard_pins.py: R11-MUTPIN-coordinator 5e696d34 an inlet 1 K under the mix still answers
pinned   custom_components/heatpump_optimizer/coordinator.py:1291 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/coordinator.py:9114 GUARD_OFF -- killed by tests/features_inputs.py: while a room source releases, the lead-time settlement (accounted) and the defrost settlement (excluded) still run
pinned   custom_components/heatpump_optimizer/dhw_charges.py:130 CLAMP_DROP -- killed by tests/guard_pins.py: R11-D3-PINS-solver a1bf87cc refill window spans 6 h
pinned   custom_components/heatpump_optimizer/dhw_charges.py:130 CLAMP_DROP -- killed by tests/guard_pins.py: R11-D3-PINS-solver 24737298 zero step length returns no plan
pinned   custom_components/heatpump_optimizer/dhw_charges.py:256 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/dhw_planner.py:1023 BOOLOP -- killed by tests/guard_pins.py: R11-D3-PINS-solver b25e80c5 off-pinned DHW energy re-bought; R11-D3-PINS-solver cd7bc939 off-pin block reaches the planners; R11-D3-PINS-sol
pinned   custom_components/heatpump_optimizer/duty_legs.py:433 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/external_heat.py:310 GUARD_OFF -- killed by tests/features_inputs.py: wood provenance: a joined plant keeps its split through one cycle without any one of the four readings, and credits again after it (D14-s3-9
pinned   custom_components/heatpump_optimizer/fabric_learning.py:404 CLAMP_DROP -- killed by tests/features_model.py: ... gains fitted below zero pull the hours toward zero and no lower, the unseen ones with the level
pinned   custom_components/heatpump_optimizer/fabric_learning.py:414 CLAMP_DROP -- killed by tests/features_model.py: an armed fit is seeded with the learned free heat and heat loss after a restart, in either load order (#4456)
pinned   custom_components/heatpump_optimizer/flow_lift.py:269 GUARD_OFF -- killed by tests/features_model.py: CouplingShare.advance_wood: a rate within COUPLING_ANCHOR_MAX_H, None on the first reading, past the horizon, or on a missing reading; the h
pinned   custom_components/heatpump_optimizer/optimizer.py:4334 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 3652dbb5 space at headroom tolerance edge is pinned; R11-D3-PINS-solver b1926550 1e-6 kW hot water is not contention
pinned   custom_components/heatpump_optimizer/sysid.py:1300 CONST -- killed by tests/features_model.py: D7-s2-01: a night whose heat was not metered is adopted at a weight of at most 0.5; null control, a metered one at 1.0, and a wide interval'
pinned   custom_components/heatpump_optimizer/sysid.py:1350 CLAMP_DROP -- killed by tests/features_model.py: D7-s2-01: a night whose heat was not metered is adopted at a weight of at most 0.5; null control, a metered one at 1.0, and a wide interval'
pinned   custom_components/heatpump_optimizer/sysid.py:1486 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-sysid b4f7503c one-state UA half-width main path (D3-wave-b4f7503c6959449d); R11-D3-PINS-sysid f6016f6a one-state UA half-width 
OPEN custom_components/heatpump_optimizer/duty_switch.py:802 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/fabric_learning.py:330 GUARD_OFF -- table's own verdict: killed by tests/features_model.py; crash: {'tests/features_model.py': "TypeError: 'NoneType' object is not subscriptable"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/valve_store.py:167 GUARD_OFF -- table's own verdict: killed by tests/features_inputs.py; crash: {'tests/features_inputs.py': "AttributeError: 'NoneType' object has no attribute 'buffer_tank_thermal_mass'"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 27 

still running: custom_components/heatpump_optimizer/valve_store.py:167 GUARD_OFF tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/valve_store.py:167 GUARD_OFF tests/features_actuation.py for 1 min; custom_components/heatpump_optimizer/valve_store.py:167 GUARD_OFF tests/finite_boundary.py for 0 min
VERDICT: INCOMPLETE
