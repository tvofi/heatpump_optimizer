"""Same coordinator, same instant, empty ask: the live record's SolveInputs beside the what-if's."""
import asyncio, sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import numpy as np
from heatpump_optimizer import manual_plan as M, whatif

CASES = {
  "plain": ({}, None, False),
  "fuse guard 16A 1ph": ({"fuse_guard_enabled": True, "main_fuse_amperes": 16, "main_fuse_phases": 1, "heat_pump_max_power": 6.0}, None, False),
  "manual pins": ({}, None, True),
  "away return 20h": ({}, AwayState(active=True, target_temperature=16.0, return_time=T0 + timedelta(hours=20), hours_until_return=20.0), False),
  "capacity curve": ({"capacity_curve_enabled": True}, None, False),
  "free heat": ({}, None, False),
  "fuse card": ({"fuse_guard_enabled": True, "main_fuse_amperes": 16, "main_fuse_phases": 1, "heat_pump_max_power": 6.0}, None, False),
}

async def run(name):
    more, away, pins = CASES[name]
    c = house(away, more, room=19.0, out=-10.0)
    if pins:
        c._manual_override = M.build_override(dhw_slots=[], space_slots=[{"start": T0.isoformat(), "end": (T0 + timedelta(hours=6)).isoformat(), "on": False}],
                                              expires_at=T0 + timedelta(hours=20), now=T0)
    if name == "capacity curve":
        c._learned.capacity_envelope = {-4: [4.0, 100]}
    if name == "free heat":
        st = c._external_heat.state
        st.active, st.free_heat_kw = True, 4.0
        type(c._external_heat).suppressing = property(lambda self: True)
    rec, res = live(c)
    c._optimization_result = res
    handed = []
    real = C._await_optimize
    async def keep(hass, opt, inputs):
        handed.append((inputs, await real(hass, opt, inputs))); return handed[-1][1]
    with mock.patch.object(C, "_await_optimize", keep):
        ans = await c.async_simulate({"comfort_weight": c._ctx._opt_config.comfort_weight}, limited=name.endswith("card"))
    wi, sim = handed[0]
    print(f"--- {name}: err={ans.get('error')}")
    for f in type(wi.limits).__dataclass_fields__:
        a, b = getattr(rec.inputs.limits, f), getattr(wi.limits, f)
        same = (a is None and b is None) or (a is not None and b is not None and np.shape(a) == np.shape(b) and str(np.asarray(a).tolist()) == str(np.asarray(b).tolist()))
        if not same:
            print(f"   limits.{f}: live={None if a is None else np.unique(np.asarray(a))[:4]} whatif={None if b is None else np.unique(np.asarray(b))[:4]}")
    for f in ("external_heat_kw", "room_heat_kw", "source_cost"):
        a, b = getattr(rec.inputs.forecast, f, None), getattr(wi.forecast, f, None)
        if str(a) != str(b): print(f"   forecast.{f} differs")
    p = lambda r: (round(float(np.max(r.power_schedule)), 2), round(float(np.sum(r.power_schedule[:24])) * 0.25, 2))
    print(f"   max kW / first-6h space kWh: live={p(res)} noop-whatif={p(sim)}")
    print(f"   baseline_cost={ans.get('baseline_cost')} simulated={ans.get('simulated_cost')} delta={ans.get('cost_delta')} monthly={ans.get('monthly_cost_delta')} peak={ans.get('projected_peak_kw')}")
    return abs(ans.get("cost_delta") or 0.0) > 0.05  # an ask that changes nothing moved the money

# "control" runs the plain house alone and exits 0; a case name runs that case.
names = ["plain"] if sys.argv[1:] == ["control"] else (sys.argv[1:] or list(CASES))
sys.exit(int(any([asyncio.run(run(n)) for n in names])))
