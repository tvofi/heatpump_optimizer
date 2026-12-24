# RESULT: pinfast-b-37ae88a3-sample

head=37ae88a3abb304c3f3e25c144e370250000911cf
main=6f2a57ea021bb4e11cbdec687351f96efcf7078d
shard=1/1
state=partial
written=14
survivors=0

36 site(s): 14 killed, 22 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 6 min on 4 workers.

pinned   custom_components/heatpump_optimizer/config_flow.py:446 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:454 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:470 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:897 BOOLOP -- killed by tests/typing_ruler.py: errors did not grow; by_code[arg-type] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:2297 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:2303 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:2433 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:3351 GUARD_OFF -- killed by tests/typing_ruler.py: errors did not grow; by_code[name-defined] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:3652 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:3688 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:3900 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/optimizer.py:249 CMP_BOUND -- killed by tests/plan_view.py: - next_slot_start does not follow the plan's own first slot: {('opens', True): None, ('opens', False): None, ('late', True): None, ('late', 
pinned   custom_components/heatpump_optimizer/services.py:501 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/settings_index.py:181 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/climate.py:176 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 17 
OPEN custom_components/heatpump_optimizer/config_flow.py:451 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 
OPEN custom_components/heatpump_optimizer/config_flow.py:459 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 
OPEN custom_components/heatpump_optimizer/config_flow.py:468 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 
OPEN custom_components/heatpump_optimizer/config_flow.py:897 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 
OPEN custom_components/heatpump_optimizer/config_flow.py:899 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 
OPEN custom_components/heatpump_optimizer/config_flow.py:2769 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 
OPEN custom_components/heatpump_optimizer/config_flow.py:2774 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 
OPEN custom_components/heatpump_optimizer/config_flow.py:3631 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 
OPEN custom_components/heatpump_optimizer/config_flow.py:3649 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 
OPEN custom_components/heatpump_optimizer/config_flow.py:3681 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 
OPEN custom_components/heatpump_optimizer/config_flow.py:3898 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 
OPEN custom_components/heatpump_optimizer/config_flow.py:3898 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 
OPEN custom_components/heatpump_optimizer/config_flow.py:3953 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 
OPEN custom_components/heatpump_optimizer/entry_config.py:123 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/issues.py:96 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/quiet_windows.py:776 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/services.py:1485 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 
OPEN custom_components/heatpump_optimizer/switch.py:90 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 16 
OPEN custom_components/heatpump_optimizer/zone_groups.py:143 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/zone_groups.py:160 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/zone_groups.py:300 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 

still running: custom_components/heatpump_optimizer/config_flow.py:468 GUARD_OFF tests/config_flow_steps.py for 1 min; custom_components/heatpump_optimizer/config_flow.py:897 GUARD_OFF tests/config_flow_steps.py for 1 min; null tests/config_flow_steps.py for 0 min; custom_components/heatpump_optimizer/config_flow.py:899 GUARD_OFF tests/config_flow_steps.py for 0 min
VERDICT: INCOMPLETE
