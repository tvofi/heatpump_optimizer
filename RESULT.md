# RESULT: pinfast-b-c40a9ce5-a3

head=c40a9ce5799baf6e26dbd117a20d75baee85b29c
main=6f2a57ea021bb4e11cbdec687351f96efcf7078d
shard=3/5
state=partial
written=33
survivors=0

36 site(s): 33 killed, 3 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 10 min on 4 workers.

pinned   custom_components/heatpump_optimizer/assistant.py:357 GUARD_OFF -- killed by tests/assistant.py: an infinite value is on no step grid
pinned   custom_components/heatpump_optimizer/assistant_flow.py:232 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:468 GUARD_OFF -- killed by tests/config_flow_steps.py: an entity source without a price sensor is price_entity_required; an entity price source with no price sensor is price_entity_required; clea
pinned   custom_components/heatpump_optimizer/config_flow.py:908 GUARD_OFF -- killed by tests/config_flow_steps.py: a stored value out of range is named by label and by the range declared, not widened; options: a refused scenario number is named, its key w
pinned   custom_components/heatpump_optimizer/config_flow.py:3661 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:3909 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/coordinator.py:10323 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/entry_config.py:102 GUARD_OFF -- killed by tests/features_inputs.py: null control: an entry with no groups, or with good ones, logs nothing
pinned   custom_components/heatpump_optimizer/freq_control.py:109 GUARD_OFF -- killed by tests/config_flow_steps.py: clearing compressor_freq_entity sticks once the manager validates the post; the same clear without the schema call clears compressor_freq_en
pinned   custom_components/heatpump_optimizer/freq_control.py:123 BOOLOP -- killed by tests/assistant.py: survivor: two-page review save equals hand saves in page order
pinned   custom_components/heatpump_optimizer/grid_fee.py:110 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/issues.py:100 GUARD_OFF -- killed by tests/features_actuation.py: cooling return, lagged: null control: the select still Cooling, the tick writes nothing and raises the kept-cooling repair; Heating then cle
pinned   custom_components/heatpump_optimizer/quick_setup.py:197 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/scenario_offer.py:168 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/scenario_offer.py:269 BOOLOP -- killed by tests/guard_pins.py: R12-MUTATION scenario_offer switching the scenario on over a stored entity that is gone is refused
pinned   custom_components/heatpump_optimizer/services.py:501 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/settings_index.py:154 BOOLOP -- killed by tests/assistant.py: a range with a lower end only reads from it
pinned   custom_components/heatpump_optimizer/settings_index.py:181 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/thermal_model.py:646 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:44 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:95 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:107 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; a stored list the reader refuses reads as no groups; the parse is 
pinned   custom_components/heatpump_optimizer/zone_groups.py:113 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:135 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:146 CMP_BOUND -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:166 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:168 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:193 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:210 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:227 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:251 CMP_BOUND -- killed by tests/features_inputs.py: null control: the same payloads on the rules' own edges are admitted
pinned   custom_components/heatpump_optimizer/zone_groups.py:271 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:302 GUARD_OFF -- killed by tests/features_inputs.py: a save refuses a room that is no configured thermometer, naming it
OPEN custom_components/heatpump_optimizer/issues.py:48 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 26 
OPEN custom_components/heatpump_optimizer/pump_arbiter.py:374 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/services.py:1399 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 

still running: custom_components/heatpump_optimizer/issues.py:48 GUARD_OFF tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/pump_arbiter.py:374 RETURN_DEL tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/services.py:1399 GUARD_OFF tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/issues.py:48 GUARD_OFF tests/block_duty.py for 0 min
VERDICT: INCOMPLETE
