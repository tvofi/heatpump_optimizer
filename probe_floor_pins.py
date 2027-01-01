"""Reviewer's probe: an asked floor against a house configured with it; a cap's answer with a manual plan. argv: repo arm"""
import sys, asyncio, logging, contextlib, os, itertools
repo, arm = sys.argv[1:3]
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[v] = "1"
sys.path[:0] = [f"{repo}/{d}" for d in ("tests", "tests/hastub", "custom_components")]
logging.disable(logging.CRITICAL)
from datetime import timedelta
from unittest import mock
import numpy as np
from homeassistant.util import dt as dt_util
from plants import _R9F13_NOW as NOW, _r9f13_make as make
from heatpump_optimizer import coordinator as cm, manual_plan

C = cm.HeatPumpOptimizerCoordinator
NEW = hasattr(C, "_simulate_against")
dt_util.freeze(NOW)


def solving(job, plan):
    s = contextlib.ExitStack()
    s.enter_context(mock.patch.object(cm, "_await_optimize", job))
    s.enter_context(mock.patch.object(C, "_optimization_result", property(lambda _c: plan)))
    return s


def rec(c):
    return c._solve_record(cm.plan_step_start(NOW), c._forecast_arrays(NOW))


def eco(c): c._mode = cm.MODE_ECONOMY
def win(c): c._learned.vent_cusum.tripped = True


if arm == "floor":
    for conf, ask, modes in itertools.product((16.0, 17.0, 18.0, 20.0), (17.0, 19.0, 20.0), ((eco,), (win,), (eco, win))):
        tag = "+".join(m.__name__ for m in modes)
        got = []
        for base in (conf, ask):
            c = make(f"f{conf}{ask}{tag}{base}", {"min_temperature": base, "open_window_relax_enabled": True})[2]
            for m in modes:
                m(c)
            jobs = []

            async def keep(_h, o, i):
                jobs.append(o.config)
                raise RuntimeError

            async def go(asked):
                r = rec(c)
                if not asked:
                    return r.config.min_temp
                with solving(keep, object()):
                    await c.async_simulate({"min_temp": ask}, limited=False)
                return jobs[0].min_temp
            got.append(asyncio.run(go(len(got) == 0)))
        print(f"{tag} configured {conf} ask {ask}: what-if floor {got[0]}; configured so {got[1]} {'DIFF' if abs(got[0]-got[1]) > 1e-9 else ''}", flush=True)
else:
    async def solve(_h, o, i):
        return cm.optimize_in_process(o, i)

    async def later(_h, f, *a):
        return f(*a)

    def pin(slots, hours):
        def f(c):
            c._manual_override = manual_plan.build_override(
                dhw_slots=None, space_slots=[{"start": (NOW + timedelta(hours=a)).isoformat(), "end": (NOW + timedelta(hours=b)).isoformat()} for a, b in slots],
                expires_at=NOW + timedelta(hours=hours), now=NOW)
        return f

    def heat(c):
        c._external_heat_forecast = lambda n: np.r_[np.full(8, 3.0), np.zeros(n - 8)]

    async def go(c, cap):
        r = rec(c)
        plan = cm.optimize_in_process(cm.HeatPumpOptimizer(cm.ThermalModel(r.params), r.config), r.inputs)
        with solving(solve, plan), mock.patch.object(cm, "_await_off_loop", later):
            kw = dict(base=r, steady=True)
            return await (c._simulate_against({"power_cap_kw": cap}, **kw) if NEW else c.async_simulate({"power_cap_kw": cap}, limited=False, **kw))

    for cap in (3.0, 2.0):
        for name, st in {"none": None, "off 12h": pin([], 12), "on 2-5": pin([(2, 5)], 12), "on 0-20": pin([(0, 20)], 20), "stove": heat}.items():
            c = make(f"p{name}{cap}", {})[2]
            if st is not None:
                st(c)
            a = asyncio.run(go(c, cap))
            print(cap, name, {k: a.get(k) for k in ("error", "baseline_cost", "cost_delta", "monthly_steady_cost_delta", "power_cap_breach_c",
                                                   "baseline_min_room_temperature", "min_room_temperature", "projected_peak_kw")}, flush=True)
