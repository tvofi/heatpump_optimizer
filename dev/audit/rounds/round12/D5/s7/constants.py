#!/usr/bin/env python3
"""Values that comment units of tests/features.py state for production constants, against production.

Metric: rows of constants.tsv (unit, text the unit must hold, expression over production modules) that fail:
        the unit no longer holds the text, or the expression, evaluated on the imported modules, is not true.
Run:    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s7/constants.py [--set module.NAME=value]
        --set edits one constant in memory: constants_false rises (e.g. --set const.DHW_COOLING_ALPHA_UP=0.03).
Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce. Expect constants_false=0. Counts only.
"""
import os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import importlib, math
from pathlib import Path
sys.path[:0] = ["tests", "custom_components", "tools/audit"]
import text_ledger  # noqa: E402
A = sys.argv[1:]
class Ns(dict):
    def __missing__(self, k):
        try: self[k] = importlib.import_module("heatpump_optimizer." + k)
        except ImportError: raise KeyError(k)
        return self[k]
ns = Ns(math=math, abs=abs, max=max, min=min, round=round, int=int, len=len, read=lambda p: Path(p).read_text())
ns["P"] = lambda **k: ns["thermal_model"].ThermalParameters(**k)
for i, a in enumerate(A):
    if a == "--set":
        n, v = A[i + 1].split("=", 1); m, c = n.rsplit(".", 1); setattr(ns[m], c, float(v))
units = {u: " ".join(t.replace("#", " ").split()) for u, _, _, t in text_ledger.units_of("tests/features.py", Path("tests/features.py").read_text(), "D5")}
bad = 0
rows = [l.split("\t") for l in (Path(__file__).parent / "constants.tsv").read_text().splitlines() if l and not l.startswith("##")]
for u, held, ex in rows:
    try: ok = held in units.get(u, "") and bool(eval(ex, {"__builtins__": {}}, ns))
    except Exception as e: ok = False; ex += f"  [{type(e).__name__}: {e}]"
    bad += not ok
    print(("true " if ok else "FALSE"), u, "|", held, "|", ex)
print(f"RESULT constants={len(rows)} count\nRESULT constants_false={bad} count\nRESULT load1={os.getloadavg()[0]:.2f} load")
