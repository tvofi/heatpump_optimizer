"""D9.M2: does the unmodified baseline hold its own recorded stress budgets?

Metric: per scenario given, the solve CPU over tests/stress.py:reference_solve
(median of ROUNDS solves, a reference sample on each side), beside the row's recorded
ratio and the budget scenario_verdict holds it to (recorded x SCENARIO_BUDGET_FACTOR).

Command (from the export root, seconds):
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s3/valve_budget.py [--tree DIR] [--only LABEL]
Expected: see REPORT.md; a CPU ratio, provisional, +-15 %.
Instrumented symbols: optimizer:HeatPumpOptimizer.optimize via stress:build_case,
stress:scenario_verdict.
Perturbation: --tree DIR measures another checkout by the same text.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-core Linux microVM.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import contextlib
import io
import statistics
import sys

ROOT = sys.argv[sys.argv.index("--tree") + 1] if "--tree" in sys.argv else os.getcwd()
os.chdir(ROOT)
sys.path[:0] = [os.path.join(ROOT, p) for p in ("tests/hastub", "custom_components", "tests")]
with contextlib.redirect_stdout(io.StringIO()):
    import stress

ROUNDS = 9
table = stress.load_budget_table()
for combo in stress.sweep_combinations():
    combo = dict(combo)
    label = combo.pop("label")
    if not ("valve" in label or "wood" in label or label in ("summer/1z/space", "summer/2z/space")):
        continue
    if "--only" in sys.argv and label != sys.argv[sys.argv.index("--only") + 1]:
        continue
    if "hybrid" in label:
        rounds = 2
    else:
        rounds = ROUNDS
    ratios, kern, sims, evals = [], [], 0, 0
    stress.build_case(**combo)
    for _ in range(rounds):
        a = stress.reference_solve()[1]
        run = stress.build_case(**combo)
        ref = (a + stress.reference_solve()[1]) / 2.0
        ratios.append(run["solve_cpu_ms"] / ref)
        kern.append(run["solver_kernel_ms"] / run["solve_cpu_ms"])
        sims, evals = run.get("solver_simulate_steps", 0), run["solver_evals"]
    # An older tree has the table but not the per-BLAS lookup or the verdict function.
    rec = (stress.scenario_recorded_ratio(label, table) if hasattr(stress, "scenario_recorded_ratio")
           else (table.get(label) or {}).get("ratio"))
    med = statistics.median(ratios)
    limit = stress.scenario_budget(label, table)
    over = limit is not None and med > limit
    print(f"RESULT ratio[{label}]={med:.2f} [{min(ratios):.2f}..{max(ratios):.2f}] recorded={rec} "
          f"budget={limit} over={int(over)} "
          f"kernel_share={statistics.median(kern):.2f} simulate={sims} evals={evals}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
