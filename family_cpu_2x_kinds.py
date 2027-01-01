"""D9.M2: does the gate catch a solve that costs 2x the CPU on one family of plants?

Metric: `channels[family]` = how many of the gate's verdicts fire when every solve
of the family's scenarios costs twice its CPU (tests/stress.py:cpu_scaler(2.0)
around optimizer:HeatPumpOptimizer.optimize) and every other scenario costs what it
did: evaluations and simulate steps (work_drift_compare over/sim_over), kernel CPU
per call (cost_over), the recorded per-scenario budget (scenario_verdict), the
per-scenario ceiling (live_solve_budget_ratio), the covered median (solve_cpu_median)
and the sweep sum (sweep_budget_verdict). The burn runs no production bytecode, so
the production-call channel is measured on one family member by production_calls.
A family is the scenarios whose sweep_combinations() spec carries the feature.

Each scenario is solved plain (the baseline), plain again (the null, and the reading
of every scenario outside the family) and burned, back to back in one process, so a
co-runner cancels in the ratio.

Command (from the export root; ~4 min of CPU over WORKERS, default 1):
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s3/family_cpu_2x.py [--workers N] [--factor F]
Expected: channels[none]=0; channels[all]>=1 (control); tariff, pv and cycle each
0 with family_cpu 2.0 +- 0.1 and sweep_sum 1.3 +- 0.08 against its 1.414 factor.
Perturbation: --factor 4 lifts the per-scenario ratio over SCENARIO_BUDGET_FACTOR:
channels[tariff] goes up from 0.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-core Linux microVM.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import contextlib
import io
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor

ROOT = os.getcwd()
sys.path[:0] = [os.path.join(ROOT, p) for p in ("tests/hastub", "custom_components", "tests")]
with contextlib.redirect_stdout(io.StringIO()):
    import stress
from heatpump_optimizer.optimizer import HeatPumpOptimizer  # noqa: E402

REAL = HeatPumpOptimizer.optimize
SWEEP = [(c["label"], {k: v for k, v in c.items() if k != "label"}) for c in stress.sweep_combinations()]
FAMILIES = {
    "none": lambda s: False,
    "all": lambda s: True,
    "tariff": lambda s: bool(s.get("tariff")),
    "pv": lambda s: bool(s.get("pv")),
    "cycle": lambda s: bool(s.get("cycling")),
    "valve_or_hybrid": lambda s: "mixing_valve_mode" in (s.get("config") or {}),
    "building": lambda s: bool(s.get("building")),
    "one_zone": lambda s: not s.get("two_zone"),
    "two_zone": lambda s: bool(s.get("two_zone")),
}


def measure(job):
    label, spec, factor = job
    out = {}
    for arm in ("base", "null", "burn"):
        ref = stress.reference_solve()[1]
        if arm == "burn":
            HeatPumpOptimizer.optimize = stress.cpu_scaler(factor)(REAL)
        try:
            run = stress.build_case(**spec)
        finally:
            HeatPumpOptimizer.optimize = REAL
        out[arm] = {"evals": run["solver_evals"], "simulate": run["solver_simulate_steps"],
                    "objective": float(run["result"].objective_value), "kernel_ms": run["solver_kernel_ms"],
                    "solve_cpu_ms": run["solve_cpu_ms"], "thread": run["solve_thread_ms"],
                    "ref": statistics.median([ref, stress.reference_solve()[1], stress.reference_solve()[1]])}
    return label, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--factor", type=float, default=2.0)
    args = ap.parse_args()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        got = dict(pool.map(measure, [(lb, sp, args.factor) for lb, sp in SWEEP]))
    table = stress.load_budget_table()
    base = {lb: r["base"] for lb, r in got.items()}
    KINDS = {l: stress.solve_kinds(*b) for l, b in stress.built_plants(stress.sweep_combinations()).items()} if hasattr(stress, "solve_kinds") else {}
    for name, has in FAMILIES.items():
        mine = {lb for lb, sp in SWEEP if has(sp)}
        seen = {lb: r["burn" if lb in mine else "null"] for lb, r in got.items()}
        col = lambda k: {lb: r[k] for lb, r in seen.items()}  # noqa: E731
        d = stress.work_drift_compare(col("evals"), col("simulate"), col("objective"), col("kernel_ms"), base)
        ratio = {lb: r["solve_cpu_ms"] / r["ref"] for lb, r in seen.items()}
        budget = [lb for lb in ratio if (stress.scenario_verdict(lb, ratio[lb], table) or (None,))[0]]
        ceiling = [lb for lb in ratio if ratio[lb] > stress.live_solve_budget_ratio()]
        med, _ = stress.solve_cpu_median(col("solve_cpu_ms"), col("evals"), col("simulate"), base, d.covered)
        ok, _, _ = stress.sweep_budget_verdict(0.0, col("solve_cpu_ms"), base)
        if hasattr(stress, "judge_solve_cpu"):  # reviewer's companion: the head's two new verdicts, no second look
            rat = stress.solve_cpu_ratios(col("solve_cpu_ms"), col("evals"), col("simulate"), base, d.covered)
            ss, _ = stress.judge_solve_cpu(rat, lambda ls: (None, ""))
            times, _, _ = stress.judge_kind_time(col("solve_cpu_ms"), base, KINDS, lambda ls: (None, ""))
            sk = [k for k, (r, _) in times.items() if stress.solve_cpu_over_verdict(r)]
        else:
            sk, ss = [], []
        total = sum(r["solve_cpu_ms"] for r in seen.values()) / sum(r["solve_cpu_ms"] for r in base.values())
        fam = (sum(seen[lb]["solve_cpu_ms"] for lb in mine) / sum(base[lb]["solve_cpu_ms"] for lb in mine)) if mine else 1.0
        fired = [n for n, f in (("evals", d.over), ("simulate", d.sim_over), ("kernel", d.cost_over),
                                ("scenario_budget", budget), ("ceiling", ceiling),
                                ("median", stress.solve_cpu_over_verdict(med)), ("sweep_sum", not ok), ("kind", sk), ("scenario_cpu", ss)) if f]
        print(f"RESULT channels[{name}]={len(fired)} count scenarios={len(mine)} family_cpu={fam:.3f} "
              f"sweep_sum={total:.3f} median={med:.3f} factor={stress.SWEEP_SOLVE_CPU_FACTOR:.3f} "
              f"covered={len(d.covered)} over_own_budget={len(budget)} fired={','.join(fired) or '-'} kinds={[x.split(':')[0] for x in sk]} slow_scenarios={len(ss)}")
    # The call channel: the burn spends CPU and runs no production bytecode.
    spec = dict(SWEEP)["shoulder/tariff"]
    pkg = os.path.join(ROOT, "custom_components", "heatpump_optimizer")
    calls = []
    for f in (REAL, stress.cpu_scaler(args.factor)(REAL)):
        HeatPumpOptimizer.optimize = f
        try:
            calls.append(sum(stress.production_calls(lambda: stress.build_case(**spec), pkg)[1].values()))
        finally:
            HeatPumpOptimizer.optimize = REAL
    print(f"RESULT production_calls_ratio[shoulder/tariff]={calls[1] / calls[0]:.4f} ratio")
    every = [r for a in got.values() for r in a.values()]
    print(f"RESULT thread_factor={sum(r['solve_cpu_ms'] for r in every) / sum(r['thread'] for r in every):.4f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    with open("/proc/vmstat") as fh:
        print("RESULT swapins=" + next(x.split()[1] for x in fh if x.startswith("pswpin")) + " count")


if __name__ == "__main__":
    main()
