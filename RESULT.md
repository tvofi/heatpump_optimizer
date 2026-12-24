# RESULT: pinfast-b-dbf2bd90-t6

head=dbf2bd908aeb5ab9f3774f41d580150909cf2c86
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
shard=6/12
state=partial
written=14
survivors=0

15 site(s): 14 killed, 1 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 6 min on 4 workers.

pinned   custom_components/heatpump_optimizer/assistant.py:472 GUARD_OFF -- killed by tests/assistant.py: each of 228 hostile key and value pairs is one answer, its refusal a value the service can send; a container is shown by its type whichever 
pinned   custom_components/heatpump_optimizer/config_flow.py:451 GUARD_OFF -- killed by tests/typing_ruler.py: errors did not grow; by_code[arg-type] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:3909 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/freq_control.py:113 GUARD_OFF -- killed by tests/config_flow_steps.py: {'compressor_freq_entity': 'number.hz', 'freq_control_mode': 'control'} over {'compressor_modulation': 'on_off'}: refused; {'compressor_freq
pinned   custom_components/heatpump_optimizer/inputs.py:960 BOOLOP -- killed by tests/config_flow_steps.py: clearing pv_production_entity sticks once the manager validates the post; the same clear without the schema call clears pv_production_entity
pinned   custom_components/heatpump_optimizer/number_restore.py:76 GUARD_OFF -- killed by tests/features_actuation.py: the first cycle on an on/off compressor writes back the frequency an earlier release held; null control, a modulating one's cycle restores n
pinned   custom_components/heatpump_optimizer/scenario_offer.py:168 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/services.py:1069 GUARD_OFF -- killed by tests/config_flow_steps.py: assign_entity switch.c on every entry: assign_entity_duplicate
pinned   custom_components/heatpump_optimizer/settings_index.py:174 GUARD_OFF -- killed by tests/typing_ruler.py: errors did not grow; by_code[name-defined] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:103 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:113 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:172 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:181 CMP_BOUND -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:232 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
OPEN custom_components/heatpump_optimizer/zone_groups.py:316 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 27 

still running: base tests/features.py for 6 min; custom_components/heatpump_optimizer/zone_groups.py:316 GUARD_OFF tests/features_inputs.py for 1 min; custom_components/heatpump_optimizer/zone_groups.py:316 GUARD_OFF tests/features_surface.py for 0 min; custom_components/heatpump_optimizer/zone_groups.py:316 GUARD_OFF tests/features_model.py for 0 min
VERDICT: INCOMPLETE
