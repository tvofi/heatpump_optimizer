# RESULT: pinfast-f-e666b8a2-s1

head=e666b8a2b716acb35d7f201c7a3edfc024487fcc
main=32ae616ba0b6417f140332b352d3b14cf1afbd12
shard=1/1
state=partial
written=2
survivors=0

8 site(s): 2 killed, 6 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 33 min on 4 workers.

pinned   custom_components/heatpump_optimizer/coordinator.py:5569 RETURN_DEL -- killed by tests/features_cycle.py: the life table: answer, plan, failures, cut step, gate and solves of nine solve lives
pinned   custom_components/heatpump_optimizer/dhw_start.py:100 CMP_BOUND -- killed by tests/features_plan.py: a dropped run is zero from the step served to its end, and a later run stays
OPEN custom_components/heatpump_optimizer/coordinator.py:677 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/coordinator.py:5708 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 19 
OPEN custom_components/heatpump_optimizer/coordinator.py:7813 GUARD_OFF -- table's own verdict: killed by tests/features_cycle.py; crash: {'tests/features_cycle.py': "TypeError: unsupported operand type(s) for *: 'NoneType' and 'int'"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 25 
OPEN custom_components/heatpump_optimizer/coordinator.py:9423 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/dhw_start.py:91 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/freq_control.py:280 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 

still running: base tests/features.py for 14 min; null tests/features.py for 13 min; custom_components/heatpump_optimizer/coordinator.py:5708 BOOLOP tests/features.py for 13 min; custom_components/heatpump_optimizer/coordinator.py:7813 GUARD_OFF tests/features.py for 13 min
VERDICT: INCOMPLETE
