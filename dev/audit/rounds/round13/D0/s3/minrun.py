"""D0.M7 finding harness: hot-water steps a later repair stage made redundant and no stage takes back.

Metric: surplus_sek = hot-water bill (price * kW * h) of production's 24 h plan - that of the
  same plan after single-step moves that keep its priced requirement (no breach, tank never
  lower at the end of the day, window minimum >= the 45 degC floor - 0.05 K), admitted only
  where production's own `_played_plan` objective falls. 40 cells: every price x weather of
  the grid at single-zone/dhw/plain/24h.
Hooks: heatpump_optimizer.dhw_planner:ship_charges (the last stage; `redundant` counts the charging
  steps of its plan whose removal alone leaves no step further under its requirement),
  heatpump_optimizer.optimizer:_played_plan (the score), HeatPumpOptimizer.optimize.
Perturbation: `--prune` takes those steps back, dearest first, where ship_charges returns;
  surplus_sek must go DOWN. (`--no-raise`, `_apply_dhw_min_run` raising nothing, is the
  refuted suspect: it moves the number little, see the report.)
Null control: the 5 `flat` cells, printed apart: moving a step at one price saves nothing.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s3/minrun.py [--jobs 4] [--prune] [--no-raise]
Expected: surplus_sek 5.08 SEK/day, --prune 1.66 (results/minrun.txt, minrun_prune.txt). Tolerance +-3 %.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-core Linux cloud box.
"""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(k, "1")
import argparse, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
from unittest import mock
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import d0s3_lib as L, decomp
from heatpump_optimizer import dhw_planner as dp
from heatpump_optimizer.dhw_planner import DhwPlanner
RAISE = DhwPlanner._apply_dhw_min_run
SHIP = dp.ship_charges

def shipping(prune, redundant):
    def ship(planner, plan, store, limits, forced_off, start_below, space_demand, charge_running=True):
        out = SHIP(planner, plan, store, limits, forced_off, start_below, space_demand, charge_running)
        ctx, tank = store[0], store[1:]
        need = np.minimum(np.asarray(limits[0], dtype=float), np.asarray(limits[1], dtype=float))
        # a step already inside the planner's tolerance may use it up, one outside it may not get worse
        short = lambda x: np.maximum(need - planner._ctx_temps(ctx, *tank, x)[1:], dp.SHORTFALL_K)
        base, x, n = short(out), np.array(out, dtype=float), 0
        for i in sorted(np.flatnonzero(out > 1e-6), key=lambda i: -ctx.prices[i]):
            y = x.copy(); y[i] = 0.0
            if np.all(short(y) <= base + 1e-9):
                x, n = y, n + 1
        redundant.append(n)
        return x if prune else out
    return ship

def one(job):
    name, noraise, prune = job
    redundant = []
    t0, w0 = time.process_time(), time.thread_time()
    raised = []
    def run(self, *args, **kw):
        plan = np.asarray(kw["plan"] if "plan" in kw else args[0], dtype=float)
        if noraise:
            return np.clip(plan, 0.0, kw["p_dhw_max"] if "p_dhw_max" in kw else args[5])
        out = RAISE(self, *args, **kw)
        raised.append(int(np.sum((np.asarray(plan) > 1e-6) & (np.asarray(plan) < out - 1e-9))))
        return out
    with mock.patch.object(DhwPlanner, "_apply_dhw_min_run", run), mock.patch.object(dp, "ship_charges", shipping(prune, redundant)):
        r, m = decomp.moves(L.build(name), 600)
    if m["move"] != "ran":
        return dict(cell=name, move=m["move"], gain=0.0, bill=0.0, breach=0.0, raised=0, redundant=0, tf=1.0)
    return dict(cell=name, move="ran", gain=m["dhw_sek"][0] - m["dhw_sek"][1], obj=m["obj"][0] - m["obj"][1], bill=m["dhw_sek"][0], total=float(r.predicted_cost),
                breach=m["breach"][0], win=m["window_min"], raised=max(raised, default=0), redundant=redundant[-1] if redundant else 0,
                tf=(time.process_time() - t0) / max(1e-9, time.thread_time() - w0))

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--jobs", type=int, default=4); ap.add_argument("--no-raise", action="store_true"); ap.add_argument("--prune", action="store_true"); a = ap.parse_args()
    plane = subprocess.run([sys.executable, "tools/audit/enumerate.py", "d0-grid", "--plane", "price-weather"], capture_output=True, text=True, check=True).stdout.split()
    with ProcessPoolExecutor(a.jobs) as ex:
        R = list(ex.map(one, [(f"{c}/single-zone/dhw/plain/24h", a.no_raise, a.prune) for c in plane]))
    for r in R:
        print(f"{r['cell']:55s} {r['move']} saved={r['gain']:.3f} of dhw bill {r['bill']:.3f} (plan bill {r.get('total', 0):.2f}) obj={r.get('obj', 0):.3f} breach={r['breach']:.1f} window_min={r.get('win')} raised={r['raised']} redundant={r['redundant']}")
    # a plan that already misses its requirement is another phenomenon: counted apart
    ok = [r for r in R if r["breach"] == 0]
    G = [r for r in ok if not r["cell"].startswith("flat/")]; F = [r for r in ok if r["cell"].startswith("flat/")]
    g = sorted(r["gain"] for r in G)
    print(f"RESULT surplus_sek={sum(g):.4f} SEK/day over {len(G)} non-flat cells\nRESULT surplus_share={100 * sum(g) / max(1e-9, sum(r['bill'] for r in G)):.3f} % of their hot-water bill")
    print(f"RESULT surplus_drop_best={sum(g[:-1]):.4f} SEK/day\nRESULT surplus_min={g[0]:.4f} SEK\nRESULT surplus_max={g[-1]:.4f} SEK")
    print(f"RESULT redundant_steps={sum(r['redundant'] for r in R)} count over {len(R)} cells")
    print(f"RESULT surplus_flat={sum(r['gain'] for r in F):.4f} SEK/day over {len(F)} flat cells\nRESULT breached_cells={len(R) - len(ok)} count")
    print(f"RESULT thread_factor={max(r['tf'] for r in R):.3f} ratio\nRESULT load1={L.load1():.2f} load\nRESULT swapins={L.swapins()} count")
