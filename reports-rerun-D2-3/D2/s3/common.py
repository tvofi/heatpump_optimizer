"""Shared capture for the D2-s3 round 13 harnesses: no RESULT of its own.

Runs tests/golden.py:capture on a scenario with production's optimize,
_solve_objectives, _settle_horizon and _terminal_row_cost wrapped (called
through, never replaced), so every number is read off the program's own solve.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time, logging
sys.path[:0] = ["tests", "custom_components", "tests/hastub"]
import numpy as np
logging.disable(logging.CRITICAL)
import golden as G
from heatpump_optimizer import optimizer as O

_T0 = (time.process_time(), time.thread_time())


def footer():
    p, t = time.process_time() - _T0[0], time.thread_time() - _T0[1]
    swap = next((int(l.split()[1]) for l in open("/proc/vmstat") if l.startswith("pswpin ")), 0)
    print(f"RESULT thread_factor={p / max(t, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={swap} pages")


class Rec:
    """What one golden scenario's solve used and returned."""

    def __init__(self):
        self.calls, self.ends, self.opt, self.inputs, self.result = [], [], None, None, None


def solve(opt, inputs):
    """(Rec) of one production optimize call."""
    rec = Rec()
    C = O.HeatPumpOptimizer
    so, sh = C._solve_objectives, C._settle_horizon

    def _so(self, h):
        out = so(self, h)
        rec.calls.append((h, out))
        return out

    def _sh(self, h, weather, targets, base_end, opt_end, *a, **k):
        rec.ends.append((h, base_end, opt_end))
        return sh(self, h, weather, targets, base_end, opt_end, *a, **k)

    C._solve_objectives, C._settle_horizon = _so, _sh
    try:
        rec.result = opt.optimize(inputs=inputs)
    finally:
        C._solve_objectives, C._settle_horizon = so, sh
    rec.opt, rec.inputs = opt, inputs
    return rec


def golden_rec(name):
    """The scenario exactly as tests/golden.py:capture solves it."""
    box = []
    C = O.HeatPumpOptimizer
    orig = C.optimize

    def grab(self, *, inputs):
        C.optimize = orig
        box.append(solve(self, inputs))
        return box[0].result

    C.optimize = grab
    try:
        G.capture(name, G.SCENARIOS[name])
    finally:
        C.optimize = orig
    return box[0]


def adopted(rec):
    """(h, objectives, end state) of the solve whose objective_value the result carries."""
    r = rec.result
    p = np.array(r.power_schedule)
    d = np.array(r.dhw_power_schedule) if r.dhw_power_schedule else None
    best = None
    for (h, objs), (h2, _, end) in zip(rec.calls, rec.ends):
        assert h is h2
        v = float(objs[1](p, d, rec.opt._space_avail) if d is not None else objs[1](p))
        gap = abs(v - r.objective_value)
        if best is None or gap < best[0]:
            best = (gap, h, objs, end, v)
    return best


def shard(names):
    """``--shard i/n`` of names, so a run splits over cores."""
    a = sys.argv
    if "--only" in a:
        return [a[a.index("--only") + 1]]
    if "--shard" in a:
        i, n = map(int, a[a.index("--shard") + 1].split("/"))
        return names[i::n]
    return names
