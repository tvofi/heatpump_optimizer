#!/usr/bin/env python3
"""What `settle` does to the charges it leaves alone: one hot-water build per house, the plan before and after it, each
judged by the pump's own start condition (`drop_unstartable`) on its own tank.

  PYTHONPATH=tests:tests/hastub python3 settle_start.py            two houses, step by step
  PYTHONPATH=tests:tests/hastub python3 settle_start.py 200 1      a random survey: seconds, seed, and the most houses drawn (one seed draws one list of houses)

Run from the root of a tree that holds dev/audit/harnesses/r13_hot_water_step.py.
"""
import os
import random
import sys
import time
from dataclasses import replace
from unittest import mock

for _n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_n, "1")
sys.path[:0] = [".", "tests", "custom_components", "tests/hastub", "dev/audit/harnesses"]
import numpy as np  # noqa: E402

import r13_hot_water_step as hs  # noqa: E402
from heatpump_optimizer import dhw_charges as dc, dhw_start as ds  # noqa: E402
from heatpump_optimizer.dhw_planner import DhwPlanner  # noqa: E402
from profiles import solve_inputs  # noqa: E402


class Stop(Exception):
    pass


SEEN, REAL_SETTLE, REAL_BUILD = [], dc.settle, DhwPlanner._build_dhw_requirements


def _spy(rule, plan, free):
    out = REAL_SETTLE(rule, plan, free)
    SEEN.append((rule, np.array(plan), np.array(out)))
    return out


def _build(self, h, **k):
    REAL_BUILD(self, h, **k)
    raise Stop


def one(h, seed, hyst, running, tank):
    """The plan before and after `settle` in the first build of house ``h``."""
    opt, state, price, outdoor = hs.built(h, seed)
    state = replace(state, dhw_start_hysteresis_k=hyst, dhw_charge_under_way=running, dhw_temperature=tank)
    SEEN.clear()
    with mock.patch.object(dc, "settle", _spy), mock.patch.object(DhwPlanner, "_build_dhw_requirements", _build):
        try:
            opt.optimize(inputs=solve_inputs(initial_state=state, prices=price, outdoor_temps=outdoor, start_time=hs.START))
        except Stop:
            pass
    rule, *plans = SEEN[-1]
    walk = lambda p: rule.planner._ctx_temps(rule.ctx, *rule.tank, p)  # noqa: E731
    out = []
    for plan in plans:
        runs = plan if rule.start_below is None else ds.drop_unstartable(plan, rule.start_below, walk, rule.running)
        temps, real = walk(plan), walk(runs)
        out.append(dict(plan=plan, temps=temps, real=real, lost=np.flatnonzero((plan > 0) & ~(runs > 0)),
                        planned=np.maximum(rule.need - temps[1:] - 0.05, 0.0), missed=np.maximum(rule.need - real[1:] - 0.05, 0.0),
                        cycle=dc.shows_a_cycle(real, opt.model.params.dhw_legionella_temp)))
    return rule, out


def told(h, seed, hyst, running, tank, steps=False):
    rule, (b, a) = one(h, seed, hyst, running, tank)
    print(f"{h} seed {seed} hysteresis {hyst} tank {tank} charge running {running}")
    print(f"  charges the pump does not start: {b['lost'].tolist()} -> {a['lost'].tolist()}; missed in the plan {b['planned'].sum():.2f} -> {a['planned'].sum():.2f} K steps, "
          f"as the pump runs it {b['missed'].sum():.2f} -> {a['missed'].sum():.2f}, deepest {b['missed'].max():.2f} -> {a['missed'].max():.2f} K; cycle {b['cycle']} -> {a['cycle']}")
    if steps:
        moved = np.flatnonzero(b["plan"] != a["plan"])
        for i in range(max(0, int(moved[0]) - 2), min(96, int(moved[-1]) + 10)) if moved.size else ():
            print(f"   step {i:2d} plan {b['plan'][i]:.2f} -> {a['plan'][i]:.2f} kW, opens at {b['temps'][i]:.2f} -> {a['temps'][i]:.2f}, as the pump runs it {a['real'][i]:.2f};"
                  f" starts under {rule.start_below[i]:.2f}, need at its end {rule.need[i]:.2f}")


def survey(seconds, seed, most=10**9):
    rng, began, rows = random.Random(seed), time.time(), []
    while time.time() - began < seconds and len(rows) < most:
        h = hs.house(rng.choice(tuple(hs.STORES)), rng.random() < 0.5, rng.choice((150.0, 200.0, 250.0, 300.0)), rng.choice((0.1, 0.15, 0.22)),
                     rng.choice((2.0, 2.5, 3.0, 4.0, 6.0)), rng.choice((None, None, 55.0, 60.0)), rng.choice((-12.0, -2.0, 4.0, 12.0)),
                     since_h=rng.choice((24.0, 24.0, 160.0, 200.0)))
        job = (h, rng.randrange(1, 40), rng.choice((2.0, 3.0, 4.0, 5.0, 7.0, 8.0, 10.0)), rng.choice((False, False, True)), rng.choice((50.0, 48.0, 46.0, 44.0, 42.0, 38.0)))
        _rule, (b, a) = one(*job)
        rows.append((float(a["missed"].sum() - b["missed"].sum()), a["lost"].size > b["lost"].size, b["cycle"] and not a["cycle"], job))
    worse = sorted((r for r in rows if r[1]), key=lambda r: -r[0])
    print(f"RESULT plans={len(rows)} with_a_charge_that_no_longer_starts={len(worse)} cycle_lost={sum(r[2] for r in rows)}")
    for r in worse[:6]:
        told(*r[3])


if __name__ == "__main__":
    if len(sys.argv) > 1:
        survey(float(sys.argv[1]), int(sys.argv[2]), *map(int, sys.argv[3:]))
    else:
        told(hs.house("layered", True, 150.0, 0.1, 3.0, None, 4.0, since_h=24.0), 10, 8.0, True, 44.0, steps=True)
        told(hs.house("layered", True, 150.0, 0.15, 4.0, None, 12.0, since_h=200.0), 21, 7.0, False, 50.0)
        told(hs.house("own", False, 250.0, 0.1, 4.0, 55.0, 4.0, since_h=160.0), 23, 2.0, True, 44.0)
        # the six worst of `settle_start.py 240 2` at f9d019d902f
        told(hs.house("layered", False, 150.0, 0.15, 2.5, 60.0, 12.0, since_h=24.0), 18, 7.0, False, 46.0)
        told(hs.house("layered", True, 150.0, 0.15, 2.0, 60.0, 12.0, since_h=24.0), 21, 5.0, False, 50.0)
        told(hs.house("layered", True, 150.0, 0.1, 2.0, 55.0, 4.0, since_h=24.0), 2, 8.0, True, 50.0)
        told(hs.house("tank_in_tank", False, 200.0, 0.22, 2.5, 55.0, -12.0, since_h=200.0), 26, 4.0, False, 42.0)
        told(hs.house("tank_in_tank", False, 150.0, 0.1, 4.0, None, 4.0, since_h=200.0), 14, 10.0, True, 38.0)
        told(hs.house("layered", True, 250.0, 0.22, 2.0, 60.0, -12.0, since_h=200.0), 28, 5.0, True, 44.0)
