"""V2 independent harness, D16-k2-5.
Metric (one line): stale_min[key] per step = minute samples m in 15.5..59.5 (production supply_tick
each minute; no cycle after T0+1) where the device's state != index step_of(m) of the plan's own
valve_target_schedule / freq_map(power_schedule+dhw_power_schedule), after a device outage on ONLY
that key over [15.0, 16.0) (just the boundary tick's write fails; the device is back at T0+16).
--fix: coordinator._async_step_tail answers True (pending) also when a service call raised inside
it (the production change the finding implies; the tick then re-runs the tail next minute).
--null: no outage.
"""
import argparse, asyncio, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vrig as V  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord  # noqa: E402


async def run(key, outage, fix):
    r = V.Rig()
    orig = Coord._async_step_tail
    if fix:
        async def tail(self, *a, **k):
            n = len(r.raised)
            p = await orig(self, *a, **k)
            return p or len(r.raised) != n
        Coord._async_step_tail = tail
    plan = V.make_plan()
    await r.cycle(plan, 1, 1)
    if outage:
        r.outage[key] = (15.0, 16.0)
    per_step, m, first_ok = {1: 0, 2: 0, 3: 0}, 15.5, None
    while m < 60:
        await r.tick(m)
        if r.state(key) != V.want(plan, V.step_of(m))[key]:
            per_step[V.step_of(m)] += 1
        elif first_ok is None:
            first_ok = m
        m += 1.0
    Coord._async_step_tail = orig
    return per_step, first_ok, len(r.raised)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fix", action="store_true")
    ap.add_argument("--null", action="store_true")
    a = ap.parse_args()
    for key in ("number.valve", "number.freq"):
        ps, f, nr = asyncio.run(run(key, not a.null, a.fix))
        print(f"RESULT {key} stale_min={sum(ps.values())} per_step={ps} first_correct_minute={f} raised={nr}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} fix={int(a.fix)} null={int(a.null)}")


if __name__ == "__main__":
    main()
