"""R12-OUTSIDE-REPORT-LEARN-WHY: the why-now judgement moves no plan, and what it says and costs.

    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_outside_why_now.py run OUT.json [--jobs N] [--only A,B]
    python3 dev/audit/harnesses/r12_outside_why_now.py compare BASE.json HEAD.json

``run`` solves every golden scenario of the tree it stands in, unrounded, the
outside report's house, and one short plan per row of the D12 combination
matrix (``tests/generality_matrix.py``'s pairwise rows), with one plan that
heats the tank beside them, since none of theirs does. It writes each plan
with the judgement's account; ``--only`` names scenarios, ``matrix`` the rows.
``compare`` prints per scenario whether plan, trajectories, costs and switches
are the same to the last bit, which reason labels changed, and the judgement's
share of the solve. The null control is ``compare`` of two runs of one tree.
"""
from __future__ import annotations

import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

for _pin in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_pin, "1")

ROOT = Path.cwd()
sys.path[:0] = [str(ROOT / "custom_components"), str(ROOT / "tests" / "hastub"), str(ROOT / "tests")]


def _reported(tank_c: float = 50.0, **plant):
    """Two zones, no valve, 500 L, an 18 C setback with no return, prices 3.00, 2.33, then 2.10."""
    from datetime import datetime, timezone

    import numpy as np
    from heatpump_optimizer.optimizer import ForecastSeries, HeatPumpOptimizer, OptimizationConfig, SolveInputs
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

    hour = (14 + np.arange(96) / 4) % 24
    prices = np.where((hour >= 14) & (hour < 22), 3.0, np.where((hour >= 10) & (hour < 14), 2.1, 2.33))
    opt = HeatPumpOptimizer(
        ThermalModel(ThermalParameters(two_zone_enabled=True, buffer_tank_volume=500.0, **plant)),
        OptimizationConfig(horizon_hours=24, time_step_minutes=15, target_temp=18.0, min_temp=18.0, max_temp=23.0))
    return opt.optimize(inputs=SolveInputs(
        state=ThermalState(room_temperature=19.0, upper_floor_temperature=19.0, lower_floor_temperature=19.2,
                           slab_temperature=22.0, outdoor_temperature=4.0, dhw_temperature=tank_c),
        start_time=datetime(2026, 1, 15, 14, 0, tzinfo=timezone.utc),
        forecast=ForecastSeries(prices=prices, outdoor_temps=np.full(96, 4.0))))


def _matrix_row(index: int) -> None:
    """One pairwise row of the D12 matrix, solved as its own smoke does."""
    import generality_matrix as gm

    axes, _, spec = gm.load_population(ROOT)
    ok, detail, _ = gm.execute_row(
        index, gm.generate_covering_array(axes)[index], spec, horizon_h=gm.DEFAULT_HORIZON_H, step_min=gm.DEFAULT_STEP_MIN)
    if not ok:
        raise RuntimeError(f"row {index}: {detail}")


def _scenario(name: str) -> tuple[str, dict]:
    import golden
    from heatpump_optimizer import slot_drivers
    from heatpump_optimizer.optimizer import HeatPumpOptimizer

    kept, judged = [], []
    solve = HeatPumpOptimizer.optimize
    HeatPumpOptimizer.optimize = lambda self, **kw: kept.append(solve(self, **kw)) or kept[-1]
    real = getattr(slot_drivers, "judge_runs", None)
    if real is not None:
        def timed(score, plan, *args):
            t0 = time.perf_counter()
            out = real(score, plan, *args)
            house = [c for (_, zone), c in plan.terms.items() if zone != "hot_water"]
            judged.append((time.perf_counter() - t0, abs(sum(house) - plan.total) / max(1.0, abs(plan.total))))
            return out
        slot_drivers.judge_runs = timed
    t0, cpu0, th0 = time.perf_counter(), time.process_time(), time.thread_time()
    if name == "outside_report":
        _reported()
    elif name == "hot water":
        _reported(42.0, dhw_enabled=True, cop_partload_derate=0.3)
    elif name.startswith("d12 row "):
        _matrix_row(int(name[8:]))
    else:
        golden.capture(name, golden.SCENARIOS[name])
    wall = time.perf_counter() - t0
    factor = (time.process_time() - cpu0) / max(time.thread_time() - th0, 1e-9)
    if real is not None:
        slot_drivers.judge_runs = real
    HeatPumpOptimizer.optimize = solve
    if not kept:  # a documented refusal: the row's form is not accepted, so nothing is planned
        return name, {"plan": "refused", "space_reasons": [], "dhw_reasons": [], "why": {}, "wall_s": wall, "judge_s": 0.0,
                      "term_gap": 0.0, "thread_factor": factor}
    res = kept[-1]
    plan = {k: v for k, v in vars(res).items() if k not in (
        "space_reasons", "dhw_reasons", "solve_time_ms", "space_drivers", "run_why", "timestamps", "prices")}
    why = {c: {"start": w.steps.start, "stop": w.steps.stop, "floor": w.floor,
               "rises": {":".join(k).rstrip(":"): round(v, 3) for k, v in w.rises.items()}}
           for c, w in getattr(res, "run_why", {}).items()}
    return name, {"plan": repr(sorted(plan.items())), "space_reasons": res.space_reasons, "dhw_reasons": res.dhw_reasons,
                  "why": why, "wall_s": wall, "judge_s": sum(j[0] for j in judged),
                  "term_gap": max((j[1] for j in judged), default=0.0), "thread_factor": factor}


def run(out: str, jobs: int, only: list[str]) -> None:
    import golden
    import generality_matrix as gm
    rows_n = len(gm.generate_covering_array(gm.load_population(ROOT)[0]))
    matrix = [f"d12 row {i}" for i in range(rows_n)] + ["hot water"]  # no d12 row's plan heats the tank
    names = [n for o in only for n in (matrix if o == "matrix" else [o])] or [*golden.SCENARIOS, "outside_report", *matrix]
    with ProcessPoolExecutor(jobs) as pool:
        rows = dict(pool.map(_scenario, names))
    Path(out).write_text(json.dumps(rows))
    print(f"{len(rows)} scenario(s) solved")


def compare(base_path: str, head_path: str) -> int:
    base, head = (json.loads(Path(p).read_text()) for p in (base_path, head_path))
    moved = 0
    print("| scenario | plan | reasons relabelled | first space run is for | first hot-water run is for | judgement, % of solve |")
    print("|---|---|---|---|---|---|")
    for name in head:
        b, h = base[name], head[name]
        same = b["plan"] == h["plan"]
        moved += not same
        changed = sorted({f"{x}->{y}" for x, y in zip(b["space_reasons"], h["space_reasons"]) if x != y})
        changed += sorted({f"{x}->{y}" for x, y in zip(b["dhw_reasons"], h["dhw_reasons"]) if x != y})
        lead = [next(iter(h["why"][c]["rises"])) if c in h["why"] else "no run" for c in ("space", "hot_water")]
        print(f"| {name} | {'same bits' if same else 'MOVED'} | {', '.join(changed) or 'none'} | {lead[0]} | {lead[1]} "
              f"| {100 * h['judge_s'] / h['wall_s']:.2f} |")
    spent, wall = (sum(r[k] for r in head.values()) for k in ("judge_s", "wall_s"))
    print(f"\n{moved} of {len(head)} plan(s) moved; judgement {100 * spent / wall:.2f} % of {wall:.1f} s solving; "
          f"the terms miss the objective by at most {max(r['term_gap'] for r in head.values()):.1e} of it")
    print(f"RESULT plans_moved={moved}")
    print(f"RESULT judgement_share_pct={100 * spent / wall:.3f}")
    print(f"RESULT thread_factor={max(r['thread_factor'] for r in head.values()):.3f}")
    return 1 if moved else 0


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["compare"] and len(args) == 3:
        sys.exit(compare(*args[1:]))
    if args[:1] != ["run"] or len(args) < 2:
        sys.exit(__doc__)
    flag = lambda name, default: args[args.index(name) + 1] if name in args else default  # noqa: E731
    run(args[1], int(flag("--jobs", "4")), [n for n in flag("--only", "").split(",") if n])
