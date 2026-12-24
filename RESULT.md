# RESULT: pinfast-b-dbf2bd90-t4

head=dbf2bd908aeb5ab9f3774f41d580150909cf2c86
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
shard=4/12
state=partial
written=14
survivors=0

15 site(s): 14 killed, 1 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 31 min on 4 workers.

pinned   custom_components/heatpump_optimizer/config_flow.py:468 GUARD_OFF -- killed by tests/config_flow_steps.py: an entity source without a price sensor is price_entity_required; an entity price source with no price sensor is price_entity_required; clea
pinned   custom_components/heatpump_optimizer/config_flow.py:3907 BOOLOP -- killed by tests/config_flow_steps.py: no Modbus entities, no suggestions: refused on the first form, nothing written (D4-s2-02); and a typed prefix that found nothing is not writ
pinned   custom_components/heatpump_optimizer/entry_config.py:123 GUARD_OFF -- killed by tests/features_inputs.py: a stored list the reader refuses reads as no groups; the parse is silent and setup logs the reason once; the entry's own setup names refused
pinned   custom_components/heatpump_optimizer/freq_control.py:82 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/issues.py:141 GUARD_OFF -- killed by tests/features_surface.py: D6-s6-03: an entry's release clears each notice it holds that a restart would drop, and keeps the persistent one; another entry's release cl
pinned   custom_components/heatpump_optimizer/quiet_windows.py:761 BOOLOP -- killed by tests/manual_plan.py: a service call whose off window overlaps hot water is refused
pinned   custom_components/heatpump_optimizer/services.py:1399 GUARD_OFF -- killed by tests/features_surface.py: D17-s3-05: apply_manual_plan refuses hot-water slots on an entry without hot water; with a tank, or with space slots or an empty hot-water l
pinned   custom_components/heatpump_optimizer/settings_index.py:156 GUARD_OFF -- killed by tests/config_flow_steps.py: a range is written as both ends, one end, options, or not at all
pinned   custom_components/heatpump_optimizer/zone_groups.py:44 BOOLOP -- killed by tests/typing_ruler.py: errors did not grow; by_code[call-overload] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:97 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:120 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:132 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:166 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:195 RETURN_DEL -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; a group stored with every field is written back as it was stored, 
OPEN custom_components/heatpump_optimizer/assistant.py:472 BOOLOP -- table's own verdict: killed by tests/assistant.py; crash: {'tests/assistant.py': "AttributeError AT THE MUTATED LINE, to be read: AttributeError: 'float' object has no attribute 'bit_length'", 'tests/config_flow_steps.py': "AttributeError AT THE MUTATED LINE, to be read: AttributeError: 'float' object has no attribute 'bit_length'"}; time limit: none; cannot judge: none; not run: 5 

still running: custom_components/heatpump_optimizer/assistant.py:472 BOOLOP tests/finite_boundary.py for 2 min; custom_components/heatpump_optimizer/assistant.py:472 BOOLOP tests/doc_claims.py for 1 min; custom_components/heatpump_optimizer/assistant.py:472 BOOLOP tests/env_drift.py for 0 min; custom_components/heatpump_optimizer/assistant.py:472 BOOLOP tests/entities.py for 0 min
VERDICT: INCOMPLETE
