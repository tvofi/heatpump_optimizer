# RESULT: pinfast-b-dbf2bd90-left

head=dbf2bd908aeb5ab9f3774f41d580150909cf2c86
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
shard=1/1
state=partial
written=7
survivors=0

10 site(s): 7 killed, 3 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 8 min on 4 workers.

pinned   custom_components/heatpump_optimizer/config_flow.py:3962 GUARD_OFF -- killed by tests/config_flow_steps.py: no Modbus entities, no suggestions: refused on the first form, nothing written (D4-s2-02); a device with no entity the table names is refuse
pinned   custom_components/heatpump_optimizer/freq_control.py:109 GUARD_OFF -- killed by tests/config_flow_steps.py: clearing compressor_freq_entity sticks once the manager validates the post; the same clear without the schema call clears compressor_freq_en
pinned   custom_components/heatpump_optimizer/freq_control.py:123 GUARD_OFF -- killed by tests/config_flow_steps.py: {'compressor_modulation': 'on_off'} over {'compressor_freq_entity': 'number.hz', 'freq_control_mode': 'control'}: refused
pinned   custom_components/heatpump_optimizer/inputs.py:961 GUARD_OFF -- killed by tests/config_flow_steps.py: five saved top pages accumulate on the entry, not replace each other; clearing grid_fee_entity sticks once the manager validates the post; t
pinned   custom_components/heatpump_optimizer/zone_groups.py:153 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:227 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:260 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
OPEN custom_components/heatpump_optimizer/scenario_offer.py:643 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/services.py:984 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 
OPEN custom_components/heatpump_optimizer/services.py:1046 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 

still running: base tests/features.py for 5 min; null tests/features.py for 5 min; custom_components/heatpump_optimizer/scenario_offer.py:643 BOOLOP tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/services.py:984 BOOLOP tests/features_surface.py for 0 min
VERDICT: INCOMPLETE
