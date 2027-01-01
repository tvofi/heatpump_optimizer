#!/usr/bin/env python3
"""D6-s1-03, line 326 ('no price is formed until it reads again'): the plan's fee vector with the grid fee entity absent, unavailable, text, or absurd.
Metric: finite steps of 4 per state; control: a good reading. Run from the tree root: PYTHONPATH=tests/hastub python3 $HOME/verify-D6-1/v_fee.py"""
import sys; sys.path[:0]=['tests','custom_components']
from datetime import datetime,timedelta,timezone
from harness import FakeEntry,FakeHass,FakeState
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as C
now=datetime(2026,1,5,tzinfo=timezone.utc); steps=[now+timedelta(minutes=15*i) for i in range(4)]
for name,st in (('absent',{}),('unavailable',{'sensor.fee':FakeState('unavailable')}),('text',{'sensor.fee':FakeState('abc')}),('absurd',{'sensor.fee':FakeState('999')}),('good_0.40',{'sensor.fee':FakeState('0.40')})):
    c=C(FakeHass(st),FakeEntry(data={'tibber_token':'x','weather_entity':'weather.home','grid_fee_mode':'entity','grid_fee_entity':'sensor.fee','grid_fee_fixed':.25}))
    v=[float(x) for x in c._fee_series(steps)]; print(f'RESULT finite_plan_fees_{name}={sum(x==x for x in v)} of 4',v,'published',c._current_grid_fee(now))
