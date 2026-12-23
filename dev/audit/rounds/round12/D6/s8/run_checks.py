#!/usr/bin/env python3
"""Execute the sv.json claim checks of checks/part<N>.py and print each verdict.

Metric: a check is a zero-argument callable that evaluates production code and returns True (the Swedish sentence holds) or False.
Run from the export root: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s8/run_checks.py [N ...]
Prints `<part> <hash> true|false|error|unverifiable|no-claim <note>` and RESULT lines. Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce; linux x86_64, 4 cores.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import collections, importlib.util, logging, sys, time
logging.disable(logging.CRITICAL)
from pathlib import Path
HERE = Path(__file__).parent
sys.path[:0] = [p for p in ("tests/hastub", "tests", "custom_components", ".") if p not in sys.path]

def run(n):
    """hash -> (verdict, note) for one part file."""
    spec = importlib.util.spec_from_file_location(f"part{n}", HERE / "checks" / f"part{n}.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    out = {}
    for h, (fn, note) in m.CHECKS.items():
        try:
            r = fn()
            out[h] = ("true" if r is True else "false" if r is False else "error", note if isinstance(r, bool) else f"returned {r!r}")
        except Exception as e:  # noqa: BLE001 -- a check that cannot run is no verdict
            out[h] = ("error", f"{type(e).__name__}: {e}"[:200])
    for h, why in m.UNVERIFIABLE.items():
        out.setdefault(h, ("unverifiable", why))
    for h, why in m.NO_CLAIM.items():
        out.setdefault(h, ("no-claim", why))
    return out

if __name__ == "__main__":
    t = time.time(); c = collections.Counter()
    parts = sys.argv[1:] or [p.stem[4:] for p in sorted((HERE / "checks").glob("part*.py"))]
    for n in parts:
        for h, (v, note) in run(n).items():
            c[v] += 1; print(n, h, v, note, sep="\t")
    for k, v in sorted(c.items()):
        print(f"RESULT {k}={v} count")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
