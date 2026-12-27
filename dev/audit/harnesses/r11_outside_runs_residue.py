"""R11-OUTSIDE-RUNS-RESIDUE: the commit stage's re-solves, and the off-time headroom cut.

    OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub:custom_components:tests:dev/audit/harnesses \\
        python3 dev/audit/harnesses/r11_outside_runs_residue.py matrix|parts|headroom

Synthetic throughout; no private data. The houses are
``r11_honest_starts_runs.py``'s (``_switch_solve`` with hot water,
``_grid_solve`` without), so the cells are the ones that harness's ``stage``
mode already reads.

``matrix``: the D12 combination matrix the commit stage reaches, one solve
per cell. Axes cover the compressor (duty-cycle unclamped at a 1.5 kW floor,
modulating clamped at 1.5 kW, fixed-speed clamped at 5.5 kW). Hot water is
on with the contributor's duty-switch pair (a certain stop from hot water to
heating with 501 s off), on with no pair, or off (buffered space only). The
start price is 0.3 or 0 (the null, where the duty-cycle install never enters the
stage), across two price phases. Per cell, it prints the sha1 of the shipped
space and hot-water arrays and the objective's repr. It adds the process CPU of
``optimizer._resolved_runs``, the L-BFGS-B runs it starts, and the batch
evaluations it makes at a point the same box already valued. Runs on any tree
with ``_resolved_runs``; read the sha1 column against the merge base's.
Exits 1 when an unpriced duty-cycle cell enters the stage.

``parts``: inside ``_resolved_runs`` on the ``matrix`` cells, every
candidate re-solved and the winner polished with no memo (the merge base's
form, 578ebe43c3), step by step beside the tree's own call. It prints CPU of
the first and second candidate's runs and of the polish, which candidate wins
and by how much, and how often the polish gains. What each cut that changes the
shipped plan (one candidate, no polish) would save and lose.

``headroom``: the ``median_off_s`` headroom cut after a duty change, end to
end from the learner. A ``DutySwitchLearner`` whose hot-water-to-heating
direction is latched with off times 480, 501 and 520 s publishes its pairs
into ``OptimizationConfig``; ``optimizer._stop_availability`` and
``duty_legs.space_headroom`` then bound a duty-cycle install's heating in the
step after a hot-water block. Null control: the same learner with no off time
recorded charges nothing (``None``), and the bound is ``p_max - dhw``. Exits 1
when the charged step's bound is not ``avail * p_max - dhw`` or the null cuts.
"""
from __future__ import annotations

import hashlib
import sys
import time

import numpy as np

import heatpump_optimizer.optimizer as om
from heatpump_optimizer import duty_legs, duty_switch, runs
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters

import r11_honest_starts_runs as H

COMPRESSORS = (("duty-cycle", False, 1.5), ("modulating clamped", True, 1.5), ("fixed-speed", True, 5.5))
HOT_WATER = ("pair", "no pair", "off")
PRICES = (0.3, 0.0)
PHASES = (30, 60)


def _cells():
    for name, clamp, p_min in COMPRESSORS:
        for water in HOT_WATER:
            for price in PRICES:
                for phase in PHASES:
                    if water == "off":
                        solve = (lambda c=clamp, p=p_min, pr=price:
                                 H._grid_solve(pr, c, p, 1.0, 2.0))
                    else:
                        pair = H.PAIR if water == "pair" else (0.0, 0.0)
                        solve = (lambda c=clamp, p=p_min, pr=price, ph=phase, pp=pair:
                                 H._switch_solve(c, p, pp, "both", ph, 2.0, cost=pr))
                    yield f"{name:18s} water {water:7s} price {price} phase {phase}", solve
                    if water == "off":
                        break


def _shipped(result) -> str:
    if isinstance(result, tuple):
        space, dhw, value = result[3], result[4], result[0]
    else:
        space, dhw, value = result.power_schedule, result.dhw_power_schedule, result.objective_value
    digest = hashlib.sha1()
    for arr in (space, dhw):
        digest.update(np.asarray(arr if arr is not None else [], dtype=float).tobytes())
    digest.update(repr(float(value)).encode())
    return digest.hexdigest()[:12]


def matrix() -> int:
    kept_rr, kept_run = om._resolved_runs, om._lbfgsb_run
    acc = {"s": 0.0, "runs": 0, "calls": 0, "repeats": 0}
    inside = [False]

    def run(objective, batch, x0, bounds, args, maxiter, memo=None):
        if not inside[0] or batch is None:
            return kept_run(objective, batch, x0, bounds, args, maxiter, memo)
        acc["runs"] += 1
        key = tuple(bounds)
        seen = acc.setdefault(key, set())

        def counted(rows, *a):
            point = np.asarray(rows, dtype=float)[0].tobytes()
            acc["repeats"] += point in seen
            seen.add(point)
            return batch(rows, *a)

        return kept_run(objective, counted, x0, bounds, args, maxiter, memo)

    def rr(*args):
        inside[0] = True
        t = time.process_time()
        try:
            return kept_rr(*args)
        finally:
            acc["s"] += time.process_time() - t
            acc["calls"] += 1
            inside[0] = False

    om._resolved_runs, om._lbfgsb_run = rr, run
    bad, total = 0, 0.0
    try:
        for label, solve in _cells():
            acc.clear()
            acc.update({"s": 0.0, "runs": 0, "calls": 0, "repeats": 0})
            t = time.process_time()
            result = solve()
            seconds = time.process_time() - t
            total += acc["s"]
            print(f"{label}: shipped {_shipped(result)} stage_calls {acc['calls']} runs {acc['runs']}"
                  f" repeated_points {acc['repeats']} resolved_s {acc['s']:.2f} solve_s {seconds:.2f}")
            bad += "duty-cycle" in label and "price 0.0" in label and acc["calls"] > 0
    finally:
        om._resolved_runs, om._lbfgsb_run = kept_rr, kept_run
    print(f"resolved_s total {total:.2f}; unpriced duty-cycle cells that entered the stage {bad}")
    return 1 if bad else 0


def parts() -> int:
    kept_rr = om._resolved_runs
    st = {"cand_s": [0.0, 0.0], "pol_s": 0.0, "win": [0, 0], "gains": [], "pol": []}

    def rr(opt, dhw, maxiter, scoped):
        floor, args = runs.floor_kw(opt.model.params.min_electrical_power), () if dhw is None else (dhw,)
        found = []
        for i, (plan, scope) in enumerate(scoped):
            lo, hi, _, _ = om._stage_box(opt, scope[0], dhw)
            box = om._run_bounds(plan, lo, hi, floor)
            t = time.process_time()
            run = om._lbfgsb_run(scope[1], scope[2], plan, box, args, maxiter)
            st["cand_s"][i] += time.process_time() - t
            found.append((float(scope[1](np.asarray(run.x, dtype=float), *args)), run, box, scope))
        if len(found) == 2:
            st["win"][int(found[1][0] < found[0][0])] += 1
            if found[1][0] < found[0][0]:
                st["gains"].append(found[0][0] - found[1][0])
        s0, run, box, scope = min(found, key=lambda c: c[0])
        t = time.process_time()
        x = np.asarray(om._lbfgsb_restart(run, scope[1], box, args, maxiter, scope[2]).x, dtype=float)
        st["pol_s"] += time.process_time() - t
        st["pol"].append(s0 - float(scope[1](x, *args)))
        return kept_rr(opt, dhw, maxiter, scoped)

    om._resolved_runs = rr
    try:
        for _, solve in _cells():
            solve()
    finally:
        om._resolved_runs = kept_rr
    pol = np.array(st["pol"])
    print(f"first candidate run_s {st['cand_s'][0]:.2f}, second {st['cand_s'][1]:.2f}, polish_s {st['pol_s']:.2f}")
    print(f"second candidate wins {st['win'][1]} of {sum(st['win'])} two-candidate calls,"
          f" by {sorted(round(g, 4) for g in st['gains'])}")
    print(f"polish gains in {(pol > 0).sum()} of {pol.size} calls, max {pol.max() if pol.size else 0:.4g}")
    return 0


def _learner(off_s: list[float]) -> duty_switch.DutySwitchLearner:
    learner = duty_switch.DutySwitchLearner()
    d = learner.directions[duty_switch.DIRECTIONS[0]]
    d.k, d.kept_w, d.usable, d.off_s = 6.0, 0.0, True, list(off_s)
    return learner


def headroom() -> int:
    params = ThermalParameters()
    params.min_electrical_power, params.max_electrical_power, params.dhw_enabled = 1.5, 5.5, True
    space = np.array([2.0, 2.0, 0.0, 3.0, 3.0, 3.0, 2.0, 2.0])
    dhw = np.array([0.0, 0.0, 0.0, 4.0, 0.0, 0.0, 0.0, 0.0])
    bad = 0
    for label, offs in (("off times 480/501/520 s", [480.0, 501.0, 520.0]), ("null: no off time", [])):
        learner = _learner(offs)
        cfg = om.OptimizationConfig(clamp_planned_levels=False, cycling_cost=0.3)
        for key, value in learner.config_fields().items():
            setattr(cfg, key, value)
        opt = om.HeatPumpOptimizer(ThermalModel(params), cfg)
        avail = om._stop_availability(opt, space, dhw, 5.5)
        bound = duty_legs.space_headroom(5.5, dhw, avail, None)
        pairs = learner.planner_pairs()
        print(f"{label}: planner pairs {pairs}, availability"
              f" {None if avail is None else np.round(avail, 4).tolist()}, bound {np.round(bound, 4).tolist()}")
        if offs:
            lost = duty_legs.lost_share(pairs[0], pairs[1])
            charged = avail is not None and np.flatnonzero(avail < 1.0).tolist() == [4]
            bad += not (charged and np.isclose(bound[4], (1.0 - lost) * 5.5 - dhw[4]))
            print(f"  lost share p x median off / 900 s = {lost:.4f}; charged steps"
                  f" {[] if avail is None else np.flatnonzero(avail < 1.0).tolist()}")
        else:
            bad += not (avail is None and np.array_equal(bound, np.maximum(0.0, 5.5 - dhw)))
    print(f"cells off their rule {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    sys.exit({"matrix": matrix, "parts": parts, "headroom": headroom}.get(mode, lambda: print(__doc__) or 2)())
