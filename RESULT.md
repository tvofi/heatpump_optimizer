# RESULT: pinfast-b-dbf2bd90-t3

head=dbf2bd908aeb5ab9f3774f41d580150909cf2c86
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
shard=3/12
state=partial
written=14
survivors=0

16 site(s): 15 killed, 1 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 33 min on 4 workers.

pinned   custom_components/heatpump_optimizer/config_flow.py:2312 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:3697 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/entry_config.py:117 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/freq_control.py:82 BOOLOP -- killed by tests/features_actuation.py: frequency control on a compressor declared on/off writes nothing and reads as observe; null controls, undeclared and modulating are written;
pinned   custom_components/heatpump_optimizer/issues.py:48 GUARD_OFF -- killed by tests/features_surface.py: D6-s6-03: an entry's release clears each notice it holds that a restart would drop, and keeps the persistent one; another entry's release cl
pinned   custom_components/heatpump_optimizer/quiet_windows.py:784 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/services.py:485 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/settings_index.py:154 GUARD_OFF -- killed by tests/config_flow_steps.py: a stored value out of range is named by label and by the range declared, not widened; a range is written as both ends, one end, options, or 
pinned   custom_components/heatpump_optimizer/zone_groups.py:95 GUARD_OFF -- killed by tests/typing_ruler.py: errors did not grow; by_code[no-any-return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:122 CMP_BOUND -- killed by tests/features_inputs.py: null control: the same payloads on the rules' own edges are admitted
pinned   custom_components/heatpump_optimizer/zone_groups.py:122 CMP_BOUND -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:128 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:163 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:191 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:287 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/assistant.py:357 GUARD_OFF -- table's own verdict: killed by tests/assistant.py; crash: {'tests/assistant.py': 'OverflowError: cannot convert float infinity to integer'}; time limit: none; cannot judge: none; not run: 9 

still running: custom_components/heatpump_optimizer/assistant.py:357 GUARD_OFF tests/class_ratchet.py for 1 min; custom_components/heatpump_optimizer/assistant.py:357 GUARD_OFF tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/assistant.py:357 GUARD_OFF tests/arch_score_head.py for 0 min; custom_components/heatpump_optimizer/assistant.py:357 GUARD_OFF tests/features_model.py for 0 min
VERDICT: INCOMPLETE
