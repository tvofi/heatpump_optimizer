#!/usr/bin/env python3
"""The group's harness over houses it has no set for: a read start hysteresis, a cold tank, a disinfection cycle due on a weak pump
or behind an outlet limit, a manual block, free heat on the tank. Whole solves, one tree against another.

  python3 houses_read.py --set hyst --out OUT.json            in each tree (from its root)
  python3 houses_read.py --against BASE.json --out OUT.json    in the head

Besides the harness's own figures it prints, per tree, the charges the pump would not start and what the tap then misses, each plan
walked by the tree that compares.
"""
import argparse
import json
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

for _n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_n, "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [".", "tests", "custom_components", "tests/hastub", "dev/audit/harnesses", HERE]
import numpy as np  # noqa: E402

import r13_hot_water_step as hs  # noqa: E402

REAL_BUILT = hs.built


def houses(name, seed=5):
    rng, out = random.Random(f"{name}{seed}"), []
    pick = rng.choice
    for _ in range(400):
        h = hs.house(pick(tuple(hs.STORES)), rng.random() < 0.4, pick((150.0, 200.0, 250.0, 300.0)), pick((0.1, 0.15, 0.22)), pick((2.0, 3.0, 4.0, 6.0)),
                     pick((None, None, 55.0, 60.0)), pick((-12.0, -2.0, 4.0, 12.0)), since_h=pick((24.0, 160.0, 200.0)))
        h.update(tank=pick((50.0, 48.0, 45.0, 42.0)), running=False, hyst=None)
        if name == "hyst":
            h.update(hyst=pick((2.0, 3.0, 5.0, 7.0, 10.0)), running=rng.random() < 0.3)
        elif name == "cold":
            h.update(tank=pick((15.0, 25.0, 32.0)), hyst=pick((None, None, 5.0)))
        elif name == "cycle":
            h.update(since_h=pick((140.0, 160.0, 170.0, 200.0)), pump=pick((1.5, 2.0, 3.0)), outlet=pick((None, 60.0, 61.0, 65.0)), tank=pick((50.0, 40.0, 30.0)))
        elif name == "derated":
            h.update(derate=pick((0.1, 0.2, 0.3)), hyst=pick((None, 5.0)))
        elif name == "mixed":  # one tank whose charge also warms the heating's half
            h.update(store="uniform", share=pick((0.3, 0.5, 0.7, 0.9)), eff=pick((0.75, 0.85, 1.0)), pump=pick((2.0, 3.0, 5.0, 8.0)), outlet=pick((None, 50.0, 55.0, 60.0)),
                     hyst=pick((None, None, 5.0)), derate=pick((0.0, 0.0, 0.2)))
        elif name == "plain":
            pass
        else:
            raise SystemExit(f"no set {name!r}")
        out.append(h)
    return out


def built(h, seed):
    opt, state, price, outdoor = REAL_BUILT(h, seed)
    if "share" in h:
        opt.model.params = replace(opt.model.params, dhw_charge_below=h["share"], dhw_effectiveness=h["eff"])
    return opt, replace(state, dhw_temperature=h["tank"], dhw_start_hysteresis_k=h["hyst"], dhw_charge_under_way=h["running"]), price, outdoor


hs.built = built


def started(job):
    """Both plans as the pump's thermostat runs them, on this tree's tank: lost steps, the miss in K h, the hottest, a cycle shown."""
    from heatpump_optimizer import dhw_charges as dc, dhw_start as ds
    from heatpump_optimizer.thermal_model import WeatherSeries

    old, new = job
    h = old["house"]
    opt, state, price, outdoor, res, _cpu, _score = hs.solved(h, old["seed"])
    p, out = opt.model.params, []
    target = p.dhw_legionella_temp
    need = np.zeros(hs.N) if res._dhw_requirement is None else np.asarray(res._dhw_requirement, dtype=float)
    cycle = np.flatnonzero(need > p.dhw_max_temp + 0.5)
    for plan in (old, new):
        space, dhw = np.asarray(plan["space"]), np.asarray(plan["dhw"])

        def walk(series):
            return np.asarray(opt.model.simulate_trajectory_with_dhw(
                state, space, series, WeatherSeries(outdoor_temps=outdoor), step_hours=np.arange(hs.N) * hs.DT % 24, dt_hours=hs.DT)[4])

        below = ds.dhw_start_temps(p, state, hs.N, int(cycle[0]) if cycle.size else None)
        runs = dhw if below is None else ds.drop_unstartable(dhw, below, walk, state.dhw_charge_under_way)
        real, planned = walk(runs), walk(dhw)
        short = np.maximum(need - real[1:] - 0.05, 0.0)
        out.append((int(np.sum((dhw > 0) & ~(runs > 0))), float(short.sum() * hs.DT), float(real.max()), bool(dc.shows_a_cycle(real, target)), float(short.max()), float(planned.mean()),
                    float(np.sum(dhw) * hs.DT), int(np.sum((dhw[1:] > 0) & ~(dhw[:-1] > 0)) + (dhw[0] > 0))))
    return dict(house=h, seed=old["seed"], old=out[0], new=out[1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default="hyst")
    ap.add_argument("--first", type=int, default=0)
    ap.add_argument("--count", type=int, default=60)
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--out", required=True)
    ap.add_argument("--against")
    a = ap.parse_args()
    with ProcessPoolExecutor(a.jobs) as pool:
        if a.against is None:
            jobs = [(h, k % 7 + 1) for k, h in enumerate(houses(a.set))][a.first:a.first + a.count]
            with open(a.out, "w") as handle:
                json.dump(list(pool.map(hs.row, jobs)), handle)
            print("RESULT plans", len(jobs))
            return
        with open(a.against) as old, open(a.out) as new:
            pairs = list(zip(json.load(old), json.load(new), strict=True))
        got, run = list(pool.map(hs.judged, pairs)), list(pool.map(started, pairs))
    print(f"RESULT plans={len(got)} same={sum(r['same'] for r in got)} misses_more={sum(r['miss'] > 0.02 for r in got)} misses_less={sum(r['miss'] < -0.02 for r in got)} "
          f"worst_step_k={max(r['step_k'] for r in got):.3f} worse_scored={sum(r['score'] > 0.05 for r in got)} mean sek {np.mean([r['sek'] for r in got]):+.3f} "
          f"cpu {np.mean([r['cpu'] for r in got]):+.2f} on {np.mean([r['base_cpu'] for r in got]):.2f}")
    print(f"RESULT as the pump runs it: lost steps {sum(r['old'][0] for r in run)} -> {sum(r['new'][0] for r in run)}, misses more {sum(r['new'][1] > r['old'][1] + 0.05 for r in run)}, "
          f"less {sum(r['new'][1] < r['old'][1] - 0.05 for r in run)}, cycles {sum(r['old'][3] for r in run)} -> {sum(r['new'][3] for r in run)}, lost {sum(r['old'][3] and not r['new'][3] for r in run)}, "
          f"hottest {max(r['old'][2] for r in run):.2f} -> {max(r['new'][2] for r in run):.2f}")
    print(f"RESULT the tank's mean {np.mean([r['old'][5] for r in run]):.2f} -> {np.mean([r['new'][5] for r in run]):.2f} C, hot-water power {np.mean([r['old'][6] for r in run]):.2f} -> {np.mean([r['new'][6] for r in run]):.2f} kWh, "
          f"charges {np.mean([r['old'][7] for r in run]):.2f} -> {np.mean([r['new'][7] for r in run]):.2f}, rooms under 20.5 C {np.mean([g['cold'] for g in got]):+.3f} K h")
    for r, g in sorted(zip(run, got), key=lambda x: -(x[0]["new"][1] - x[0]["old"][1]))[:8]:
        print(f"worse as run {r['old'][1]:.2f} -> {r['new'][1]:.2f} K h, deepest {r['old'][4]:.2f} -> {r['new'][4]:.2f}, lost {r['old'][0]} -> {r['new'][0]}, cycle {r['old'][3]} -> {r['new'][3]}, "
              f"plan miss {g['miss']:+.2f}, sek {g['sek']:+.2f}, score {g['score']:+.2f}, seed {r['seed']} {r['house']}")
    for g in sorted(got, key=lambda g: -g["score"])[:4]:
        print(f"scored worse {g['score']:+.2f} sek {g['sek']:+.2f} miss {g['miss']:+.2f} cold {g['cold']:+.2f} seed {g['seed']} {g['house']}")


if __name__ == "__main__":
    main()
