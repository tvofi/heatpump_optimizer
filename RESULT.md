# RESULT: pinfast-b-26076b31-mode

head=26076b31becb9991566d0fdfa551eb25ec7dbee8
main=6f2a57ea021bb4e11cbdec687351f96efcf7078d
shard=1/1
state=partial
written=1
survivors=0

8 site(s): 1 killed, 7 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 35 min on 4 workers.

pinned   custom_components/heatpump_optimizer/climate.py:178 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/climate.py:165 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 17 
OPEN custom_components/heatpump_optimizer/climate.py:173 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 17 
OPEN custom_components/heatpump_optimizer/climate.py:175 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 17 
OPEN custom_components/heatpump_optimizer/climate.py:177 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 17 
OPEN custom_components/heatpump_optimizer/climate.py:185 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 17 
OPEN custom_components/heatpump_optimizer/switch.py:95 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 16 
OPEN custom_components/heatpump_optimizer/switch.py:100 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 16 

still running: custom_components/heatpump_optimizer/climate.py:165 GUARD_OFF tests/entities.py for 30 min; custom_components/heatpump_optimizer/climate.py:173 GUARD_OFF tests/entities.py for 30 min; custom_components/heatpump_optimizer/climate.py:175 GUARD_OFF tests/entities.py for 30 min; custom_components/heatpump_optimizer/climate.py:177 RETURN_DEL tests/entities.py for 29 min
VERDICT: INCOMPLETE
