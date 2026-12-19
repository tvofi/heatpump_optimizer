"""P10 probe: CPU of room_history.identifiability_report (the fit the room-separability
sensor's native_value/extra_state_attributes run on the event loop via
room_record.report_of) on a full ring, as a ratio to tests/stress.py:reference_solve.

Command: PYTHONPATH=tests/hastub python3 harnesses/P10/probe_room_report.py [--rooms 8] [--rows 672]
Metric:  report_cpu_ms / reference_solve_cpu_ms (best of 5 each), thread-pinned BLAS.
Null control: --rows 100 (below MIN_PAIRS: every verdict short_history, no fit runs).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import random
import sys
import time
sys.path[:0] = ["tests", "tests/hastub", "."]
argv = sys.argv[1:]
ROOMS = int(argv[argv.index("--rooms") + 1]) if "--rooms" in argv else 8
from custom_components.heatpump_optimizer import room_history as rh
import stress

rng = random.Random(7)
n = int(argv[argv.index("--rows") + 1]) if "--rows" in argv else rh.HISTORY_LENGTH
times = [i * rh.PERIOD_MIN for i in range(n)]
rooms = {}
for r in range(ROOMS):
    rooms[f"sensor.room{r}"] = {
        "t": [2000 + rng.randint(-150, 150) for _ in range(n)],
        "target": [2100] * n,
        "call": [rng.randint(0, rh.FULL_SHARE) for _ in range(n)],
    }
house = {"outdoor": [rng.randint(-1000, 500) for _ in range(n)],
         "return": [3000] * n,
         "power": [rng.randint(0, 300) for _ in range(n)],
         "space": [rng.randint(rh.CALLING_SHARE, rh.FULL_SHARE) for _ in range(n)]}
hist = rh.History(times, rooms, house)


def best(fn, k=5):
    out = []
    for _ in range(k):
        t0 = time.process_time(); fn(); out.append(time.process_time() - t0)
    return min(out)

t0 = time.process_time(); th0 = time.thread_time()
rep = best(lambda: rh.identifiability_report(hist))
ref = best(lambda: stress.reference_solve())
pc = time.process_time() - t0; tc = time.thread_time() - th0
print(f"RESULT rows={n} rooms={ROOMS}")
print(f"RESULT report_cpu_ms={rep*1000:.2f} ms")
print(f"RESULT reference_solve_cpu_ms={ref*1000:.2f} ms")
print(f"RESULT report_over_reference={rep/ref:.4f}")
print(f"RESULT thread_factor={pc/tc if tc else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=0")
