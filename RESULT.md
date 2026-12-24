# RESULT: pinfast-b-dbf2bd90-t4

head=dbf2bd908aeb5ab9f3774f41d580150909cf2c86
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
shard=4/12
state=partial
written=4
survivors=0

15 site(s): 4 killed, 11 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 3 min on 4 workers.

pinned   custom_components/heatpump_optimizer/freq_control.py:82 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/quiet_windows.py:761 BOOLOP -- killed by tests/manual_plan.py: a service call whose off window overlaps hot water is refused
pinned   custom_components/heatpump_optimizer/zone_groups.py:44 BOOLOP -- killed by tests/typing_ruler.py: errors did not grow; by_code[call-overload] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:97 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/assistant.py:472 BOOLOP -- table's own verdict: killed by tests/assistant.py; crash: {'tests/assistant.py': "AttributeError AT THE MUTATED LINE, to be read: AttributeError: 'float' object has no attribute 'bit_length'"}; time limit: none; cannot judge: none; not run: 20 
OPEN custom_components/heatpump_optimizer/config_flow.py:468 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 21 
OPEN custom_components/heatpump_optimizer/config_flow.py:3907 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 21 
OPEN custom_components/heatpump_optimizer/entry_config.py:123 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 32 
OPEN custom_components/heatpump_optimizer/issues.py:141 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 28 
OPEN custom_components/heatpump_optimizer/services.py:1399 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 21 
OPEN custom_components/heatpump_optimizer/settings_index.py:156 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 21 
OPEN custom_components/heatpump_optimizer/zone_groups.py:120 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_groups.py:132 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_groups.py:166 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_groups.py:195 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 

still running: base tests/features.py for 2 min; custom_components/heatpump_optimizer/zone_groups.py:195 RETURN_DEL tests/typing_ruler.py for 0 min; custom_components/heatpump_optimizer/zone_groups.py:120 GUARD_OFF tests/features_inputs.py for 0 min; custom_components/heatpump_optimizer/zone_groups.py:132 GUARD_OFF tests/features_inputs.py for 0 min
VERDICT: INCOMPLETE
