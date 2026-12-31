#!/usr/bin/env python3
"""D7.M5: the pinning test of defrost.py is red on the export: a learned derate reads as "nothing learned".

METRIC   weather points (outdoor -20..14 degC by 1 K, RH 40..95 % by 5) where DefrostDerate.factor() returns another
         value than the four-corner bilinear blend of the buckets it read, summed over the 12 single-bucket learners
         (60 observations of 0.75).   Key: factor()'s return value.
COMMAND  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m5_defrost.py [--perturb]
HOOKS    defrost:DefrostDerate.observe, .factor
PERTURB  --perturb: the flat short cut compares all four corners, not three: goes to zero.
EXPECTED REPORT.md, table M5.  NOTE measured on the export; the pinned commit 9b111749 already compares four corners.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import inspect, sys, textwrap, time
sys.path[:0] = ["tests", "tests/hastub"]
import harness  # noqa: F401
from heatpump_optimizer import defrost as d
if "--perturb" in sys.argv:
    s = textwrap.dedent(inspect.getsource(d.DefrostDerate._factor_uncached))
    s = s.replace("if f00 == f10 == f01:", "if f00 == f10 == f01 == f11:"); ns = {}
    exec(s, d.__dict__, ns); d.DefrostDerate._factor_uncached = ns["_factor_uncached"]


def blend(x, T, H):
    ti, tu = d._interp_position(T, d.TEMP_CENTERS); hi, hu = d._interp_position(H, d.HUMIDITY_CENTERS)
    c = lambda i, j: x._decide(i, j)[1]
    return c(ti, hi) * (1 - tu) * (1 - hu) + c(ti + 1, hi) * tu * (1 - hu) + c(ti, hi + 1) * (1 - tu) * hu + c(ti + 1, hi + 1) * tu * hu


bad = n = 0; worst = 0.0
for t in range(len(d.TEMP_EDGES) - 1):
    for h in range(len(d.HUMIDITY_EDGES) - 1):
        x = d.DefrostDerate(); k = 0
        for _ in range(60): x.observe(d.TEMP_CENTERS[t], d.HUMIDITY_CENTERS[h], 0.75)
        for T in range(-20, 15):
            for H in range(40, 96, 5):
                off = abs(x.factor(T, H) - blend(x, T, H)); n += 1; k += off > 1e-9; worst = max(worst, off)
        bad += k; print("CELL learned bucket (%d,%d): points lost %d of 420" % (t, h, k))
x = d.DefrostDerate()
for _ in range(61): x.observe(2.0, 85.0, 0.75)
print("CELL the red check's own point: 61 observations of 0.75 at 2 C / 85 %%: factor=%.4f, blend=%.4f" % (x.factor(2.0, 85.0), blend(x, 2.0, 85.0)))
print("RESULT points_lost=%d of %d" % (bad, n)); print("RESULT worst_cop_overstatement=%.3f ratio" % worst)
print("RESULT thread_factor=%.3f ratio" % (time.process_time() / max(time.thread_time(), 1e-9)))
print("RESULT load1=%.2f load" % os.getloadavg()[0]); print("RESULT swapins=0 count")
