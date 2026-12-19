"""V2 independent harness, D16-k2-6.
Metric (one line): for a re-solve cycle (cut + _actuate_plan) at minute R inside step 1 that raises
step 1's booked space kW from 1.5 to 2.5, stale_s = seconds of [R, 30) during which number.freq's
device state != freq_map(power_schedule[1] + dhw_power_schedule[1]) of the RE-SOLVED plan (plain
indexing); lands = whether it ever matches before the step-2 boundary. Device state sampled every
10 s; production supply_tick at 15.5 + n min (tick phase 30 s). Swept over R.
--fix: whatever _async_step_tail answers is stored in pump_arbiter.state_for(coord).step_pending
(so the cycle's rate-limited answer reaches the tick, as a tick's own answer already does).
"""
import argparse, asyncio, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vrig as V  # noqa: E402
from heatpump_optimizer import pump_arbiter as pa  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord  # noqa: E402


async def run(R, fix):
    r = V.Rig()
    orig = Coord._async_step_tail
    if fix:
        async def tail(self, *a, **k):
            p = await orig(self, *a, **k)
            pa.state_for(self).step_pending = bool(p)
            return p
        Coord._async_step_tail = tail
    plan_a = V.make_plan()
    await r.cycle(plan_a, 1, 1)
    await r.tick(15.5)
    pw = list(plan_a.power_schedule); pw[1] = 2.5
    plan_b = V.make_plan(pw)
    target = V.want(plan_b, 1)["number.freq"]
    events = sorted([(R, "cycle")] + [(15.5 + n, "tick") for n in range(1, 15) if 15.5 + n > R])
    stale_s, lands, t = 0, None, R
    ei = 0
    while t < 30.0 - 1e-9:
        while ei < len(events) and events[ei][0] <= t + 1e-9:
            if events[ei][1] == "cycle":
                await r.cycle(plan_b, R, R)
            else:
                await r.tick(events[ei][0])
            ei += 1
        if r.state("number.freq") != target:
            stale_s += 10
        elif lands is None:
            lands = round(t, 2)
        t += 10 / 60
    Coord._async_step_tail = orig
    return stale_s, lands, target


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fix", action="store_true")
    a = ap.parse_args()
    for R in (16.0, 17.0, 18.0, 19.0, 20.0, 20.4, 20.6, 21.0, 25.0):
        s, l, tg = asyncio.run(run(R, a.fix))
        print(f"RESULT R={R} stale_s={s} of {round((30 - R) * 60)} lands_min={l} target_hz={tg}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} fix={int(a.fix)}")


if __name__ == "__main__":
    main()
