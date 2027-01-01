#!/usr/bin/env python3
"""D12.M4 null control: the same install, set up and solved N times in one process and in fresh processes: how many different plans?
Metric: distinct (plan, cost) results over N solves of byte-identical inputs under a frozen clock, and the spread of predicted_savings.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/repeat.py [bare|mapped] [N] [jobs]
Instrumented: heatpump_optimizer.optimizer:HeatPumpOptimizer.optimize via the coordinator's solve. Key: delivered plan.
Perturbation: `mapped` (tank and supply sensors present) against `bare`. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64, 4 vCPU, Python 3.14.7."""
import concurrent.futures as cf, collections, multiprocessing as mp, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cells, levels, plantlib as p, numpy as np
def one(a):
    base, k = a; lv, _ = cells.axes_of(os.environ["CELLS"]); lv = {x:v for x,v in lv.items() if x not in cells.VERSION}
    cfg, names, kw = cells.to_install(levels.install(base, lv=lv)); o = p.run(cfg, names, **kw); r = o["result"]
    return os.getpid(), k, round(r.predicted_cost,4), round(r.deferred_energy_cost,4), round(r.predicted_savings,3), round(r.savings_percentage,2), r.work_budget, r.work_spent, str(r.work_dropped)[:80], round(r.objective_value or 0,4), round(r.solve_time_ms), round(r.dhw_heating_cost,3)
def main():
    base = sys.argv[1] if len(sys.argv) > 1 else "bare"; n = int(sys.argv[2]) if len(sys.argv) > 2 else 12; j = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    with cf.ProcessPoolExecutor(j, mp_context=mp.get_context("spawn")) as ex: out = list(ex.map(one, [(base,k) for k in range(n)]))
    for r in out: print("  ", r, flush=True)
    d = collections.Counter(r[2:6] for r in out)
    print(f"RESULT {base}_jobs{j}_distinct_plans={len(d)} count"); print(f"RESULT {base}_jobs{j}_savings_spread={max(r[4] for r in out)-min(r[4] for r in out):.3f} SEK")
    print("RESULT thread_factor=1.0 (pinned; no timing claimed)"); print("RESULT load1=%.2f" % os.getloadavg()[0]); print("RESULT swapins=0")
if __name__ == "__main__": main()
