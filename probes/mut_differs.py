#!/usr/bin/env python3
"""Is a mutant of `settle` that no check fails a gap in the tests, or the same function? Each mutant settles the very plans the head settles, in random houses.

  PYTHONPATH=tests:tests/hastub python3 mut_differs.py SECONDS SEED [NAME-PART ...]      from the root of a tree

A mutant that gives another plan in some house is a gap (one house is printed: what the other plan misses more, K steps, how far it passes the ceiling, K,
and how many charges it leaves that the pump will not start); one that never does in the houses drawn is printed as such.
"""
import importlib.util
import os
import random
import sys
import time
from dataclasses import replace
from functools import partial
from unittest import mock

for _n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_n, "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [".", "tests", "custom_components", "tests/hastub", "dev/audit/harnesses", HERE]
import numpy as np  # noqa: E402

import mut  # noqa: E402
import r13_hot_water_step as hs  # noqa: E402
import settle_start as ss  # noqa: E402
from heatpump_optimizer import dhw_charges as dc  # noqa: E402
from heatpump_optimizer.dhw_planner import DhwPlanner  # noqa: E402
from profiles import solve_inputs  # noqa: E402

PATH = dc.__file__


def module(i, old, new):
    """The head's dhw_charges with one replacement, as a module of its own in the same package."""
    text = open(PATH).read()
    if text.count(old) != 1:
        return None
    name = f"heatpump_optimizer.dhw_charges_mutant_{i}"
    mod = importlib.util.module_from_spec(importlib.util.spec_from_loader(name, loader=None))
    mod.__file__, mod.__package__ = PATH, "heatpump_optimizer"
    sys.modules[name] = mod
    exec(compile(text.replace(old, new), PATH, "exec"), mod.__dict__)
    return mod


def settled(mod, rule, plan, free):
    """`settle` of ``mod`` on the yardstick ``rule`` of the head."""
    own = object.__new__(mod._Yardstick)
    own.__dict__.update(rule.__dict__)
    own.price_of = partial(mod.run_cost, *rule.price_of.args)
    return mod.settle(own, np.array(plan), np.array(free))


def main():
    seconds, seed, parts = float(sys.argv[1]), int(sys.argv[2]), sys.argv[3:]
    mods = {}
    for i, (what, path, old, new, _suites) in enumerate(mut.MUTANTS):
        if path.endswith("dhw_charges.py") and "shows a cycle" not in what and "reach the pass" not in what and (not parts or any(p in what for p in parts)):
            mods[what] = module(i, old, new)
    rng, began, houses = random.Random(seed), time.time(), 0
    differs, first, worst = dict.fromkeys(mods, 0), {}, {}
    held = []

    def spy(rule, plan, free):
        held.append((rule, np.array(plan), np.array(free)))
        return ss.REAL_SETTLE(rule, plan, free)

    while time.time() - began < seconds:
        h = hs.house(rng.choice(tuple(hs.STORES)), rng.random() < 0.5, rng.choice((150.0, 200.0, 250.0, 300.0)), rng.choice((0.1, 0.15, 0.22)),
                     rng.choice((2.0, 2.5, 3.0, 4.0, 6.0)), rng.choice((None, None, 55.0, 60.0)), rng.choice((-12.0, -2.0, 4.0, 12.0)),
                     since_h=rng.choice((24.0, 24.0, 160.0, 200.0)), **(dict(start_cost=1.0, limited=rng.random() < 0.5) if rng.random() < 0.4 else {}))
        job = (h, rng.randrange(1, 40), rng.choice((None, 3.0, 5.0, 8.0)), rng.choice((False, False, True)), rng.choice((50.0, 48.0, 46.0, 44.0, 42.0, 38.0)))
        opt, state, price, outdoor = hs.built(job[0], job[1])
        state = replace(state, dhw_start_hysteresis_k=job[2], dhw_charge_under_way=job[3], dhw_temperature=job[4])
        held.clear()
        with mock.patch.object(dc, "settle", spy), mock.patch.object(DhwPlanner, "_build_dhw_requirements", ss._build):
            try:
                opt.optimize(inputs=solve_inputs(initial_state=state, prices=price, outdoor_temps=outdoor, start_time=hs.START))
            except ss.Stop:
                pass
        houses += 1
        rule, plan, free = held[-1]
        was = rule.judge(plan)
        ours = rule.judge(ss.REAL_SETTLE(rule, plan, free))
        top = np.maximum(rule.ceiling, was.temps[1:])
        for what, mod in mods.items():
            if mod is None:
                continue
            try:
                other = rule.judge(settled(mod, rule, plan, free))
            except Exception as err:  # noqa: BLE001  a mutant that stops is no silent one
                differs[what] += 1
                first.setdefault(what, f"{type(err).__name__}: {err}"[:120])
                continue
            if np.array_equal(other.plan, ours.plan):
                continue
            differs[what] += 1
            first.setdefault(what, job)
            bad = (other.missed - was.missed, float(np.max(other.temps[1:] - top)), int(np.sum(rule.idle_steps(other) & ~rule.idle_steps(was))), other.cost - ours.cost)
            w = worst.setdefault(what, list(bad))
            for n, v in enumerate(bad):
                w[n] = max(w[n], v)
    for what in mods:
        if mods[what] is None:
            print(f"NOT APPLIED {what}")
        elif not differs[what]:
            print(f"same plan in all {houses} houses   {what}")
        else:
            m = worst.get(what)
            print(f"another plan in {differs[what]} of {houses}   {what}" + ("" if m is None else
                  f"   worst: misses {m[0]:+.3f} K steps more than before settle, {m[1]:+.3f} K over the ceiling, {m[2]} charges not started, {m[3]:+.3f} dearer") + f"   first: {first[what]}")
    print(f"RESULT houses={houses}")


if __name__ == "__main__":
    main()
