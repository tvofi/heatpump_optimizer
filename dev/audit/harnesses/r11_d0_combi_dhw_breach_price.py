#!/usr/bin/env python3
"""R11-D0-COMBI-DHW-BREACH-PRICE: which descent arm ships, and how far under its hot-water requirement.

WHY IT EXISTS. #4183's combi house at 0 degC (tests/features_plan.py's ``_SA_ROWS`` combi store row,
clamped levels, no approach) solves twice on main: at the fixed valve target and at the smart-write valve
hold schedule (``optimize``'s hold candidate). Both rank on ``objective_value``, and the hold candidate,
18.874 K under its hot-water requirement, shipped over the fixed one, 14.988 K under, on electricity
alone. This harness drives that house and its D12 siblings, every descent arm forced
(``h.branch_descents``), and prints per row each solve's arms (``_lowest_arm`` calls) with their ranking
score (``objective_value`` plus ``dhw_breach_cost`` where the arm carries it, as ``_better_objective``
adds them) and their published walk's worst hot-water shortfall, then the plan the result publishes.

    PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py [--unpriced]
    PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py section
    PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py candidates
    PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py hold
    PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py switch

``section`` runs tests/features_plan.py's header (everything before its first ``R.section``) and then its
R11-D0-COMBI-DHW-BREACH-PRICE section alone, exiting with that section's ``R.close``: the killing check of
the fix's mutation proof, a minute where the whole script takes many.

Run from a tree's root: the modules come from that tree, so the same file run from a ``git worktree``
at another commit measures that commit. ``--unpriced`` makes ``optimizer.hot_water_breach_cost`` return
0.0 (the null control; a tree without it is unchanged): rows where no arm's walk falls more than 0.05 K
under its requirement print the same ``shipped`` digest priced and unpriced, and at the merge base.

``candidates`` drives ``_co_optimize``'s re-planned hot-water candidate on the separate-store rows
(``CANDIDATE_ROWS``) and prints, per row, the decision production made beside the priced one; its own
docstring states the line. ``hold`` drives ``optimize``'s smart-write valve hold candidate on every store
kind (``HOLD_ROWS``), priced and with the price zeroed. ``switch`` runs the ``tests/features.py`` block that drives
``_avoid_priced_switches``, exiting with its close.

Per row: ``solve <i> arm <score> short_k <K>`` per arm each ``_lowest_arm`` call ran, then ``shipped
<sha256[:16] of the space and hot-water schedules' tobytes()> solve <i> short_k <K> predicted_cost
<cost>``: ``solve`` the call whose returned walk the result publishes.
"""
from __future__ import annotations

import dataclasses
import hashlib
import sys
from datetime import datetime, timezone

import numpy as np

import heatpump_optimizer.optimizer as om
from profiles import solve_inputs

_MOD = {"min_electrical_power": 0.53, "max_electrical_power": 3.0}
_COMBI = {"dhw_combi_tank_enabled": True, "combi_dhw_effectiveness": 0.85, "combi_potable_volume_l": 40.0,
          "mixing_valve_mode": "smart_write", "dhw_enabled": True, "dhw_tank_volume": 200.0}
#: name, plant, outdoor degC: the D12 rows the arm ranking reaches (a hot-water solve), and the space-only null.
ROWS = (
    ("combi store, 504 l buffer", {**_COMBI, "buffer_tank_volume": 504.0}, 0.0),
    ("combi store, 504 l buffer, mild", {**_COMBI, "buffer_tank_volume": 504.0}, 9.0),
    ("combi enabled, no buffer", {**_COMBI, "buffer_tank_volume": 0.0}, 0.0),
    ("separate store, no buffer", {"dhw_enabled": True, "dhw_tank_volume": 200.0}, 0.0),
    ("separate store, 750 l buffer behind a valve",
     {"dhw_enabled": True, "dhw_tank_volume": 200.0, "buffer_tank_volume": 750.0, "mixing_valve_mode": "manual"}, 0.0),
    ("separate store, two zones, buffer behind a valve",
     {"dhw_enabled": True, "dhw_tank_volume": 200.0, "two_zone_enabled": True, "buffer_tank_volume": 750.0,
      "mixing_valve_mode": "manual"}, 0.0),
    ("space only, no hot water", {"dhw_enabled": False}, 0.0),
)


def _short(requirement, temps) -> float:
    req = np.asarray(requirement, dtype=float)
    return float(np.max(req - np.asarray(temps, dtype=float)[1 : req.size + 1]))


def solve(plant: dict, out_c: float) -> tuple[list[list[tuple[float, float]]], object, list[tuple[np.ndarray, float]]]:
    opt = om.HeatPumpOptimizer(om.ThermalModel(om.ThermalParameters(**{**_MOD, **plant})),
                               om.OptimizationConfig(clamp_planned_levels=True))
    n, real_lo, real_owd, arms, shipped = opt.config.n_steps, om._lowest_arm, opt._optimize_with_dhw, [], []

    def lowest(o, through, branch):
        arms.append([])

        def seen(arm, first):
            got = through(arm, first)
            arms[-1].append((float(got.objective_value) + getattr(got, "dhw_breach_cost", 0.0), _short(got.kept[1], got.walk[4])))
            return got
        got = real_lo(o, seen, branch)
        shipped.append((np.asarray(got.walk[4], dtype=float), _short(got.kept[1], got.walk[4])))
        return got

    opt._optimize_with_dhw = lambda h, planner: real_owd(dataclasses.replace(h, branch_descents=True), planner)
    state = om.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=out_c)
    inputs = solve_inputs(initial_state=state, prices=0.2 + 0.1 * np.sin(np.arange(n) * 4 * np.pi / n),
                          outdoor_temps=np.full(n, out_c), start_time=datetime(2026, 1, 10, tzinfo=timezone.utc))
    om._lowest_arm = lowest
    try:
        res = opt.optimize(inputs=inputs)
    finally:
        om._lowest_arm = real_lo
    return arms, res, shipped


_SECTION = 'R.section("R11-D0-COMBI-DHW-BREACH-PRICE'


def section() -> None:
    path = "tests/features_plan.py"
    src = open(path, encoding="utf-8").read()
    head = src[: src.index("\nR.section(") + 1]
    body = src[src.index(_SECTION): src.rindex("sys.exit(R.close(")]
    # The two module aliases the section borrows from earlier sections of the script.
    pre = "from unittest import mock as _sa_mk\nimport dataclasses as _sa_dc\n"
    sys.path[:0] = ["tests", "custom_components"]
    code = head + pre + body + 'sys.exit(R.close("BREACH PRICE SECTION CHECKS"))\n'
    exec(compile(code, path, "exec"), {"__name__": "__main__", "__file__": path})


_WOOD = {"two_zone_enabled": True, "buffer_tank_volume": 200.0, "mixing_valve_mode": "manual", "mixing_valve_target": 21.0,
         "wood_tank_configured": True, "wood_tank_volume": 500.0, "dhw_enabled": True, "dhw_tank_volume": 200.0,
         "dhw_wood_coil_enabled": True, "topology_layout_override": "two_tank_4way"}
#: The separate-store plants ``candidates`` drives: the fix review's ``coopt_probe.py`` rows (verdict/4254), then a
#: wood-tank coil (``dhw_coil_active``, wood at 60 degC), whose re-plan reads the space plan's wood trajectory.
CANDIDATE_ROWS = (
    ("separate store, no buffer", {"dhw_enabled": True, "dhw_tank_volume": 200.0}),
    ("separate store, 750 l buffer behind a valve",
     {"dhw_enabled": True, "dhw_tank_volume": 200.0, "buffer_tank_volume": 750.0, "mixing_valve_mode": "manual"}),
    ("separate store, two zones, buffer behind a valve",
     {"dhw_enabled": True, "dhw_tank_volume": 200.0, "two_zone_enabled": True, "buffer_tank_volume": 750.0,
      "mixing_valve_mode": "manual"}),
    ("separate store, small 120 l tank", {"dhw_enabled": True, "dhw_tank_volume": 120.0}),
    ("separate store, weak 1.5 kW pump",
     {"dhw_enabled": True, "dhw_tank_volume": 200.0, "max_electrical_power": 1.5, "min_electrical_power": 0.4}),
    ("wood coil, two-tank 4-way", _WOOD),
    ("wood coil, two-tank 4-way, 120 l tank", {**_WOOD, "dhw_tank_volume": 120.0}),
)


def candidates() -> None:
    """Per separate-store row, 0 and -10 degC, levels clamped and not: what ``_co_optimize`` did with its
    re-planned hot-water candidate (``adopted`` reads the plan it returned) beside each side's score and the
    priced shortfall of its tank walk at the raw powers (``hot_water_breach_cost`` x ``price_weight``, the
    harness's own walk, the same for both sides). ``priced`` is the decision that sum makes; ``AGREES`` or
    ``DIFFERS`` compares it with what production did."""
    from heatpump_optimizer.dhw_planner import hot_water_breach_cost
    real = om.HeatPumpOptimizer._co_optimize
    log: list[str] = []

    def breach(self, h, space, dhw, req, rates):
        walk = self.model.simulate_trajectory_with_dhw(
            initial_state=h.initial_state, space_power_schedule=space, dhw_power_schedule=dhw,
            weather=om.WeatherSeries.from_horizon(h), step_hours=h.step_hours, dt_hours=h.dt,
            dhw_draw_rates=rates, valve_targets=h.valve_targets)
        return hot_water_breach_cost(req, walk[4], h.prices) * self.config.price_weight

    def spied(self, h, **kw):
        seen, req_in = {}, np.array(self._dhw_requirement, dtype=float)

        def spy(*a, **k):
            out = kw["solve_space"](*a, **k)
            seen["cand"], seen["req"] = (np.asarray(a[0], dtype=float), out), np.array(self._dhw_requirement, dtype=float)
            return out
        got = real(self, h, **{**kw, "solve_space": spy})
        if "cand" not in seen:
            log.append("  co_optimize: no scored candidate")
            return got
        replanned, (cand_space, _status, score) = seen["cand"]
        rates = kw["draw_rates"]
        b_in = breach(self, h, np.asarray(kw["space_power"], dtype=float), np.asarray(kw["dhw_power"], dtype=float),
                      req_in, rates)
        b_c = breach(self, h, np.asarray(cand_space, dtype=float), replanned, seen["req"], rates)
        adopted = bool(np.array_equal(np.asarray(got[1], dtype=float), replanned))
        priced = score + b_c < kw["best_score"] + b_in - 1e-9
        log.append(f"  incumbent {kw['best_score']:.4f} breach {b_in:.4f} | candidate {score:.4f} breach {b_c:.4f}"
                   f" | adopted {adopted} priced {priced} {'AGREES' if adopted == priced else 'DIFFERS'}")
        return got

    om.HeatPumpOptimizer._co_optimize = spied
    for out_c in (0.0, -10.0):
        for name, plant in CANDIDATE_ROWS:
            for clamp in (True, False):
                opt = om.HeatPumpOptimizer(om.ThermalModel(om.ThermalParameters(**{**_MOD, **plant})),
                                           om.OptimizationConfig(clamp_planned_levels=clamp))
                n = opt.config.n_steps
                state = om.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=out_c,
                                        wood_tank_temperature=60.0 if plant.get("wood_tank_configured") else None)
                log.clear()
                opt.optimize(inputs=solve_inputs(
                    initial_state=state, prices=0.2 + 0.1 * np.sin(np.arange(n) * 4 * np.pi / n),
                    outdoor_temps=np.full(n, out_c), start_time=datetime(2026, 1, 10, tzinfo=timezone.utc)))
                print(f"{name} at {out_c:g} degC clamp={clamp}")
                print("\n".join(log) or "  co_optimize: not called")


_SW_STORE = {"dhw_enabled": True, "dhw_tank_volume": 200.0, "buffer_tank_volume": 750.0, "mixing_valve_mode": "smart_write"}
#: The smart-write rows ``hold`` drives: a buffer that is a store (``buffer_is_store``) draws ``optimize``'s
#: valve hold candidate; a 35 l buffer is none, and a space-only solve carries no hot-water breach.
HOLD_ROWS = (
    ("separate store, 750 l buffer, smart_write", _SW_STORE),
    ("separate store, two zones, 750 l buffer, smart_write", {**_SW_STORE, "two_zone_enabled": True}),
    ("separate store, small 120 l tank, 750 l buffer, smart_write", {**_SW_STORE, "dhw_tank_volume": 120.0}),
    ("separate store, weak 1.5 kW pump, 750 l buffer, smart_write",
     {**_SW_STORE, "max_electrical_power": 1.5, "min_electrical_power": 0.4}),
    ("combi store, 504 l buffer, smart_write", {**_COMBI, "buffer_tank_volume": 504.0}),
    ("space only, 750 l buffer, smart_write", {**_SW_STORE, "dhw_enabled": False}),
    ("separate store, 35 l buffer (not a store), smart_write", {**_SW_STORE, "buffer_tank_volume": 35.0}),
)


def hold() -> None:
    """Per ``HOLD_ROWS`` row at 0 and -10 degC, levels clamped: whether ``optimize`` drew its valve hold
    candidate, each side of that ranking (``_better_objective``'s first call on two ``OptimizationResult``
    after ``_derive_hold_schedule`` proposed one) as objective and ``dhw_breach_cost``, the side it took, and
    whether the published schedules are byte-identical with ``hot_water_breach_cost`` returning 0.0."""
    real_better, real_derive = om._better_objective, om.HeatPumpOptimizer._derive_hold_schedule

    def run(plant, out_c, priced):
        seen: dict = {}

        def derive(self, *a, **k):
            got = real_derive(self, *a, **k)
            seen["proposed"] = got is not None
            return got

        def better(left, right):
            got = real_better(left, right)
            if seen.get("proposed") and "hold" not in seen and isinstance(left, om.OptimizationResult) \
                    and isinstance(right, om.OptimizationResult):
                seen["hold"] = (left.objective_value, left.dhw_breach_cost, right.objective_value,
                                right.dhw_breach_cost, "hold" if got is right else "fixed")
            return got
        opt = om.HeatPumpOptimizer(om.ThermalModel(om.ThermalParameters(**{**_MOD, **plant})),
                                   om.OptimizationConfig(clamp_planned_levels=True))
        n = opt.config.n_steps
        state = om.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=out_c)
        saved = om.hot_water_breach_cost
        om._better_objective, om.HeatPumpOptimizer._derive_hold_schedule = better, derive
        om.hot_water_breach_cost = saved if priced else (lambda *a: 0.0)
        try:
            res = opt.optimize(inputs=solve_inputs(
                initial_state=state, prices=0.2 + 0.1 * np.sin(np.arange(n) * 4 * np.pi / n),
                outdoor_temps=np.full(n, out_c), start_time=datetime(2026, 1, 10, tzinfo=timezone.utc)))
        finally:
            om._better_objective, om.HeatPumpOptimizer._derive_hold_schedule = real_better, real_derive
            om.hot_water_breach_cost = saved
        dhw = np.asarray(res.dhw_power_schedule if res.dhw_power_schedule is not None else [], dtype=float)
        return seen, np.asarray(res.power_schedule, dtype=float).tobytes() + dhw.tobytes()

    for out_c in (0.0, -10.0):
        for name, plant in HOLD_ROWS:
            seen, blob = run(plant, out_c, True)
            _, blob0 = run(plant, out_c, False)
            if "hold" in seen:
                fo, fb, ho, hb, took = seen["hold"]
                ranked = f"fixed {fo:.4f} breach {fb:.4f} | hold {ho:.4f} breach {hb:.4f} | took {took}"
            else:
                ranked = f"hold candidate proposed {seen.get('proposed', False)}, not ranked"
            print(f"{name} at {out_c:g} degC: {ranked} | priced==unpriced {blob == blob0}")


def switch() -> int:
    """``tests/features.py``'s R10-DUTY-SWITCH-PLANNER-PRICE block through ``tools/audit/seat/features_block.py``,
    with the two imports it borrows from earlier blocks: the killing check of ``_avoid_priced_switches``' ranking."""
    import os
    import subprocess
    pre = "from dataclasses import replace as _dhw_store_with\nfrom types import SimpleNamespace"
    return subprocess.call(
        [sys.executable, "tools/audit/seat/features_block.py", "--prelude", pre,
         "from types import SimpleNamespace as _DspNS", 'R.section("R11-OUTSIDE-HONEST-STARTS-RUNS'],
        env={**os.environ, "PYTHONPATH": "tests/hastub"})


def main(argv: list[str]) -> None:
    if argv[:1] == ["section"]:
        section()
        return
    if argv[:1] == ["candidates"]:
        candidates()
        return
    if argv[:1] == ["switch"]:
        sys.exit(switch())
    if argv[:1] == ["hold"]:
        hold()
        return
    if "--unpriced" in argv and hasattr(om, "hot_water_breach_cost"):
        om.hot_water_breach_cost = lambda *a: 0.0
    for name, plant, out_c in ROWS:
        arms, res, walks = solve(plant, out_c)
        print(f"{name} at {out_c:g} degC")
        for i, call in enumerate(arms):
            for score, gap in call:
                print(f"  solve {i} arm {score:.4f} short_k {gap:.3f}")
        dhw = np.asarray(res.dhw_power_schedule if res.dhw_power_schedule is not None else [], dtype=float)
        blob = np.asarray(res.power_schedule, dtype=float).tobytes() + dhw.tobytes()
        tank = np.asarray(res.dhw_temp_trajectory if res.dhw_temp_trajectory is not None else [], dtype=float)
        hit = [i for i, (w, _) in enumerate(walks) if w.shape == tank.shape and np.array_equal(w, tank)]
        which = f"solve {hit[-1]} short_k {walks[hit[-1]][1]:.3f}" if hit else "solve n/a short_k n/a"
        print(f"  shipped {hashlib.sha256(blob).hexdigest()[:16]} {which} predicted_cost {float(res.predicted_cost):.4f}")


if __name__ == "__main__":
    main(sys.argv[1:])
