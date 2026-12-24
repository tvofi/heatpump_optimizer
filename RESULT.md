# RESULT: pinfast-b-273576b6-gp

head=273576b622c13c81ff725e8229c3f8d6a274b860
main=e418c45ad1fb3ca828f1c48f082181d10790b838
shard=1/1
state=partial
written=0
survivors=0

3 site(s): 0 killed, 3 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 4 min on 4 workers.

OPEN custom_components/heatpump_optimizer/issues.py:100 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 28 
OPEN custom_components/heatpump_optimizer/scenario_offer.py:269 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/scenario_offer.py:371 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 

still running: custom_components/heatpump_optimizer/scenario_offer.py:269 BOOLOP tests/features_surface.py for 0 min; custom_components/heatpump_optimizer/scenario_offer.py:371 BOOLOP tests/features_surface.py for 0 min; custom_components/heatpump_optimizer/issues.py:100 GUARD_OFF tests/guard_pins.py for 0 min; custom_components/heatpump_optimizer/issues.py:100 GUARD_OFF tests/features_actuation.py for 0 min
VERDICT: INCOMPLETE
