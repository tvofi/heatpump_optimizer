# RESULT: pinfast-b-37ae88a3-sample

head=37ae88a3abb304c3f3e25c144e370250000911cf
main=6f2a57ea021bb4e11cbdec687351f96efcf7078d
shard=1/1
state=partial
written=35
survivors=0

36 site(s): 35 killed, 1 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 68 min on 4 workers.

pinned   custom_components/heatpump_optimizer/config_flow.py:446 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:451 GUARD_OFF -- killed by tests/config_flow_steps.py: Tibber without a token is tibber_token_required
pinned   custom_components/heatpump_optimizer/config_flow.py:454 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:459 RETURN_DEL -- killed by tests/config_flow_steps.py: an untouched stored price sensor satisfies the entity source and is kept; price_entity: one already in force that is down does not block its
pinned   custom_components/heatpump_optimizer/config_flow.py:468 GUARD_OFF -- killed by tests/config_flow_steps.py: an entity source without a price sensor is price_entity_required; an entity price source with no price sensor is price_entity_required; clea
pinned   custom_components/heatpump_optimizer/config_flow.py:470 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:897 BOOLOP -- killed by tests/typing_ruler.py: errors did not grow; by_code[arg-type] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:897 GUARD_OFF -- killed by tests/config_flow_steps.py: a holiday above the ceiling is refused, and its section renders expanded with the code on it; a holiday night above day is refused, and its 
pinned   custom_components/heatpump_optimizer/config_flow.py:899 GUARD_OFF -- killed by tests/config_flow_steps.py: a stored value out of range is named by label and by the range declared, not widened; options: a refused scenario number is named, its key w
pinned   custom_components/heatpump_optimizer/config_flow.py:2297 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:2303 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:2433 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:2769 GUARD_OFF -- killed by tests/config_flow_steps.py: an entity source without a price sensor is price_entity_required; an entity price source proceeds without a Tibber token; an unreadable pric
pinned   custom_components/heatpump_optimizer/config_flow.py:2774 GUARD_OFF -- killed by tests/config_flow_steps.py: a valid first screen offers finish-setup-now; and carries the plant identity as the flow's unique id; the same answers a second time abort a
pinned   custom_components/heatpump_optimizer/config_flow.py:3351 GUARD_OFF -- killed by tests/typing_ruler.py: errors did not grow; by_code[name-defined] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:3631 RETURN_DEL -- killed by tests/config_flow_steps.py: submitting writes quick_setup.derive's keys onto the entry's options and returns to the menu; the Configure path derives what the initial pa
pinned   custom_components/heatpump_optimizer/config_flow.py:3649 GUARD_OFF -- killed by tests/config_flow_steps.py: an entities save does not probe Tibber and cleared slots stick as None; an identity slot edited here re-derives the unique id (D10-s1-01); a
pinned   custom_components/heatpump_optimizer/config_flow.py:3652 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:3681 GUARD_OFF -- killed by tests/config_flow_steps.py: an unparseable window spec is invalid_dhw_windows on this page too; an unparseable HOLIDAY window spec is invalid_dhw_windows on its own fie
pinned   custom_components/heatpump_optimizer/config_flow.py:3688 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:3898 BOOLOP -- killed by tests/config_flow_steps.py: no Modbus entities, no suggestions: refused on the first form, nothing written (D4-s2-02); and a typed prefix that found nothing is not writ
pinned   custom_components/heatpump_optimizer/config_flow.py:3898 GUARD_OFF -- killed by tests/config_flow_steps.py: the pre-fill page offers the switch, and turning it on stores it; the switch alone, turned to True, is stored; the switch alone, turned to F
pinned   custom_components/heatpump_optimizer/config_flow.py:3900 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:3953 GUARD_OFF -- killed by tests/config_flow_steps.py: no Modbus entities, no suggestions: refused on the first form, nothing written (D4-s2-02); a device with no entity the table names is refuse
pinned   custom_components/heatpump_optimizer/entry_config.py:123 GUARD_OFF -- killed by tests/features_inputs.py: a stored list the reader refuses reads as no groups; the parse is silent and setup logs the reason once; the entry's own setup names refused
pinned   custom_components/heatpump_optimizer/issues.py:96 GUARD_OFF -- killed by tests/features_surface.py: D10-s2-02: a clear drops one entry's hold: the notice stays while another holds it, showing that entry's values, and goes with the last hold
pinned   custom_components/heatpump_optimizer/optimizer.py:249 CMP_BOUND -- killed by tests/plan_view.py: - next_slot_start does not follow the plan's own first slot: {('opens', True): None, ('opens', False): None, ('late', True): None, ('late', 
pinned   custom_components/heatpump_optimizer/quiet_windows.py:776 GUARD_OFF -- killed by tests/features_surface.py: an off window overlapping only a silent window is refused with the silent wording and the day's selector token (#1910, #3798); D6-s11-06: wi
pinned   custom_components/heatpump_optimizer/services.py:501 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/services.py:1485 GUARD_OFF -- killed by tests/features_surface.py: D6-s11-09: a reset's undo refused by the unload is not reported as no snapshot; no snapshot still is
pinned   custom_components/heatpump_optimizer/settings_index.py:181 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/switch.py:90 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:143 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:160 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:300 GUARD_OFF -- killed by tests/features_inputs.py: a save refuses a circuit around the valve beside a wood tank; null control: either alone is admitted
OPEN custom_components/heatpump_optimizer/climate.py:176 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 11 
UNCHANGED RUN RED tests/entities.py: a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pu

still running: custom_components/heatpump_optimizer/climate.py:176 GUARD_OFF tests/config_flow_steps.py for 0 min; custom_components/heatpump_optimizer/climate.py:176 GUARD_OFF tests/features_surface.py for 0 min; custom_components/heatpump_optimizer/climate.py:176 GUARD_OFF tests/features_model.py for 0 min; custom_components/heatpump_optimizer/climate.py:176 GUARD_OFF tests/doc_claims.py for 0 min
VERDICT: INCOMPLETE
