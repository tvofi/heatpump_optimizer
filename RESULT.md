# RESULT: pinfast-proof-known12

head=a0fcecb386756d1ebf08e13d0d79550722095b0c
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
shard=1/1
state=partial
written=4
survivors=0

12 site(s): 4 killed, 8 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 7 min on 4 workers.

pinned   custom_components/heatpump_optimizer/coordinator.py:533 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/coordinator.py:8946 BOOLOP -- killed by tests/typing_ruler.py: errors did not grow; by_code[arg-type] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/coordinator.py:9053 CMP_BOUND -- killed by tests/guard_pins.py: R11-D3-PINS-fabric 2e4d4a89 aperture folds at the irradiance minimum
pinned   custom_components/heatpump_optimizer/coordinator.py:9298 GUARD_OFF -- killed by tests/typing_ruler.py: errors did not grow; by_code[name-defined] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/coordinator.py:993 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 28 
OPEN custom_components/heatpump_optimizer/coordinator.py:5130 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 28 
OPEN custom_components/heatpump_optimizer/coordinator.py:6718 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 25 
OPEN custom_components/heatpump_optimizer/coordinator.py:9183 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 29 
OPEN custom_components/heatpump_optimizer/dhw_learning.py:585 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/pump_signals.py:214 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/room_record.py:139 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/store.py:1313 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 

still running: base tests/features.py for 4 min; null tests/features.py for 4 min; custom_components/heatpump_optimizer/dhw_learning.py:585 GUARD_OFF tests/typing_ruler.py for 0 min; custom_components/heatpump_optimizer/pump_signals.py:214 GUARD_OFF tests/typing_ruler.py for 0 min
VERDICT: INCOMPLETE
