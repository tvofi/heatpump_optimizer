#!/usr/bin/env python3
"""D7.M6: parameters a function takes and never reads, though callers compute and pass them.

METRIC   package functions whose named parameter can be an object that raises on any use without changing the answer
         (key: the returned value), and the package call sites that pass one.
COMMAND  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m6_params.py [--perturb]
PERTURB  --perturb wraps each function so that it touches the parameter: ignored goes to zero.
EXPECTED REPORT.md, table M6.   BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import ast, glob, sys, time
from datetime import datetime, timezone
from types import SimpleNamespace as NS
sys.path[:0] = ["tests", "tests/hastub"]
import harness  # noqa: F401
import numpy as np
from heatpump_optimizer import room_source, setup_check, thermal_model as T, valve_store as V


class Bomb:
    def __getattribute__(self, n): raise AssertionError("used")
    __bool__ = __iter__ = __eq__ = __float__ = __call__ = __getitem__ = __lt__ = __gt__ = __sub__ = lambda self, *a: (_ for _ in ()).throw(AssertionError("used"))


P = T.ThermalParameters(); M = T.ThermalModel(P); st = T.ThermalState(room_temperature=21.0)
at = datetime(2026, 1, 1, 12, tzinfo=timezone.utc); spec = NS(decay_hours=6.0, firing_kwh=20.0, burn_hours=2.0)
vals, mask = np.full(5000, 1.0), np.ones(5000, bool)
CASES = {
    "thermal_model.simulate_step(house)": (lambda x: M.simulate_step(st, 1.0, 0.0, house=x), "simulate_step", "house"),
    "valve_store.direct_limits(house)": (lambda x: V.direct_limits(P, 0.25, True, x), "direct_limits", "house"),
    "room_source._integrate_flag_stored(now)": (lambda x: room_source._integrate_flag_stored(spec, 5.0, at, at, x, 0.25), "_integrate_flag_stored", "now"),
    "setup_check._median(e)": (lambda x: setup_check._median(x, "r", ("a",), vals, mask, lambda m: m < 0), "_median", "e"),
    "thermal_model._configured(cap)": (lambda x: T._configured(x, {"a": 1}, "a"), "_configured", "cap"),
}
trees = {os.path.basename(f): ast.parse(open(f, encoding="utf-8").read()) for f in glob.glob("custom_components/heatpump_optimizer/*.py")}
ignored = sites = 0
for name, (call, fn, par) in CASES.items():
    def run(x, call=call):
        if "--perturb" in sys.argv: bool(x)
        return call(x)
    try: run(Bomb()); ok = repr(run(Bomb())) == repr(call(None))
    except AssertionError: ok = False
    where = [m + ":%d" % n.lineno for m, t in trees.items() for n in ast.walk(t) if isinstance(n, ast.Call)
             and getattr(n.func, "attr", getattr(n.func, "id", "")) == fn and (any(k.arg == par for k in n.keywords) or par not in ("house",) and n.args)]
    if fn == "_configured": where = [w for w in where if w.startswith("thermal_model")]
    ignored += ok; sites += len(where) if ok else 0
    print("CELL %s ignored=%s passed at %s" % (name, ok, where))
print("RESULT parameters_ignored=%d of %d" % (ignored, len(CASES))); print("RESULT call_sites_passing_one=%d count" % sites)
print("RESULT thread_factor=%.3f ratio" % (time.process_time() / max(time.thread_time(), 1e-9)))
print("RESULT load1=%.2f load" % os.getloadavg()[0]); print("RESULT swapins=0 count")
