# RESULT: pinfast-proof-live3

head=a0fcecb386756d1ebf08e13d0d79550722095b0c
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
shard=1/1
state=partial
written=1
survivors=0

4 site(s): 1 killed, 3 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 61 min on 4 workers.

pinned   custom_components/heatpump_optimizer/boost.py:325 CMP_BOUND -- killed by tests/features_actuation.py: #4481 (control): an honest stamp is restored without a write; an ahead one is written back
OPEN custom_components/heatpump_optimizer/dhw_learning.py:364 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 17 
OPEN custom_components/heatpump_optimizer/duty_switch.py:234 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 14 
OPEN custom_components/heatpump_optimizer/boost.py:57 NULL_COMMENT -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 20 

still running: custom_components/heatpump_optimizer/duty_switch.py:234 CMP_BOUND tests/debug_collect.py for 0 min; custom_components/heatpump_optimizer/dhw_learning.py:364 CMP_BOUND tests/debug_collect.py for 0 min; custom_components/heatpump_optimizer/boost.py:57 NULL_COMMENT tests/debug_collect.py for 0 min; custom_components/heatpump_optimizer/dhw_learning.py:364 CMP_BOUND tests/deployment_shape.py for 0 min
VERDICT: INCOMPLETE
