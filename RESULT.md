# RESULT: pinfast-b-dbf2bd90-t8

head=dbf2bd908aeb5ab9f3774f41d580150909cf2c86
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
shard=8/12
state=partial
written=13
survivors=0

15 site(s): 13 killed, 2 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 9 min on 4 workers.

pinned   custom_components/heatpump_optimizer/assistant_flow.py:232 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:446 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:3640 RETURN_DEL -- killed by tests/config_flow_steps.py: submitting writes quick_setup.derive's keys onto the entry's options and returns to the menu; the Configure path derives what the initial pa
pinned   custom_components/heatpump_optimizer/freq_control.py:115 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/inputs.py:964 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/scenario_offer.py:643 GUARD_OFF -- killed by tests/features_surface.py: R11-SCEN-COV-3: backfill hourly maps, basis abort guard, task scheduling, and flow acceptance
pinned   custom_components/heatpump_optimizer/services.py:1485 GUARD_OFF -- killed by tests/features_surface.py: D6-s11-09: a reset's undo refused by the unload is not reported as no snapshot; no snapshot still is
pinned   custom_components/heatpump_optimizer/zone_groups.py:124 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:143 BOOLOP -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; null control: the same payloads on the rules' own edges are admitt
pinned   custom_components/heatpump_optimizer/zone_groups.py:185 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:200 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:210 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:234 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule; the matrix refuses a spec's conductance that is not one, without t
OPEN custom_components/heatpump_optimizer/pump_arbiter.py:374 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 27 
OPEN custom_components/heatpump_optimizer/solve_gate.py:248 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 29 

still running: base tests/features.py for 8 min; custom_components/heatpump_optimizer/solve_gate.py:248 GUARD_OFF tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/pump_arbiter.py:374 RETURN_DEL tests/features.py for 0 min; base tests/features_surface.py for 0 min
VERDICT: INCOMPLETE
