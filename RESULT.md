# RESULT: pinfast-b-c243a2f8-asst

head=c243a2f8096bed6d5d0edb853791cd8f34dd6a7e
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
shard=1/1
state=partial
written=7
survivors=0

10 site(s): 7 killed, 3 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 5 min on 4 workers.

pinned   custom_components/heatpump_optimizer/assistant.py:357 GUARD_OFF -- killed by tests/assistant.py: an infinite value is on no step grid
pinned   custom_components/heatpump_optimizer/assistant.py:472 BOOLOP -- killed by tests/assistant.py: a refused float is shown as it was given
pinned   custom_components/heatpump_optimizer/assistant.py:472 CMP_BOUND -- killed by tests/assistant.py: a refused integer is shown up to 64 bits signed, by its type past that
pinned   custom_components/heatpump_optimizer/assistant.py:472 GUARD_OFF -- killed by tests/assistant.py: each of 228 hostile key and value pairs is one answer, its refusal a value the service can send; a container is shown by its type whichever 
pinned   custom_components/heatpump_optimizer/assistant.py:597 GUARD_OFF -- killed by tests/assistant.py: brief scalar/enum/source/size-cap guards raise ValueError; flow handles export/review/setup error branches and dynamic stored save cleanly; 
pinned   custom_components/heatpump_optimizer/assistant.py:641 GUARD_OFF -- killed by tests/assistant.py: brief scalar/enum/source/size-cap guards raise ValueError
pinned   custom_components/heatpump_optimizer/freq_control.py:123 BOOLOP -- killed by tests/assistant.py: survivor: two-page review save equals hand saves in page order
OPEN custom_components/heatpump_optimizer/assistant.py:474 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 
OPEN custom_components/heatpump_optimizer/settings_index.py:154 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 
OPEN custom_components/heatpump_optimizer/settings_index.py:208 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 

still running: base tests/features.py for 1 min; null tests/features.py for 1 min; custom_components/heatpump_optimizer/assistant.py:474 RETURN_DEL tests/typing_ruler.py for 0 min; custom_components/heatpump_optimizer/settings_index.py:154 BOOLOP tests/config_flow_steps.py for 0 min
VERDICT: INCOMPLETE
