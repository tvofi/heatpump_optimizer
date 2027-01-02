"""Reviewer's probe: the weekly fuse verdict (20 to 16 A) of a cold house, by what the day holds. argv: repo"""
import asyncio, logging, os, sys
from datetime import timedelta
from unittest import mock
repo = sys.argv[1]
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[v] = "1"
sys.path[:0] = [f"{repo}/{d}" for d in ("tests", "tests/hastub", "custom_components")]
logging.disable(logging.CRITICAL)
import numpy as np
from homeassistant.util import dt as dt_util
from plants import _R9F13_NOW as NOW, _r9f13_make as make
from heatpump_optimizer import coordinator as cm, fuse_advisor as fa, manual_plan, solve_gate, whatif
C = cm.HeatPumpOptimizerCoordinator


def off_all_day(c):
    s = {"start": (NOW + timedelta(hours=19)).isoformat(), "end": (NOW + timedelta(hours=20)).isoformat()}
    c._manual_override = manual_plan.build_override(dhw_slots=None, space_slots=[s], expires_at=NOW + timedelta(hours=21), now=NOW)


STATES = {"quiet": None, "manual plan off 20 h": off_all_day,           "fire 2 kW": lambda c: setattr(c, "_external_heat_forecast", lambda n: np.full(n, 2.0))}


async def inline(_h, o, i, *_a):
    return cm.optimize_in_process(o, i)


async def off(_h, fn, *a):
    return fn(*a)


async def go(c):
    r = c._solve_record(cm.plan_step_start(NOW), c._forecast_arrays(NOW))
    plan = cm.optimize_in_process(cm.HeatPumpOptimizer(cm.ThermalModel(r.params), r.config), r.inputs)
    with mock.patch.object(cm, "_await_optimize", inline), mock.patch.object(cm, "_await_off_loop", off), mock.patch.object(C, "_optimization_result", property(lambda _c: plan)):
        kw = 16 * 230 / 1000.0
        ask = {"power_cap_kw": kw}
        a = await (c._simulate_against(ask, base=r, steady=True, lasting=True) if hasattr(c, "_simulate_against") else c.async_simulate(ask, limited=False, base=r, steady=True))
    v = fa.fuse_advice(a, "2026-01", 20, 16, kw, whatif.STEADY_KEY)
    return v["feasible"], v["comfort_shortfall_c"], v["cost_delta_sek_month"], a["baseline_min_room_temperature"], a["min_room_temperature"], a.get("power_cap_breach_c")

for name, st in STATES.items():
    dt_util.freeze(NOW)
    c = make(f"f{name}", {"fuse_guard_enabled": True, "main_fuse_amperes": 20, "main_fuse_phases": 1, "heat_pump_max_power": 6.0})[2]
    c._weather_forecast = [{**w, "temperature": -22.0} for w in c._weather_forecast]
    c._measured_house_power = 0.0
    if st:
        st(c)
    print(f"{name}: feasible, short, month, plan coldest, asked coldest, breach = {asyncio.run(go(c))}", flush=True)
