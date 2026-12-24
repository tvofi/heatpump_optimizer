# RESULT: pinfast-b-dbf2bd90-t12

head=dbf2bd908aeb5ab9f3774f41d580150909cf2c86
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
shard=12/12
state=partial
written=14
survivors=0

15 site(s): 14 killed, 1 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 5 min on 4 workers.

pinned   custom_components/heatpump_optimizer/config_flow.py:2306 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:3658 GUARD_OFF -- killed by tests/config_flow_steps.py: an entities save does not probe Tibber and cleared slots stick as None; an identity slot edited here re-derives the unique id (D10-s1-01); a
pinned   custom_components/heatpump_optimizer/coordinator.py:1650 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/freq_control.py:123 BOOLOP -- killed by tests/assistant.py: survivor: two-page review save equals hand saves in page order
pinned   custom_components/heatpump_optimizer/quick_setup.py:188 GUARD_OFF -- killed by tests/config_flow_steps.py: the answers are written as the model's own keys; an entry the quick path configured is suggested its own answers back; buffer no, close: sto
pinned   custom_components/heatpump_optimizer/scenario_offer.py:270 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/settings_index.py:208 GUARD_OFF -- killed by tests/assistant.py: null control 4: dropping DHW, wood, PV, or zone shrinks catalog; buffer registry-copy controls kill unmark and shape guard separately; zone 
pinned   custom_components/heatpump_optimizer/thermal_model.py:646 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:91 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:143 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:170 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:246 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:271 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:304 GUARD_OFF -- killed by tests/features_inputs.py: a save refuses a room that is no configured thermometer, naming it
OPEN custom_components/heatpump_optimizer/issues.py:96 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 20 

still running: custom_components/heatpump_optimizer/issues.py:96 GUARD_OFF tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/issues.py:96 GUARD_OFF tests/features_model.py for 0 min; custom_components/heatpump_optimizer/issues.py:96 GUARD_OFF tests/finite_boundary.py for 0 min; custom_components/heatpump_optimizer/issues.py:96 GUARD_OFF tests/features.py for 0 min
VERDICT: INCOMPLETE
