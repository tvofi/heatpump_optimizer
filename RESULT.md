# RESULT: pinfast-lf-72f45c77-s2b

head=e27af03c614afeafd98aec02fe38c9a745801e41
main=659aa761a9d82437857193287e2270798c9fe431
shard=1/1
state=partial
written=2
survivors=0

12 site(s): 2 killed, 10 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 5 min on 4 workers.

pinned   custom_components/heatpump_optimizer/early_cutoff.py:213 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/frost_hold.py:175 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/drift.py:109 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 35 
OPEN custom_components/heatpump_optimizer/drift.py:109 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/early_cutoff.py:123 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 27 
OPEN custom_components/heatpump_optimizer/early_cutoff.py:179 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/early_cutoff.py:210 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/early_cutoff.py:210 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/frost_hold.py:173 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/pump_arbiter.py:2368 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/pump_arbiter.py:2368 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/setpoint_check.py:133 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 25 

still running: custom_components/heatpump_optimizer/setpoint_check.py:133 CMP_BOUND tests/features_inputs.py for 0 min; custom_components/heatpump_optimizer/early_cutoff.py:123 RETURN_DEL tests/config_flow_steps.py for 0 min; custom_components/heatpump_optimizer/drift.py:109 RETURN_DEL tests/features_inputs.py for 0 min; custom_components/heatpump_optimizer/early_cutoff.py:210 CMP_BOUND tests/config_flow_steps.py for 0 min
VERDICT: INCOMPLETE
