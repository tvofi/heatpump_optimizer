# RESULT: pinfast-b-dbf2bd90-t3

head=dbf2bd908aeb5ab9f3774f41d580150909cf2c86
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
shard=3/12
state=partial
written=8
survivors=0

16 site(s): 8 killed, 8 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 7 min on 4 workers.

pinned   custom_components/heatpump_optimizer/config_flow.py:2312 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:3697 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/entry_config.py:117 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/freq_control.py:82 BOOLOP -- killed by tests/features_actuation.py: frequency control on a compressor declared on/off writes nothing and reads as observe; null controls, undeclared and modulating are written;
pinned   custom_components/heatpump_optimizer/quiet_windows.py:784 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/services.py:485 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:95 GUARD_OFF -- killed by tests/typing_ruler.py: errors did not grow; by_code[no-any-return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:287 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/assistant.py:357 GUARD_OFF -- table's own verdict: killed by tests/assistant.py; crash: {'tests/assistant.py': 'OverflowError: cannot convert float infinity to integer'}; time limit: none; cannot judge: none; not run: 20 
OPEN custom_components/heatpump_optimizer/issues.py:48 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 24 
OPEN custom_components/heatpump_optimizer/settings_index.py:154 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 21 
OPEN custom_components/heatpump_optimizer/zone_groups.py:122 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_groups.py:122 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_groups.py:128 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_groups.py:163 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_groups.py:191 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 34 

still running: base tests/features.py for 3 min; custom_components/heatpump_optimizer/zone_groups.py:122 CMP_BOUND tests/features_inputs.py for 0 min; custom_components/heatpump_optimizer/zone_groups.py:122 CMP_BOUND tests/features_inputs.py for 0 min; custom_components/heatpump_optimizer/zone_groups.py:128 GUARD_OFF tests/features_inputs.py for 0 min
VERDICT: INCOMPLETE
