"""D9.M2: a whole-solve 2x confined to one plant shape, against the gate's sweep.

Metric: `sampled[shape]` = scenarios of tests/stress.py:sweep_combinations() whose
optimizer, as build_case constructs it, has the shape (read off
model.params / the limits optimize() receives, never off the scenario's label);
`flags[shape]` = verdicts work_drift_compare returns over those scenarios when
HeatPumpOptimizer.optimize solves twice for that shape only; `work[shape]` = the
same 2x's solver work on a plant of that shape. sampled=0, flags=0 with
work=2.0 is a 2x the gate passes.

Command (from the export root; under a minute):
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s3/shape_2x.py [--add]
Expected (exact): zones sampled=0 flags=0 work=2.000 on 5 of 5 plants;
control shape two_zone sampled>0 and flags>0.
Instrumented symbols: optimizer:HeatPumpOptimizer.optimize, stress:sweep_combinations,
stress:build_case, stress:work_drift_compare.
Perturbation: --add appends one zone plant to sweep_combinations(): zones sampled
and flags go 0 -> 1.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-core Linux microVM.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import contextlib
import io
import sys
import time
from concurrent.futures import ProcessPoolExecutor

ROOT = os.getcwd()
sys.path[:0] = [os.path.join(ROOT, p) for p in ("tests/hastub", "custom_components", "tests")]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):
    import stress
from heatpump_optimizer import mixing_valve  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer  # noqa: E402

from blind_plants import PLANTS  # noqa: E402

SHAPES = {
    "zones": lambda o, i: o.model.params.nzone_active,
    "valve_hold": lambda o, i: mixing_valve.can_schedule_store(o.model.params),
    "dhw_wood_coil": lambda o, i: bool(o.model.params.dhw_coil_active),
    # The control: a shape the sweep does sample.
    "two_zone": lambda o, i: o.model.params.several_zones and not o.model.params.nzone_active,
}
ON = {"zones": [p for p in PLANTS if "/zones/" in p], "valve_hold": ["winter/hold", "shoulder/hold"],
      "dhw_wood_coil": ["winter/coil"], "two_zone": ["winter/start-price"]}
_REAL = HeatPumpOptimizer.optimize


class _Seen(Exception):
    pass


def shapes_of(spec):
    """The shapes one build_case plant has, without paying for its solve."""
    found = []

    def look(self, *a, **k):
        found.extend(n for n, f in SHAPES.items() if f(self, k.get("inputs")))
        raise _Seen
    HeatPumpOptimizer.optimize = look
    try:
        stress.build_case(**spec)
    except _Seen:
        return found
    finally:
        HeatPumpOptimizer.optimize = _REAL
    raise SystemExit("build_case never reached optimize()")


def solve(job):
    """One scenario plain, or with every solve of `shape` run twice."""
    label, spec, shape = job

    def twice(self, *a, **k):
        if shape and SHAPES[shape](self, k.get("inputs")):
            _REAL(self, *a, **k)
        return _REAL(self, *a, **k)
    HeatPumpOptimizer.optimize = twice
    try:
        run = stress.build_case(**spec)
    finally:
        HeatPumpOptimizer.optimize = _REAL
    return {"evals": run["solver_evals"], "simulate": run["solver_simulate_steps"],
            "objective": float(run["result"].objective_value),
            "cpu": run["solve_cpu_ms"], "thread": run["solve_thread_ms"]}


def main():
    began = time.time()
    sweep = [(c["label"], {k: v for k, v in c.items() if k != "label"})
             for c in stress.sweep_combinations()]
    if "--add" in sys.argv:
        sweep.append(("shoulder/zones/space", PLANTS["shoulder/zones/space"]))
    has = {label: shapes_of(spec) for label, spec in sweep}
    print(f"RESULT scenarios={len(sweep)} count")
    jobs = []
    for shape in SHAPES:
        mine = [(lb, sp) for lb, sp in sweep if shape in has[lb]]
        print(f"RESULT sampled[{shape}]={len(mine)} count")
        # The control needs one flagged scenario, not the dearest twenty.
        for lb, sp in (mine[:4] if shape == "two_zone" else mine):
            jobs += [("gate", shape, lb, (lb, sp, None)), ("gate", shape, lb, (lb, sp, shape))]
        for p in ON[shape]:
            if shape not in shapes_of(PLANTS[p]):
                print(f"RESULT plant[{p}] does not have shape {shape}")
                continue
            jobs += [("plant", shape, p, (p, PLANTS[p], None)), ("plant", shape, p, (p, PLANTS[p], shape))]
    with ProcessPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(solve, [j[3] for j in jobs]))
    pairs = {}
    for (side, shape, lb, _), row in zip(jobs, rows):
        pairs.setdefault((side, shape, lb), []).append(row)
    for shape in SHAPES:
        flags = 0
        for (side, sh, lb), (one, two) in pairs.items():
            if sh != shape:
                continue
            v = stress.work_drift_compare({lb: two["evals"]}, {lb: two["simulate"]},
                                          {lb: two["objective"]}, {}, {lb: one})
            hit = int(bool(v.over or v.sim_over))
            if side == "gate":
                flags += hit
            else:
                print(f"RESULT work[{shape} | {lb}]={two['simulate'] / one['simulate']:.3f} ratio "
                      f"evals={two['evals'] / one['evals']:.3f} flag_if_sampled={hit} "
                      f"cpu_ms={one['cpu']:.0f}->{two['cpu']:.0f}")
        print(f"RESULT flags[{shape}]={flags} count")
    print(f"RESULT thread_factor={sum(r['cpu'] for r in rows) / max(sum(r['thread'] for r in rows), 1e-9):.4f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    with open("/proc/vmstat") as fh:
        print("RESULT swapins=" + next(x.split()[1] for x in fh if x.startswith("pswpin")) + " count")
    print(f"wall {time.time() - began:.0f} s")


if __name__ == "__main__":
    main()
