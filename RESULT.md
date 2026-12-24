# RESULT: pinfast-b-dbf2bd90-t12

head=dbf2bd908aeb5ab9f3774f41d580150909cf2c86
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
shard=12/12
state=partial
written=1
survivors=0

15 site(s): 1 killed, 14 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 1 min on 4 workers.

pinned   custom_components/heatpump_optimizer/freq_control.py:123 BOOLOP -- killed by tests/assistant.py: survivor: two-page review save equals hand saves in page order
OPEN custom_components/heatpump_optimizer/config_flow.py:2306 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 
OPEN custom_components/heatpump_optimizer/config_flow.py:3658 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 
OPEN custom_components/heatpump_optimizer/coordinator.py:1650 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/issues.py:96 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 23 
OPEN custom_components/heatpump_optimizer/quick_setup.py:188 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 
OPEN custom_components/heatpump_optimizer/scenario_offer.py:270 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/settings_index.py:208 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 
OPEN custom_components/heatpump_optimizer/thermal_model.py:646 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/zone_groups.py:91 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/zone_groups.py:143 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/zone_groups.py:170 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/zone_groups.py:246 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/zone_groups.py:271 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/zone_groups.py:304 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 

still running: custom_components/heatpump_optimizer/scenario_offer.py:270 RETURN_DEL tests/typing_ruler.py for 0 min; base tests/typing_ruler.py for 0 min; custom_components/heatpump_optimizer/thermal_model.py:646 RETURN_DEL tests/typing_ruler.py for 0 min; custom_components/heatpump_optimizer/issues.py:96 GUARD_OFF tests/block_duty.py for 0 min
VERDICT: INCOMPLETE
