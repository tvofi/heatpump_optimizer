#!/usr/bin/env python3
"""The hot-water set-point repair over every domain its slot offers, in both units (D12.M3, D12.M5; C5).

Metric: offered entities the Fix button clears the issue for without the configured temperature landing (60 degC).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3/repairs_probe.py
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Exact. Hooks repairs:async_create_fix_flow.
Perturbation: the two entities the slot does not offer (select, sensor) are the arm where nothing is written.
"""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v,"1")
import sys, asyncio
sys.path[:0]=["tests","custom_components"]
from harness import FakeHass, FakeEntry, FakeState
from heatpump_optimizer import const, issues, repairs, setpoint_check as sc
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as C
base={"tibber_token":"x","weather_entity":"weather.home","indoor_temp_entity":"sensor.indoor","outdoor_temp_entity":"sensor.outdoor","dhw_tank_volume":200.0,"dhw_enabled":True}
S={"sensor.indoor":FakeState("21",unit="°C"),"sensor.outdoor":FakeState("-3",unit="°C")}
cases={
 "number.sp":FakeState("40",unit="°C",attributes={"min":30,"max":65,"step":1}),
 "input_number.sp":FakeState("40",unit="°C",attributes={"min":30,"max":65,"step":0.5}),
 "number.spf":FakeState("104",unit="°F",attributes={"min":86,"max":149,"step":1}),
 "water_heater.sp":FakeState("eco",attributes={"temperature":40.0,"min_temp":30,"max_temp":65,"target_temp_step":1}),
 "climate.sp":FakeState("heat",attributes={"temperature":40.0,"min_temp":30,"max_temp":65,"target_temp_step":1}),
 "select.sp":FakeState("40"),"sensor.sp":FakeState("40",unit="°C"),
}
tot=[0,0]
for e,st in cases.items():
    h=FakeHass({**S,e:st}); c=C(h,FakeEntry(data={**base,"dhw_setpoint_entity":e}))
    asyncio.run(c._update_current_state())
    sc.evaluate(c)
    ids=[x[1] for x in h.issues]; print(e,"issues:",ids)
    for _d,name,rec in [x for x in h.issues if "below_disinfection" in x[1]]:
        data=rec.get("data")
        fl=asyncio.run(repairs.async_create_fix_flow(h,name,data)); fl.hass=h; fl.data=data; fl.issue_id=name
        n=len(h.services.calls)
        asyncio.run(fl.async_step_confirm({}))
        _w=[list(x[2].values())[1] for x in h.services.calls[n:]]; _ok=bool(_w) and _w[0] in (60,140); tot[e.split('.')[0] in ('select','sensor')]+=not _ok
        print("   fixable",rec["is_fixable"],"flow",type(fl).__name__,"calls",h.services.calls[n:],"left",[x[1] for x in h.issues])
print("RESULT offered_not_landed=%d count\nRESULT not_offered_not_landed=%d count"%tuple(tot))
