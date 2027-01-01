#!/usr/bin/env python3
"""D9.M1 retained_bytes: what debugger:DebugCollector holds while a collection runs and after it is final.

Metric: deep sys.getsizeof of the DebugCollector object (MiB) at the end of each simulated day, by field,
with its minute trace fired every minute, on the owner's recorded house at --interval minutes; "after final"
is the reading --after days past the seven-day stop, and "after reload" the one after an unload and set-up.
Budget: B4 (dev/governance/dimensions/criteria/D9-criteria.md): 10 MiB of retained growth.

    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/debug_hold.py --interval 10
    ... --span 2       perturbation: debugger.COLLECT_SPAN of 2 days; the held bytes fall in proportion
    ... --off          null control: the collect option off; no collector, 0 MiB
Expected: REPORT.md's table, +-5 %. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; cloud seat, 4 vCPU Linux.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig
import argparse, asyncio, gc, json, time
from datetime import timedelta
from heatpump_optimizer import const, debugger

ap = argparse.ArgumentParser()
ap.add_argument("--arm", default="owner")
ap.add_argument("--interval", type=int, default=10)
ap.add_argument("--span", type=float, default=7)
ap.add_argument("--after", type=int, default=2)
ap.add_argument("--off", action="store_true")
a = ap.parse_args()
debugger.COLLECT_SPAN = timedelta(days=a.span)
ticks = []


def track(hass, action, every, **k):
    ticks.append(action)
    return lambda: ticks.remove(action)


debugger.async_track_time_interval = track


def size(o):
    return rig.deep(o, set(), set())


async def main():
    p0, th0 = time.process_time(), time.thread_time()
    r = rig.Rig(a.arm, overrides={"optimization_interval": a.interval, const.CONF_DEBUG_COLLECT: not a.off})
    await r.setup()
    P = f"RESULT debug_{a.arm}_{a.interval}min{'_off' if a.off else ''}_"

    def col():
        c = [v for v in debugger._COLLECTORS.values()]
        return c[0] if c else None

    def read(tag):
        gc.collect()
        c = col()
        skip = {id(r.hass)}
        total = rig.deep(vars(c), set(), skip) if c else 0
        print(P + f"held_{tag}={total / 2**20:.3f} MiB", flush=True)
        if c:
            print("   ", {k: size(getattr(c, k)) for k in ("rows", "snapshots", "trace", "issued_forecasts", "lifecycle")},
                  "final", c.final, "rows", len(c.rows), "trace blocks", len(c.trace), "stored JSON", len(json.dumps(c.as_dict())))
        return total

    per_day = int(rig.DAY / r.step)
    days = int(a.span + a.after)
    for n in range(1, days * per_day + 1):
        t0 = r.t
        await r.cycle()
        after = r.t
        for m in range(1, a.interval):
            r.t = t0 + timedelta(minutes=m)
            r.feed()
            for act in list(ticks):
                x = act(r.t)
                if asyncio.iscoroutine(x):
                    await x
        r.t = after
        if n % per_day == 0:
            read(f"day{n // per_day}")
    await r.unload(); await r.setup()
    read("after_reload")
    print(P + f"errors={len(r.errors)} count", r.errors[:1])
    rig.epilogue(p0, th0)

asyncio.run(main())
