"""Card what-if (as services.simulate_plan calls it) on a fuse-guarded house. exit 1: what-if plans above the fuse."""
import asyncio, sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import numpy as np

async def run(guard):
    more = {"main_fuse_amperes": 16, "main_fuse_phases": 1, "heat_pump_max_power": 6.0, "fuse_guard_enabled": guard}
    c = house(None, more, room=19.0, out=-15.0, rh="30")
    rec, res = live(c)
    c._optimization_result = res
    handed = []
    real = C._await_optimize
    async def keep(hass, opt, inputs):
        handed.append(inputs); return await real(hass, opt, inputs)
    with mock.patch.object(C, "_await_optimize", keep):
        w = c._ctx._opt_config.comfort_weight
        ans = await c.async_simulate({"comfort_weight": w}, steady=True)
    cap = lambda i: None if i.limits.power_caps_extra is None else round(float(np.min(i.limits.power_caps_extra)), 2)
    print(f"fuse_guard={guard}: caps live={cap(rec.inputs)} whatif={cap(handed[0])}")
    for k in ("baseline_cost", "simulated_cost", "cost_delta", "monthly_cost_delta", "monthly_steady_cost_delta", "projected_peak_kw", "baseline_min_room_temperature", "min_room_temperature"):
        print(f"   {k}={ans.get(k)}")
    return cap(rec.inputs) != cap(handed[0])

CONTROL = sys.argv[1:] == ["control"]  # the ordinary input alone: exits 0
if CONTROL:
    sys.exit(int(asyncio.run(run(False))))
bad = asyncio.run(run(True))
asyncio.run(run(False))
sys.exit(int(bad))
