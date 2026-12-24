# RESULT: pinfast-b-273576b6-gp

head=273576b622c13c81ff725e8229c3f8d6a274b860
main=e418c45ad1fb3ca828f1c48f082181d10790b838
shard=1/1
state=complete
written=3
survivors=0

3 site(s): 3 killed, 0 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 6 min on 4 workers.

pinned   custom_components/heatpump_optimizer/issues.py:100 GUARD_OFF -- killed by tests/features_actuation.py: cooling return, lagged: null control: the select still Cooling, the tick writes nothing and raises the kept-cooling repair; Heating then cle
pinned   custom_components/heatpump_optimizer/scenario_offer.py:269 BOOLOP -- killed by tests/guard_pins.py: R12-MUTATION scenario_offer switching the scenario on over a stored entity that is gone is refused
pinned   custom_components/heatpump_optimizer/scenario_offer.py:371 BOOLOP -- killed by tests/guard_pins.py: R12-MUTATION scenario_offer an entity scenario with no entity asks for no state; R12-MUTATION scenario_offer a flat scenario does not read t
VERDICT: PASS
