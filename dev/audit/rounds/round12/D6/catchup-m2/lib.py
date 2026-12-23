"""Shared check registry of the D6.M2 catch-up pass. A check binds quoted claim text to an executed production value."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
from pathlib import Path

ROOT = Path(__file__).resolve()
while not (ROOT / "custom_components/heatpump_optimizer/manifest.json").is_file():
    ROOT = ROOT.parent
for _p in ("custom_components", "tests", "tests/hastub", "tools/audit", "dev/audit/harnesses"):
    if str(ROOT / _p) not in sys.path:
        sys.path.insert(0, str(ROOT / _p))
CHECKS = []


def claim(file, quote, expect, symbol):
    """@claim(file, "verbatim words of the sentence", <value the sentence states>, "module:symbol driven")
    def f(): return <the value production delivers, by executing it>
    `quote` (whitespace-normalised) may be a list: every unit of `file` containing any of them is bound.
    Verdict true iff f() == expect. Never compute expect from production, never copy a comment."""
    quotes = [quote] if isinstance(quote, str) else list(quote)

    def deco(fn):
        CHECKS.append(dict(file=file, quotes=quotes, expect=expect, symbol=symbol, fn=fn, where=fn.__module__ + ":" + fn.__name__))
        return fn
    return deco
