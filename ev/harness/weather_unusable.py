#!/usr/bin/env python3
"""D1-s3 weather_unusable (D1.M6): is a weather reply with no usable temperature/time told as fresh?

Metric: per reply, after one real input read: rows held, published weather_forecast_stale_hours
(None = fresh), WARNING records, and the outdoor temperatures the plan is given (steps, min, max).
Run (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3/weather_unusable.py
Null: `healthy` must be fresh with the reply's own temperatures; `empty` must be stale.
Perturbation (in the harness, fix=1): forecast_reply_problem refuses a reply with fewer than half its
rows carrying a finite temperature -> worst_outdoor_error goes to 0, stale is set, one warning.
Expected: held_then[temp none] fix=0 worst_outdoor_error >= 10 K, warn 0; exact, no wall time.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: linux cloud container, 4 cpu.
"""
import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k,"1")
import asyncio, copy, logging, sys
from datetime import datetime, timedelta, timezone
sys.path[:0]=["tests","custom_components","tests/hastub"]
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import const, coordinator as cm
import numpy as np
T0=datetime(2026,1,15,6,0,tzinfo=timezone.utc); recs=[]
class Cap(logging.Handler):
    def emit(s,r):
        if r.levelno>=30 and "eather" in r.getMessage(): recs.append(r.getMessage()[:110])
logging.getLogger().addHandler(Cap())
def rows(): return [{"datetime":(T0+timedelta(hours=h)).isoformat(),"temperature":-10.0-h/10,"wind_speed":3.0,"precipitation":0.0} for h in range(60)]
def mut(k,v,start=0):
    r=rows()
    for x in r[start:]:
        if v is KeyError: x.pop(k)
        else: x[k]=v
    return r
C={"healthy":rows(),"empty":[],"temp none":mut("temperature",None),"temp missing":mut("temperature",KeyError),"temp str":mut("temperature","abc"),"temp nan":mut("temperature",float("nan")),
   "temp none after row 1":mut("temperature",None,1),"time none":mut("datetime",None),"time garbage":mut("datetime","zz"),"yesterday":[{**x,"datetime":(T0-timedelta(days=5)+timedelta(hours=i)).isoformat()} for i,x in enumerate(rows())]}
async def one(name,fc):
    recs.clear(); hass=FakeHass()
    async def call(d,s,data=None,**k): return {"weather.home":{"forecast":copy.deepcopy(fc)}} if s=="get_forecasts" else {}
    hass.services.async_call=call; dt_util.freeze(T0)
    hass.states.set("sensor.indoor",FakeState("21",last_updated=T0)); hass.states.set("sensor.outdoor",FakeState("-3",last_updated=T0))
    hass.states.set("weather.home",FakeState("cloudy",attributes={"temperature":-3.0,"temperature_unit":"°C","wind_speed_unit":"m/s"},last_updated=T0))
    co=cm.HeatPumpOptimizerCoordinator(hass,FakeEntry(data={const.CONF_INDOOR_TEMP_ENTITY:"sensor.indoor",const.CONF_OUTDOOR_TEMP_ENTITY:"sensor.outdoor",const.CONF_WEATHER_ENTITY:"weather.home"}))
    await co._fetch_weather_forecast(); await co._update_current_state()
    co._price_feed.rows=[{"total":0.5+0.01*h,"starts_at":(T0+timedelta(hours=h)).isoformat(),"level":"NORMAL"} for h in range(42)]
    out=np.asarray(co._forecast_arrays()[1],float); d=co._build_data_dict()
    print(f"RESULT {name}: rows={len(co._weather.rows)} stale_h={d.get('weather_forecast_stale_hours')} warn={len(recs)} outdoor n={len(out)} min={out.min():.2f} max={out.max():.2f}  {recs[:1]}")
async def held(fix):
    """A good forecast is held; the next fetch answers with no temperature. Error against the held one."""
    orig=sys.modules["heatpump_optimizer.weather_feed"].forecast_reply_problem
    if fix:  # the perturbation: refuse a reply in which no row from now on carries a finite temperature
        def refuse(r,now,e):
            from heatpump_optimizer.const import finite_float
            return orig(r,now,e) or (None if sum(finite_float(x.get("temperature")) is not None for x in r)>=len(r)/2 else f"Forecast for {e} carries no temperature")
        sys.modules["heatpump_optimizer.weather_feed"].forecast_reply_problem=refuse
    try:
        for name in ("temp none","temp none after row 1"):
            recs.clear(); hass=FakeHass(); cur=[rows()]
            async def call(d,s,data=None,**k): return {"weather.home":{"forecast":copy.deepcopy(cur[0])}} if s=="get_forecasts" else {}
            hass.services.async_call=call; dt_util.freeze(T0)
            hass.states.set("sensor.indoor",FakeState("21",last_updated=T0)); hass.states.set("sensor.outdoor",FakeState("-10",last_updated=T0))
            hass.states.set("weather.home",FakeState("cloudy",attributes={"temperature":-10.0,"temperature_unit":"°C","wind_speed_unit":"m/s"},last_updated=T0))
            co=cm.HeatPumpOptimizerCoordinator(hass,FakeEntry(data={const.CONF_INDOOR_TEMP_ENTITY:"sensor.indoor",const.CONF_OUTDOOR_TEMP_ENTITY:"sensor.outdoor",const.CONF_WEATHER_ENTITY:"weather.home"}))
            co._price_feed.rows=[{"total":0.5+0.01*h,"starts_at":(T0+timedelta(hours=h)).isoformat(),"level":"NORMAL"} for h in range(42)]
            await co._fetch_weather_forecast(); await co._update_current_state(); good=np.asarray(co._forecast_arrays()[1],float)
            cur[0]=C[name]; await co._fetch_weather_forecast(); bad=np.asarray(co._forecast_arrays()[1],float)
            print(f"RESULT held_then[{name}] fix={int(fix)}: worst_outdoor_error={np.abs(bad-good).max():.2f} K mean={np.abs(bad-good).mean():.2f} K stale={co.weather_stale_hours()} warn={len(recs)}")
    finally: sys.modules["heatpump_optimizer.weather_feed"].forecast_reply_problem=orig
async def plan():
    """Two REAL cycles from one start: a good forecast, then one reply; the plan the second cycle solved."""
    import numpy as np
    for name in ("healthy","temp none"):
        for fix in ((0,) if name=="healthy" else (0,1)):
            orig=sys.modules["heatpump_optimizer.weather_feed"].forecast_reply_problem
            if fix: sys.modules["heatpump_optimizer.weather_feed"].forecast_reply_problem=lambda r,n,e: orig(r,n,e) or (None if any(isinstance(x.get("temperature"),(int,float)) for x in r) else "no temperature")
            try:
                hass=FakeHass(); cur=[rows()]
                async def call(dm,s,data=None,**k): return {"weather.home":{"forecast":copy.deepcopy(cur[0])}} if s=="get_forecasts" else {}
                hass.services.async_call=call
                co=cm.HeatPumpOptimizerCoordinator(hass,FakeEntry(data={const.CONF_INDOOR_TEMP_ENTITY:"sensor.indoor",const.CONF_OUTDOOR_TEMP_ENTITY:"sensor.outdoor",const.CONF_WEATHER_ENTITY:"weather.home"}))
                co._price_feed.rows=[{"total":0.5+0.5*((h%12)/12),"starts_at":(T0+timedelta(hours=h)).isoformat(),"level":"NORMAL"} for h in range(42)]
                async def ok(): pass
                co._fetch_tibber_prices=ok
                for c in (0,1):
                    now=T0+timedelta(minutes=30*c); dt_util.freeze(now)
                    if c: cur[0]=C[name]
                    hass.states.set("sensor.indoor",FakeState("21",last_updated=now)); hass.states.set("sensor.outdoor",FakeState("-10",last_updated=now))
                    hass.states.set("weather.home",FakeState("cloudy",attributes={"temperature":-10.0,"temperature_unit":"°C","wind_speed_unit":"m/s"},last_updated=now))
                    co.data=await co._async_update_data()
                r=co._optimization_result
                print(f"RESULT plan[{name}] fix={fix}: predicted_cost={r.predicted_cost:.2f} baseline_cost={r.baseline_cost:.2f} SEK stale_h={co.data.get('weather_forecast_stale_hours')}")
            finally: sys.modules["heatpump_optimizer.weather_feed"].forecast_reply_problem=orig
async def main():
    if "--plan" in sys.argv: return await plan()
    for k,v in C.items(): await one(k,v)
    await held(False); await held(True)
asyncio.run(main()); print(f"RESULT load1={os.getloadavg()[0]:.2f}")
import time as _t, resource as _r
print(f"RESULT thread_factor={_t.process_time()/max(_t.thread_time(),1e-9):.3f}"); print(f"RESULT swapins={_r.getrusage(_r.RUSAGE_SELF).ru_nswap}")
