"""Reviewer's probe: the card's ask that restates a configured figure, in each mode; the field it moves and its cost_delta. argv: repo"""
import sys, asyncio, logging, os
repo = sys.argv[1]
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[v] = "1"
sys.path[:0] = [f"{repo}/{d}" for d in ("tests", "tests/hastub", "custom_components")]
logging.disable(logging.CRITICAL)
from datetime import timedelta
from unittest import mock
from homeassistant.util import dt as dt_util
from plants import _R9F13_NOW as NOW, _r9f13_make as make
from heatpump_optimizer import coordinator as cm
from heatpump_optimizer.away import AwayState
C = cm.HeatPumpOptimizerCoordinator
dt_util.freeze(NOW)


def away(hours):
    return lambda c: setattr(c, "_away_state", AwayState(
        active=True, setback_temperature=16.0, target_temperature=16.0, hours_until_return=hours,
        return_time=None if hours is None else NOW + timedelta(hours=hours)))


MODES = {"home": None, "economy": lambda c: setattr(c, "_mode", cm.MODE_ECONOMY), "away, no return": away(None), "away, back in 6 h": away(6.0)}


async def go(c, key):
    jobs = []

    async def solve(_h, o, i):
        jobs.append(o.config)
        return cm.optimize_in_process(o, i)
    r = c._solve_record(cm.plan_step_start(NOW), c._forecast_arrays(NOW))
    plan = cm.optimize_in_process(cm.HeatPumpOptimizer(cm.ThermalModel(r.params), r.config), r.inputs)
    opt = cm._ctx_of(c)._opt_config
    with mock.patch.object(cm, "_await_optimize", solve), mock.patch.object(C, "_optimization_result", property(lambda _c: plan)):
        a = await c.async_simulate({key: getattr(opt, key)}, limited=False)
    return getattr(r.config, key), getattr(jobs[0], key), a.get("cost_delta"), a.get("baseline_cost")


for name, st in MODES.items():
    for key in ("min_temp", "comfort_temp_day", "target_temp"):
        c = make(f"r{name}{key}", {})[2]
        if st is not None:
            st(c)
        got = asyncio.run(go(c, key))
        print(f"{name}: restates {key}: plan {got[0]} ask {got[1]} cost_delta {got[2]} of {got[3]}", flush=True)
