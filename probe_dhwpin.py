"""Reviewer's probe: a cap's monthly figure with and without a hand-set hot-water plan. argv: repo"""
import asyncio, logging, os, sys
from datetime import timedelta
from unittest import mock
repo = sys.argv[1]
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[v] = "1"
sys.path[:0] = [f"{repo}/{d}" for d in ("tests", "tests/hastub", "custom_components")]
logging.disable(logging.CRITICAL)
from homeassistant.util import dt as dt_util
from plants import _R9F13_NOW as NOW, _r9f13_make as make
from heatpump_optimizer import coordinator as cm, manual_plan, whatif


async def inline(_h, o, i):
    return cm.optimize_in_process(o, i)


async def off(_h, fn, *a):
    return fn(*a)


async def go(c):
    r = c._solve_record(cm.plan_step_start(NOW), c._forecast_arrays(NOW))
    plan = cm.optimize_in_process(cm.HeatPumpOptimizer(cm.ThermalModel(r.params), r.config), r.inputs)
    with mock.patch.object(cm, "_await_optimize", inline), mock.patch.object(cm, "_await_off_loop", off), \
            mock.patch.object(cm.HeatPumpOptimizerCoordinator, "_optimization_result", property(lambda _c: plan)):
        a = await c.async_simulate({"power_cap_kw": 3.0}, limited=False, steady=True)
    return round(plan.predicted_cost, 2), a["cost_delta"], a[whatif.STEADY_KEY], r.inputs.limits.dhw_pins is not None

for pinned in (False, True):
    dt_util.freeze(NOW)
    c = make(f"p{pinned}", {"dhw_enabled": True, "dhw_tank_volume": 200.0})[2]
    if pinned:
        s = {"start": (NOW + timedelta(hours=9)).isoformat(), "end": (NOW + timedelta(hours=12)).isoformat()}
        c._manual_override = manual_plan.build_override(dhw_slots=[s], space_slots=None, expires_at=NOW + timedelta(hours=20), now=NOW)
    print("hot-water plan" if pinned else "none", "(plan, cost_delta, month, pinned) =", asyncio.run(go(c)))
