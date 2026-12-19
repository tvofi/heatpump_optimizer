"""D9 M2 harness: the stress gate judges only COLD solves; production solves WARM.

Instrumented symbols (production):
  heatpump_optimizer.optimizer:HeatPumpOptimizer._warm_start_starts  (warm candidate seam)
  heatpump_optimizer.optimizer:_scoped_minimize, ThermalModel.simulate_step /
  simulate_trajectory_batch / simulate_dhw_step  (via stress.SolverWork, unchanged)
Count key: stress.SolverWork.evaluations (nfev+njev) and .simulate_steps of one
optimize() call -- the values the shipped gate judges.
Metric: warm/cold ratio per scenario, warm = same case re-solved by a fresh
optimizer with _prev_shipped_plan = the cold solve's result.power_schedule
(coordinator._warm_seeded at steady state, plan on its own clock, offset 0).
Universe: stress.calls_population(sweep_combinations(), load_budget_table()).
Perturbation: in-memory wrap of _warm_start_starts returning its candidate
twice (the warm path's lead doubled). Cold counts must stay bit-identical;
warm counts move. Null control: identity wrapper -> warm counts unchanged.
Run from the tree root:
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 /home/user/d9/warm/warm.py
Deterministic counts; thread-pinned; no temp files written.
"""
import os, sys, statistics
for _t in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_t, "1")
ROOT = os.getcwd()
for part in ("custom_components", os.path.join("tests", "hastub"), "tests"):
    sys.path.insert(0, os.path.join(ROOT, part))
_argv = sys.argv
sys.argv = [_argv[0]]
import numpy as np
import stress
from profiles import solve_inputs
from heatpump_optimizer.optimizer import HeatPumpOptimizer
from heatpump_optimizer.thermal_model import ThermalModel
sys.argv = _argv

ORIG_WSS = HeatPumpOptimizer._warm_start_starts


def warm_solve(c, plan):
    """Re-solve case c with a fresh model+optimizer, warm-seeded with plan."""
    model = ThermalModel(c["params"])
    opt = HeatPumpOptimizer(model, c["config"])
    opt._prev_shipped_plan = np.asarray(plan, dtype=float).copy()
    work = stress.SolverWork()
    with work:
        res = opt.optimize(inputs=solve_inputs(
            initial_state=c["initial"], prices=c["prices"], outdoor_temps=c["outdoor"],
            wind_speeds=c["wind"], precipitation=c["rain"], solar_radiation=c["solar"],
            start_time=stress.START, pv_surplus=c["surplus"], space_pins=c["space_pins"],
            power_caps_extra=c["power_caps_extra"]))
    return work.evaluations, work.simulate_steps, res


def run_all(label):
    rows = {}
    for combo in SCEN:
        spec = {k: v for k, v in combo.items() if k != "label"}
        c = stress.build_case(**spec)  # unmemoised: a fresh cold solve each arm
        plan = c["result"].power_schedule
        we, ws, wres = warm_solve(c, plan)
        rows[combo["label"]] = dict(
            ce=c["solver_evals"], cs=c["solver_simulate_steps"], we=we, ws=ws,
            cobj=float(c["result"].objective_value), wobj=float(wres.objective_value),
            plan=np.asarray(plan, dtype=float))
    return rows


def loo(vals):
    s = sorted(vals)
    # most favourable cell for "warm costs more" = the largest ratio; drop it
    return min(s), statistics.median(s), max(s), statistics.median(s[:-1]), max(s[:-1])


def summarise(tag, rows):
    re = [r["we"] / r["ce"] for r in rows.values()]
    rs = [r["ws"] / r["cs"] for r in rows.values()]
    print(f"RESULT {tag} scenarios_examined={len(rows)}/{len(SCEN)}")
    for name, v in (("evals", re), ("simulate", rs)):
        mn, md, mx, lmd, lmx = loo(v)
        print(f"RESULT {tag} warm/cold {name} ratio min={mn:.4f} median={md:.4f} max={mx:.4f} "
              f"| leave-one-out(drop max) median={lmd:.4f} max={lmx:.4f}")
    tw = sum(r["we"] for r in rows.values()); tc = sum(r["ce"] for r in rows.values())
    sw = sum(r["ws"] for r in rows.values()); sc = sum(r["cs"] for r in rows.values())
    print(f"RESULT {tag} pooled warm/cold evals={tw}/{tc}={tw/tc:.4f} simulate={sw}/{sc}={sw/sc:.4f}")
    print(f"RESULT {tag} warm_more_evals_cells={sum(x > 1 for x in re)}/{len(re)} "
          f"warm_more_simulate_cells={sum(x > 1 for x in rs)}/{len(rs)}")


def compare(tag, base, pert):
    cold_same = all(base[k]["ce"] == pert[k]["ce"] and base[k]["cs"] == pert[k]["cs"]
                    and np.array_equal(base[k]["plan"], pert[k]["plan"]) for k in base)
    ce = sum(p["ce"] for p in pert.values()) / sum(b["ce"] for b in base.values())
    cs = sum(p["cs"] for p in pert.values()) / sum(b["cs"] for b in base.values())
    we = sum(p["we"] for p in pert.values()) / sum(b["we"] for b in base.values())
    ws = sum(p["ws"] for p in pert.values()) / sum(b["ws"] for b in base.values())
    moved = sum(1 for k in base if (pert[k]["we"], pert[k]["ws"]) != (base[k]["we"], base[k]["ws"]))
    pe = [pert[k]["we"] / base[k]["we"] for k in base]
    ps = [pert[k]["ws"] / base[k]["ws"] for k in base]
    print(f"RESULT {tag} cold(stress-judged) evals ratio={ce:.4f} simulate ratio={cs:.4f} "
          f"bit_identical_cold_counts_and_plans={cold_same}")
    print(f"RESULT {tag} warm pooled evals ratio={we:.4f} simulate ratio={ws:.4f} "
          f"warm_cells_moved={moved}/{len(base)} per-cell evals min={min(pe):.4f} max={max(pe):.4f} "
          f"simulate min={min(ps):.4f} max={max(ps):.4f}")


SCEN = stress.calls_population(stress.sweep_combinations(), stress.load_budget_table())
print(f"thread_factor pin: OMP={os.environ.get('OMP_NUM_THREADS')} OPENBLAS={os.environ.get('OPENBLAS_NUM_THREADS')}")
print(f"{'scenario':40s} {'coldE':>7s} {'warmE':>7s} {'E w/c':>7s} {'coldS':>9s} {'warmS':>9s} {'S w/c':>7s} {'obj w-c':>10s}")
base = run_all("base")
for k, r in base.items():
    print(f"{k:40s} {r['ce']:7d} {r['we']:7d} {r['we']/r['ce']:7.4f} {r['cs']:9d} {r['ws']:9d} "
          f"{r['ws']/r['cs']:7.4f} {r['wobj']-r['cobj']:10.4f}")
summarise("base", base)

# Null control: identity wrapper on the warm seam.
HeatPumpOptimizer._warm_start_starts = lambda self, n: ORIG_WSS(self, n)
null = run_all("null")
HeatPumpOptimizer._warm_start_starts = ORIG_WSS
compare("null_control(identity wrapper)", base, null)

# Perturbation: the warm candidate handed twice (one line, in memory).
HeatPumpOptimizer._warm_start_starts = lambda self, n: (lambda t: None if t is None else t + t)(ORIG_WSS(self, n))
pert = run_all("pert")
HeatPumpOptimizer._warm_start_starts = ORIG_WSS
compare("perturbation(warm candidate x2)", base, pert)
