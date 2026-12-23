"""Reviewer's probe (#4857): the raw tank-minimum comparisons left beside the two the PR corrects.
Metric: tank_reason / boost._dhw_floor at a combi store between the tap minimum and the store
temperature that delivers it. Null: the separate tank at the same reading; and a store under both."""
import sys; sys.path[:0]=["tests","custom_components"]
from types import SimpleNamespace as N
from unittest import mock
from datetime import datetime, timezone
import dataclasses
from heatpump_optimizer import supply_hold, boost
from heatpump_optimizer.thermal_model import DhwStore
f={x.name for x in dataclasses.fields(DhwStore)}; print("fields",sorted(f))
def store(combi):
    s=mock.Mock(spec=DhwStore); s.combi=combi; s.inlet_c=10.0; s.effectiveness=0.8
    s.store_temp_for_tap=lambda t: DhwStore.store_temp_for_tap(s,t); return s
for combi in (True,False):
    for t in (47.0,60.0,40.0):
        p=N(dhw_enabled=True,dhw_min_temp=45.0,dhw_store=store(combi)); st=N(dhw_temperature=t)
        inp=N(disinfecting=False,params=p,state=st)
        with mock.patch.object(boost,"_due_inside_horizon",return_value=False), mock.patch.object(boost,"_window_open",return_value=True):
            try: b=boost._dhw_floor(N(),N(params=p,state=st,disinfecting=False),datetime(2026,1,1,tzinfo=timezone.utc))
            except Exception as e: b=repr(e)
        need=p.dhw_store.store_temp_for_tap(45.0)
        print(f"RESULT combi={combi} store={t} needs={need:.2f} below={t<need} tank_reason={supply_hold.tank_reason(inp)} boost_floor={b}")
