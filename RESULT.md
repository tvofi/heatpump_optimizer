# RESULT: pinfast-c-5ea352d5-again

head=5ea352d5243b89cec7eb167b090b9b2e8453c80e
main=459a8346896673f7eb0c73476d1fce1da76ff1b0
shard=1/1
state=partial
written=9
survivors=0

12 site(s): 10 killed, 2 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 54 min on 4 workers.

pinned   custom_components/heatpump_optimizer/config_flow.py:3388 BOOLOP -- killed by tests/config_flow_steps.py: the hot water page's text gets the shortest window from the function the page registers; null control: a page registered without values open
pinned   custom_components/heatpump_optimizer/ledger.py:301 BOOLOP -- killed by tests/features_cycle.py: a price known at capture is what the interval pays, whatever is quoted at settlement
pinned   custom_components/heatpump_optimizer/ledger.py:301 GUARD_OFF -- killed by tests/features_cycle.py: null control: the same interval without a price at capture pays that quote; a price unpublished at capture is read at settlement
pinned   custom_components/heatpump_optimizer/ledger.py:783 GUARD_OFF -- killed by tests/features_plan.py: no load profile value and no cheapest contract
pinned   custom_components/heatpump_optimizer/ledger.py:905 CMP_BOUND -- killed by tests/features_cycle.py: a quarter the sun covers whole buys nothing and books no grid fee; half covered it pays the fee on the other half
pinned   custom_components/heatpump_optimizer/ledger.py:913 GUARD_OFF -- killed by tests/features_cycle.py: an interval still unpriced takes its kWh and no cost
pinned   custom_components/heatpump_optimizer/ledger.py:1047 BOOLOP -- killed by tests/features_plan.py: half covered by the sun, a kWh bought for its price keeps that reason whole; only a solar one is split
pinned   custom_components/heatpump_optimizer/pv.py:130 CMP_BOUND -- killed by tests/features_plan.py: a surplus series ends with its last quarter: the step behind it has none
pinned   custom_components/heatpump_optimizer/pv.py:153 CLAMP_DROP -- killed by tests/features_cycle.py: one hour over surpluses 0, 1, 2, 3 kW books what its four quarters book; a quarter the sun covers whole buys nothing and books no grid fee; 
pinned   custom_components/heatpump_optimizer/scenario_savings.py:598 CMP_BOUND -- killed by tests/features_plan.py: no covered hour and nothing to spread books zero energy without dividing
OPEN custom_components/heatpump_optimizer/pv.py:126 GUARD_OFF -- table's own verdict: killed by tests/features_inputs.py; crash: {'tests/features_inputs.py': "TypeError: 'NoneType' object is not subscriptable", 'tests/features_surface.py': "TypeError: 'NoneType' object is not subscriptable", 'tests/features_plan.py': "TypeError: 'NoneType' object is not subscriptable", 'tests/features_dhw.py': "TypeError: 'NoneType' object is not subscriptable", 'tests/features_model.py': "TypeError: 'NoneType' object is not subscriptable", 'tests/boost_drift_replay.py': "TypeError: 'NoneType' object is not subscriptable", 'tests/features.py': "TypeError: 'NoneType' object is not subscriptable"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 11 
OPEN custom_components/heatpump_optimizer/pv.py:130 CMP_BOUND -- table's own verdict: killed by tests/features_plan.py; crash: {'tests/features_plan.py': 'IndexError AT THE MUTATED LINE, to be read: IndexError: index 2 is out of bounds for axis 0 with size 2'}; time limit: none; cannot judge: ['tests/entities.py']; not run: 14 

still running: custom_components/heatpump_optimizer/pv.py:126 GUARD_OFF tests/finite_boundary.py for 2 min; custom_components/heatpump_optimizer/pv.py:130 CMP_BOUND tests/backtest.py for 1 min; custom_components/heatpump_optimizer/pv.py:126 GUARD_OFF tests/cycle_lane.py for 0 min; custom_components/heatpump_optimizer/pv.py:130 CMP_BOUND tests/features_actuation.py for 0 min
VERDICT: INCOMPLETE
