"""Reviewer's probe: cost_delta and the month's figure of the card's ask that changes nothing, after real cycles: at once, 10 and 20 min later. argv: repo house"""
import asyncio, logging, os, sys
from datetime import timedelta
from unittest import mock
repo, which = sys.argv[1], sys.argv[2]
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[v] = "1"
sys.path[:0] = [f"{repo}/{d}" for d in ("tests", "tests/hastub", "custom_components")]
logging.disable(logging.CRITICAL)
from harness import FakeState
from homeassistant.util import dt as dt_util
from plants import _R9F13_NOW as NOW, _r9f13_make as make
from heatpump_optimizer import coordinator as cm
H = {"plain": {}, "hot water": {"dhw_enabled": True, "dhw_tank_volume": 200.0, "dhw_temp_entity": "sensor.dhw"},
     "fuse": {"fuse_guard_enabled": True, "main_fuse_amperes": 16, "house_power_entity": "sensor.house"}}


async def inline(_h, o, i):
    return cm.optimize_in_process(o, i)


async def off(_h, fn, *a):
    return fn(*a)


async def go():
    dt_util.freeze(NOW)
    hass, _e, c = make(f"n{which}", {**H[which], "optimization_interval": 30})
    for n in range(4):
        at = NOW + timedelta(minutes=30 * n + 2)
        dt_util.freeze(at)
        for e, v, u in (("sensor.indoor", 21.0 - 0.1 * n, "°C"), ("sensor.dhw", 50.0 - n, "°C"), ("sensor.house", 2.0, "kW")):
            hass.states.set(e, FakeState(f"{v:.2f}", unit=u))
        c.data = await c._async_update_data()
        row = []
        for late in (0, 10, 20):
            dt_util.freeze(at + timedelta(minutes=late))
            a = await c.async_simulate({}, limited=False, steady=True)
            row.append((late, a.get("cost_delta"), a.get("monthly_steady_cost_delta")))
        print(f"{which} cycle {n}: plan {c._optimization_result.predicted_cost:.2f} (min later, cost_delta, month) {row}", flush=True)

with mock.patch.object(cm, "_await_optimize", inline), mock.patch.object(cm, "_await_off_loop", off):
    asyncio.run(go())
