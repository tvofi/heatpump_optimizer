"""V2 independent harness, D16-k2-4.
Metric (one line): stale_min[key] = minute samples m in 15.5..59.5 (production supply_tick each
minute, no cycle after T0+1) where the device's state for key != index step_of(m) of the plan's
displace_schedule, after a device outage on ONLY that key over [15.0, 16.0) (the boundary tick).
Own plan: displace -2 | 3 3 | 1 1 ... so step 3 (T0+45) books a new value.
--fix: heat_curve.publish answers False when any service call raised inside it (the minimal
production change the finding implies). --null: no outage.
"""
import argparse, asyncio, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vrig as V  # noqa: E402
from heatpump_optimizer import heat_curve as hc  # noqa: E402


async def run(key, outage, fix):
    r = V.Rig()
    if fix:
        orig = hc.publish

        async def publish(*a, **k):
            n = len(r.raised)
            ok = await orig(*a, **k)
            return ok and len(r.raised) == n
        hc.publish = publish
    plan = V.make_plan()
    await r.cycle(plan, 1, 1)
    if outage:
        r.outage[key] = (15.0, 16.0)
    stale, per_step, m = 0, {1: 0, 2: 0, 3: 0}, 15.5
    while m < 60:
        await r.tick(m)
        if r.state(key) != V.want(plan, V.step_of(m))[key]:
            stale += 1
            per_step[V.step_of(m)] += 1
        m += 1.0
    if fix:
        hc.publish = orig
    return stale, per_step, len(r.raised)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fix", action="store_true")
    ap.add_argument("--null", action="store_true")
    a = ap.parse_args()
    for key in ("number.offset", "mqtt:ecl110/displace/set"):
        s, ps, nr = asyncio.run(run(key, not a.null, a.fix))
        print(f"RESULT {key} stale_min={s} per_step={ps} raised={nr}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} fix={int(a.fix)} null={int(a.null)}")


if __name__ == "__main__":
    main()
