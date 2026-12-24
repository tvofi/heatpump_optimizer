# RESULT: pinfast-b-dbf2bd90-t11

head=dbf2bd908aeb5ab9f3774f41d580150909cf2c86
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
shard=11/12
state=partial
written=14
survivors=0

16 site(s): 15 killed, 1 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 33 min on 4 workers.

pinned   custom_components/heatpump_optimizer/config_flow.py:908 GUARD_OFF -- killed by tests/config_flow_steps.py: a stored value out of range is named by label and by the range declared, not widened; options: a refused scenario number is named, its key w
pinned   custom_components/heatpump_optimizer/config_flow.py:2778 GUARD_OFF -- killed by tests/config_flow_steps.py: an entity source without a price sensor is price_entity_required; an entity price source proceeds without a Tibber token; an unreadable pric
pinned   custom_components/heatpump_optimizer/coordinator.py:1644 GUARD_OFF -- killed by tests/features_actuation.py: learners factory reset clears room_source learned coeff/samples, undo restores an unflushed one, and settings reset keeps the store (#4444)
pinned   custom_components/heatpump_optimizer/freq_control.py:100 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/issues.py:102 GUARD_OFF -- killed by tests/features_surface.py: D10-s2-02: a clear drops one entry's hold: the notice stays while another holds it, showing that entry's values, and goes with the last hold
pinned   custom_components/heatpump_optimizer/quick_setup.py:194 GUARD_OFF -- killed by tests/config_flow_steps.py: wood tank no, close: stored, and read back as answered; wood tank no, menu: stored, and read back as answered; wood tank no, a probe alone, 
pinned   custom_components/heatpump_optimizer/settings_index.py:206 GUARD_OFF -- killed by tests/config_flow_steps.py: each of 31 installs: every registry page's index keys equal the keys the driven page renders; each install's text page carries one line per 
pinned   custom_components/heatpump_optimizer/solve_gate.py:122 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:89 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:146 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:168 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:249 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:271 CMP_BOUND -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:271 CMP_BOUND -- killed by tests/features_inputs.py: null control: the same payloads on the rules' own edges are admitted
pinned   custom_components/heatpump_optimizer/zone_groups.py:300 GUARD_OFF -- killed by tests/features_inputs.py: a save refuses a circuit around the valve beside a wood tank; null control: either alone is admitted
OPEN custom_components/heatpump_optimizer/scenario_offer.py:269 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 12 

still running: custom_components/heatpump_optimizer/scenario_offer.py:269 BOOLOP tests/features_model.py for 2 min; custom_components/heatpump_optimizer/scenario_offer.py:269 BOOLOP tests/cycle_lane.py for 2 min; custom_components/heatpump_optimizer/scenario_offer.py:269 BOOLOP tests/finite_boundary.py for 2 min; custom_components/heatpump_optimizer/scenario_offer.py:269 BOOLOP tests/doc_claims.py for 1 min
VERDICT: INCOMPLETE
