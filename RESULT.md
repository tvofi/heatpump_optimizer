# RESULT: pinfast-b-273576b6-gp

head=273576b622c13c81ff725e8229c3f8d6a274b860
main=e418c45ad1fb3ca828f1c48f082181d10790b838
shard=1/1
state=partial
written=1
survivors=0

3 site(s): 1 killed, 2 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 5 min on 4 workers.

pinned   custom_components/heatpump_optimizer/issues.py:100 GUARD_OFF -- killed by tests/features_actuation.py: cooling return, lagged: null control: the select still Cooling, the tick writes nothing and raises the kept-cooling repair; Heating then cle
OPEN custom_components/heatpump_optimizer/scenario_offer.py:269 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/scenario_offer.py:371 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 

still running: custom_components/heatpump_optimizer/scenario_offer.py:269 BOOLOP tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/scenario_offer.py:371 BOOLOP tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/scenario_offer.py:269 BOOLOP tests/config_flow_steps.py for 0 min; custom_components/heatpump_optimizer/scenario_offer.py:371 BOOLOP tests/config_flow_steps.py for 0 min
VERDICT: INCOMPLETE
