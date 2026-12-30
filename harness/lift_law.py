"""The substepped hybrid lift against a fine integration, and what it costs.

Run from a checkout: PYTHONPATH=tests/hastub python3 lift_law.py <checkout>
A step's store and source kWh: the reference walks the undivided law
series_lift in 1500 slices; "old" is the one-shot law before #4967.
"""
import sys
import time

sys.path[:0] = [sys.argv[1] + "/custom_components", sys.argv[1] + "/tests/hastub"]
import numpy as np
from heatpump_optimizer import mixing_valve as mv, thermal_model as tm, valve_store as vs

rng = np.random.default_rng(7)


def old(c, flow, tank, floor, kw, loss, cb, dt, s, d):
    return vs.series_lift(c, flow, tank, lambda x: vs.tank_bounded_draw(x, kw, loss, cb, tank, floor, dt), s, d)


def ref(c, flow, tank, floor, kw, loss, cb, dt, s, d, n=1500):
    h, t, a, b = dt / n, tank, 0.0, 0.0
    for _ in range(n):
        st, sr = old(c, flow, t, floor, kw, loss, cb, h, s, d)
        a, b = a + vs.circuit_total(st) / n, b + vs.circuit_total(sr) / n
        t = t + (kw - vs.circuit_total(st) - loss) * h / cb
    return a, b


def sub(n):
    import inspect
    d = dict(vs.__dict__)
    src = inspect.getsource(vs._step_series_lift)
    assert src.count("8, dt_hours / 8") == 1
    exec(src.replace("8, dt_hours / 8", f"{n}, dt_hours / {n}"), d)
    return d["_step_series_lift"]


ARMS = {"old": old, "n=1": sub(1), "n=2": sub(2), "n=4": sub(4), "n=8 (main)": vs._step_series_lift}
N = 3000
for label, dt, cb in (("15 min 500 L", .25, .58), ("15 min 100 L", .25, .116), ("60 min 100 L", 1., .116), ("15 min 35 L", .25, .04)):
    flow, slab, tank = rng.uniform(28, 50, N), rng.uniform(20, 30, N), rng.uniform(20, 58, N)
    kw, loss = rng.choice([0., 3., 8.], N), rng.uniform(0, .2, N)
    q = np.maximum(0., rng.uniform(.1, .8, N) * (flow - slab))
    for cap, hold in ((np.inf, None), (2., None), (np.inf, 55.)):
        s = vs.SourceStep(cap, hold, 5.)
        a = ([(q, slab)], flow, tank, slab, kw, loss, cb, dt, s, 15.)
        r = ref(*a)
        print(f"{label} cap {cap} hold {hold}")
        for nm, f in ARMS.items():
            st, sr = f(*a)
            print("   %-11s store err mean %.3f max %.2f, source err mean %.3f max %.2f kW; min(st+src) %.3f, max src %.2f" % (
                nm, abs(st[0] - r[0]).mean(), abs(st[0] - r[0]).max(), abs(sr[0] - r[1]).mean(), abs(sr[0] - r[1]).max(),
                (st[0] + sr[0]).min(), sr[0].max()))


def params(two):
    p = tm.ThermalParameters()
    p.mixing_valve_mode, p.mixing_valve_target, p.buffer_tank_volume = mv.MODE_MANUAL, 21., 500.
    p.emitter_design_delta_t, p.two_zone_enabled = 15., two
    return p


new = vs._step_series_lift
for two in (False, True):
    m = tm.ThermalModel(params(two))
    st = tm.ThermalState(room_temperature=20., slab_temperature=22., upper_floor_temperature=20., lower_floor_temperature=20.,
                         buffer_tank_temperature=30., outdoor_temperature=-5.)
    n = 96
    for src in (None, vs.SecondSource(capacity_kw=np.full(n, 12.), design_spread_k=5.)):
        w = tm.WeatherSeries(outdoor_temps=np.full(n, -5.), second_source=src)
        for nm, f in ARMS.items() if src else (("off", new),):
            vs._step_series_lift = f
            r = []
            for run in (lambda: m.simulate_trajectory(st, np.full(n, 1.5), w), lambda: m.simulate_trajectory_batch(st, np.full((97, n), 1.5), w)):
                best = 9
                for _ in range(7):
                    t = time.process_time(); run(); best = min(best, time.process_time() - t)
                r.append(best * 1e3)
            print(f"two_zone {two} source {nm}: scalar walk {r[0]:.1f} ms, batch of 97 {r[1]:.1f} ms")
