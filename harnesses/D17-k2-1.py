"""Lens-2 harness for D17-k2-1 (independent of the finder's).
Promise A (strings.json config.step.user_sensors.data_description.solar_radiation_entity):
  "Expected sun later in the day comes from the Solar irradiance source, not from this sensor."
Promise B (docs/configuration.md:87): "the sensor's reading stands in for the whole horizon only
  when no forecast is available."
Metric: during a full coordinator refresh (_async_update_data, the update a user's HA runs),
  capture SolveInputs.forecast.solar_radiation handed to HeatPumpOptimizer.optimize; count steps
  i>=1 (after the current one) equal to the live sensor reading, and the irradiance the solver
  sees summed over local 22:00-05:00 (kWh/m2). Arms: sensor reading 750 W/m2 at the current wall-clock hour with
  weather forecast fetch returning nothing (no forecast held), and with a forecast that
  has a zero-at-night irradiance column (control), and the sensor reading 0 (control).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, itertools
from datetime import timedelta
sys.path.insert(0, "tests"); sys.path.insert(0, "custom_components")
from harness import FakeHass, FakeEntry, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import const as c
from heatpump_optimizer import optimizer as opt_mod
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
ids = itertools.count()
captured = []
starts = []
# The solve runs in a worker process (optimizer.optimize_in_process), so capture the
# SolveRecord the coordinator builds in-process and hands to it.
_orig = HeatPumpOptimizerCoordinator._solve_record
def spy(self, solve_now, horizon):
    rec = _orig(self, solve_now, horizon)
    starts.append(solve_now)
    captured.append(list(map(float, rec[2].forecast.solar_radiation)) if isinstance(rec, tuple) else list(map(float, rec.inputs.forecast.solar_radiation)))
    return rec
HeatPumpOptimizerCoordinator._solve_record = spy

def arm(reading, forecast):
    captured.clear(); starts.clear()
    hass = FakeHass()
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState("2.0"))
    hass.states.set("sensor.pyrano", FakeState(str(reading)))
    hass.states.set("weather.w", FakeState("cloudy", attributes={"temperature": 2.0}))
    async def svc(domain, service, data=None, **k):
        if service == "get_forecasts" and forecast:
            rows = [{"datetime": (now + timedelta(hours=h)).isoformat(), "temperature": 2.0,
                     "solar_irradiance": 300.0 if 8 <= (now + timedelta(hours=h)).hour < 16 else 0.0}
                    for h in range(0, 48)]
            return {"weather.w": {"forecast": rows}}
        return {}
    hass.services.async_call = svc
    cfg = {c.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", c.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
           c.CONF_WEATHER_ENTITY: "weather.w", c.CONF_SOLAR_RADIATION_ENTITY: "sensor.pyrano"}
    co = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg, entry_id=f"l2k21_{next(ids)}"))
    co._prices = [{"total": 0.5 + 0.3 * ((h % 24) in range(17, 21)), "starts_at": (now + timedelta(hours=h)).isoformat(),
                   "level": "NORMAL"} for h in range(-13, 40)]
    try:
        async def go():
            await co._async_update_data()   # first refresh (light)
            await co._async_update_data()   # a full cycle: reads inputs, fetches weather, solves
            if not captured:
                r = await co.async_run_optimization()
                print("# async_run_optimization ->", r)
        asyncio.run(go())
    except Exception as e:
        print("# refresh raised", type(e).__name__, e)
    if not captured:
        # fall back: horizon the next solve would get
        captured.append(list(map(float, co._forecast_arrays(now).solar_radiation)))
        print("# optimize not reached; used _forecast_arrays")
    s = captured[0]
    start = dt_util.as_local(starts[0]) if starts else now  # the solve's own first step (wall clock)
    later_eq = sum(1 for v in s[1:] if reading > 0 and v == float(reading))
    night = sum(v for i, v in enumerate(s) if not (5 <= (start + timedelta(minutes=15 * i)).hour < 22)) * 0.25 / 1000
    return len(s), later_eq, night, bool(co._weather_forecast)

for name, r, f in (("no_forecast", 750, False), ("ctrl_forecast", 750, True), ("ctrl_dark_sensor", 0, False)):
    n, eq, night, held = arm(r, f)
    print(f"RESULT {name}: later_steps_equal_sensor={eq} of {n-1}; night_irradiance_kWh_m2={night:.2f}; forecast_held={held}")
print("# note: the coordinator plans from the wall clock; forecast rows and the night metric are both keyed from it")
print("RESULT load1=%.2f" % os.getloadavg()[0])
