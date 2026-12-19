"""V2 harness for D1-k1-3: production HeatPumpOptimizerCoordinator.async_simulate(steady=True)
on an all-features golden config with an indoor humidity sensor, stub executor (sequential,
no concurrency at all), in-process solve route. Identity what-if = {"power_cap_kw": 1000}.
For each RH step 50 -> X: ask A at RH 50 (live half kept), sensor reports X, ask B (same
quarter-hour, same published plan). Reference R: a fresh coordinator state (held.live_steady
cleared) asked at RH X. Metric: B's monthly_steady_cost_delta vs R's (correct: 0 for an identity).
Usage: PYTHONPATH=tests/hastub:custom_components python3 _v2/D1-k1-3.py
"""
import os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
sys.path.insert(0, os.path.join(os.getcwd(), "custom_components"))
import asyncio
from datetime import timedelta
import golden
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
import heatpump_optimizer.coordinator as C
from heatpump_optimizer import whatif

async def direct(hass, fn, *args):   # the process route's job, run on the (stub) executor
    return await hass.async_add_executor_job(fn, *args)
C._await_process = direct

def make():
    cfg = dict(golden.coordinator_scenarios()["coord_all_features"])
    cfg.update(indoor_humidity_entity="sensor.rh", mold_guard_enabled=True)
    hass = FakeHass()
    coord = C.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    S = dt_util.now().replace(minute=0, second=0, microsecond=0)
    coord._prices = [{"total": round(0.5 + 0.8 * ((h * 7) % 12) / 12.0, 4),
                      "starts_at": (S + timedelta(hours=h)).isoformat(), "level": "NORMAL"} for h in range(48)]
    coord._weather_forecast = [{"datetime": (S + timedelta(hours=h)).isoformat(), "temperature": -8.0 + 4.0 * (h % 24) / 24.0,
                                "wind_speed": 2.0, "precipitation": 0.0, "humidity": 80.0} for h in range(48)]
    coord._solar_radiation_forecast = [0.0] * 48
    hass.states.set("sensor.rh", FakeState("50", last_updated=dt_util.utcnow()))
    now = dt_util.now()
    rec = coord._solve_record(C.plan_step_start(now), coord._forecast_arrays(now))
    coord._optimization_result = C.optimize_in_process(rec.optimizer(), rec.inputs)
    return hass, coord

ID = {"power_cap_kw": 1000.0}
import numpy as np
SEEN = []
_real_oip = C.optimize_in_process
def spy(opt, inputs):
    if inputs.held_start:
        f = inputs.limits.min_temp_floors
        SEEN.append(None if f is None else float(np.max(f)))
    return _real_oip(opt, inputs)
C.optimize_in_process = spy
async def main():
    hass, coord = make()
    print("room", coord._current_state.room_temperature)
    for x in sys.argv[1:] or ("50", "55", "60", "68", "75"):
        hass.states.set("sensor.rh", FakeState("50", last_updated=dt_util.utcnow()))
        whatif.state_for(coord).live_steady = None
        a = await coord.async_simulate(dict(ID), limited=False, steady=True)
        hass.states.set("sensor.rh", FakeState(x, last_updated=dt_util.utcnow()))
        b = await coord.async_simulate(dict(ID), limited=False, steady=True)
        held = whatif.state_for(coord) if hasattr(whatif, "state_for") else None
        if held is not None:
            held.live_steady = None
        r = await coord.async_simulate(dict(ID), limited=False, steady=True)
        print(f"RESULT rh_50_to_{x}: A={a.get('monthly_steady_cost_delta')} B={b.get('monthly_steady_cost_delta')} "
              f"R_fresh={r.get('monthly_steady_cost_delta')} err={b.get('error')} held_floor_max={SEEN}")
        SEEN.clear()
asyncio.run(main())
