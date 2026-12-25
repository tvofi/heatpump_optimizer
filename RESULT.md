# RESULT: pinfast-b-26076b31-mode

head=26076b31becb9991566d0fdfa551eb25ec7dbee8
main=26076b31becb9991566d0fdfa551eb25ec7dbee8
shard=1/1
state=partial
written=7
survivors=0

7 site(s): 6 killed, 1 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 61 min on 4 workers.

pinned   custom_components/heatpump_optimizer/climate.py:165 GUARD_OFF -- killed by tests/entities.py: hvac_action reports HEATING while the compressor runs at high power; hvac_action reports IDLE while auto but the compressor is not running; 
pinned   custom_components/heatpump_optimizer/climate.py:173 GUARD_OFF -- killed by tests/entities.py: hvac_action reports HEATING while the compressor runs at high power; hvac_action reports HEATING for a space step at minimum modulation; hva
pinned   custom_components/heatpump_optimizer/climate.py:175 GUARD_OFF -- killed by tests/entities.py: hvac_action reports OFF for the off mode with a zeroed action
pinned   custom_components/heatpump_optimizer/climate.py:177 RETURN_DEL -- killed by tests/entities.py: hvac_action reports IDLE while auto but the compressor is not running; hvac_action reports IDLE in a system-identification off phase over an
pinned   custom_components/heatpump_optimizer/climate.py:185 RETURN_DEL -- killed by tests/entities.py: preset_mode reports a real preset unchanged; preset_mode falls back to auto with no coordinator data; every entity action publishes its own 
pinned   custom_components/heatpump_optimizer/switch.py:100 RETURN_DEL -- killed by tests/entities.py: and its extra attributes degrade to empty rather than raising
OPEN custom_components/heatpump_optimizer/switch.py:95 GUARD_OFF -- table's own verdict: killed by tests/entities.py; crash: {'tests/entities.py': "KeyError: 'mode'"}; time limit: none; cannot judge: none; not run: 14 

still running: custom_components/heatpump_optimizer/switch.py:95 GUARD_OFF tests/finite_boundary.py for 2 min; custom_components/heatpump_optimizer/switch.py:95 GUARD_OFF tests/features.py for 2 min; base tests/features.py for 1 min; null tests/features.py for 0 min
VERDICT: INCOMPLETE
