"""Verifier B (D9 lens 2), finding D9-k3-1: the real retained slope of a coordinator cycle.
Run from the worktree root:  PYTHONPATH=tests/hastub python3 slope.py LABEL WARM N LEAKS...
Metric (mine): least-squares slope, bytes/cycle, of tracemalloc current (after gc.collect()) over N cycles
that follow WARM untraced-then-traced warm-up cycles of one coordinator; solves replayed cyclically from a
real counting cycle (same mechanism as cycle_lane's memory pass, but unbounded). LEAK = bytes of a
bytearray appended per _build_data_dict call to a module list (0 = null control).
Also prints cycle_lane's own estimator (mean of 3 consecutive diffs after 1 warm-up) on the first 5 traced
cycles of a fresh coordinator, for each leak, so both definitions are side by side.
"""
import os, sys, gc, json, asyncio, tracemalloc, statistics
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
argv = sys.argv; sys.argv = [argv[0]]
sys.path.insert(0, "tests"); sys.path.insert(0, "custom_components")
import cycle_lane as cl
sys.argv = argv
from heatpump_optimizer import coordinator as cm
from homeassistant.util import dt as dt_util

label = argv[1]; WARM = int(argv[2]); N = int(argv[3]); leaks = [int(x) for x in argv[4:]] or [0]


class Cyc:
    def __init__(self, items): self.items, self.i = list(items), 0
    def pop(self, _=0):
        r = self.items[self.i % len(self.items)]; self.i += 1; return r


C = cm.HeatPumpOptimizerCoordinator
ob = C._build_data_dict
LEAK = []
cur = {"n": 0}
def build(self, *a, **k):
    d = ob(self, *a, **k)
    if cur["n"]:
        LEAK.append(bytearray(cur["n"]))
    return d
C._build_data_dict = build

# capture solves from cycle_lane's own counting pass (real solves)
with cl.instrument("clean"):
    cl._C["record"], cl._C["replay"] = [], None
    cl.measure(label, False)
    rec = list(cl._C["record"])
    per_cycle = len(rec) // (cl.WARMUP + cl.MEASURED)
    print(f"label {label} recorded solves {len(rec)} per_cycle {per_cycle}")


def run_cycles(leak, warm, n, est_lane=False):
    """Drive one coordinator for warm+n cycles; return list of traced-current after each traced cycle."""
    cur["n"] = 0; LEAK.clear(); gc.collect()
    cl._C["replay"] = Cyc(rec[:max(per_cycle, 1)])
    dt_util.freeze(cl.FROZEN_NOW)
    mem = []
    try:
        # reuse cycle_lane's _measure set-up by monkeypatching its loop count: copy of its coordinator build
        combo = next(c for c in cl.stress.sweep_combinations() if c["label"] == label)
        orig_wm = (cl.WARMUP, cl.MEASURED)
        if est_lane:
            cur["n"] = leak
            r = cl._measure(label, True)
            return r["retained_b_per_cycle"]
        # untraced warm-up cycles then traced: emulate via a patched _measure with custom counts
        cl.WARMUP, cl.MEASURED = 0, warm + n
        orig_tm_get = tracemalloc.get_traced_memory
        cnt = {"i": 0}
        def gtm():
            cnt["i"] += 1
            v = orig_tm_get()
            mem.append(v[0])
            if cnt["i"] == warm:
                cur["n"] = leak  # leak starts with the measured window's first cycle
            return v
        tracemalloc.get_traced_memory = gtm
        try:
            cl._measure(label, True)
        finally:
            tracemalloc.get_traced_memory = orig_tm_get
            cl.WARMUP, cl.MEASURED = orig_wm
    finally:
        dt_util.freeze(None)
        cl._C["replay"] = None
    return mem[warm:]


def slope(ys):
    xs = range(len(ys)); mx = (len(ys) - 1) / 2; my = sum(ys) / len(ys)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)


with cl.instrument("clean"):
    for leak in leaks:
        mem = run_cycles(leak, WARM, N)
        s = slope(mem)
        half = len(mem) // 2
        s1, s2 = slope(mem[:half]), slope(mem[half:])
        diffs = [b - a for a, b in zip(mem, mem[1:])]
        lane = run_cycles(leak, 0, 0, est_lane=True)
        print(f"RESULT {label} leak={leak} warm={WARM} n={N} slope_b_per_cycle={s:.1f} "
              f"slope_first_half={s1:.1f} slope_second_half={s2:.1f} slope_minus_leak={s - leak:.1f} "
              f"diff_sd={statistics.pstdev(diffs):.0f} lane_estimator={lane}", flush=True)
