# RESULT: pinfast-dc-cbd989bd

head=cbd989bdb43af1c62726061f9769d59bcd4de27b
main=659aa761a9d82437857193287e2270798c9fe431
shard=1/1
state=partial
written=4
survivors=0

5 site(s): 4 killed, 1 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 23 min on 4 workers.

pinned   custom_components/heatpump_optimizer/dhw_charges.py:402 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/dhw_charges.py:416 BOOLOP -- killed by tests/guard_pins.py: R11-D3-PINS-solver deb28126 0.1 kW steps not logged active; R11-D3-PINS-solver 4e5a67b9 0.1 kW steps not planned heating hours; R11-D3-PINS-
pinned   custom_components/heatpump_optimizer/dhw_charges.py:418 GUARD_OFF -- killed by tests/features_model.py: the combi flux a published plan is scored on is derated at space + hot water, one and two zones; at derate 0 the level is not read
pinned   custom_components/heatpump_optimizer/dhw_charges.py:420 RETURN_DEL -- killed by tests/guard_pins.py: R11-D3-PINS-solver deb28126 0.1 kW steps not logged active; R11-D3-PINS-solver 4e5a67b9 0.1 kW steps not planned heating hours; R11-D3-PINS-
OPEN custom_components/heatpump_optimizer/dhw_charges.py:416 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 23 

still running: custom_components/heatpump_optimizer/dhw_charges.py:416 GUARD_OFF tests/features_plan.py for 13 min; base tests/features_plan.py for 13 min; null tests/features_plan.py for 13 min; custom_components/heatpump_optimizer/dhw_charges.py:416 GUARD_OFF tests/features.py for 13 min
VERDICT: INCOMPLETE
