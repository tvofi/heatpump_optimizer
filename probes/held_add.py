#!/usr/bin/env python3
"""Two limits of `settle` taken away, in one house each: the free steps in the branch that adds heat, and the ceiling of a trial.

  PYTHONPATH=tests:tests/hastub python3 held_add.py      from the root of a tree that holds the group's harness
"""
import os
import sys
from dataclasses import replace
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [".", "tests", "custom_components", "tests/hastub", "dev/audit/harnesses", HERE]
import numpy as np  # noqa: E402

import mut  # noqa: E402
import mut_differs as md  # noqa: E402
import r13_hot_water_step as hs  # noqa: E402
import settle_start as ss  # noqa: E402
from heatpump_optimizer import dhw_charges as dc  # noqa: E402
from heatpump_optimizer.dhw_planner import DhwPlanner  # noqa: E402
from profiles import solve_inputs  # noqa: E402

MODS = {what: md.module(900 + i, old, new) for i, (what, path, old, new, _s) in enumerate(mut.MUTANTS)
        if what in ("heat is added in a held step", "a trial over the ceiling is kept")}


def given(h, seed, hyst, running, tank):
    opt, state, price, outdoor = hs.built(h, seed)
    state = replace(state, dhw_start_hysteresis_k=hyst, dhw_charge_under_way=running, dhw_temperature=tank)
    held = []

    def spy(rule, plan, free):
        held.append((rule, np.array(plan), np.array(free)))
        return ss.REAL_SETTLE(rule, plan, free)
    with mock.patch.object(dc, "settle", spy), mock.patch.object(DhwPlanner, "_build_dhw_requirements", ss._build):
        try:
            opt.optimize(inputs=solve_inputs(initial_state=state, prices=price, outdoor_temps=outdoor, start_time=hs.START))
        except ss.Stop:
            pass
    return held[-1]


rule, plan, free = given(hs.house("uniform", False, 300.0, 0.22, 2.5, 55.0, -12.0, since_h=160.0), 11, 5.0, True, 42.0)
ours = ss.REAL_SETTLE(rule, plan, free)
added = np.flatnonzero(ours > plan + 1e-6)
print("adds heat in steps", added.tolist(), "where the plan misses", round(rule.judge(plan).missed, 2), "K steps")
free[added] = False
for what in (None, "heat is added in a held step"):
    got = ss.REAL_SETTLE(rule, plan, free) if what is None else md.settled(MODS[what], rule, plan, free)
    print(f"  the same steps held: {what or 'as it stands'}: heat added in held steps {np.flatnonzero((got > plan + 1e-6) & ~free).tolist()}")

rule, plan, free = given(hs.house("layered", False, 200.0, 0.15, 6.0, 60.0, -12.0, since_h=24.0), 31, 5.0, True, 48.0)
was = rule.judge(plan)
top = np.maximum(rule.ceiling, was.temps[1:])
for what in (None, "a trial over the ceiling is kept"):
    got = rule.judge(ss.REAL_SETTLE(rule, plan, free) if what is None else md.settled(MODS[what], rule, plan, free))
    print(f"  ceiling {rule.ceiling.max():.2f} C, hottest before {was.temps.max():.2f}: {what or 'as it stands'}: hottest {got.temps.max():.2f} C, {float(np.max(got.temps[1:] - top)):+.2f} K over")
