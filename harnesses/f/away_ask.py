"""Away: card asks day comfort 22 (sends comfort_temp_day+target_temp). What-if vs the live plan after saving exactly that. exit 1 when they differ."""
import asyncio, sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import numpy as np

AWAY = AwayState(active=True, target_temperature=16.0)

async def run(state):
    ask = {"comfort_temp_day": 22.0, "target_temp": 22.0}
    c = house(state, {}, room=19.0, out=-5.0, rh="30")
    rec, res = live(c)
    c._optimization_result = res
    handed = []
    real = C._await_optimize
    async def keep(hass, opt, inputs):
        r = await real(hass, opt, inputs); handed.append((opt, r)); return r
    with mock.patch.object(C, "_await_optimize", keep):
        ans = await c.async_simulate(ask, steady=True)
    saved = house(state, {"comfort_temp_day": 22.0, "target_temperature": 22.0}, room=19.0, out=-5.0, rh="30")
    srec, sres = live(saved)
    opt = handed[0][0]
    print(f"away={state is not None}: what-if day comfort/min={opt.config.comfort_temp_day}/{opt.config.min_temp}, live-after-save={srec.config.comfort_temp_day}/{srec.config.min_temp}")
    print(f"   card: monthly_steady={ans.get('monthly_steady_cost_delta')} shifted={ans.get('monthly_steady_cost_delta_shifted')} min_room={ans.get('min_room_temperature')}"
          f" | plan cost now={res.predicted_cost:.2f} what-if={handed[0][1].predicted_cost:.2f} after-save={sres.predicted_cost:.2f}")
    return abs(handed[0][1].predicted_cost - sres.predicted_cost) > 0.5

CONTROL = sys.argv[1:] == ["control"]  # the ordinary input alone: exits 0
if CONTROL:
    sys.exit(int(asyncio.run(run(None))))
away = asyncio.run(run(AWAY))
asyncio.run(run(None))
sys.exit(int(away))
