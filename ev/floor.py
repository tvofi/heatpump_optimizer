"""Floor-held house under slow solves, no cold tank: compressor stops and minutes booked under the floor."""
import sys, os, asyncio, logging, itertools
sys.path[:0] = [os.environ["LPL"]]
import late_plan_closed_loop as L
from heatpump_optimizer.thermal_model import planned_draw_runs
from concurrent.futures import ProcessPoolExecutor


def one(a):
    solve, wait, floor, dhw, phase, extra = a
    logging.disable(logging.CRITICAL)
    o = {"heat_pump_min_power": floor, "heat_pump_switch_entity": "switch.pump", "dhw_enabled": dhw, **extra}
    seen = []

    class M(L.Loop):
        def legs(self, plan, at):
            v = super().legs(plan, at)
            if at == self.now:
                fl = None if plan is None else plan.duty_floor_kw
                on = [planned_draw_runs(float(x), modulation_floor=fl) for x in v]
                seen.append((self.at, [float(x) for x in v], on, fl))
                v = v * on
            return v

    h = M(f"f{a}", phase - 2 * (solve + wait), 1e9, **o)
    try:
        asyncio.run(h.run(phase + 360.0, [solve], wait=wait))
    finally:
        L.dt_util.freeze(None)
    s = [x for x in seen if phase <= x[0] < phase + 360]
    on = [any(x[2]) for x in s]
    runs = [(k, len(list(g))) for k, g in itertools.groupby(on)]
    stops = sum(b and not c for b, c in zip(on, on[1:]))
    short = sum(1 for k, n in runs[1:-1] if not k and n <= 10)
    under = sum(1 for x in s if 0.1 < x[1][0] and not x[2][0])
    kwh = [sum(x[1][i] * x[2][i] for x in s) / 60 for i in (0, 1)]
    return a[:5], tuple(extra), stops, short, under, round(kwh[0], 2), round(kwh[1], 2), round(h.state.room_temperature, 3), s[0][3]


if __name__ == "__main__":
    c = [(s, 15, 1.0, True, 0, {}) for s in (3, 4, 5, 8, 10)]
    if sys.argv[1:] == ["new"]:
        c = [(s, 15, fl, d, p, e) for fl, d, e in ((1.5, False, {}), (2.0, True, {}), (1.0, True, L.fuse_options(9.13)))
             for s, p in ((4, 7), (8, 3), (12, 0))]
    with ProcessPoolExecutor(2) as pool:
        tot = [0] * 3
        for r in pool.map(one, c):
            print(r, flush=True)
            tot = [x + y for x, y in zip(tot, r[2:5])]
        print("TOTAL stops, short stops, min under floor", tot)
