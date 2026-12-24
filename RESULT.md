# RESULT: pinfast-c-ff89bc11-money-s2

head=ff89bc1165cafd48c54dc1a6c671b9c6b1c30ed0
main=6f2a57ea021bb4e11cbdec687351f96efcf7078d
shard=2/7
state=partial
written=13
survivors=0

18 site(s): 14 killed, 4 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 33 min on 4 workers.

pinned   custom_components/heatpump_optimizer/coordinator.py:2830 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/ledger.py:271 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/ledger.py:311 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/ledger.py:368 GUARD_OFF -- killed by tests/features_surface.py: an interval with no spot has no paid price
pinned   custom_components/heatpump_optimizer/ledger.py:785 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/ledger.py:907 BOOLOP -- killed by tests/features_surface.py: a covered interval with no spot still charges the fee on what was bought; with nothing covered the fee line is the bought kWh at the fee, to
pinned   custom_components/heatpump_optimizer/narrative.py:233 CMP_BOUND -- killed by tests/features_surface.py: a step past the covered list is narrated as bought
pinned   custom_components/heatpump_optimizer/optimizer.py:6535 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/plan_slots.py:36 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/plan_slots.py:49 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/scenario_savings.py:620 CLAMP_DROP -- killed by tests/features_surface.py: half cover: the hourly month equals the live one; covered SEK is shared by the kWh spread
pinned   custom_components/heatpump_optimizer/scenario_savings.py:620 CLAMP_DROP -- killed by tests/features_surface.py: a line that spreads no kWh takes none of the covered SEK
pinned   custom_components/heatpump_optimizer/scenario_savings.py:632 CLAMP_DROP -- killed by tests/features_surface.py: half cover: the hourly month equals the live one; with no live hours the covered memo is all pre-cutoff
pinned   custom_components/heatpump_optimizer/slot_drivers.py:64 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/config_flow.py:3388 BOOLOP -- table's own verdict: killed by tests/config_flow_steps.py; crash: {'tests/config_flow_steps.py': "TypeError AT THE MUTATED LINE, to be read: TypeError: 'NoneType' object is not callable", 'tests/assistant.py': "TypeError AT THE MUTATED LINE, to be read: TypeError: 'NoneType' object is not callable", 'tests/features_surface.py': "TypeError: 'function' object is not subscriptable", 'tests/features.py': "TypeError: 'function' object is not subscriptable"}; time limit: none; cannot judge: none; not run: 18 
OPEN custom_components/heatpump_optimizer/pv.py:130 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 34 
OPEN custom_components/heatpump_optimizer/pv.py:130 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 34 
OPEN custom_components/heatpump_optimizer/slot_drivers.py:91 CLAMP_DROP -- table's own verdict: killed by tests/features_surface.py; crash: {'tests/features_surface.py': 'ValueError: could not broadcast input array from shape (2,) into shape (3,)'}; time limit: none; cannot judge: none; not run: 21 

still running: custom_components/heatpump_optimizer/pv.py:130 CMP_BOUND tests/features.py for 21 min; custom_components/heatpump_optimizer/pv.py:130 CMP_BOUND tests/features.py for 21 min; custom_components/heatpump_optimizer/slot_drivers.py:91 CLAMP_DROP tests/features.py for 10 min; custom_components/heatpump_optimizer/config_flow.py:3388 BOOLOP tests/features_plan.py for 4 min
VERDICT: INCOMPLETE
