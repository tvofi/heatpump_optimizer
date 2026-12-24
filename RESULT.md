# RESULT: pinfast-b-c40a9ce5-a2

head=c40a9ce5799baf6e26dbd117a20d75baee85b29c
main=6f2a57ea021bb4e11cbdec687351f96efcf7078d
shard=2/5
state=partial
written=34
survivors=0

38 site(s): 36 killed, 2 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 9 min on 4 workers.

pinned   custom_components/heatpump_optimizer/assistant.py:474 RETURN_DEL -- killed by tests/assistant.py: a refused float is shown as it was given; a refused integer is shown up to 64 bits signed, by its type past that
pinned   custom_components/heatpump_optimizer/assistant.py:597 GUARD_OFF -- killed by tests/assistant.py: brief scalar/enum/source/size-cap guards raise ValueError; flow handles export/review/setup error branches and dynamic stored save cleanly; 
pinned   custom_components/heatpump_optimizer/config_flow.py:446 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:906 GUARD_OFF -- killed by tests/config_flow_steps.py: a holiday above the ceiling is refused, and its section renders expanded with the code on it; a holiday night above day is refused, and its 
pinned   custom_components/heatpump_optimizer/config_flow.py:2312 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:3658 GUARD_OFF -- killed by tests/config_flow_steps.py: an entities save does not probe Tibber and cleared slots stick as None; an identity slot edited here re-derives the unique id (D10-s1-01); a
pinned   custom_components/heatpump_optimizer/config_flow.py:3907 GUARD_OFF -- killed by tests/config_flow_steps.py: the pre-fill page offers the switch, and turning it on stores it; the switch alone, turned to True, is stored; the switch alone, turned to F
pinned   custom_components/heatpump_optimizer/coordinator.py:2927 RETURN_DEL -- killed by tests/debug_collect.py: _forecast_arrays captures raw pre-transform weather and grid_fee on rules/entity, omits grid_fee on none, and accepts 3-tuple _price_series 
pinned   custom_components/heatpump_optimizer/freq_control.py:82 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/freq_control.py:100 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/freq_control.py:113 GUARD_OFF -- killed by tests/config_flow_steps.py: {'compressor_freq_entity': 'number.hz', 'freq_control_mode': 'control'} over {'compressor_modulation': 'on_off'}: refused; {'compressor_freq
pinned   custom_components/heatpump_optimizer/inputs.py:944 RETURN_DEL -- killed by tests/debug_collect.py: _forecast_arrays captures raw pre-transform weather and grid_fee on rules/entity, omits grid_fee on none, and accepts 3-tuple _price_series 
pinned   custom_components/heatpump_optimizer/issues.py:107 RETURN_DEL -- killed by tests/features_actuation.py: D1-s3-80: a notice whose delete failed once is deleted on the next cycle and then left; null: a delete that lands is made once; one that kee
pinned   custom_components/heatpump_optimizer/price_model.py:1000 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/quick_setup.py:188 GUARD_OFF -- killed by tests/config_flow_steps.py: the answers are written as the model's own keys; an entry the quick path configured is suggested its own answers back; buffer no, close: sto
pinned   custom_components/heatpump_optimizer/scenario_offer.py:199 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/services.py:485 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/settings_index.py:174 GUARD_OFF -- killed by tests/typing_ruler.py: errors did not grow; by_code[name-defined] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/settings_index.py:210 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/solve_gate.py:122 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:44 BOOLOP -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:91 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:122 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:132 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:143 BOOLOP -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:148 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:158 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:163 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:208 BOOLOP -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:232 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:251 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:260 CMP_BOUND -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:260 CMP_BOUND -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:271 CMP_BOUND -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:271 CMP_BOUND -- killed by tests/features_inputs.py: null control: the same payloads on the rules' own edges are admitted
pinned   custom_components/heatpump_optimizer/zone_groups.py:300 BOOLOP -- killed by tests/features_inputs.py: null control: the same payloads on the rules' own edges are admitted; a save refuses a circuit around the valve beside a wood tank; null con
OPEN custom_components/heatpump_optimizer/quiet_windows.py:761 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 29 
OPEN custom_components/heatpump_optimizer/services.py:1485 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 

still running: custom_components/heatpump_optimizer/quiet_windows.py:761 GUARD_OFF tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/services.py:1485 GUARD_OFF tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/quiet_windows.py:761 GUARD_OFF tests/config_flow_steps.py for 0 min; custom_components/heatpump_optimizer/services.py:1485 GUARD_OFF tests/features.py for 0 min
VERDICT: INCOMPLETE
