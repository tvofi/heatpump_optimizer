#!/usr/bin/env python3
"""Which stage of a hot-water build leaves a charge the pump will not start, and whether a disinfection cycle the plan had is lost.

  python3 stages.py SECONDS SEED [cycle]        from the root of a tree that holds the group's harness

One build per random house. Each stage after `commit_charges` is caught with what it was given and what it gave, and each plan is judged by
the pump's own start condition (`drop_unstartable`) on its own walk. With `cycle`: only houses with a cycle due, on a weak pump and a cold tank.
"""
import os
import random
import sys
import time
from collections import Counter
from dataclasses import replace
from unittest import mock

for _n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_n, "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [".", "tests", "custom_components", "tests/hastub", "dev/audit/harnesses", HERE]
import numpy as np  # noqa: E402

import r13_hot_water_step as hs  # noqa: E402
from heatpump_optimizer import dhw_charges as dc, dhw_planner as dp, dhw_start as ds  # noqa: E402
from profiles import solve_inputs  # noqa: E402


class Stop(Exception):
    pass


LOG = []
REAL = {name: getattr(dc, name) for name in ("commit_charges", "hold_to_the_hour", "settle", "ship_charges") if hasattr(dc, name)}


def stage(name, at):
    def spy(*args, **kwargs):
        out = REAL[name](*args, **kwargs)
        LOG.append((name, np.array(args[at], dtype=float), np.array(out, dtype=float)))
        return out
    return spy


def ship(planner, plan, store, limits, forced_off, start_below, space_demand, charge_running=True):
    out = REAL["ship_charges"](planner, plan, store, limits, forced_off, start_below, space_demand, charge_running)
    LOG.append(("ship_charges", np.array(plan, dtype=float), np.array(out, dtype=float)))
    LOG.append(("ctx", planner, store, limits, start_below, charge_running))
    return out


REAL_BUILD = dp.DhwPlanner._build_dhw_requirements


def build(self, h, **k):
    REAL_BUILD(self, h, **k)
    raise Stop


def one(h, seed, hyst, running, tank, cost):
    opt, state, price, outdoor = hs.built(h, seed)
    if cost:
        opt.config = replace(opt.config, cycling_cost=cost, clamp_planned_levels=h["limited"])
    state = replace(state, dhw_start_hysteresis_k=hyst, dhw_charge_under_way=running, dhw_temperature=tank)
    LOG.clear()
    with mock.patch.object(dp, "ship_charges", ship), mock.patch.object(dp.DhwPlanner, "_build_dhw_requirements", build):
        patches = [mock.patch.object(dc, name, stage(name, 1 if name in ("commit_charges", "settle") else 0)) for name in REAL if name != "ship_charges"]
        for p in patches:
            p.start()
        try:
            opt.optimize(inputs=solve_inputs(initial_state=state, prices=price, outdoor_temps=outdoor, start_time=hs.START))
        except Stop:
            pass
        finally:
            for p in patches:
                p.stop()
    ctxs = [row for row in LOG if row[0] == "ctx"]
    if not ctxs:
        return None
    _, planner, store, limits, below, under_way = ctxs[-1]
    cut = max(i for i, row in enumerate(LOG) if row[0] == "ctx")
    last = [row for row in LOG[:cut]]
    begin = max((i for i, row in enumerate(last[:-1]) if row[0] == "ctx"), default=-1)
    ctx, tank0, draws = store
    target = opt.model.params.dhw_legionella_temp
    need = np.minimum(np.asarray(limits[0], dtype=float), np.asarray(limits[1], dtype=float))

    def walk(plan):
        return planner._ctx_temps(ctx, tank0, draws, plan)

    def seen(plan):
        runs = plan if below is None else ds.drop_unstartable(plan, below, walk, under_way)
        temps, real = walk(plan), walk(runs)
        return dict(lost=int(np.sum((plan > 0) & ~(runs > 0))), planned=float(np.maximum(need - temps[1:] - 0.05, 0).sum()),
                    missed=float(np.maximum(need - real[1:] - 0.05, 0).sum()), deep=float(np.maximum(need - real[1:] - 0.05, 0).max()),
                    cycle=dc_shows(temps, target), ran=dc_shows(real, target), hot=float(np.max(temps[1:] - np.maximum(np.asarray(limits[1], dtype=float), temps[0]))))
    return [(row[0], seen(row[1]), seen(row[2])) for row in last[begin + 1:]]


def dc_shows(temps, target):
    return bool(np.any(np.asarray(temps)[1:] >= target - 0.5 - 1e-9)) if not hasattr(dc, "CREDIT_HOLD_MARGIN_K") else bool(
        np.any(np.asarray(temps)[1:] >= target - dc.CREDIT_HOLD_MARGIN_K))


def main():
    seconds, seed, hard = float(sys.argv[1]), int(sys.argv[2]), len(sys.argv) > 3
    rng, began = random.Random(seed), time.time()
    made, lost_by, cycle_by, cases, short_cycles = Counter(), Counter(), Counter(), [], 0
    while time.time() - began < seconds:
        pick = rng.choice
        h = hs.house(pick(tuple(hs.STORES)), rng.random() < 0.4, pick((120.0, 150.0, 200.0, 250.0, 300.0)), pick((0.1, 0.15, 0.22)),
                     pick((1.0, 1.2, 1.5, 2.0, 2.5)) if hard else pick((2.0, 2.5, 3.0, 4.0, 6.0)), pick((None, 60.0, 61.0, 65.0)) if hard else pick((None, None, 55.0, 60.0)),
                     pick((-12.0, -2.0, 4.0, 12.0)), since_h=pick((150.0, 165.0, 168.0, 200.0)) if hard else pick((24.0, 24.0, 160.0, 200.0)), limited=pick((True, False)))
        cost = pick((0.0, 0.0, 0.0, 1.0, 3.0))
        job = (h, rng.randrange(1, 60), pick((None, None, 5.0)) if hard else pick((2.0, 3.0, 4.0, 5.0, 7.0, 8.0, 10.0)), pick((False, False, True)),
               pick((50.0, 44.0, 38.0, 32.0, 25.0, 15.0)) if hard else pick((50.0, 48.0, 46.0, 44.0, 42.0, 38.0)), cost)
        rows = one(*job)
        if rows is None:
            continue
        made["builds"] += 1
        for name, before, after in rows:
            made[name] += 1
            if after["lost"] > before["lost"]:
                lost_by[name] += 1
                cases.append((after["missed"] - before["missed"], name, before, after, job))
            if before["cycle"]:
                made[name + " with a cycle"] += 1
                if before["planned"] > 0.5:
                    made[name + " with a cycle and a miss"] += 1
            if before["cycle"] and not after["cycle"]:
                cycle_by[name] += 1
                cases.append((1e6, name, before, after, job))
            if after["hot"] > max(before["hot"], 0.0) + 1e-3:
                made[name + " hotter than before over the ceiling"] += 1
    print("RESULT made", dict(made))
    print("RESULT leaves a charge the pump will not start that it was not given", dict(lost_by))
    print("RESULT loses a cycle it was given", dict(cycle_by))
    for name in sorted({c[1] for c in cases}):
        for gain, _n, before, after, job in sorted((c for c in cases if c[1] == name), key=lambda c: -c[0])[:4]:
            print(name, {k: (round(before[k], 2), round(after[k], 2)) if not isinstance(before[k], bool) else (before[k], after[k]) for k in before}, job)


if __name__ == "__main__":
    main()
