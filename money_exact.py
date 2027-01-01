"""Cause of the remaining moves: the same rows with J = objective / k in the starts column; --exact hands L-BFGS-B the
objective in SEK-sized money (value and slope over the level). From comfort_money.py.

Prototype evidence for R13-COMFORT-MONEY: every golden solver scenario, one money scale at a time.

Every money input of the solve (prices, source cost, price sigma, start price, peak price, export price) times k; the
comfort level times L (the prototype's OptimizationConfig.money_level; on an unpatched tree only L=1 runs); weight w.
Run: PYTHONPATH=tests/hastub python3 comfort_money.py --shard i/n [--arms today,design,weight,level]
"""
import os, sys, time, logging
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path[:0] = ["tests", "custom_components", "tests/hastub"]
from dataclasses import replace, fields
import numpy as np
logging.disable(logging.CRITICAL)
import golden as G
from heatpump_optimizer import optimizer as O

ARMS = {"today": [(k, 1.0, 5.0) for k in (0.09, 0.65, 15.0, 35.0)],
        "design": [(k, k, 5.0) for k in (0.09, 0.65, 15.0, 35.0)],
        "weight": [(1.0, 1.0, w) for w in (2.5, 1.0, 0.5, 0.25, 0.1)],
        "level": [(k, 1.0, 5.0) for k in (2.0, 3.0, 4.0)],
        "binary": [(k, k, 5.0) for k in (0.0625, 16.0)],
        "low": [(1.0, 1.0, w) for w in (0.045, 0.0225)],
        "error": [(1.0, 1.0, 5.0 * e) for e in (0.7, 0.85, 1.15, 1.4)]}
C = O.HeatPumpOptimizer
ORIG = C.optimize
UNIT = [1.0]
if "--exact" in sys.argv:
    _run = O._run_once

    def _unit_run(minimize, batch, fun, x0, **kw):
        u = UNIT[0]
        if u == 1.0:
            return _run(minimize, batch, fun, x0, **kw)
        both = kw.get("jac")

        def g(x, *a):
            v = fun(x, *a)
            return (v[0] / u, v[1] / u) if both else v / u
        res = _run(minimize, None, g, x0, **kw)
        res.fun = res.fun * u
        return res
    O._run_once = _unit_run


def scaled(self, inputs, k, level, w):
    m = lambda x: None if x is None else np.asarray(x, dtype=float) * k
    f = inputs.forecast
    named = {x.name for x in fields(f)}
    change = {n: m(getattr(f, n)) for n in ("prices", "source_cost", "price_sigma") if n in named and getattr(f, n) is not None}
    if getattr(f, "fuel_sek_per_kwh", None):
        change["fuel_sek_per_kwh"] = {a: None if b is None else b * k for a, b in f.fuel_sek_per_kwh.items()}
    c = self.config; UNIT[0] = level
    extra = {"money_level": level} if level != 1.0 else {}
    self.config = replace(c, cycling_cost=c.cycling_cost * k, peak_price_per_kw=c.peak_price_per_kw * k,
                          pv_export_price=c.pv_export_price * k, comfort_weight=c.comfort_weight * w / 5.0, **extra)
    return replace(inputs, forecast=replace(f, **change)) if change else inputs


def solve(name, k, level, w):
    box = {}

    def opt(self, *, inputs):
        C.optimize = ORIG
        inp = scaled(self, inputs, k, level, w)
        r = ORIG(self, inputs=inp)
        n = len(r.power_schedule)
        lo = self._build_comfort_bounds(*(lambda c: (c[1], n, None, None, c[0]))(O._step_clock(G.START, n, self.config.dt_hours)))[1]
        airs = [r.upper_temp_trajectory, r.lower_temp_trajectory] if self.model.params.several_zones else [r.room_temp_trajectory]
        airs = [np.asarray(a, float)[1:n + 1] for a in airs if a and len(a) > n]
        lo = np.asarray(lo, float); lo = lo if lo.ndim == 1 else lo[0]
        box.update(cost=r.predicted_cost / k, p=np.asarray(r.power_schedule, float), dt=self.config.dt_hours, starts=r.objective_value / k,
                   breach=max((float(np.sum(np.maximum(0, lo - a)) * self.config.dt_hours) for a in airs), default=0.0),
                   margin=min((float((a - lo).min()) for a in airs), default=9.0), mean=float(np.mean(airs)) if airs else 0.0)
        return r

    C.optimize = opt
    try:
        G.capture(name, G.SCENARIOS[name])
    except (SystemExit, Exception) as e:  # an invariant of the capture itself, not of the plan
        box.setdefault("err", repr(e)[:60])
    finally:
        C.optimize = ORIG
    return box


if __name__ == "__main__":
    a = sys.argv
    i, n = map(int, a[a.index("--shard") + 1].split("/"))
    arms = a[a.index("--arms") + 1].split(",")
    for name in list(G.SCENARIOS)[i::n]:
        b = solve(name, 1.0, 1.0, 5.0)
        if "cost" not in b:
            print(f"SKIP {name} {b}", flush=True); continue
        print(f"ROW\t{name}\tbase\t1\t1\t5\t{b['cost']:.4f}\t1.0000\t0.000\t{b['breach']:.3f}\t{b['margin']:.3f}\t{b['mean']:.3f}\t{b['starts']:.6f}", flush=True)
        for arm in arms:
            for k, l, w in ARMS[arm]:
                r = solve(name, k, l, w)
                if "cost" not in r:
                    print(f"SKIP {name} {arm} {k} {r}", flush=True); continue
                moved = float(np.sum(np.abs(r["p"] - b["p"])) * b["dt"])
                print(f"ROW\t{name}\t{arm}\t{k:g}\t{l:g}\t{w:g}\t{r['cost']:.4f}\t{r['cost'] / b['cost'] if b['cost'] else float('nan'):.4f}\t{moved:.3f}\t{r['breach']:.3f}\t{r['margin']:.3f}\t{r['mean']:.3f}\t{r['starts']:.6f}", flush=True)
    print("END")
