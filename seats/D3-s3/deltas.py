#!/usr/bin/env python3
"""Each survivor changes what production returns: the shipped line's answer beside the mutant's, same call, same input.
Metric: differing = sites whose two delivered answers differ (key: the returned value, never an input).
Run (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3/deltas.py [file:line ...]
Hooks: the production function named per row, its code object swapped for the mutated line's (the perturbation).
Null control: the same swap with the unmutated text changes no answer (RESULT null_differing=0).
Expected: differing=6, exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86-64, Python 3.14."""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v, "1")
import sys, types
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "tests")]
import harness  # noqa: F401 - the suite's own stub wiring
import importlib
PK = "custom_components/heatpump_optimizer/"
def mod(n):
    for pre in ("custom_components.heatpump_optimizer.", "heatpump_optimizer."):
        try: return importlib.import_module(pre + n)
        except ModuleNotFoundError: pass
    raise
now = datetime(2027, 1, 1, 12, tzinfo=timezone.utc)
def heat_curve():
    m = mod("heat_curve"); NR = getattr(m, "NumberReading", None) or mod("supply_write").NumberReading
    return m.offset_target(NR(0.0, "K", -2.0, None), -3.0, 3.0)
def settle():
    c = mod("dhw_learning").ChargeSettle(); c.advance(True, False, [40.0, 0.0, 0.25, 10, False])
    return c.advance(False, False, [40.0, -7.0, 0.25, 10, False])[0], c.credit_k
def replay():
    class M: _step_source_kw = 2.0; _step_emitter_kwh = 0.1
    return mod("hybrid_source").replay_kwh(lambda m, *a: None, M(), None, None, None, None, 0.25)
def rate():
    m = mod("external_heat"); d = m.ExternalHeatDetector(m.ExternalHeatConfig(enabled=True))
    return d._rate((now, 20.0), now + timedelta(seconds=10), 21.0)[0]
def cooling():
    f = mod("fabric_learning").fold_buffer_cooling
    return str(f(0.5, float("nan"), 40.0, 1.0, (0.1, 5.0), 20.0, longest_h=4.0))
def preset(): return bool(mod("config_flow")._building_preset_warning(NS(config=NS(language="en")), {}))
ROWS = {"heat_curve.py:406": heat_curve, "dhw_learning.py:140": settle, "hybrid_source.py:321": replay,
        "external_heat.py:375": rate, "fabric_learning.py:261": cooling, "config_flow.py:973": preset}
KIND = {"hybrid_source.py:321": "CLAMP_DROP", "external_heat.py:375": "GUARD_OFF"}
import mutation_table as mt
from pathlib import Path
sites = {}
for m in mt.inventory([Path(PK + k.split(":")[0]).resolve() for k in ROWS]):
    k = f"{m['file'].split('/')[-1]}:{m['line']}"
    if k in ROWS and m["kind"] == KIND.get(k, m["kind"]): sites[k] = m
def codes(co, out):
    for c in co.co_consts:
        if isinstance(c, types.CodeType): out[(c.co_qualname, c.co_firstlineno)] = c; codes(c, out)
    return out
def swapped(m, mutate, call):
    full = os.path.realpath(m["file"]); L = open(full).read().splitlines(); assert L[m["line"] - 1] == m["old"]
    if mutate: L[m["line"] - 1] = m["new"]
    new = codes(compile("\n".join(L) + "\n", full, "exec", dont_inherit=True), {}); import gc; undo = []
    for f in gc.get_objects():
        if type(f) is types.FunctionType and os.path.realpath(f.__code__.co_filename) == full:
            c = new.get((f.__code__.co_qualname, f.__code__.co_firstlineno))
            if c is not None and c.co_freevars == f.__code__.co_freevars: undo.append((f, f.__code__)); f.__code__ = c
    try: return call()
    except Exception as e: return f"{type(e).__name__}: {e}"
    finally:
        for f, c in undo: f.__code__ = c
want = sys.argv[1:] or list(ROWS); d = n = 0
for k in want:
    a = ROWS[k](); z = swapped(sites[k], False, ROWS[k]); b = swapped(sites[k], True, ROWS[k])
    d += repr(a) != repr(b); n += repr(a) != repr(z); print(f"{k} shipped={a!r} mutant={b!r}")
print(f"RESULT differing={d} sites\nRESULT null_differing={n} sites\nRESULT load1={os.getloadavg()[0]:.2f}")
