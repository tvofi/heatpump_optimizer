#!/usr/bin/env python3
"""The figures of R13-SEAM-SOLVE-RECORD's seven findings, read on whichever tree it runs in.

The round's own harnesses drive names the solve record removed (``_replay_end_state``, ``_plateau_aware_topk_sum``, the optimizer's
``_space_avail`` and ``_dhw_requirement``, tuples in place of a record). Each figure here is the same one by the finder's own rule.

RESULT leaked_state=       #5198, #5486: what a refused re-plan leaves changed of the incumbent's availability and requirement, over the
                           two exits that refuse it before the ranking (an equal schedule; a solve that raises). 0 wanted.
RESULT escaped=            #5222: 1 if an objective that raises leaves ``_solve_space`` instead of ending in a failed plan. 0 wanted.
RESULT end_slab_diff_k=    #5119: the slab the settlement is handed against the published track's end, K, under a learned approach. 0 wanted.
RESULT fd_down=            #5259: the capacity charge's slope, money per kW, as one of four equal runner-ups under one higher peak falls. Over 0 wanted.
RESULT upper_slab_gap=     #5348: the largest |objective(p) - objective_batch(p)[0]| over the four pairs of emitters, money. 0 wanted.
RESULT params_over_10=     #5408: the architecture score's own count.
Null: every figure but the last has a control printed beside it that reads the same on both trees.

Command, from the tree to read:
  PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r13_solve_record_findings.py
"""
from __future__ import annotations

import os
import sys
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_name, "1")

import numpy as np

ROOT = Path.cwd()
START = datetime(2026, 1, 15, tzinfo=timezone.utc)


def house(tm, om, **options):
    """A house on a six-hour horizon."""
    return om.HeatPumpOptimizer(
        tm.ThermalModel(tm.ThermalParameters.from_config(options)), om.OptimizationConfig(horizon_hours=6, time_step_minutes=15))


def solved(opt, tm, approach=None):
    from profiles import prices, solve_inputs, weather
    n = opt.config.n_steps
    out, wind, rain, sun = (np.asarray(x, dtype=float)[:n] for x in weather("winter_cold", START))
    return opt.optimize(inputs=replace(solve_inputs(
        initial_state=tm.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(out[0])),
        prices=np.asarray(prices("winter_typical", START), dtype=float)[:n], outdoor_temps=out, wind_speeds=wind, precipitation=rain,
        solar_radiation=sun, start_time=START), approach=approach))


def leaked(om, tm):
    """(over the refusing exits, over an adopted candidate: the control, which has to change both)."""
    opt = house(tm, om)
    space, hot = np.array([3.0, 1.0, 1.0, 1.0]), np.array([0.0, 2.0, 0.0, 0.0])
    avail, owed = np.ones(4), np.full(4, 45.0)
    record = getattr(om, "_PlanRecord", None)

    def one(schedule, solve, better=False):
        h = SimpleNamespace(step_hours=np.arange(4) / 4.0, dt=0.25)
        more = dict(solve_space=solve, p_max=3.0, planner=SimpleNamespace(_dhw_coil_wood_forecast=lambda *_a: None))
        build = SimpleNamespace(schedule=schedule), np.full(4, 50.0)
        with mock.patch.object(om, "_dhw_build", lambda *_a, **_k: build), \
                mock.patch.object(om, "_hot_water_better", lambda *_a: better):
            if record is None:
                opt._space_avail, opt._dhw_requirement = avail, owed
                opt._co_optimize(h, space_power=space, dhw_power=hot, status="optimal", best_score=10.0, **more)
                left = opt._space_avail, opt._dhw_requirement
            else:
                out = opt._co_optimize(h, record(
                    space=space, dhw=hot, status="optimal", objective_value=10.0, avail=avail, requirement=owed), **more)
                left = out.avail, out.requirement
        return (left[0] is not avail) + (left[1] is not owed)

    def solve(*args):
        if record is None:
            opt._space_avail = np.zeros(4)
            return np.zeros(4), "optimal", 1.0
        return record(space=np.zeros(4), dhw=args[0], status="optimal", objective_value=1.0, avail=np.zeros(4), requirement=args[1])

    def boom(*args):
        solve(*args)
        raise RuntimeError("the candidate's solve failed")
    moved = np.array([1.0, 0.0, 0.0, 0.0])
    return one(hot.copy(), boom) + one(moved, boom), one(moved, solve, better=True)


def escaped(om, tm):
    """(whether the raising objective escapes, how a sound one ends)."""
    opt, n = house(tm, om), 4
    h = SimpleNamespace(n_steps=n, dt=0.25, prices=np.ones(n), space_blocked=False, space_pins=None, dhw_pins=None, extra_starts=None,
                        power_caps=None, power_caps_extra=None, off_steps=None)

    def status(objective):
        out = opt._solve_space(np.zeros(n), None, h, 3.0, np.zeros(n), np.zeros(n), objective, lambda rows, *_a, **_k: np.sum(rows, axis=1))
        return out[1] if isinstance(out, tuple) else out.status

    def broken(*_a, **_k):
        raise ArithmeticError("the objective")
    try:
        out = int(not status(broken).startswith("failed ("))
    except ArithmeticError:
        out = 1
    return out, status(lambda x, *_a, **_k: float(np.sum(x)))


def end_diff(om, tm, runs):
    """(slab difference, saving) under a learned approach, and without one."""
    def diff(approach):
        opt, seen = house(tm, om), []
        real = opt._settle_horizon
        opt._settle_horizon = lambda *a, **k: seen.append(a[4]) or real(*a, **k)
        result = solved(opt, tm, approach)
        return abs(seen[-1].slab_temperature - result.slab_temp_trajectory[-1]), result.predicted_savings
    return diff(runs.Approach(np.full(8, 3.0), np.zeros(0), 0.0, 0.25)), diff(None)


def fd_down(om, tariff):
    """Five days of one hourly window, excesses 5, 5, 5, 5, 10 over 2 kW, three peaks billed at 20 a kW; then five of 5.
    Read in the form a solve without a start price descends on: the scored one, where the tree has no other for it."""
    hinge = tariff.DESCENT_HINGE_KW if hasattr(om, "_peaks_can_tie") else None
    def charge(first, top):
        bill = tariff.PeakBilling(threshold_kw=2.0, price_per_kw=20.0, window_minutes=60, dt_hours=1.0, peaks_averaged=3,
                                  distinct_days=True, window_days=np.arange(5))
        return float(tariff.peak_cost_batch(np.array([[first, 7.0, 7.0, 7.0, top]]), np.zeros(5), bill, hinge)[0])
    eps = 1e-4
    return tuple((charge(7.0, top) - charge(7.0 - eps, top)) / eps for top in (12.0, 7.0))


def upper_slab_gap(om, tm):
    """Pair of emitters -> the scalar objective less the batch's row, on one plan."""
    gaps = {}
    for upper in ("radiators", "floor"):
        for lower in ("radiators", "floor"):
            opt = house(tm, om, two_zone_mode="on", upper_floor_thermal_mass=3.0, lower_floor_thermal_mass=4.5, upper_floor_heat_loss=0.10,
                        lower_floor_heat_loss=0.09, upper_floor_emitter=upper, lower_floor_emitter=lower)
            real, seen = opt._solve_objectives, []
            opt._solve_objectives = lambda h, real=real, seen=seen: seen.append(real(h)) or seen[-1]
            solved(opt, tm)
            objective, batch, plan = *seen[-1][1:3], np.full(opt.config.n_steps, 2.0)
            gaps[f"{upper}/{lower}"] = round(abs(float(objective(plan)) - float(batch(plan[None])[0])), 6)
    return gaps


def over_ten():
    sys.path.insert(0, str(ROOT / "tools" / "audit"))
    from archscore.metrics import common, footprint
    pkg = common.load(str(ROOT))
    return sorted(footprint.params_over_10_sites({m.name: m.tree for m in pkg.mods.values() if "." not in m.name}))


def main():
    import logging
    logging.disable(logging.CRITICAL)
    from heatpump_optimizer import optimizer as om, runs, tariff, thermal_model as tm
    left, adopted = leaked(om, tm)
    print(f"RESULT leaked_state={left} (control, an adopted re-plan moves {adopted})")
    out, sound = escaped(om, tm)
    print(f"RESULT escaped={out} (control, a sound objective ends '{sound}')")
    (slab, saving), (plain, plain_saving) = end_diff(om, tm, runs)
    print(f"RESULT end_slab_diff_k={slab:.6f} saving {saving:.4f} (control, no learned approach: {plain:.6f} saving {plain_saving:.4f})")
    down, tied = fd_down(om, tariff)
    print(f"RESULT fd_down={down:.6f} (control, five equal peaks: {tied:.6f})")
    gaps = upper_slab_gap(om, tm)
    print(f"RESULT upper_slab_gap={max(gaps.values())} {gaps}")
    sites = over_ten()
    print(f"RESULT params_over_10={len(sites)} {sites}")


if __name__ == "__main__":
    main()
