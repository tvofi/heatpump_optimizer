"""D2 M2 derate-unit-interval: every derate in [0, 1]; the defrost derate bounded and
continuous at its band edges -- swept over each climate's own weather series.

Metric (one line): per climate, `violations` = number of production-delivered derate values
outside [0, 1] (tolerance 0, i.e. v < 0 or v > 1 + 1e-12, or non-finite), and `max_jump` =
largest |f(e + 1e-9) - f(e - 1e-9)| of the delivered defrost derate (and of the effective COP
ratio it produces) across every temperature bucket edge / centre, the frost-band edges 0 and
5 degC and the humidity edge/centres (tolerance 1e-6: a Lipschitz derate moves ~1e-10 there).
Count key: the value the production seam returns (DefrostDerate.factor via
ThermalModel._derate_factor; compute_cop / _batch_cop with-learner over without-learner;
partload_factor; flow_lift_factor; carnot_ratio; derate_from_duty; the capacity cap over
nameplate from HeatPumpOptimizerCoordinator._capacity_caps), never an input attribute.

Instrumented symbols: defrost:DefrostDerate.factor, defrost:derate_from_duty,
thermal_model:ThermalModel._derate_factor, thermal_model:ThermalModel.compute_cop,
thermal_model:ThermalModel._batch_cop, thermal_model:ThermalModel.compute_cop_dhw,
defrost:DefrostDerate.summary (published derate), thermal_model:partload_factor,
thermal_model:ThermalModel.flow_lift_factor, cop_law:priced,
coordinator:HeatPumpOptimizerCoordinator._capacity_caps.

Learner states are built only through production entry points (observe, observe_duty,
from_dict), including adversarial stores (factors 1.05, 5, -2, inf, NaN; duty 1.0, -0.1).

Command (from the export root):
  PYTHONPATH=tests/hastub:. python3 dev/audit/rounds/round12/D2/m2_derate_unit_interval.py
  optional: --climate <name>   one cell only
            --perturb max      in-memory: defrost.DERATE_MAX = 1.05 (violations must rise > 0)
            --perturb step     in-memory: defrost._interp_position snaps to the lower centre
                               (bucket step; max_jump must rise above 1e-6)
Expected at baseline: violations=0 and max_jump <= 1e-6 for every climate (tolerances above).
Null control: null_empty_nonunit = values from the evidence-free learner that differ from 1.0
(expected 0 in every arm, baseline and perturbed: with no evidence the derate is inert).
Baseline SHA 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: shared 4-vCPU Linux sandbox.
"""
import os

for _threads in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                 "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_threads, "1")

import argparse  # noqa: E402
import math  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
import types  # noqa: E402
from dataclasses import replace  # noqa: E402
from datetime import datetime  # noqa: E402

sys.path[:0] = ["custom_components", "tests"]

import numpy as np  # noqa: E402

from heatpump_optimizer import cop_law, defrost as df, thermal_model as tm  # noqa: E402
import profiles  # noqa: E402

CLIMATES = ("shoulder", "summer_cool", "summer_warm", "winter_cold", "winter_mild")
START = datetime(2026, 1, 15, 0, 0)  # tests/golden.py:START
EPS = 1e-9
JUMP_TOL = 1e-6
HI = 1.0 + 1e-12
MAP_TEXT = "-15 -7 2 7 15\n35 2.0 2.6 3.2 4.0 4.8\n45 1.7 2.1 2.6 3.2 3.9\n55 1.3 1.7 2.1 2.6 3.1\n"


def bad(v):
    v = float(v)
    return (not math.isfinite(v)) or v < 0.0 or v > HI


def n_t():
    return len(df.TEMP_EDGES) - 1


def n_h():
    return len(df.HUMIDITY_EDGES) - 1


def grid(v):
    return [[v for _ in range(n_h())] for _ in range(n_t())]


def learner_states(rng):
    """(name, DefrostDerate) built through production entry points only."""
    out = [("empty", df.DefrostDerate())]
    bucket_pts = [((df.TEMP_EDGES[i] + df.TEMP_EDGES[i + 1]) / 2, (df.HUMIDITY_EDGES[j] + df.HUMIDITY_EDGES[j + 1]) / 2)
                  for i in range(n_t()) for j in range(n_h())]
    for duty in (0.0, 0.02, 0.1, 0.2, 0.3, 0.5, 1.0):
        for reps in (1, 5, 12, 60):
            d = df.DefrostDerate()
            for t, h in bucket_pts:
                for _ in range(reps):
                    d.observe_duty(t, h, duty, events=1)
            out.append((f"measured d={duty} n={reps}", d))
    for ratio in (0.05, 0.3, 0.55, 0.8, 0.97, 1.0, 1.05, 2.9):
        for reps in (1, 12, 200):
            d = df.DefrostDerate()
            for t, h in bucket_pts:
                for _ in range(reps):
                    d.observe(t, h, ratio)
            out.append((f"inferred r={ratio} n={reps}", d))
    # Mixed: inferred trusted, measured partially trusted, both orders of which is lower.
    for ratio, duty in ((0.6, 0.0), (0.95, 0.3), (1.0, 0.25)):
        d = df.DefrostDerate()
        for t, h in bucket_pts:
            for _ in range(40):
                d.observe(t, h, ratio)
            for _ in range(5):
                d.observe_duty(t, h, duty)
        out.append((f"mixed r={ratio} d={duty}", d))
    # Adversarial stores through from_dict.
    for f, du, n in ((1.05, 0.0, 50), (5.0, 1.0, 50), (-2.0, 0.3, 50), (float("inf"), -0.1, 50),
                     (float("nan"), 0.5, 3), (0.3, 1.0, 10 ** 9), (1.05, 0.0, -4)):
        store = {"version": 2, "factors": grid(f), "counts": grid(n), "duty": grid(du),
                 "duty_counts": grid(n), "duty_events": grid(1)}
        out.append((f"store f={f} duty={du} n={n}", df.DefrostDerate.from_dict(store)))
    v1 = {"factors": grid(1.05), "counts": grid(30)}
    out.append(("store v1 f=1.05", df.DefrostDerate.from_dict(v1)))
    # Heterogeneous seeded grids: what makes the interpolant non-trivial at every edge.
    for k in range(12):
        store = {"version": 2,
                 "factors": rng.uniform(0.4, 1.2, (n_t(), n_h())).tolist(),
                 "counts": rng.integers(0, 40, (n_t(), n_h())).tolist(),
                 "duty": rng.uniform(0.0, 1.0, (n_t(), n_h())).tolist(),
                 "duty_counts": rng.integers(0, 40, (n_t(), n_h())).tolist(),
                 "duty_events": rng.integers(0, 9, (n_t(), n_h())).tolist()}
        out.append((f"random#{k}", df.DefrostDerate.from_dict(store)))
    return out


def outdoor_sweep(climate):
    t = profiles.weather(climate, START)[0]
    lo, hi = float(np.min(t)), float(np.max(t))
    dense = np.arange(lo - 3.0, hi + 3.0 + 1e-9, 0.05)
    return t, np.concatenate([t, dense])


HUMS = [None, float("nan"), -10.0, 150.0] + [float(x) for x in np.arange(0.0, 100.01, 2.5)]


def models(learner):
    """(label, model with learner, model without) across the COP laws a derate passes through."""
    base = tm.ThermalParameters(defrost_derate=learner, ambient_humidity=82.0)
    nolearn = replace(base, defrost_derate=None)
    cmap_nodef = cop_law.parse_map(MAP_TEXT, includes_defrost=False)
    cmap_def = cop_law.parse_map(MAP_TEXT, includes_defrost=True)
    arms = [
        ("nameplate", base),
        ("nameplate_scale0.6", replace(base, cop_scale=0.6)),
        ("nameplate_curve", replace(base, flow_curve_cop=True)),
        ("map_nodefrost", replace(base, cop_map=cmap_nodef)),
        ("map_includes", replace(base, cop_map=cmap_def)),
        ("carnot_valve", replace(base, cop_flow_carnot=True)),
    ]
    out = []
    for label, p in arms:
        out.append((label, tm.ThermalModel(p), tm.ThermalModel(replace(p, defrost_derate=None))))
    del nolearn
    return out


def eval_climate(climate, states, perturb):
    series, outs = outdoor_sweep(climate)
    viol = {}
    evals = 0
    worst = {}

    null_nonunit = 0

    def note(kind, v, where):
        nonlocal evals, null_nonunit
        evals += 1
        if isinstance(where, tuple) and where and where[0] == "empty" and kind not in ("summary_derate", "capacity_cap_fraction") and float(v) != 1.0:
            null_nonunit += 1  # null control: no learned evidence must derate nothing, bit for bit
        if bad(v):
            viol[kind] = viol.get(kind, 0) + 1
            worst.setdefault(kind, (float(v), where))

    flows = [None, 20.0, 30.0, 35.0, 40.0, 45.0, 55.0, 65.0, 80.0]
    for name, learner in states:
        mdl = tm.ThermalModel(tm.ThermalParameters(defrost_derate=learner, ambient_humidity=82.0))
        bare = tm.ThermalModel(tm.ThermalParameters(ambient_humidity=82.0))
        for row in learner.summary():  # the published per-bucket derate
            note("summary_derate", row["derate"], (name, row["outdoor_range"], row["humidity_range"]))
        for t in series:  # the hot-water law, at the tank's own water
            for h in (None, 30.0, 70.0, 95.0):
                for tank in (30.0, 45.0, 55.0, 65.0, 75.0):
                    note("dhw_cop_ratio", mdl.compute_cop_dhw(float(t), tank, humidity=h)
                         / bare.compute_cop_dhw(float(t), tank, humidity=h), (name, float(t), h, tank))
        for t in outs:
            for h in HUMS:
                note("defrost_factor", learner.factor(float(t), h), (name, float(t), h))
                note("model_derate_factor", mdl._derate_factor(float(t), h), (name, float(t), h))
        # Effective derate the COP law applies: with over without, on the series, per flow.
        for label, m_with, m_without in models(learner):
            for t in series:
                for h in (None, float("nan"), 30.0, 70.0, 95.0):
                    for f in flows:
                        a = m_with.compute_cop(float(t), humidity=h, flow_temp=f)
                        b = m_without.compute_cop(float(t), humidity=h, flow_temp=f)
                        note(f"cop_ratio[{label}]", a / b, (name, float(t), h, f))
                    tb = np.array([20.0, 35.0, 45.0, 60.0, 80.0])
                    a = m_with._batch_cop(float(t), h, tb, True)
                    b = m_without._batch_cop(float(t), h, tb, True)
                    for v in np.atleast_1d(np.asarray(a, dtype=float) / np.asarray(b, dtype=float)):
                        note(f"batch_cop_ratio[{label}]", v, (name, float(t), h))
    # derate_from_duty across its whole input line.
    for duty in list(np.linspace(-1.0, 2.0, 301)) + [float("nan"), float("inf"), -float("inf")]:
        note("derate_from_duty", df.derate_from_duty(duty), duty)
    # Flow lift (Carnot) factor, nameplate law and map-above-range ratio.
    m = tm.ThermalModel(tm.ThermalParameters())
    for t in outs:
        for f in np.arange(15.0, 90.01, 0.5):
            note("flow_lift_factor", m.flow_lift_factor(float(t), float(f)), (float(t), float(f)))
            note("carnot_ratio_above_top", cop_law.carnot_ratio(7.0, 7.0, float(f) + 55.0, 55.0, max), float(f))
    # Part-load factor: every accepted derate, band, draw.
    for d in np.linspace(-0.2, 0.7, 19):
        for pmin in (0.0, 0.5, 1.0, 2.0, 3.0):
            for pmax in (2.0, 3.0, 5.0, 8.0, 12.0):
                p = tm.ThermalParameters(min_electrical_power=pmin, max_electrical_power=pmax,
                                         cop_partload_derate=float(d))
                for pw in np.linspace(-1.0, pmax + 3.0, 41):
                    note("partload_factor", tm.partload_factor(p, float(pw)), (float(d), pmin, pmax, float(pw)))
                note("partload_factor_vec", float(np.min(tm.partload_factor(p, np.linspace(-1, pmax + 3, 41)))), (float(d), pmin, pmax))
    # Capacity cap over nameplate (the envelope's capacity derate), on the series.
    caps = capacity_fractions(series, states)
    for v, where in caps:
        note("capacity_cap_fraction", v, where)
    # Continuity at the band edges.
    edges = sorted(set(df.TEMP_EDGES) | set(df.TEMP_CENTERS) | {df.FROST_BAND_MIN_C, df.FROST_BAND_MAX_C})
    hedges = sorted(set(df.HUMIDITY_EDGES[1:-1]) | set(df.HUMIDITY_CENTERS))
    max_jump, at = 0.0, None
    max_jump_cop, at_cop = 0.0, None
    for name, learner in states:
        mw = tm.ThermalModel(tm.ThermalParameters(defrost_derate=learner, ambient_humidity=82.0))
        for e in edges:
            for h in (None, 20.0, 50.0, 70.0, 85.0, 100.0):
                j = abs(learner.factor(e + EPS, h) - learner.factor(e - EPS, h))
                if j > max_jump:
                    max_jump, at = j, (name, "T", e, h)
                jc = abs(mw.compute_cop(e + EPS, h) - mw.compute_cop(e - EPS, h)) / max(mw.compute_cop(e, h), 1e-9)
                if jc > max_jump_cop:
                    max_jump_cop, at_cop = jc, (name, "T", e, h)
        for hv in hedges:
            for t in list(series[::8]) + list(edges):
                j = abs(learner.factor(float(t), hv + EPS) - learner.factor(float(t), hv - EPS))
                if j > max_jump:
                    max_jump, at = j, (name, "H", float(t), hv)
    crossings = sum(1 for e in (df.FROST_BAND_MIN_C, df.FROST_BAND_MAX_C) + df.TEMP_EDGES + df.TEMP_CENTERS
                    if float(np.min(series)) < e < float(np.max(series)))
    return dict(violations=sum(viol.values()), null_nonunit=null_nonunit, by_kind=viol, worst=worst, evals=evals, max_jump=max_jump,
                at=at, max_jump_cop=max_jump_cop, at_cop=at_cop, crossings=crossings,
                tmin=float(np.min(series)), tmax=float(np.max(series)))


def capacity_fractions(series, states):
    from heatpump_optimizer import coordinator as co
    out = []
    for name, learner in states[:: max(1, len(states) // 8)]:
        for env_kw in (0.5, 2.0, 6.0, 15.0, 40.0):
            for run_floor in (None, 0.0, 3.0, 9.0):
                for pd in (0.0, 0.3):
                    params = tm.ThermalParameters(defrost_derate=learner, ambient_humidity=82.0,
                                                  cop_partload_derate=pd)
                    model = tm.ThermalModel(params)
                    env = {int(np.floor(t / 3.0)): [env_kw, 10] for t in series}
                    ctx = types.SimpleNamespace(_config=types.SimpleNamespace(capacity_curve_enabled=True),
                                                _thermal_params=params)
                    stub = types.SimpleNamespace(_ctx=ctx, _capacity_envelope=env, _thermal_model=model)
                    caps = co.HeatPumpOptimizerCoordinator._capacity_caps(stub, np.asarray(series), None, model,
                                                                          run_floor)
                    pmax = params.max_electrical_power
                    if caps is None:
                        out.append((1.0, (name, env_kw, run_floor, pd, "none")))
                        continue
                    for v in caps:
                        out.append((float(v) / pmax, (name, env_kw, run_floor, pd)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--climate", choices=CLIMATES)
    ap.add_argument("--perturb", choices=("max", "step"))
    a = ap.parse_args()
    if a.perturb == "max":
        df.DERATE_MAX = 1.05
    elif a.perturb == "step":
        real = df._interp_position

        def snapped(value, centers):
            i, _u = real(value, centers)
            return i, 0.0
        df._interp_position = snapped
    t0p, t0t = time.process_time(), time.thread_time()
    rng = np.random.default_rng(20261219)
    states = learner_states(rng)
    print(f"# learner states: {len(states)}; perturb={a.perturb}")
    total = 0
    for climate in ((a.climate,) if a.climate else CLIMATES):
        r = eval_climate(climate, states, a.perturb)
        total += r["violations"]
        print(f"# {climate}: outdoor {r['tmin']:.2f}..{r['tmax']:.2f} degC, edges/centres inside series={r['crossings']}, "
              f"evaluations={r['evals']}, by_kind={r['by_kind']}")
        for k, w in r["worst"].items():
            print(f"#   first violation {k}: value={w[0]!r} at {w[1]}")
        print(f"#   max_jump at {r['at']}; max_jump_cop_rel at {r['at_cop']}")
        print(f"RESULT {climate}.violations={r['violations']} count")
        print(f"RESULT {climate}.evaluations={r['evals']} count")
        print(f"RESULT {climate}.null_empty_nonunit={r['null_nonunit']} count")
        print(f"RESULT {climate}.max_jump={r['max_jump']:.3e} derate")
        print(f"RESULT {climate}.max_jump_cop_rel={r['max_jump_cop']:.3e} ratio")
        print(f"RESULT {climate}.verdict={'pass' if r['violations'] == 0 and r['max_jump'] <= JUMP_TOL and r['max_jump_cop'] <= JUMP_TOL else 'fail'}")
    print(f"RESULT total_violations={total} count")
    pc, tc = time.process_time() - t0p, time.thread_time() - t0t
    print(f"RESULT thread_factor={pc / tc if tc > 0 else float('nan'):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    sw = "nan"
    try:
        with open("/proc/vmstat") as fh:
            sw = next((ln.split()[1] for ln in fh if ln.startswith("pswpin ")), "nan")
    except OSError:
        pass
    print(f"RESULT swapins={sw}")


if __name__ == "__main__":
    main()
