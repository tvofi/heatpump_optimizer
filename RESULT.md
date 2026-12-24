# RESULT: pinfast-b-c40a9ce5-a4

head=c40a9ce5799baf6e26dbd117a20d75baee85b29c
main=6f2a57ea021bb4e11cbdec687351f96efcf7078d
shard=4/5
state=partial
written=34
survivors=0

36 site(s): 34 killed, 2 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 12 min on 4 workers.

pinned   custom_components/heatpump_optimizer/assistant.py:472 BOOLOP -- killed by tests/assistant.py: a refused float is shown as it was given
pinned   custom_components/heatpump_optimizer/config_flow.py:470 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:2306 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:3360 GUARD_OFF -- killed by tests/typing_ruler.py: errors did not grow; by_code[name-defined] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:3690 GUARD_OFF -- killed by tests/config_flow_steps.py: an unparseable window spec is invalid_dhw_windows on this page too; an unparseable HOLIDAY window spec is invalid_dhw_windows on its own fie
pinned   custom_components/heatpump_optimizer/config_flow.py:3962 GUARD_OFF -- killed by tests/config_flow_steps.py: no Modbus entities, no suggestions: refused on the first form, nothing written (D4-s2-02); a device with no entity the table names is refuse
pinned   custom_components/heatpump_optimizer/coordinator.py:9388 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/entry_config.py:117 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/freq_control.py:115 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/freq_control.py:123 GUARD_OFF -- killed by tests/config_flow_steps.py: {'compressor_modulation': 'on_off'} over {'compressor_freq_entity': 'number.hz', 'freq_control_mode': 'control'}: refused
pinned   custom_components/heatpump_optimizer/inputs.py:960 BOOLOP -- killed by tests/config_flow_steps.py: clearing pv_production_entity sticks once the manager validates the post; the same clear without the schema call clears pv_production_entity
pinned   custom_components/heatpump_optimizer/issues.py:102 GUARD_OFF -- killed by tests/features_surface.py: D10-s2-02: a clear drops one entry's hold: the notice stays while another holds it, showing that entry's values, and goes with the last hold
pinned   custom_components/heatpump_optimizer/issues.py:141 GUARD_OFF -- killed by tests/features_surface.py: D6-s6-03: an entry's release clears each notice it holds that a restart would drop, and keeps the persistent one; another entry's release cl
pinned   custom_components/heatpump_optimizer/pump_arbiter.py:1892 GUARD_OFF -- killed by tests/features_actuation.py: pump_duty_mode observe and off: a releasing room source writes nothing, as the no-source install; control writes the step's mode either way;
pinned   custom_components/heatpump_optimizer/quiet_windows.py:776 GUARD_OFF -- killed by tests/features_surface.py: an off window overlapping only a silent window is refused with the silent wording and the day's selector token (#1910, #3798); D6-s11-06: wi
pinned   custom_components/heatpump_optimizer/scenario_offer.py:270 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/scenario_offer.py:643 BOOLOP -- killed by tests/features_surface.py: a superseded backfill leaves the newer one's row (#4469)
pinned   custom_components/heatpump_optimizer/services.py:1060 GUARD_OFF -- killed by tests/config_flow_steps.py: assign_entity switch.c on every entry: assign_entity_duplicate
pinned   custom_components/heatpump_optimizer/settings_index.py:154 GUARD_OFF -- killed by tests/config_flow_steps.py: a stored value out of range is named by label and by the range declared, not widened; a range is written as both ends, one end, options, or 
pinned   custom_components/heatpump_optimizer/topology.py:905 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:97 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:109 RETURN_DEL -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:118 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:143 CMP_BOUND -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:162 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:170 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:181 CMP_BOUND -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:191 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:208 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:234 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; the matrix refuses a spec's conductance that is not one, without t
pinned   custom_components/heatpump_optimizer/zone_groups.py:249 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:284 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:300 GUARD_OFF -- killed by tests/features_inputs.py: a save refuses a circuit around the valve beside a wood tank; null control: either alone is admitted
pinned   custom_components/heatpump_optimizer/zone_groups.py:316 GUARD_OFF -- killed by tests/features_inputs.py: one zone is the group house, its slab heated, every figure the parameter itself; the legacy form is lossless: each parameter it states moves
OPEN custom_components/heatpump_optimizer/setpoint_check.py:229 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 26 
OPEN custom_components/heatpump_optimizer/solve_gate.py:248 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 

still running: custom_components/heatpump_optimizer/setpoint_check.py:229 CMP_BOUND tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/solve_gate.py:248 GUARD_OFF tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/setpoint_check.py:229 CMP_BOUND tests/manual_plan.py for 0 min; custom_components/heatpump_optimizer/solve_gate.py:248 GUARD_OFF tests/features.py for 0 min
VERDICT: INCOMPLETE
