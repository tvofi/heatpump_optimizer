"""Houses billed on the mean of several hours whatever their day: what each shipped plan costs, one tree, exact peak.

usage: ties.py <tree> <none|clamp|priced> <approach 0|1> [minutes] > out
       ties.py join <base.out> <head.out>
24 h, a marginal price of 27.1 per kW over 2 kW, two and three peaks, three draws a house: the day as it is, and every price moved by about
one part in a million, which gives the solver's own spread. ``approach`` gives the solve a learned approach: what the pump draws above its
plan in the half hour after a start and in the quarter after a stop. With ``KEEP=1`` in the environment a descent of an install that prices no
start reads that approach as the objective does; nothing else differs. ``FEW=1`` runs sixteen houses with two draws. ``BUDGET=18750`` gives every
solve that work budget, as a computer that missed its deadline gets. On stderr: each re-solve around a served plan, its objective before and after.
"""
import json, os, sys, time


def joined(a, b):
    import numpy as np
    from collections import defaultdict
    read = lambda path: {tuple(r["key"]): r for r in map(json.loads, open(path))}
    a, b = read(a), read(b)
    groups, rows = defaultdict(list), []
    for key in (k for k in a if k in b):
        x, y = np.array(a[key]["objective"]), np.array(b[key]["objective"])
        gap, spread = float(y.mean() - x.mean()), float(max(np.ptp(x), np.ptp(y)))
        rows.append((gap, spread, key, float(x.mean()), float(np.mean(b[key]["bill"]) - np.mean(a[key]["bill"]))))
        for name in ("all", f"zones {1 + key[0]}", f"hot water {key[1]}", f"load {key[2]}", f"k {key[3]}", f"day {key[4]}"):
            groups[name].append((gap, spread, rows[-1][4], float(x.mean())))
    for name, got in groups.items():
        g, s, c, o = (np.array(v) for v in zip(*got))
        print(f"{name}: {g.size} houses, worse {int(((g > s) & (g > 1e-3)).sum())} better {int(((g < -s) & (g < -1e-3)).sum())} beyond the spread; "
              f"objective mean {g.mean():+.3f} ({100 * g.sum() / abs(o).sum():+.2f} %) worst {g.max():+.3f} best {g.min():+.3f}; bill mean {c.mean():+.3f} worst {c.max():+.3f}; null spread mean {s.mean():.3f}")
    for gap, spread, key, was, bill in sorted(rows, reverse=True)[:6]:
        print(f"  {gap:+.3f} of {was:.2f} (spread {spread:.3f}, bill {bill:+.3f}) {key}")
    print("cpu", round(sum(r["cpu"] for r in a.values()), 1), round(sum(r["cpu"] for r in b.values()), 1))


if sys.argv[1] == "join":
    joined(*sys.argv[2:4])
    raise SystemExit
for n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[n] = "1"
tree = sys.argv[1]
for p in ("tests/hastub", "tests", "custom_components"):
    sys.path.insert(0, os.path.join(tree, p))
import logging
logging.disable(logging.CRITICAL)
from dataclasses import replace
from datetime import datetime, timezone
import numpy as np
from heatpump_optimizer import optimizer as om, runs, tariff, thermal_model as tm
from profiles import prices, solve_inputs, weather

START = datetime(2026, 1, 15, tzinfo=timezone.utc)
mode, approach, minutes = sys.argv[2], sys.argv[3] == "1", int(sys.argv[4]) if len(sys.argv) > 4 else 30
if os.environ.get("KEEP"):
    shipped = om._shipped_and_received

    def reads_it(opt, space, dhw, avail, descent=None):
        return shipped(opt, space, dhw, avail, None if descent and not om._engaged(opt) else descent)
    om._shipped_and_received = reads_it

real_serve = om.duty_legs.serve_solved


def serve(space, bounds, dhw_kw, floor, rule, around):
    def seen(served, box):
        end, scope = around(served, box), sys._getframe(2).f_locals["scope"]
        was, now = (float(scope[1](np.asarray(x, dtype=float), dhw_kw)) for x in (served, end))
        print(f"AROUND {now - was:+.5f} of {was:.3f}", file=sys.stderr, flush=True)
        return end
    return real_serve(space, bounds, dhw_kw, floor, rule, seen)


om.duty_legs.serve_solved = serve


def solve(two, dhw, load, k, day, draw):
    steps = 24 * 60 // minutes
    params = tm.ThermalParameters.from_config({"two_zone_mode": "on" if two else "off", "dhw_enabled": dhw, "mixing_valve_mode": "none"})
    out, wind, rain, sun = (np.asarray(x, dtype=float)[::minutes // 15][:steps] for x in weather(day, START))
    price = np.asarray(prices("winter_typical", START), dtype=float)[::minutes // 15][:steps]
    if draw:
        price = price * (1.0 + 1e-6 * np.random.default_rng(draw).uniform(-1, 1, steps))
    hour = np.arange(steps) * minutes // 60
    base = {"flat": np.full(steps, 0.5), "evening": np.where(hour == 18, 4.0, 0.4), "twin": np.where(np.isin(hour, (7, 18)), 3.0, 0.4)}[load]
    more = {"none": {}, "clamp": {"clamp_planned_levels": True}, "priced": {"cycling_cost": 1.0}}[mode]
    opt = om.HeatPumpOptimizer(tm.ThermalModel(params), om.OptimizationConfig(
        horizon_hours=24, time_step_minutes=minutes, target_temp=21.0, min_temp=19.0, max_temp=23.0,
        peak_price_per_kw=27.1, peak_threshold_kw=2.0, peak_count=k, peak_distinct_days=False, baseline_load_kw=base, **more))
    given = solve_inputs(
        initial_state=tm.ThermalState(room_temperature=21.0, slab_temperature=24.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0,
                                      outdoor_temperature=float(out[0]), dhw_temperature=50.0),
        prices=price, outdoor_temps=out, wind_speeds=wind, precipitation=rain, solar_radiation=sun, start_time=START)
    if approach:
        given = replace(given, approach=runs.Approach(entry=np.array([4.5, 4.5, 4.0, 4.0, 3.5, 3.0]), ramp=np.array([0.8, 0.5, 0.3]), age_h=0.0, bin_h=5.0 / 60.0))
    if os.environ.get("BUDGET"):
        given = replace(given, limits=replace(given.limits, work_budget=float(os.environ["BUDGET"])))
    res = opt.optimize(inputs=given)
    drawn = np.asarray(res.power_schedule, dtype=float) + (np.asarray(res.dhw_power_schedule, dtype=float) if res.dhw_power_schedule else 0.0)
    bill = opt._peak_billing(steps, minutes / 60.0, START)
    exact, soft = float(tariff.peak_cost(drawn, base, bill)), float(tariff.peak_cost_batch(drawn[None], base, bill)[0])
    return res.objective_value - soft + exact, res.predicted_cost + exact


few = bool(os.environ.get("FEW"))
for two, dhw in ((0, 0), (1, 0), (0, 1), (1, 1)):
    for day in ("winter_cold", "shoulder"):
        for load in ("flat", "evening", "twin")[:2 if few else 3]:
            for k in (3,) if few else (2, 3):
                if True:
                    began = time.process_time()
                    got = [solve(bool(two), bool(dhw), load, k, day, draw) for draw in range(2 if few else 3)]
                    print(json.dumps({"key": [two, dhw, load, k, day], "objective": [g[0] for g in got], "bill": [g[1] for g in got],
                                      "cpu": time.process_time() - began}), flush=True)
