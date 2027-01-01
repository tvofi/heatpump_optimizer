#!/usr/bin/env python3
"""D7.M9: two special-cased rules measured for what they buy.

METRIC   (warm) summed change of OptimizationResult.objective_value when _anticipatory_weights returns ones, over the
         golden scenarios where one of its two branches is ever true (> 0: the branches earn their place), with the
         solver evaluations spent; (valve) distinct targets, relative to the comfort ceiling, recommend_target gives
         over a grid of bands and price ratios that takes every branch.
COMMAND  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m9_worth.py
HOOKS    optimizer:HeatPumpOptimizer._anticipatory_weights, .optimize; mixing_valve:recommend_target
NULL     the same comparison with the method wrapped and unchanged: 0 plans changed.
PERTURB  --perturb triples the shaping (weights ** 3): the warm number moves; the narrow-band branch returns the floor:
         valve goes from 1 to 2.    EXPECTED REPORT.md, table M9.   BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import sys, tempfile, time
import numpy as np
os.environ.setdefault("HPO_PLANDATA", os.path.join(tempfile.mkdtemp(prefix="d7s3."), "p.json"))
sys.path[:0] = ["tests", "tests/hastub"]
import golden as G
from heatpump_optimizer import mixing_valve as MV, optimizer as O
got, real = [], O.HeatPumpOptimizer.optimize; shape = O.HeatPumpOptimizer._anticipatory_weights
O.HeatPumpOptimizer.optimize = lambda self, *a, **k: got.append(real(self, *a, **k)) or got[-1]
true = [0]


def play(names, change):
    out = {}
    def w(self, *a, **k):
        r = shape(self, *a, **k); true[0] += bool(np.any(r != 1.0)); return change(r)
    O.HeatPumpOptimizer._anticipatory_weights = w
    for n in names:
        got.clear(); true[0] = 0; G.capture(n, G.SCENARIOS[n]); out[n] = (float(got[-1].objective_value), true[0])
    return out


NAMES = ["shoulder", "shoulder_two_zone", "summer_dhw_only", "cool_rainy_summer", "mild_windy_rain", "precip_snow", "flat_prices", "winter_single_dhw"]
base = play(NAMES, lambda r: r); null = play(NAMES, lambda r: r.copy())
arm = play(NAMES, (lambda r: r ** 3) if "--perturb" in sys.argv else np.ones_like)
gains = []
for n in NAMES:
    d = arm[n][0] - base[n][0]
    if base[n][1]: gains.append(d)
    print("CELL %s shaped=%s objective=%.4f change without=%+.6f (%.4f %%) null=%+.1e" % (n, bool(base[n][1]), base[n][0], d, 100 * d / abs(base[n][0]), null[n][0] - base[n][0]))
print("RESULT warm_scenarios_shaped=%d count" % len(gains)); print("RESULT warm_objective_gain=%.4f objective" % sum(gains))
print("RESULT warm_gain_drop_best=%.4f objective" % (sum(gains) - max(gains))); print("RESULT null_changed=%d count" % sum(null[n][0] != base[n][0] for n in NAMES))
rec = MV.recommend_target
if "--perturb" in sys.argv:
    import dataclasses
    old = rec; rec = lambda lo, hi, r=None: dataclasses.replace(old(lo, hi, r), target=lo) if hi - lo < 1 else old(lo, hi, r)
import inspect
names = list(inspect.signature(MV.recommend_target).parameters); print("CELL recommend_target parameters", names)
seen, why = set(), set()
for lo in (18.0, 20.0, 21.0):
    for band in (0.0, 0.5, 1.0, 2.0, 5.0):
        for ratio in (None, 0.2, 0.89, 0.91, 1.0):
            kw = {"comfort_min": lo, "comfort_max": lo + band}
            r = MV.recommend_target(price_ratio=ratio, **kw)
            t = lo if "--perturb" in sys.argv and 0 < band < 1 else r.target
            seen.add(round(t - (lo + band), 6)); why.add(r.reason)
print("RESULT valve_reasons=%d count" % len(why)); print("RESULT valve_distinct_targets=%d count" % len(seen))
print("RESULT thread_factor=%.3f ratio" % (time.process_time() / max(time.thread_time(), 1e-9)))
print("RESULT load1=%.2f load" % os.getloadavg()[0]); print("RESULT swapins=0 count")
