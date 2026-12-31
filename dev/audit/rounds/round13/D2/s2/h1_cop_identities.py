#!/usr/bin/env python3
"""D2.M2 cop-monotone, carnot-band, derate-unit-interval over every climate of tests/profiles.py:weather.

Metric: counts of grid points violating each identity (tolerance 1e-12 COP / 1e-9 factor), and the largest
        derate jump across a 1e-6 degC (or 1e-6 %RH) step for a learner whose evidence is one frost-band bucket.
Key: the VALUE returned by thermal_model:ThermalModel.compute_cop / compute_cop_dhw / _batch_cop and
     defrost:DefrostDerate.factor, never an input attribute.
Run: PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s2/h1_cop_identities.py [--perturb]
     --perturb swaps in memory DefrostDerate._factor_uncached for the plain four-corner bilinear.
Expected at baseline: monotone/carnot/unit violations 0; derate_jump_max about 0.2 (tolerance 1e-3); --perturb: < 1e-6.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: linux x86_64 cloud box, 4 cores.
"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(k, "1")
import sys, time, resource
from datetime import datetime
from pathlib import Path
sys.path[:0] = ["tests", "custom_components", "."]
import numpy as np
from profiles import weather
from custom_components.heatpump_optimizer import defrost, cop_law
from custom_components.heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, partload_factor

CLIMATES = ("shoulder", "summer_cool", "summer_warm", "winter_cold", "winter_mild")
if "--perturb" in sys.argv:
    def plain(self, t, h):
        ti, tu = defrost._interp_position(t, defrost.TEMP_CENTERS)
        hi, hu = defrost._interp_position(h, defrost.HUMIDITY_CENTERS)
        v = lambda a, b: self._decide(a, b)[1]
        return (v(ti, hi)*(1-tu)*(1-hu) + v(ti+1, hi)*tu*(1-hu) + v(ti, hi+1)*(1-tu)*hu + v(ti+1, hi+1)*tu*hu)
    defrost.DefrostDerate._factor_uncached = plain

MAP = "-15 -7 2 7 12\n35 2.4 2.9 3.6 4.6 5.1\n45 2.0 2.4 3.0 3.7 4.1\n55 1.6 2.0 2.5 3.0 3.3"
def learner(temp, hum, duty=0.15, n=60):
    d = defrost.DefrostDerate()
    for _ in range(n):
        d.observe_duty(temp, hum, duty)
    return d

def models():
    for scale in (0.5, 1.0, 1.6):
        for name, kw in (("plain", {}), ("carnot", dict(cop_flow_carnot=True)),
                         ("curve", dict(flow_curve_cop=True)), ("curve+20", dict(flow_curve_cop=True, flow_curve_bias=20.0)),
                         ("map", dict(cop_map=cop_law.parse_map(MAP), cop_flow_carnot=True)),
                         ("map_curve", dict(cop_map=cop_law.parse_map(MAP), flow_curve_cop=True))):
            yield f"{name}@{scale}", ThermalModel(ThermalParameters(cop_scale=scale, **kw))

p0, t0 = time.process_time(), time.thread_time()
R = []
for cl in CLIMATES:
    w = weather(cl, datetime(2026, 1, 15))
    lo, hi = float(np.min(w[0])), float(np.max(w[0]))
    outs = np.linspace(lo, hi, 61)
    flows = np.linspace(20.0, 75.0, 56)
    bad_o = bad_f = above = parity = 0; fr = []
    for name, m in models():
        g = np.array([[m.compute_cop(float(o), flow_temp=float(f)) for f in flows] for o in outs])
        d = np.array([[m.compute_cop_dhw(float(o), float(f)) for f in flows] for o in outs])
        for a in (g, d):
            bad_o += int((np.diff(a, axis=0) < -1e-12).sum()); bad_f += int((np.diff(a, axis=1) > 1e-12).sum())
        for i, o in enumerate(outs):
            b = np.broadcast_to(m._batch_cop(float(o), None, flows, m.params.cop_flow_carnot), flows.shape)
            parity += int((b != g[i]).sum())
            eff = np.maximum(flows, m.params.cop_flow_reference_temp)
            c = np.array([cop_law.carnot_cop(float(f), float(o)) for f in eff])
            above += int((d[i] > c + 1e-12).sum())
            if name.endswith("@1.0"):
                fr += list(d[i] / c)
    R += [(f"{cl}.outdoor_nonmonotone", bad_o, "count"), (f"{cl}.flow_nonmonotone", bad_f, "count"),
          (f"{cl}.above_carnot", above, "count"), (f"{cl}.batch_scalar_mismatch", parity, "count"),
          (f"{cl}.carnot_fraction_min", round(min(fr), 4), "ratio"), (f"{cl}.carnot_fraction_max", round(max(fr), 4), "ratio")]
    # derates: one learned bucket at a time, over the climate's range plus band edges inside it
    out_unit = 0; jump = (0.0, None)
    edges = [t for t in (*defrost.TEMP_CENTERS, *defrost.TEMP_EDGES) if lo - 1e-9 <= t <= hi + 1e-9]
    for bt in (-10.0, -2.5, 1.0, 3.5, 6.5, 24.0):
        for bh in (50.0, 90.0):
            L = learner(bt, bh)
            for h in (30.0, 60.0, 72.0, 85.5, 95.0, 100.0):
                for t in outs:
                    v = L.factor(float(t), h); out_unit += int(not 0.0 <= v <= 1.0)
                for t in edges:
                    j = abs(L.factor(t + 5e-7, h) - L.factor(t - 5e-7, h))
                    if j > jump[0]: jump = (j, f"bucket({bt:g},{bh:g})_at_{t:g}C_{h:g}%")
            for t in outs:
                for h in defrost.HUMIDITY_CENTERS + (70.0,):
                    j = abs(L.factor(float(t), h + 5e-7) - L.factor(float(t), h - 5e-7))
                    if j > jump[0]: jump = (j, f"bucket({bt:g},{bh:g})_at_{t:g}C_{h:g}%hum")
    for d_ in (0.0, 0.1, 0.3, 0.4):
        pp = ThermalParameters(cop_partload_derate=d_)
        out_unit += sum(not 0.0 <= float(partload_factor(pp, x)) <= 1.0 for x in np.linspace(0, 8, 81))
    m = ThermalModel(ThermalParameters())
    out_unit += sum(not 0.0 <= m.flow_lift_factor(float(o), float(f)) <= 1.0 for o in outs for f in flows)
    R += [(f"{cl}.derate_outside_unit", out_unit, "count"), (f"{cl}.derate_jump_max", round(jump[0], 6), f"factor {jump[1]}")]
for n, v, u in R: print(f"RESULT {n}={v} {u}")
print(f"RESULT thread_factor={(time.process_time()-p0)/(time.thread_time()-t0):.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_nswap}")
