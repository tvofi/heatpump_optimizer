# RESULT: pinfast-b-c40a9ce5-a5

head=c40a9ce5799baf6e26dbd117a20d75baee85b29c
main=6f2a57ea021bb4e11cbdec687351f96efcf7078d
shard=5/5
state=partial
written=33
survivors=0

37 site(s): 34 killed, 3 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 11 min on 4 workers.

pinned   custom_components/heatpump_optimizer/assistant.py:472 CMP_BOUND -- killed by tests/assistant.py: a refused integer is shown up to 64 bits signed, by its type past that
pinned   custom_components/heatpump_optimizer/config_flow.py:451 GUARD_OFF -- killed by tests/config_flow_steps.py: Tibber without a token is tibber_token_required
pinned   custom_components/heatpump_optimizer/config_flow.py:2442 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:2783 GUARD_OFF -- killed by tests/config_flow_steps.py: a valid first screen offers finish-setup-now; and carries the plant identity as the flow's unique id; the same answers a second time abort a
pinned   custom_components/heatpump_optimizer/config_flow.py:3640 RETURN_DEL -- killed by tests/config_flow_steps.py: submitting writes quick_setup.derive's keys onto the entry's options and returns to the menu; the Configure path derives what the initial pa
pinned   custom_components/heatpump_optimizer/config_flow.py:3697 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/coordinator.py:1644 GUARD_OFF -- killed by tests/features_actuation.py: learners factory reset clears room_source learned coeff/samples, undo restores an unflushed one, and settings reset keeps the store (#4444)
pinned   custom_components/heatpump_optimizer/entry_config.py:123 GUARD_OFF -- killed by tests/features_inputs.py: a stored list the reader refuses reads as no groups; the parse is silent and setup logs the reason once; the entry's own setup names refused
pinned   custom_components/heatpump_optimizer/freq_control.py:95 BOOLOP -- killed by tests/features_actuation.py: frequency control on a compressor declared on/off writes nothing and reads as observe; null controls, undeclared and modulating are written;
pinned   custom_components/heatpump_optimizer/freq_control.py:125 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/inputs.py:961 GUARD_OFF -- killed by tests/config_flow_steps.py: five saved top pages accumulate on the entry, not replace each other; clearing grid_fee_entity sticks once the manager validates the post; t
pinned   custom_components/heatpump_optimizer/number_restore.py:76 BOOLOP -- killed by tests/features_actuation.py: the first cycle on an on/off compressor writes back the frequency an earlier release held; null control, a modulating one's cycle restores n
pinned   custom_components/heatpump_optimizer/quick_setup.py:192 GUARD_OFF -- killed by tests/config_flow_steps.py: the answers are written as the model's own keys; wood tank yes, no probe, close: stored, and read back as answered; wood tank yes, no probe,
pinned   custom_components/heatpump_optimizer/quiet_windows.py:784 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/services.py:1069 GUARD_OFF -- killed by tests/config_flow_steps.py: assign_entity switch.c on every entry: assign_entity_duplicate
pinned   custom_components/heatpump_optimizer/settings_index.py:156 GUARD_OFF -- killed by tests/config_flow_steps.py: a range is written as both ends, one end, options, or not at all
pinned   custom_components/heatpump_optimizer/settings_index.py:206 GUARD_OFF -- killed by tests/config_flow_steps.py: each of 31 installs: every registry page's index keys equal the keys the driven page renders; each install's text page carries one line per 
pinned   custom_components/heatpump_optimizer/solve_gate.py:251 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:30 CONST -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; the most groups is the most room thermometers
pinned   custom_components/heatpump_optimizer/zone_groups.py:101 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:122 CMP_BOUND -- killed by tests/features_inputs.py: null control: the same payloads on the rules' own edges are admitted
pinned   custom_components/heatpump_optimizer/zone_groups.py:122 CMP_BOUND -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:124 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:146 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:153 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:172 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:181 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:195 RETURN_DEL -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; a group stored with every field is written back as it was stored, 
pinned   custom_components/heatpump_optimizer/zone_groups.py:212 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:230 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:246 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:275 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:304 GUARD_OFF -- killed by tests/features_inputs.py: a save refuses a room that is no configured thermometer, naming it
pinned   custom_components/heatpump_optimizer/zone_groups.py:336 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/issues.py:96 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 27 
OPEN custom_components/heatpump_optimizer/scenario_offer.py:643 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/services.py:984 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 

still running: custom_components/heatpump_optimizer/issues.py:96 GUARD_OFF tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/scenario_offer.py:643 GUARD_OFF tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/services.py:984 BOOLOP tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/issues.py:96 GUARD_OFF tests/features_actuation.py for 0 min
VERDICT: INCOMPLETE
