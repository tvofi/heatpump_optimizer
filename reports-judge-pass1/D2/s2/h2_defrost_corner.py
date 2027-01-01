#!/usr/bin/env python3
"""D2.M2 derate-unit-interval: what the dropped fourth corner costs a frost-band learner.

Metric: electrical kWh for 1 kW of steady heat over a 24 h humid (90 %RH) winter_mild day priced by
        thermal_model:ThermalModel.compute_cop, as a percent short of the same learner's own four-corner bilinear.
Key: the returned COP (delivered value), learner filled through its own observe()/observe_duty().
Cells: (estimator, evidence) x 6; the learner is fed only where production feeds it (inferred: 0..5 degC).
Null control: same learners at 30 %RH dry air (below the dry centre, 35), and an empty learner: shortfall 0.
Run: PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s2/h2_defrost_corner.py [--perturb]
     --perturb makes the shortcut test all four corners (f11 included): every shortfall goes to 0.
Expected: understated_max 10.487 % (tolerance 0.05 points), null 0.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: linux x86_64 cloud box, 4 cores.
"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(k, "1")
import sys, time, resource
from datetime import datetime
sys.path[:0] = ["tests", "custom_components", "."]
import numpy as np
from profiles import weather
from custom_components.heatpump_optimizer import defrost
from custom_components.heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters

def corners(self, t, h):
    ti, tu = defrost._interp_position(t, defrost.TEMP_CENTERS)
    hi, hu = defrost._interp_position(h, defrost.HUMIDITY_CENTERS)
    v = lambda a, b: self._decide(a, b)[1]
    return (v(ti, hi)*(1-tu)*(1-hu) + v(ti+1, hi)*tu*(1-hu) + v(ti, hi+1)*(1-tu)*hu + v(ti+1, hi+1)*tu*hu)
if "--perturb" in sys.argv:
    defrost.DefrostDerate._factor_uncached = corners

def fill(kind, temps, x):
    d = defrost.DefrostDerate()
    for _ in range(60):
        for t in temps:
            d.observe(t, 90.0, x) if kind == "inferred" else d.observe_duty(t, 90.0, x)
    return d
CELLS = {"inferred_0to5_r0.75": ("inferred", (0.5, 1.5, 2.5, 4.0), 0.75), "inferred_0to5_r0.85": ("inferred", (0.5, 1.5, 2.5, 4.0), 0.85),
         "inferred_2to5_r0.75": ("inferred", (2.5, 4.0), 0.75), "inferred_0to2_r0.75": ("inferred", (0.5, 1.5), 0.75),
         "duty_0to5_d0.10": ("duty", (0.5, 1.5, 2.5, 4.0), 0.10), "duty_0to5_d0.15": ("duty", (0.5, 1.5, 2.5, 4.0), 0.15)}
outs = np.interp(np.arange(0, 24, 0.25), np.arange(24), np.asarray(weather("winter_mild", datetime(2026, 1, 15))[0], float)[:24])
def kwh(L, h, law=None):
    m = ThermalModel(ThermalParameters(defrost_derate=L))
    if law:
        m._derate_factor = lambda t, hum: law(L, float(t), hum)
    c = np.array([m.compute_cop(float(t), humidity=h) for t in outs]); return float((0.25 / c).sum()), c
p0, t0 = time.process_time(), time.thread_time(); s = []; dry = []
for n, a in CELLS.items():
    L = fill(*a); got, c = kwh(L, 90.0); want, cw = kwh(L, 90.0, corners)
    s.append(100 * (want - got) / want)
    g2, _ = kwh(L, 30.0); w2, _ = kwh(L, 30.0, corners); dry.append(abs(100 * (w2 - g2) / w2))
    print(f"RESULT {n}.understated={s[-1]:.3f} % kWh"); print(f"RESULT {n}.cop_overprice_max={100*float((c/cw-1).max()):.2f} %")
E0 = defrost.DefrostDerate()
print(f"RESULT null_empty_learner={abs(kwh(E0,90.0)[0]-kwh(E0,90.0,corners)[0]):.3g} kWh"); print(f"RESULT null_dry_max={max(dry):.3g} %")
print(f"RESULT understated_max={max(s):.3f} %"); print(f"RESULT understated_min={min(s):.3f} %")
print(f"RESULT understated_max_drop_most_favourable={sorted(s)[-2]:.3f} %")
L = fill(*CELLS["inferred_0to5_r0.75"]); m = ThermalModel(ThermalParameters(defrost_derate=L))
for t in (-1.0, 0.0, 0.5, 0.999, 1.0, 1.5): print(f"RESULT cop_at_{t}C_90rh={m.compute_cop(t, humidity=90.0):.4f} COP")
print(f"RESULT thread_factor={(time.process_time()-p0)/(time.thread_time()-t0):.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_nswap}")
