"""a3: cold late cycle (cut 14:40, actuate 15:10, no earlier cycle), then minute ticks; minutes of step 1 with number.freq != step-1 oracle."""
import os, sys, asyncio, argparse
sys.path.insert(0, os.path.abspath("dev/audit/rounds/round12pre/D16/k2"))
import m3_tail as M
import plants as P
ap = argparse.ArgumentParser(); ap.add_argument("--perturb", action="store_true"); ap.add_argument("--null", action="store_true"); a = ap.parse_args()
if a.perturb: M.perturb()
async def go():
    hass, c = M.coord(); plan = M.build_plan()
    cut, act = (14 + 10/60, 14 + 40/60) if a.null else (14 + 40/60, 15 + 10/60)
    await M.cycle(c, plan, cut, act); P._r11ar_settle(hass)
    want = M.oracle(plan, 1); stale = {k: 0 for k in ("number.freq", "number.valve", "number.offset")}
    m = 15 + 10/60 + 1
    while m < 30:
        await M.tick(c, m); P._r11ar_settle(hass)
        for k in stale:
            if float(hass.states.get(k).state) != want[k]: stale[k] += 1
        m += 1
    for k, v in stale.items(): print(f"RESULT cold_late_stale_minutes_{k}={v}")
asyncio.run(go())
