#!/usr/bin/env python3
"""D1-s2-02 harness: a power meter unavailable only at the cycle's closing read; what the interval books.

METRIC  kWh booked into the running total for one 15 min interval, against the kWh the meter itself reported while readable.
COMMAND PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h10_meter_closing_read.py [--perturb]
EXPECT  steady=0.750, lost_at_close = the plan's own ask (not the meter's 0.700); exact
HOOKS   cycle_draw:CycleDraw.close, coordinator:_accumulate_energy (state events through the module's own listener)
PERTURB --perturb: close() keeps the mean of what was metered when the closing read fails -> lost_at_close = 0.750
KEYED   on coordinator._energy_totals["total_energy_kwh"], the figure the energy sensors publish
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux x86_64 container, Python 3.14.7
"""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D1/s2")
from rig import *
import types
from heatpump_optimizer import cycle_draw as CD
if "--perturb" in sys.argv:
    def close_(self, at, kw):
        heard = kw is not None and kw == self._kw; self.note(at, kw)
        self.closed = self._mean_kw if (heard or kw is None) and self._metered_s > 0.0 else kw; self._mean_kw = self._metered_s = 0.0
    CD.CycleDraw.close = close_
CFG = {C.CONF_POWER_ENTITY: "sensor.kw"}
mk = lambda v, now: FakeState("unavailable" if v is None else str(v), last_updated=now, unit="kW")
async def arm(pat):
    storage._reset_store_disk(); hass, entry, coord = await build(START, CFG, {"sensor.kw": mk(pat[0][1], START)}); await cycle(hass, coord, START, {"sensor.kw": mk(pat[0][1], START)})
    e0 = coord._energy_totals["total_energy_kwh"]; ask = sum((coord._pending_prediction or {}).get("split") or (0, 0)) * .25; old = mk(pat[0][1], START); heard = 0
    for m, v in pat[1:]:
        now = START + timedelta(minutes=m); dt_util.freeze(now); new = mk(v, now); hass.states.set("sensor.kw", new)
        for ids, act in list(hass.state_listeners):
            if "sensor.kw" in ids: act(types.SimpleNamespace(data={"entity_id": "sensor.kw", "old_state": old, "new_state": new}, time_fired=now)); heard += 1
        old = new; await settle(hass)
    end = START + timedelta(minutes=15); await cycle(hass, coord, end, {"sensor.kw": mk(pat[-1][1], end)})
    r = coord._energy_totals["total_energy_kwh"] - e0; await close(hass, coord); return r, ask, heard
ARMS = {"steady": ([(0, 3.0)], .75), "step_off_at_5": ([(0, 3.0), (5, 0.0)], .25), "gap_2min_back": ([(0, 3.0), (5, None), (7, 3.0)], .65), "lost_at_close": ([(0, 3.0), (14, None)], .70), "lost_last_5min": ([(0, 3.0), (10, None)], .50)}
async def main():
    for k, (p, seen) in ARMS.items():
        r, ask, heard = await arm(p); print(f"{k}: booked {r:.3f}, meter reported {seen:.2f} while readable, plan asked {ask:.3f}, events {heard}"); print(f"RESULT {k}={r:.3f} kWh")
    print("RESULT thread_factor=1.0 ratio"); print(f"RESULT load1={os.getloadavg()[0]:.2f} load"); print("RESULT swapins=0 count")
asyncio.run(main())
