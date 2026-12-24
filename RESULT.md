# RESULT: pinfast-b-ae0c5f19-s1

head=ae0c5f19093cd65c19e4887262a3099140c87f99
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
shard=1/6
state=partial
written=21
survivors=0

18 site(s): 8 killed, 10 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 12 min on 4 workers.

pinned   custom_components/heatpump_optimizer/zone_groups.py:107 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; a stored list the reader refuses reads as no groups; the parse is 
pinned   custom_components/heatpump_optimizer/zone_groups.py:118 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:146 BOOLOP -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:181 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:208 BOOLOP -- killed by tests/typing_ruler.py: errors did not grow; by_code[arg-type] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:284 GUARD_OFF -- killed by tests/typing_ruler.py: errors did not grow; by_code[name-defined] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:306 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:336 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/config_flow.py:3962 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 21 
OPEN custom_components/heatpump_optimizer/freq_control.py:109 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 33 
OPEN custom_components/heatpump_optimizer/freq_control.py:123 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 32 
OPEN custom_components/heatpump_optimizer/inputs.py:961 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 33 
OPEN custom_components/heatpump_optimizer/scenario_offer.py:643 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 29 
OPEN custom_components/heatpump_optimizer/services.py:984 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 21 
OPEN custom_components/heatpump_optimizer/services.py:1046 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 21 
OPEN custom_components/heatpump_optimizer/zone_groups.py:153 GUARD_OFF -- table's own verdict: killed by tests/features_inputs.py; crash: {'tests/features_inputs.py': "KeyError: 'group_id'"}; time limit: none; cannot judge: none; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_groups.py:227 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_groups.py:260 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 34 

still running: base tests/features.py for 8 min; null tests/features.py for 8 min; custom_components/heatpump_optimizer/zone_groups.py:227 GUARD_OFF tests/features_inputs.py for 1 min; custom_components/heatpump_optimizer/zone_groups.py:260 GUARD_OFF tests/features_inputs.py for 0 min
VERDICT: INCOMPLETE
