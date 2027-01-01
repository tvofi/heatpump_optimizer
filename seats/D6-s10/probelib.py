"""Shared helper of the D6-s10 claim probes: one named check per stated fact, run against production.

A probe module calls ``check(unit_path, fact, fn, kind=...)``. ``fn`` returns True when production does
what the text says and False when it does not; an exception is an ERROR, never a pass. ``kind`` is
"drive" (calls production code) or "value" (reads a production constant/schema at run time).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
for _p in ("tests/hastub", "tools/audit", "tests", "."):
    if _p not in sys.path:
        sys.path.insert(0, _p)
CHECKS = []


def check(unit_path, fact, fn, kind="drive"):
    assert kind in ("drive", "value")
    CHECKS.append((unit_path, fact, kind, fn))
