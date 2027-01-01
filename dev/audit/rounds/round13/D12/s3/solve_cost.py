#!/usr/bin/env python3
"""CPU of each solve a house's cycles run, over tests/stress.py:reference_solve (D12.M3). provisional: true.

Metric: one solve's CPU / the reference solve's CPU, same process, same pin.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3/solve_cost.py HOUSE...
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Hooks optimizer:optimize_in_process.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time
sys.path[:0] = ["dev/audit/rounds/round13/D12/s3"]
import cycle_houses as ch
import stress
def ref():
    t = time.process_time(); stress.reference_solve(); return time.process_time() - t
unit = sorted(ref() for _ in range(3))[1]
print(f"RESULT reference_cpu={unit:.3f} s", flush=True)
H = ch.load_houses()
for h in map(int, sys.argv[1:]):
    costs = []
    async def timed(_h, o, i, *a, **k):
        t = time.process_time(); r = ch.optimize_in_process(o, i); costs.append(time.process_time() - t)
        print(h, f"cpu={costs[-1]:.1f}s x{costs[-1]/unit:.1f} status={r.status}", flush=True); return r
    ch.solve = timed
    bad, _ = ch.run_house(H["configs"][h], H["rows"][h], 1, extras=False)
    c = H["configs"][h]
    print(f"RESULT solve_x_house_{h}={max(costs):.0f}s".replace("s", "", 1) if False else f"RESULT solve_ratio_house_{h}={max(costs)/unit:.1f} ratio", bad, {k: H["rows"][h][k] for k in ("layout", "two_zone_mode", "hot_water", "buffer", "day", "mixing_valve_mode", "climate", "price_shape")}, flush=True)
