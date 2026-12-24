# RESULT: pinfast-b-bb543f49-new

head=bb543f4907f4f175539b522f4ecced180d929b35
main=6f2a57ea021bb4e11cbdec687351f96efcf7078d
shard=1/1
state=partial
written=2
survivors=0

13 site(s): 2 killed, 11 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 4 min on 4 workers.

pinned   custom_components/heatpump_optimizer/optimizer.py:249 CMP_BOUND -- killed by tests/plan_view.py: - next_slot_start does not follow the plan's own first slot: {('opens', True): None, ('opens', False): None, ('late', True): None, ('late', 
pinned   custom_components/heatpump_optimizer/optimizer.py:1886 GUARD_OFF -- killed by tests/plan_view.py: - next_slot_start does not follow the plan's own first slot: {('opens', True): None, ('opens', False): None, ('late', True): None, ('late', 
OPEN custom_components/heatpump_optimizer/issues.py:100 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/optimizer.py:249 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/optimizer.py:279 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:282 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/optimizer.py:283 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/optimizer.py:1888 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 34 
OPEN custom_components/heatpump_optimizer/scenario_offer.py:269 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/scenario_offer.py:371 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/tariff.py:1065 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/tariff.py:1070 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/tariff.py:1187 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 

still running: custom_components/heatpump_optimizer/issues.py:100 GUARD_OFF tests/features_actuation.py for 0 min; custom_components/heatpump_optimizer/optimizer.py:279 CLAMP_DROP tests/guard_pins.py for 0 min; custom_components/heatpump_optimizer/optimizer.py:282 CLAMP_DROP tests/guard_pins.py for 0 min; custom_components/heatpump_optimizer/optimizer.py:283 CLAMP_DROP tests/guard_pins.py for 0 min
VERDICT: INCOMPLETE
