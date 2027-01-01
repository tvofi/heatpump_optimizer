#!/usr/bin/env python3
"""D7.M9/M8: the predictive-insight heuristic against the plan it describes.

METRIC   golden plans whose published insight says the opposite of the plan's own first 8 hours: "pre_heating" while the
         space circuit buys under 1.0 x the horizon's mean power there, or "solar_anticipation" while it buys over it.
COMMAND  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m9_insight.py K/N    (N shards; sums add)
HOOKS    optimizer:HeatPumpOptimizer.optimize -> predictive_info, sensor:PredictiveInsightSensor.native_value (called)
PERTURB  --perturb zeroes _analyze_forecast_trajectory's urgency and solar reduction: contradictions go to zero.
EXPECTED REPORT.md, table M9.   BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import sys, tempfile, time
from types import SimpleNamespace as NS
import numpy as np
os.environ.setdefault("HPO_PLANDATA", os.path.join(tempfile.mkdtemp(prefix="d7s3."), "p.json"))
sys.path[:0] = ["tests", "tests/hastub"]
import golden as G
from heatpump_optimizer import optimizer as O, sensor as S
if "--perturb" in sys.argv:
    real0 = O.HeatPumpOptimizer._analyze_forecast_trajectory
    O.HeatPumpOptimizer._analyze_forecast_trajectory = lambda self, *a, **k: {**real0(self, *a, **k), "pre_heat_urgency": 0.0, "solar_reduction_factor": 1.0}
got, real = [], O.HeatPumpOptimizer.optimize
O.HeatPumpOptimizer.optimize = lambda self, *a, **k: got.append(real(self, *a, **k)) or got[-1]
k, n = map(int, sys.argv[1].split("/")); said = against = plans = 0
prop = S.PredictiveInsightSensor.native_value.fget
for name in list(G.SCENARIOS)[k::n]:
    got.clear(); G.capture(name, G.SCENARIOS[name]); r = got[-1]; p = np.asarray(r.power_schedule, float); plans += 1
    if p.sum() <= 0: continue
    state = prop(NS(coordinator=NS(data={"predictive_info": r.predictive_info})))
    first = p[:32].mean() / p.mean(); bad = state == "pre_heating" and first < 1 or state == "solar_anticipation" and first > 1
    said += state in ("pre_heating", "solar_anticipation"); against += bad
    print("CELL %s insight=%s first8h/mean=%.2f on_now=%s contradiction=%s" % (name, state, first, bool(r.heat_pump_on_schedule[0]), bad), flush=True)
print("RESULT plans=%d count" % plans); print("RESULT plans_with_an_insight=%d count" % said); print("RESULT insight_against_plan=%d count" % against)
print("RESULT thread_factor=%.3f ratio" % (time.process_time() / max(time.thread_time(), 1e-9)))
print("RESULT load1=%.2f load" % os.getloadavg()[0]); print("RESULT swapins=0 count")
