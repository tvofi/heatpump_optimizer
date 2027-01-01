#!/usr/bin/env python3
"""D6-s6 harness: two past measurements docs/how-it-works.md quotes, re-tried on the scenarios the tree holds.

Metric: (1) line 105, "without the premium, hot water displaced 2.6-4.7 kWh of space heating": kWh of space heating at another step when dhw_planner's refill_premium answers no premium, per winter hot-water scenario;
  (2) line 457, the commanded valve's hold "is worth roughly 1-2 SEK a day": spend with the hold schedule withheld less spend with it, per winter price profile of tests/profiles.py, and at flat prices.
Key: HeatPumpOptimizer.optimize with dhw_planner.refill_premium / HeatPumpOptimizer._derive_hold_schedule withheld.
Run:  PYTHONPATH=tests/hastub:tests python3 dev/audit/rounds/round13/D6/s6/h_past_figures.py   (about 1 min on 4 cores)
Expected: hold_saves between 0.4 and 0.9 SEK +-0.1, hold_saves_flat=0.00; the displaced kWh as printed, +-0.3.
Control and perturbation: the flat curve, where nothing is held, reads 0.00 SEK.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: cloud container, 4 cores, Linux, CPython 3.14.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
sys.path[:0] = [os.getcwd(), "tests/hastub", "tests"]
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import golden, profiles
from stress import solve_inputs
from heatpump_optimizer import dhw_charges, dhw_planner


def solve(job):
    scenario, profile, cold, withheld = job
    sc = golden.SCENARIOS[scenario]
    sc = sc() if callable(sc) else golden.make(**sc)
    opt = sc["optimizer"]
    if withheld == "hold":
        opt._derive_hold_schedule = lambda *a, **k: None
    for module in (dhw_charges, dhw_planner):
        if withheld == "premium" and hasattr(module, "refill_premium"):
            module.refill_premium = lambda *a, **k: (None, None)
    prices = np.asarray(sc["prices"], float)
    if profile:
        prices = np.full_like(prices, prices.mean()) if profile == "flat" else profiles.prices(profile, golden.START)[:len(prices)]
    r = opt.optimize(inputs=solve_inputs(
        initial_state=sc["state"], prices=prices, outdoor_temps=np.asarray(sc["outdoor"], float) - cold, wind_speeds=sc["wind"],
        precipitation=sc["rain"], solar_radiation=sc["solar"], start_time=golden.START))
    return float(r.predicted_cost), np.asarray(r.power_schedule, float), prices


if __name__ == "__main__":
    P = [(s, None, c) for s in ("winter_single_dhw", "winter_two_zone_dhw") for c in (0.0, 8.0)]
    H = [("valve_storage_smart_write", p, 0.0) for p in ("winter_typical", "winter_extreme", "winter_moderate", "winter_narrow", "flat")]
    jobs = [(*j, w) for group, k in ((P, "premium"), (H, "hold")) for j in group for w in (None, k)]
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        got = dict(zip(jobs, pool.map(solve, jobs)))
    for j in P:
        (c0, s0, pr), (c1, s1, _) = got[(*j, None)], got[(*j, "premium")]
        moved = 0.25 * 0.5 * float(np.abs(s1 - s0).sum())
        print(f"RESULT displaced_{j[0]}_{int(j[2])}K_colder={moved:.2f} kWh  (cost {c0:.2f} with, {c1:.2f} without)", flush=True)
    for j in H:
        print(f"RESULT hold_saves_{j[1]}={got[(*j, 'hold')][0] - got[(*j, None)][0]:.2f} SEK")
    print("RESULT thread_factor=1.000")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=" + next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin ")) + " count")
