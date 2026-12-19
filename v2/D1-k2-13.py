"""V2 for D1-k2-13: weather entity unavailable at boot, get_forecasts raises HomeAssistantError.
Metric: horizon minimum and count of steps >= 0 C in production _weather_series(...)[0] with the outdoor
thermometer at -15 C, after 1 fetch and after 6 more hourly fetches (weather still unavailable), across arms:
 unavailable (refused), unavailable-but-empty-response (no raise), weather entity absent (state None).
"""
import os, sys, asyncio
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
sys.path.insert(0,"tests")
from datetime import datetime, timedelta, timezone
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.exceptions import HomeAssistantError
from homeassistant.util import dt as dt_util
from heatpump_optimizer import const
from heatpump_optimizer import coordinator as cmod
T0 = datetime(2026,12,2,3,0,tzinfo=timezone.utc)
def run(arm):
    dt_util.freeze(T0); hass=FakeHass()
    def put(t):
        hass.states.set("sensor.indoor", FakeState("20.5", last_updated=t))
        hass.states.set("sensor.outdoor", FakeState("-15.0", last_updated=t, unit="°C"))
    put(T0)
    if arm!="absent": hass.states.set("weather.home", FakeState("unavailable"))
    async def refuse(call): raise HomeAssistantError("Service call requested response data but did not match any entities")
    async def empty(call): return {}
    hass.services.async_register("weather","get_forecasts", empty if arm=="empty" else refuse)
    cfg={const.CONF_INDOOR_TEMP_ENTITY:"sensor.indoor",const.CONF_OUTDOOR_TEMP_ENTITY:"sensor.outdoor",const.CONF_WEATHER_ENTITY:"weather.home"}
    c=cmod.HeatPumpOptimizerCoordinator(hass,FakeEntry(data=cfg))
    out=[]
    for h in range(7):
        t=T0+timedelta(hours=h); dt_util.freeze(t); put(t)
        asyncio.run(c._update_current_state()); asyncio.run(c._fetch_weather_forecast())
        if h in (0,6):
            n=c._ctx._opt_config.n_steps; mid=t.replace(hour=0)
            off=int((t-mid).total_seconds()/60/cmod.PLAN_STEP_MINUTES)
            s=c._weather_series(n,mid,off)[0]
            out.append((min(s), sum(1 for x in s if x>=0.0), n))
    dt_util.freeze(None); return out
for arm in ("refused","empty","absent"):
    r=run(arm)
    print(f"V2 arm={arm} after_1_fetch min={r[0][0]:.2f} steps_ge0C={r[0][1]}/{r[0][2]} | after_7_fetches min={r[1][0]:.2f} steps_ge0C={r[1][1]}/{r[1][2]}")
