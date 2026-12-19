"""D2 round 12, step M2: cop-monotone and carnot-band, one cell per climate.

Metric (cop-monotone): count of adjacent grid pairs where the production COP
  (ThermalModel.compute_cop / compute_cop_dhw / _batch_cop, nameplate and map
  laws) FALLS as outdoor rises at a fixed flow, or RISES as the flow rises at
  a fixed outdoor, by more than tol = 1e-12 * COP.  Learned-defrost arms are
  counted separately (mono_derate_outdoor): the frosting dip in outdoor is the
  derate's purpose, so only their flow axis enters the pass count.
Metric (carnot-band): the tree's stated band for a delivered COP is
  [1.0, COP_Carnot(supply, outdoor)] -- the resistive floor stated in
  thermal_model.py:_cop_law ("no vapour-compression cycle returns less heat
  than the electricity it is charged for") and the Carnot bound of
  tests/features.py's R4-D2-04 comment.  Delivered COP = heat / electrical
  power as thermal_model:delivered_heat_kw returns it (part-load derate
  included) over the production COP; COP_Carnot = (S+273.15)/(S-T) with S the
  supply the plant runs at (35 C reference for the plain curve, the curve flow
  on a flow-curve plant, the tank water for a store), infinite when S <= T.
  band_lo = points with delivered COP < 1 - 1e-12; band_hi = points with
  eta = COP/COP_Carnot > 1 + 1e-12.  Count key: the value delivered_heat_kw /
  compute_cop return, never an input attribute.
Grid per climate: outdoor = the climate's 96-step tests/profiles.py series
  plus a dense 0.01 K grid over its [min, max]; flow 20..80 C by 0.25 K;
  humidity 40..100 by 10; nominal COP {1.5, 3.5, 6.0} x cop_scale {0.5, 1.0,
  1.6} (the config bounds); part-load derate {0, 0.30, 0.45} at draws across
  [min, max] power (house(): 1..6 kW, limit 5/11).
Command: PYTHONPATH=tests/hastub:. python3 dev/audit/rounds/round12/D2/m2_copcarnot_sweep.py [--climate NAME]
Expected at baseline 20d2f3a9 (exact counts): mono_viol=0 and band_hi=0 in
  every climate (eta_max 0.9070 shoulder, 0.9367 summer_cool, 0.9536
  summer_warm, 0.8371 winter_cold, 0.9003 winter_mild); band_lo = 77 shoulder,
  0 summer_cool, 0 summer_warm, 8511 winter_cold, 147 winter_mild, all from the
  part-load arms (d=0 arm 0 everywhere).  Tolerance: counts exact; eta/COP 1e-12.
Perturbation (band_lo): thermal_model.py partload_factor's return ->
  np.maximum(1.0 - d*x, 1.0): band_lo -> 0 in every climate.
Positive controls (detector sensitivity, not findings):
  --scale-max 2.0 (past const.COP_SCALE_MAX) must raise band_hi above 0;
  on-disk, cop_law.carnot_ratio's capped t_out line -> `t_out = t_out_c + 273.15`
  (the #776 cap removed) must raise mono_viol above 0 in the warm climates.
Machine: Intel Xeon 2.10GHz, 4 cores, numpy 2.5.5, Linux.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import sys
import time
from datetime import datetime, timezone

import numpy as np

sys.path[:0] = ["tests/hastub", ".", "tests"]
from custom_components.heatpump_optimizer import thermal_model as tm  # noqa: E402
from custom_components.heatpump_optimizer import cop_law, defrost  # noqa: E402
from custom_components.heatpump_optimizer.thermal_model import (  # noqa: E402
    ThermalModel, ThermalParameters, delivered_heat_kw)
import profiles  # noqa: E402

CLIMATES = ("shoulder", "summer_cool", "summer_warm", "winter_cold", "winter_mild")
START = datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc)
TOL = 1e-12
FLOWS = np.arange(20.0, 80.0 + 1e-9, 0.25)
HUMS = np.arange(40.0, 100.0 + 1e-9, 10.0)
MAP_TEXT = """-15 -7 2 7
35  2.3  2.8  3.4  4.1
45  1.9  2.3  2.8  3.4
55  1.6  1.9  2.3  2.7
"""
# A map with rows below the 35 C tank floor and a warm column, for the
# flow-curve plant that reads the map's own lower rows (cop_law.priced).
MAP_LOW = """-15 -7 2 7 15
25  2.9  3.5  4.3  5.2  6.4
35  2.3  2.8  3.4  4.1  5.0
45  1.9  2.3  2.8  3.4  4.1
55  1.6  1.9  2.3  2.7  3.2
"""


def carnot(supply, t_out):
    s = np.asarray(supply, dtype=float)
    lift = s - t_out
    return np.where(lift > 0, (s + 273.15) / np.where(lift > 0, lift, 1.0), np.inf)


def outdoor_grid(climate):
    t, _w, _r, _s = profiles.weather(climate, START)
    dense = np.arange(float(t.min()), float(t.max()) + 1e-9, 0.01)
    return np.unique(np.concatenate([t, dense]))


def model(nominal=3.5, scale=1.0, partload=0.0, extra=None):
    cfg = profiles.house(heat_pump_cop_nominal=nominal, cop_scale=scale,
                         heat_pump_cop_partload_derate=partload, **(extra or {}))
    p = ThermalParameters.from_config(cfg)
    p.cop_scale = scale
    return ThermalModel(p)


def learned_derate(seed=1):
    rng = np.random.default_rng(seed)
    d = defrost.DefrostDerate()
    for ti in range(len(d.factors)):
        for hi in range(len(d.factors[ti])):
            d.factors[ti][hi] = float(rng.uniform(defrost.DERATE_MIN, 1.0))
            d.counts[ti][hi] = 500
    return d


class Tally:
    def __init__(self):
        self.mono = 0
        self.mono_where = None
        self.mono_derate_out = 0
        self.band_hi = 0
        self.band_lo = 0
        self.eta_max = (-1.0, None)
        self.cop_min = (np.inf, None)
        self.points = 0

    def mono_check(self, arm, axis_vals, cops, rising_good, derate=False, label=""):
        d = np.diff(cops)
        tol = TOL * np.maximum(np.abs(cops[:-1]), 1.0)
        bad = (d < -tol) if rising_good else (d > tol)
        n = int(bad.sum())
        if derate and rising_good:
            self.mono_derate_out += n
            return
        if n:
            self.mono += n
            if self.mono_where is None:
                k = int(np.argmax(bad))
                self.mono_where = f"{arm} {label} at {axis_vals[k]:.3f}->{axis_vals[k+1]:.3f}: {cops[k]:.12g}->{cops[k+1]:.12g}"

    def band(self, arm, cop_eff, supply, t_out, label=""):
        cop_eff = np.atleast_1d(np.asarray(cop_eff, dtype=float))
        c = np.broadcast_to(carnot(supply, t_out), cop_eff.shape)
        eta = np.where(np.isfinite(c), cop_eff / c, 0.0)
        self.points += cop_eff.size
        self.band_hi += int((eta > 1 + TOL).sum())
        self.band_lo += int((cop_eff < 1 - TOL).sum())
        k = int(np.argmax(eta))
        if eta.flat[k] > self.eta_max[0]:
            self.eta_max = (float(eta.flat[k]), f"{arm} {label} T={t_out:.2f}")
        k = int(np.argmin(cop_eff))
        if cop_eff.flat[k] < self.cop_min[0]:
            self.cop_min = (float(cop_eff.flat[k]), f"{arm} {label} T={t_out:.2f}")


def run_cell(climate, scale_max=1.6):
    T = outdoor_grid(climate)
    tl = Tally()
    corners = [(n, s) for n in (1.5, 3.5, 6.0) for s in (0.5, 1.0, scale_max)]
    for nominal, scale in corners:
        lab = f"nom={nominal} scale={scale}"
        m = model(nominal, scale)
        p = m.params
        # Plain curve: implicit supply = reference flow.
        c = np.array([m.compute_cop(t) for t in T])
        tl.mono_check("plain", T, c, True, label=lab)
        for t, v in zip(T[::25], c[::25]):
            tl.band("plain", v, p.cop_flow_reference_temp, t, lab)
        # Flow-curve plant (#1067), bias -15 / 0 / +15 K.
        for bias in (-15.0, 0.0, 15.0):
            p.flow_curve_cop, p.cop_flow_carnot, p.flow_curve_bias = True, False, bias
            c = np.array([m.compute_cop(t) for t in T])
            tl.mono_check("flowcurve", T, c, True, label=f"{lab} bias={bias}")
            for t, v in zip(T[::25], c[::25]):
                s = m.curve_flow_temp(t)
                tl.band("flowcurve", v, s if s is not None else p.cop_flow_reference_temp, t, f"{lab} bias={bias}")
        p.flow_curve_cop, p.flow_curve_bias = False, 0.0
        # Throttled valve: the tank is the flow; DHW law; batch twin.
        for arm in ("valve", "dhw", "batch"):
            p.cop_flow_carnot = arm in ("valve", "batch")
            Tsub = T[::5]
            grid = np.empty((len(Tsub), len(FLOWS)))
            for i, t in enumerate(Tsub):
                if arm == "valve":
                    grid[i] = [m.compute_cop(t, flow_temp=f) for f in FLOWS]
                elif arm == "dhw":
                    grid[i] = [m.compute_cop_dhw(t, f) for f in FLOWS]
                else:
                    grid[i] = m._batch_cop(t, None, FLOWS.copy(), True)
                tl.mono_check(arm, FLOWS, grid[i], False, label=f"{lab} T={t:.2f}")
                tl.band(arm, grid[i], FLOWS, t, lab)
            for j in range(0, len(FLOWS), 4):
                tl.mono_check(arm, Tsub, grid[:, j], True, label=f"{lab} F={FLOWS[j]}")
        p.cop_flow_carnot = False
    # Map law, both defrost switches, with a learned derate.
    for inc in (True, False):
        m = model(3.5, 1.0, extra={"heat_pump_cop_map": MAP_TEXT,
                                   "heat_pump_cop_map_includes_defrost": inc})
        assert m.params.cop_map is not None
        Tsub = T[::5]
        grid = np.array([[m.compute_cop_dhw(t, f) for f in FLOWS] for t in Tsub])
        for i, t in enumerate(Tsub):
            tl.mono_check("map", FLOWS, grid[i], False, label=f"inc={inc} T={t:.2f}")
            tl.band("map", grid[i], np.fmax(FLOWS, 35.0), t, f"inc={inc}")
        for j in range(0, len(FLOWS), 4):
            tl.mono_check("map", Tsub, grid[:, j], True, label=f"inc={inc} F={FLOWS[j]}")
    # Map law on a flow-curve plant (#1067 under #4002), bias -15 / 0 / +15 K.
    m = model(3.5, 1.0, extra={"heat_pump_cop_map": MAP_LOW})
    assert m.params.cop_map is not None
    for bias in (-15.0, 0.0, 15.0):
        m.params.flow_curve_cop, m.params.cop_flow_carnot, m.params.flow_curve_bias = True, False, bias
        c = np.array([m.compute_cop(t) for t in T])
        tl.mono_check("map-flowcurve", T, c, True, label=f"bias={bias}")
        for t, v in zip(T[::25], c[::25]):
            sup = m.curve_flow_temp(t)
            tl.band("map-flowcurve", v, sup if sup is not None else 35.0, t, f"bias={bias}")
    # Learned defrost derate: flow axis counted, outdoor axis informational.
    m = model(3.5, 1.0)
    m.params.defrost_derate = learned_derate()
    for h in HUMS:
        m.params.ambient_humidity = float(h)
        c = np.array([m.compute_cop(t) for t in T])
        tl.mono_check("derate", T, c, True, derate=True, label=f"rh={h}")
        for t in T[::50]:
            row = np.array([m.compute_cop_dhw(t, f) for f in FLOWS])
            tl.mono_check("derate-dhw", FLOWS, row, False, label=f"rh={h} T={t:.2f}")
            tl.band("derate-dhw", row, FLOWS, t, f"rh={h}")
    m.params.ambient_humidity = None
    # Part-load: delivered heat / draw through delivered_heat_kw.
    pl = {}
    for d in (0.0, 0.30, 0.45):
        m = model(3.5, 1.0, partload=d)
        p = m.params
        assert abs(p.cop_partload_derate - d) < 1e-15, (d, p.cop_partload_derate)
        draws = np.linspace(p.min_electrical_power, p.max_electrical_power, 51)
        lo0 = tl.band_lo
        for t in T[::10]:
            for f in (None, 45.0, 55.0, 65.0):
                cop = m.compute_cop(t) if f is None else m.compute_cop_dhw(t, f)
                eff = np.asarray(delivered_heat_kw(p, cop, draws)) / draws
                tl.band("partload", eff, 35.0 if f is None else f, t, f"d={d} F={f}")
        pl[d] = tl.band_lo - lo0
    return tl, pl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--climate", choices=CLIMATES)
    ap.add_argument("--scale-max", type=float, default=1.6,
                    help="positive control only: a cop_scale past COP_SCALE_MAX (1.6) must raise band_hi")
    args = ap.parse_args()
    t0p, t0t = time.process_time(), time.thread_time()
    for climate in ([args.climate] if args.climate else CLIMATES):
        tl, pl = run_cell(climate, args.scale_max)
        print(f"RESULT cop_monotone[{climate}]_viol={tl.mono} count")
        if tl.mono_where:
            print(f"#   first: {tl.mono_where}")
        print(f"RESULT cop_monotone[{climate}]_derate_outdoor_dips={tl.mono_derate_out} count (informational)")
        print(f"RESULT carnot_band[{climate}]_hi={tl.band_hi} count")
        print(f"RESULT carnot_band[{climate}]_lo={tl.band_lo} count")
        for d, n in pl.items():
            print(f"RESULT carnot_band[{climate}]_lo_partload_d{d}={n} count")
        print(f"RESULT carnot_band[{climate}]_eta_max={tl.eta_max[0]:.6f} ratio  # {tl.eta_max[1]}")
        print(f"RESULT carnot_band[{climate}]_cop_eff_min={tl.cop_min[0]:.6f} ratio  # {tl.cop_min[1]}")
        print(f"RESULT carnot_band[{climate}]_points={tl.points} count")
    pc, tc = time.process_time() - t0p, time.thread_time() - t0t
    print(f"RESULT thread_factor={pc / tc if tc else 1.0:.4f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        with open("/proc/vmstat") as fh:
            sw = next((ln.split()[1] for ln in fh if ln.startswith("pswpin")), "0")
    except OSError:
        sw = "0"
    print(f"RESULT swapins={sw}")


if __name__ == "__main__":
    main()
