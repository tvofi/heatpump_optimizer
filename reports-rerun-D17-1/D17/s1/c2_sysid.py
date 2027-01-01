"""D17-s1 c2_sysid: learning.system_identification_enabled, saved through the learning page, end to end.

METRIC: number of 15-min cycles in a cheap mild night (23:00-05:00 local, 2 C, price under the 30th
percentile) whose published system_identification phase is settling/step/relax after its button is pressed.
RUN: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1/c2_sysid.py
NULL CONTROL: option off, same button press: 0. PERTURBATION: the off arm; and an expensive night: 0.
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig, asyncio, inspect
from datetime import datetime, timedelta, timezone
from ctx import METER, METER_ST
N0 = datetime(2026, 1, 15, 23, 0, tzinfo=timezone.utc)

def night(on, cheap=True, restart_at=None, cycles=24):
    res, entry = asyncio.run(rig.save_option("learning", "system_identification_enabled", on, rig.BASE_DATA, METER))
    assert not res.get("errors"), res
    from homeassistant.helpers import storage; storage._reset_store_disk()
    st = {**METER_ST, "sensor.outdoor": "2.0", "sensor.indoor": "21.0"}
    def mk(t):
        h, c = rig.build_coord(entry, st, now=t)
        hr = N0.replace(hour=0)
        c._prices = [{"total": (0.4 if cheap else 2.0) if (hr + timedelta(hours=k)).hour in (23, 0, 1, 2, 3, 4) else 1.2,
                      "starts_at": (hr + timedelta(hours=k)).isoformat(), "level": "NORMAL"} for k in range(20, 80)]
        for w in c._weather_forecast: w["temperature"] = 2.0
        return h, c
    h, c = mk(N0); rows = []; pressed = None
    for i in range(cycles):
        t = N0 + timedelta(minutes=15 * i)
        if restart_at == i: h, c = mk(t)
        rig.dt_util.freeze(t)
        if i == 1:
            try:
                pressed = c.arm_system_identification()
                if inspect.isawaitable(pressed):
                    async def w(x): return await x
                    pressed = asyncio.run(w(pressed))
            except Exception as e: pressed = f"{type(e).__name__}: {e}"
        d = rig.run_cycles(c, 1); s = d["system_identification"]
        rows.append((s["phase"], s["kind"], round(d["current_action"]["power"], 2), s["held"], (s["result"] or {}).get("reason")))
    return pressed, rows
for name, kw in (("on", dict(on=True)), ("off", dict(on=False)), ("on_dear", dict(on=True, cheap=False)), ("on_restart", dict(on=True, restart_at=5))):
    p, r = night(**kw)
    n = sum(x[0] in ("settling", "step", "relax") for x in r)
    print("ARM", name, "pressed=", p); last = None
    for i, x in enumerate(r):
        if x != last: print("  ", i, x)
        last = x
    print(f"RESULT sysid_running_cycles_{name}={n} count")
print(f"RESULT thread_factor={rig.thread_factor()}"); print(f"RESULT load1={rig.load1()}")
