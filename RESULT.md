# RESULT: pinfast-b-dbf2bd90-rerun

head=dbf2bd908aeb5ab9f3774f41d580150909cf2c86
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
shard=1/1
state=partial
written=7
survivors=0

11 site(s): 7 killed, 4 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 103 min on 4 workers.

pinned   custom_components/heatpump_optimizer/config_flow.py:451 GUARD_OFF -- killed by tests/config_flow_steps.py: Tibber without a token is tibber_token_required
pinned   custom_components/heatpump_optimizer/config_flow.py:2783 GUARD_OFF -- killed by tests/config_flow_steps.py: a valid first screen offers finish-setup-now; and carries the plant identity as the flow's unique id; the same answers a second time abort a
pinned   custom_components/heatpump_optimizer/config_flow.py:3360 GUARD_OFF -- killed by tests/entities.py: see the driver's own summary
pinned   custom_components/heatpump_optimizer/zone_groups.py:44 BOOLOP -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:95 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:208 BOOLOP -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
pinned   custom_components/heatpump_optimizer/zone_groups.py:284 GUARD_OFF -- killed by tests/features_inputs.py: the reader refuses each payload one step outside a rule, naming the rule
OPEN custom_components/heatpump_optimizer/config_flow.py:906 BOOLOP -- table's own verdict: killed by tests/config_flow_steps.py; crash: {'tests/config_flow_steps.py': "KeyError: 'errors'", 'tests/assistant.py': "KeyError: 'errors'", 'tests/features_surface.py': "KeyError: 'errors'", 'tests/features.py': "KeyError: 'errors'", 'tests/doc_claims.py': "KeyError: 'errors'", 'tests/env_drift.py': "subprocess.CalledProcessError: Command '['/opt/hpo/venv-ci/bin/python3', '$TMP/pinfast-7ibuq681/w3/tests/env_drift.py', '--capture', '$TMP/pinfast-7ibuq681/w3', '$TMP/env_drift_gvd167ui/branch.json', ", 'tests/entities.py': "KeyError: 'errors'"}; time limit: none; cannot judge: none; not run: 5 
OPEN custom_components/heatpump_optimizer/scenario_offer.py:371 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 7 
OPEN custom_components/heatpump_optimizer/settings_index.py:154 BOOLOP -- table's own verdict: killed by tests/config_flow_steps.py; crash: {'tests/config_flow_steps.py': 'TypeError: unsupported format string passed to NoneType.__format__'}; time limit: none; cannot judge: none; not run: 7 
OPEN custom_components/heatpump_optimizer/settings_index.py:174 GUARD_OFF -- table's own verdict: killed by tests/config_flow_steps.py; crash: {'tests/config_flow_steps.py': "NameError: name 'key' is not defined", 'tests/assistant.py': "NameError: name 'key' is not defined", 'tests/features_surface.py': "NameError: name 'key' is not defined", 'tests/features.py': "NameError: name 'key' is not defined", 'tests/entities.py': "NameError: name 'key' is not defined"}; time limit: none; cannot judge: none; not run: 5 

still running: custom_components/heatpump_optimizer/scenario_offer.py:371 BOOLOP tests/entities.py for 30 min; custom_components/heatpump_optimizer/settings_index.py:154 BOOLOP tests/entities.py for 30 min; custom_components/heatpump_optimizer/settings_index.py:174 GUARD_OFF tests/typing_ruler.py for 0 min; custom_components/heatpump_optimizer/config_flow.py:906 BOOLOP tests/typing_ruler.py for 0 min
VERDICT: INCOMPLETE
