# RESULT: pinfast-b-dbf2bd90-t2

head=dbf2bd908aeb5ab9f3774f41d580150909cf2c86
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
shard=2/12
state=partial
written=1
survivors=0

15 site(s): 1 killed, 14 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 21 min on 4 workers.

pinned   custom_components/heatpump_optimizer/assistant.py:597 GUARD_OFF -- killed by tests/assistant.py: brief scalar/enum/source/size-cap guards raise ValueError; flow handles export/review/setup error branches and dynamic stored save cleanly; 
OPEN custom_components/heatpump_optimizer/config_flow.py:459 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 
OPEN custom_components/heatpump_optimizer/config_flow.py:3690 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 
OPEN custom_components/heatpump_optimizer/entry_config.py:102 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 34 
OPEN custom_components/heatpump_optimizer/freq_control.py:125 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/issues.py:107 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/quiet_windows.py:776 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 29 
OPEN custom_components/heatpump_optimizer/services.py:983 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 
OPEN custom_components/heatpump_optimizer/settings_index.py:154 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 
OPEN custom_components/heatpump_optimizer/zone_groups.py:30 CONST -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 27 
OPEN custom_components/heatpump_optimizer/zone_groups.py:109 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/zone_groups.py:155 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/zone_groups.py:193 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/zone_groups.py:251 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/zone_groups.py:275 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 

still running: base tests/features.py for 17 min; null tests/features.py for 17 min; custom_components/heatpump_optimizer/entry_config.py:102 GUARD_OFF tests/block_duty.py for 0 min; custom_components/heatpump_optimizer/zone_groups.py:30 CONST tests/manual_plan.py for 0 min
VERDICT: INCOMPLETE
