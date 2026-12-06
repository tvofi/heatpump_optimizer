#!/usr/bin/env python3
"""V2 (verifier RV-D14) for D14-s3-03 -- independent of the finder's p10_routes.py.

Metric: over the owner fixture (tests/replay/owner-2026-10-30-away.json, window cut to
HOURS h, 30-min steps) replayed by tests/replay.py:run_fixture, the ThermalModel
.simulate_step calls made under HeatPumpOptimizer.reference_day calls whose Python stack
holds no process_worker.run_worker frame (count, "on-loop reference-day kernels");
also the number of reference_day calls by route (witness the seam is reached).
Key: the call STACK (is the reference day inside the worker's run loop?), not the
thread-local route flags the finder's harness and tests/replay.py use.
Command: PYTHONPATH=tests/hastub python3 $HOME/rv-D14/seat/v2_s3_03_refday_stack.py [--hours 1]
Expected: baseline 92d38ecb -> loop_refday_kernels > 0 (finder: 384 kernels at 1 h);
main c6e70c0b -> 0 with refday_calls_worker > 0. Tolerance: exact (counts).
Machine: cloud probe container, linux.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import contextlib, io, json, sys, tempfile, threading, time
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path.cwd()
for _p in (ROOT / "tests" / "hastub", ROOT / "tests", ROOT / "custom_components",
           ROOT / "tools" / "replay"):
    sys.path.insert(0, str(_p))
HOURS = float(sys.argv[sys.argv.index("--hours") + 1]) if "--hours" in sys.argv else 1.0
c0, t0 = time.process_time(), time.thread_time()

import replay  # noqa: E402
from heatpump_optimizer import optimizer as om  # noqa: E402
from heatpump_optimizer import thermal_model as tm  # noqa: E402

tl = threading.local()
n = {"refday_loop": 0, "refday_worker": 0, "loop_kernels": 0, "all_kernels_in_refday": 0}


def in_worker(f):
    while f is not None:
        if f.f_code.co_name == "run_worker" and f.f_code.co_filename.endswith("process_worker.py"):
            return True
        f = f.f_back
    return False


real_ref = om.HeatPumpOptimizer.reference_day


def ref(self, *a, **k):
    worker = in_worker(sys._getframe(1))
    n["refday_worker" if worker else "refday_loop"] += 1
    prev = getattr(tl, "mode", None)
    tl.mode = "worker" if worker else "loop"
    try:
        return real_ref(self, *a, **k)
    finally:
        tl.mode = prev


real_step = tm.ThermalModel.simulate_step


def step(self, *a, **k):
    m = getattr(tl, "mode", None)
    if m is not None:
        n["all_kernels_in_refday"] += 1
        if m == "loop":
            n["loop_kernels"] += 1
    return real_step(self, *a, **k)


om.HeatPumpOptimizer.reference_day = ref
tm.ThermalModel.simulate_step = step

src = json.loads((ROOT / "tests" / "replay" / "owner-2026-10-30-away.json").read_text())
start = datetime.fromisoformat(src["window"]["start"])
src["window"]["end"] = (start + timedelta(hours=HOURS)).isoformat()
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "day.json"
    path.write_text(json.dumps(src))
    with contextlib.redirect_stdout(io.StringIO()):
        run = replay.run_fixture(path, 30)
print(f"RESULT cycles={run['cycles']} count")
print(f"RESULT refday_calls_loop={n['refday_loop']} count")
print(f"RESULT refday_calls_worker={n['refday_worker']} count")
print(f"RESULT loop_refday_kernels={n['loop_kernels']} count")
print(f"RESULT refday_kernels_all_routes={n['all_kernels_in_refday']} count")
pc, tc = time.process_time() - c0, time.thread_time() - t0
print(f"RESULT thread_factor={(pc / tc) if tc else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
try:
    sw = sum(int(l.split()[1]) for l in open("/proc/vmstat") if l.startswith("pswpin"))
except OSError:
    sw = -1
print(f"RESULT swapins={sw}")
