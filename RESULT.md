# RESULT: pinfast-b-dbf2bd90-t2

head=dbf2bd908aeb5ab9f3774f41d580150909cf2c86
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
shard=2/12
state=partial
written=14
survivors=0

15 site(s): 14 killed, 1 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 45 min on 4 workers.

pinned   custom_components/heatpump_optimizer/assistant.py:597 GUARD_OFF -- killed by tests/assistant.py: brief scalar/enum/source/size-cap guards raise ValueError; flow handles export/review/setup error branches and dynamic stored save cleanly; 
pinned   custom_components/heatpump_optimizer/config_flow.py:459 RETURN_DEL -- killed by tests/config_flow_steps.py: an untouched stored price sensor satisfies the entity source and is kept; price_entity: one already in force that is down does not block its
pinned   custom_components/heatpump_optimizer/config_flow.py:3690 GUARD_OFF -- killed by tests/config_flow_steps.py: an unparseable window spec is invalid_dhw_windows on this page too; an unparseable HOLIDAY window spec is invalid_dhw_windows on its own fie
pinned   custom_components/heatpump_optimizer/entry_config.py:102 GUARD_OFF -- killed by tests/features_inputs.py: null control: an entry with no groups, or with good ones, logs nothing
pinned   custom_components/heatpump_optimizer/freq_control.py:125 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/issues.py:107 RETURN_DEL -- killed by tests/features_actuation.py: D1-s3-80: a notice whose delete failed once is deleted on the next cycle and then left; null: a delete that lands is made once; one that kee
pinned   custom_components/heatpump_optimizer/quiet_windows.py:776 GUARD_OFF -- killed by tests/features_surface.py: an off window overlapping only a silent window is refused with the silent wording and the day's selector token (#1910, #3798); D6-s11-06: wi
pinned   custom_components/heatpump_optimizer/services.py:983 GUARD_OFF -- killed by tests/features_surface.py: assign_entity lead: a sensor the options page calls shared with a room heat source is refused, naming the slot that holds it; its own sensor
pinned   custom_components/heatpump_optimizer/zone_groups.py:30 CONST -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; the most groups is the most room thermometers
pinned   custom_components/heatpump_optimizer/zone_groups.py:109 RETURN_DEL -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:155 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:193 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:251 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:275 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
OPEN custom_components/heatpump_optimizer/settings_index.py:154 BOOLOP -- table's own verdict: killed by tests/config_flow_steps.py; crash: {'tests/config_flow_steps.py': 'TypeError: unsupported format string passed to NoneType.__format__'}; time limit: none; cannot judge: none; not run: 18 

still running: custom_components/heatpump_optimizer/settings_index.py:154 BOOLOP tests/features.py for 14 min; custom_components/heatpump_optimizer/settings_index.py:154 BOOLOP tests/features_plan.py for 13 min
VERDICT: INCOMPLETE
