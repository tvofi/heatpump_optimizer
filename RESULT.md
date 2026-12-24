# RESULT: pinfast-b-c40a9ce5-new

head=c40a9ce5799baf6e26dbd117a20d75baee85b29c
main=6f2a57ea021bb4e11cbdec687351f96efcf7078d
shard=1/1
state=partial
written=9
survivors=0

10 site(s): 9 killed, 1 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 12 min on 4 workers.

pinned   custom_components/heatpump_optimizer/optimizer.py:249 CMP_BOUND -- killed by tests/plan_view.py: - next_slot_start does not follow the plan's own first slot: {('opens', True): None, ('opens', False): None, ('late', True): None, ('late', 
pinned   custom_components/heatpump_optimizer/optimizer.py:249 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:279 CLAMP_DROP -- killed by tests/guard_pins.py: R11-D3-PINS-solver both solve paths commit every end
pinned   custom_components/heatpump_optimizer/optimizer.py:283 CLAMP_DROP -- killed by tests/guard_pins.py: R11-D3-PINS-solver both solve paths commit every end
pinned   custom_components/heatpump_optimizer/optimizer.py:1886 GUARD_OFF -- killed by tests/plan_view.py: - next_slot_start does not follow the plan's own first slot: {('opens', True): None, ('opens', False): None, ('late', True): None, ('late', 
pinned   custom_components/heatpump_optimizer/optimizer.py:1888 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 92e6a72a all solves failed raises
pinned   custom_components/heatpump_optimizer/tariff.py:1065 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/tariff.py:1070 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/tariff.py:1187 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/optimizer.py:282 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/features_plan.py']; not run: 33 
UNCHANGED RUN RED tests/features_plan.py: AttributeError: 'types.SimpleNamespace' object has no attribute 'ends'

still running: base tests/features.py for 10 min; null tests/features.py for 10 min; custom_components/heatpump_optimizer/optimizer.py:282 CLAMP_DROP tests/features.py for 9 min; custom_components/heatpump_optimizer/optimizer.py:282 CLAMP_DROP tests/optimality.py for 0 min
VERDICT: INCOMPLETE
