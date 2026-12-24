# RESULT: pinfast-proof-known12

head=a0fcecb386756d1ebf08e13d0d79550722095b0c
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
shard=1/1
state=partial
written=11
survivors=0

1 site(s): 0 killed, 1 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 46 min on 4 workers.

OPEN custom_components/heatpump_optimizer/coordinator.py:5130 CLAMP_DROP -- table's own verdict: killed by tests/features_model.py; crash: {'tests/features_model.py': 'ZeroDivisionError: division by zero', 'tests/features_inputs.py': 'ZeroDivisionError: division by zero', 'tests/features_surface.py': 'homeassistant.exceptions.ConfigEntryNotReady: Error updating data; technical detail: division by zero', 'tests/features.py': 'ZeroDivisionError: division by zero', 'tests/boost_drift_replay.py': 'ZeroDivisionError: division by zero'}; time limit: none; cannot judge: none; not run: 4 

still running: custom_components/heatpump_optimizer/coordinator.py:5130 CLAMP_DROP tests/doc_claims.py for 6 min; custom_components/heatpump_optimizer/coordinator.py:5130 CLAMP_DROP tests/env_drift.py for 5 min; custom_components/heatpump_optimizer/coordinator.py:5130 CLAMP_DROP tests/entities.py for 5 min
VERDICT: INCOMPLETE
