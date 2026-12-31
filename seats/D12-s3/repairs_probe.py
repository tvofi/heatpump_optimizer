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
        print("   fixable",rec["is_fixable"],"flow",type(fl).__name__,"calls",h.services.calls[n:],"left",[x[1] for x in h.issues])
