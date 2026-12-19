"""V2 for D1-k2-12: pyranometer lost at 13:00 (reading 650), no Open-Meteo, no weather entity.
Metrics (production symbols): over 36 h hourly cycles, (a) hours where SolarIrradianceSensor.native_value
(built on a coordinator stub with production _build_data_dict payload) is 650 while the clock is 18:00-06:00 UTC;
(b) number of the solve horizon's irradiance steps (_weather_series(...)[3], no forecast held) equal to 650 at 00:00.
"""
import os, sys, asyncio
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
sys.path.insert(0,"tests")
from datetime import datetime, timedelta, timezone
from harness import FakeEntry, FakeHass, FakeState, FakeCoordinator
from homeassistant.util import dt as dt_util
from heatpump_optimizer import const, sensor
from heatpump_optimizer import coordinator as cmod
T0 = datetime(2026,1,15,13,0,tzinfo=timezone.utc)
def run(mode):
    dt_util.freeze(T0); hass = FakeHass()
    def put(t, sun):
        hass.states.set("sensor.indoor", FakeState("21.0", last_updated=t))
        hass.states.set("sensor.outdoor", FakeState("-5.0", last_updated=t))
        if sun is not None: hass.states.set("sensor.sun", FakeState(sun, last_updated=t, unit="W/m²"))
    put(T0,"650")
    cfg={const.CONF_INDOOR_TEMP_ENTITY:"sensor.indoor",const.CONF_OUTDOOR_TEMP_ENTITY:"sensor.outdoor",const.CONF_SOLAR_RADIATION_ENTITY:"sensor.sun"}
    coord=cmod.HeatPumpOptimizerCoordinator(hass,FakeEntry(data=cfg))
    asyncio.run(coord._update_current_state())
    night_held=0; horizon_650=None
    for h in range(1,37):
        t=T0+timedelta(hours=h); dt_util.freeze(t)
        put(t, {"unavailable":"unavailable","silent":None,"dark":("0" if (t.hour>=17 or t.hour<7) else "300")}[mode])
        asyncio.run(coord._update_current_state())
        val = sensor.SolarIrradianceSensor(FakeCoordinator(coord._build_data_dict()), FakeEntry(data=cfg)).native_value
        if (t.hour>=18 or t.hour<6) and val==650.0: night_held+=1
        if t.hour==0 and horizon_650 is None:
            n=coord._ctx._opt_config.n_steps
            mid=t.replace(hour=0); series=coord._weather_series(n,mid,0)[3]
            horizon_650=(sum(1 for x in series if x==650.0), n)
    dt_util.freeze(None)
    return night_held, horizon_650
for m in ("unavailable","silent","dark"):
    nh, hz = run(m)
    print(f"V2 mode={m} night_hours_published_650={nh} of 24 horizon_steps_at_650_at_midnight={hz[0]} of {hz[1]}")
