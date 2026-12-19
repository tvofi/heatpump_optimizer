"""Verifier B (D9 lens 2), finding D9-k3-2: loop-side package calls per cycle, my own counter.
Run from the worktree root:  PYTHONPATH=tests/hastub python3 calls.py [LABEL...]
Metric (mine): sys.monitoring PY_START events (tool id 4, independent of sys.setprofile) whose code object
lives in any custom_components/heatpump_optimizer/*.py file, counted only while
HeatPumpOptimizerCoordinator._async_update_data is awaiting and cycle_lane._C['in_solve'] is False;
max over the 4 measured cycles (cycle_lane's own aggregation), per file. Alongside: cycle_lane's own
loop_calls from the same counting pass (its sys.setprofile coordinator.py counter).
"""
import os, sys, collections
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
argv = sys.argv; sys.argv = [argv[0]]
sys.path.insert(0, "tests"); sys.path.insert(0, "custom_components")
import cycle_lane as cl
sys.argv = argv
from heatpump_optimizer import coordinator as cm

PKG = os.path.dirname(os.path.abspath(cm.__file__)) + os.sep
labels = argv[1:] or cl.LABELS
mon = sys.monitoring
TOOL = 4
mon.use_tool_id(TOOL, "verifierB")
state = {"on": False}
cyc = collections.Counter()
def on_start(code, offset):
    if state["on"] and not cl._C["in_solve"]:
        fn = code.co_filename
        if fn.startswith(PKG):
            cyc[os.path.basename(fn)] += 1
mon.register_callback(TOOL, mon.events.PY_START, on_start)
mon.set_events(TOOL, mon.events.PY_START)

C = cm.HeatPumpOptimizerCoordinator
orig = C._async_update_data
per_cycle = []
async def wrapped(self, *a, **k):
    cyc.clear(); state["on"] = True
    try:
        return await orig(self, *a, **k)
    finally:
        state["on"] = False
        per_cycle.append(collections.Counter(cyc))
C._async_update_data = wrapped

with cl.instrument("clean"):
    for lab in labels:
        per_cycle.clear()
        cl._C["record"], cl._C["replay"] = [], None
        r = cl.measure(lab, False)
        meas = per_cycle[cl.WARMUP:]
        tot = max(sum(c.values()) for c in meas)
        best = max(meas, key=lambda c: sum(c.values()))
        coord = best.get("coordinator.py", 0)
        top = ", ".join(f"{f}:{n}" for f, n in best.most_common(7))
        print(f"RESULT {lab} lane_loop_calls={r['loop_calls']} mine_pkg_calls={tot} "
              f"mine_coordinator.py={coord} share_coord={coord / tot:.3f} const.py={best.get('const.py', 0)} "
              f"drift.py={best.get('drift.py', 0)} top: {top}", flush=True)
mon.set_events(TOOL, 0); mon.free_tool_id(TOOL)
