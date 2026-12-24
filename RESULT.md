# RESULT: pinfast-b-dbf2bd90-t5

head=dbf2bd908aeb5ab9f3774f41d580150909cf2c86
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
shard=5/12
state=partial
written=14
survivors=0

15 site(s): 14 killed, 1 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 8 min on 4 workers.

pinned   custom_components/heatpump_optimizer/assistant.py:472 CMP_BOUND -- killed by tests/assistant.py: a refused integer is shown up to 64 bits signed, by its type past that
pinned   custom_components/heatpump_optimizer/config_flow.py:470 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:3907 GUARD_OFF -- killed by tests/config_flow_steps.py: the pre-fill page offers the switch, and turning it on stores it; the switch alone, turned to True, is stored; the switch alone, turned to F
pinned   custom_components/heatpump_optimizer/freq_control.py:111 GUARD_OFF -- killed by tests/config_flow_steps.py: control without a frequency number entity is refused on the mode field (#1067); {'freq_control_mode': 'control'} over {'compressor_modulatio
pinned   custom_components/heatpump_optimizer/grid_fee.py:110 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/number_restore.py:76 BOOLOP -- killed by tests/features_actuation.py: the first cycle on an on/off compressor writes back the frequency an earlier release held; null control, a modulating one's cycle restores n
pinned   custom_components/heatpump_optimizer/services.py:1060 GUARD_OFF -- killed by tests/config_flow_steps.py: assign_entity switch.c on every entry: assign_entity_duplicate
pinned   custom_components/heatpump_optimizer/settings_index.py:160 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:44 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:101 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:122 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:135 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:162 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:234 CMP_BOUND -- killed by tests/features_inputs.py: null control: the same payloads on the rules' own edges are admitted; the matrix refuses a spec's conductance that is not one, without the r
OPEN custom_components/heatpump_optimizer/quiet_windows.py:761 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 27 

still running: base tests/features.py for 8 min; custom_components/heatpump_optimizer/quiet_windows.py:761 GUARD_OFF tests/features_surface.py for 2 min; custom_components/heatpump_optimizer/quiet_windows.py:761 GUARD_OFF tests/features.py for 0 min; custom_components/heatpump_optimizer/quiet_windows.py:761 GUARD_OFF tests/features_plan.py for 0 min
VERDICT: INCOMPLETE
