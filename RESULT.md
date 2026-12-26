# RESULT: pinfast-lf-72f45c77-s2

head=72f45c779084bccc1449997c74662148807feb07
main=381da76e7e8f303993c2fafa6b79775b8ae1e422
shard=2/2
state=partial
written=0
survivors=0

9 site(s): 0 killed, 9 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 2 min on 4 workers.

OPEN custom_components/heatpump_optimizer/arbiter_record.py:151 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/coordinator.py:1221 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/drift.py:109 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 36 
OPEN custom_components/heatpump_optimizer/drift.py:109 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 36 
OPEN custom_components/heatpump_optimizer/early_cutoff.py:210 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/early_cutoff.py:213 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/frost_hold.py:173 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/pump_arbiter.py:2368 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/setpoint_check.py:133 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 

still running: base tests/finite_boundary.py for 1 min; base tests/features_model.py for 1 min; base tests/edge.py for 1 min; base tests/features_inputs.py for 0 min

ENDED: the script was ended from outside
VERDICT: INCOMPLETE
