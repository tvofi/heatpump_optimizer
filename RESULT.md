# RESULT: pinfast-b-c40a9ce5-a1

head=c40a9ce5799baf6e26dbd117a20d75baee85b29c
main=6f2a57ea021bb4e11cbdec687351f96efcf7078d
shard=1/5
state=partial
written=35
survivors=0

37 site(s): 35 killed, 2 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 11 min on 4 workers.

pinned   custom_components/heatpump_optimizer/assistant.py:472 GUARD_OFF -- killed by tests/assistant.py: each of 228 hostile key and value pairs is one answer, its refusal a value the service can send; a container is shown by its type whichever 
pinned   custom_components/heatpump_optimizer/assistant.py:641 GUARD_OFF -- killed by tests/assistant.py: brief scalar/enum/source/size-cap guards raise ValueError
pinned   custom_components/heatpump_optimizer/config_flow.py:454 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:459 RETURN_DEL -- killed by tests/config_flow_steps.py: an untouched stored price sensor satisfies the entity source and is kept; price_entity: one already in force that is down does not block its
pinned   custom_components/heatpump_optimizer/config_flow.py:906 BOOLOP -- killed by tests/typing_ruler.py: errors did not grow; by_code[arg-type] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:2778 GUARD_OFF -- killed by tests/config_flow_steps.py: an entity source without a price sensor is price_entity_required; an entity price source proceeds without a Tibber token; an unreadable pric
pinned   custom_components/heatpump_optimizer/config_flow.py:3907 BOOLOP -- killed by tests/config_flow_steps.py: no Modbus entities, no suggestions: refused on the first form, nothing written (D4-s2-02); and a typed prefix that found nothing is not writ
pinned   custom_components/heatpump_optimizer/coordinator.py:1650 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/freq_control.py:82 BOOLOP -- killed by tests/features_actuation.py: frequency control on a compressor declared on/off writes nothing and reads as observe; null controls, undeclared and modulating are written;
pinned   custom_components/heatpump_optimizer/freq_control.py:95 GUARD_OFF -- killed by tests/features_actuation.py: the frequency rules answer with a stage and with an empty refusal: nothing to observe, a sensor alone observes under control, a stood-down c
pinned   custom_components/heatpump_optimizer/freq_control.py:111 GUARD_OFF -- killed by tests/config_flow_steps.py: control without a frequency number entity is refused on the mode field (#1067); {'freq_control_mode': 'control'} over {'compressor_modulatio
pinned   custom_components/heatpump_optimizer/inputs.py:964 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/issues.py:108 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/number_restore.py:76 GUARD_OFF -- killed by tests/features_actuation.py: the first cycle on an on/off compressor writes back the frequency an earlier release held; null control, a modulating one's cycle restores n
pinned   custom_components/heatpump_optimizer/quick_setup.py:194 GUARD_OFF -- killed by tests/config_flow_steps.py: wood tank no, close: stored, and read back as answered; wood tank no, menu: stored, and read back as answered; wood tank no, a probe alone, 
pinned   custom_components/heatpump_optimizer/quiet_windows.py:761 BOOLOP -- killed by tests/manual_plan.py: a service call whose off window overlaps hot water is refused
pinned   custom_components/heatpump_optimizer/scenario_offer.py:371 BOOLOP -- killed by tests/guard_pins.py: R12-MUTATION scenario_offer an entity scenario with no entity asks for no state; R12-MUTATION scenario_offer a flat scenario does not read t
pinned   custom_components/heatpump_optimizer/settings_index.py:160 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/settings_index.py:208 GUARD_OFF -- killed by tests/assistant.py: null control 4: dropping DHW, wood, PV, or zone shrinks catalog; buffer registry-copy controls kill unmark and shape guard separately; zone 
pinned   custom_components/heatpump_optimizer/solve_gate.py:242 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:89 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:103 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:120 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:128 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:143 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:146 BOOLOP -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:155 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:160 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:185 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:200 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:234 CMP_BOUND -- killed by tests/features_inputs.py: null control: the same payloads on the rules' own edges are admitted; the matrix refuses a spec's conductance that is not one, without the r
pinned   custom_components/heatpump_optimizer/zone_groups.py:241 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:260 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:287 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:306 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/services.py:983 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 
OPEN custom_components/heatpump_optimizer/services.py:1046 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 22 

still running: custom_components/heatpump_optimizer/services.py:983 GUARD_OFF tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/services.py:1046 GUARD_OFF tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/services.py:983 GUARD_OFF tests/config_flow_steps.py for 1 min; custom_components/heatpump_optimizer/services.py:1046 GUARD_OFF tests/config_flow_steps.py for 0 min
VERDICT: INCOMPLETE
