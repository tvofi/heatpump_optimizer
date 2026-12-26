# RESULT: pinfast-dc-cbd989bd

head=cbd989bdb43af1c62726061f9769d59bcd4de27b
main=659aa761a9d82437857193287e2270798c9fe431
shard=1/1
state=partial
written=3
survivors=0

5 site(s): 3 killed, 2 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 6 min on 4 workers.

pinned   custom_components/heatpump_optimizer/dhw_charges.py:402 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/dhw_charges.py:416 BOOLOP -- killed by tests/guard_pins.py: R11-D3-PINS-solver deb28126 0.1 kW steps not logged active; R11-D3-PINS-solver 4e5a67b9 0.1 kW steps not planned heating hours; R11-D3-PINS-
pinned   custom_components/heatpump_optimizer/dhw_charges.py:420 RETURN_DEL -- killed by tests/guard_pins.py: R11-D3-PINS-solver deb28126 0.1 kW steps not logged active; R11-D3-PINS-solver 4e5a67b9 0.1 kW steps not planned heating hours; R11-D3-PINS-
OPEN custom_components/heatpump_optimizer/dhw_charges.py:416 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:418 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 

still running: custom_components/heatpump_optimizer/dhw_charges.py:416 GUARD_OFF tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/dhw_charges.py:418 GUARD_OFF tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/dhw_charges.py:418 GUARD_OFF tests/guard_pins.py for 0 min; custom_components/heatpump_optimizer/dhw_charges.py:416 GUARD_OFF tests/manual_plan.py for 0 min
VERDICT: INCOMPLETE
