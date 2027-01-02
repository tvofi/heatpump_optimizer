"""One BLAS thread over the continuation: given back after an error, and with two solves at once. The pace: old store, downgrade."""
import os, sys, threading, tempfile, subprocess
for n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.pop(n, None)
T = "./head"
sys.path[:0] = [T + "/tests/hastub", T + "/custom_components", T + "/tests"]
import numpy as np
import golden
from profiles import solve_inputs
from heatpump_optimizer import optimizer as O, work as W
hs = O._blas_threads._handles
for h in hs:
    h.set_threads(4)
read = lambda: [h.get_threads() for h in hs]
print("handles", len(hs), "at start", read())
V = {"mixing_valve_mode": "manual", "buffer_tank_volume": 750.0, "buffer_max_temperature": 70.0}


def solve(hours=6):
    b = golden.make(two_zone=True, dhw=False, config_overrides=V, state_overrides={"buffer_tank_temperature": 32.0}, hours=hours)
    return b["optimizer"], solve_inputs(initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"], wind_speeds=b["wind"],
                                        precipitation=b["rain"], solar_radiation=b["solar"], start_time=golden.START)


seen = []
real = O._lbfgsb_run
def spy(*a, **k):
    seen.append(tuple(read()))
    return real(*a, **k)
O._lbfgsb_run = spy
o, i = solve()
one = o.optimize(inputs=i)
print("inside the descents", set(seen), "after", read())
O._lbfgsb_run = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("planted"))
o, i = solve()
try:
    o.optimize(inputs=i)
    print("planted error swallowed")
except Exception as e:
    print("planted error raised:", repr(e))
print("after the error", read(), "corner", o._breach_width_k, "threads alive", threading.active_count())
# KeyboardInterrupt in one start
def stop(*a, **k):
    raise KeyboardInterrupt
O._lbfgsb_run = stop
o, i = solve()
try:
    o.optimize(inputs=i)
except BaseException as e:
    print("interrupt:", type(e).__name__)
print("after the interrupt", read(), "corner", o._breach_width_k, "threads alive", threading.active_count())
O._lbfgsb_run = real
res = {}
def run(k):
    o, i = solve(6 if k % 2 else 12)
    res[k] = o.optimize(inputs=i)
for rnd in range(3):
    ts = [threading.Thread(target=run, args=(k,)) for k in range(4)]
    [t.start() for t in ts]; [t.join() for t in ts]
    print("four solves at once: after", read(), "same plan as alone", [np.array_equal(res[k].power_schedule, one.power_schedule) for k in (1, 3)])

print("--- pace")
old = {"need": 600000.0, "speed": 200.0, "kills": 4, "row": 0, "waited": 3}
print("old store:", W.stored_pace(old), "budget", W.budget(W.stored_pace(old), 15.0, ""))
for bad in ({}, None, [], {"short_speed": None, "speed": 5.0, "kills": 7}, {"short_speed": "x"}, {"short_speed": float("nan"), "speed": 3.0, "need": 1.0, "kills": 2}, {**old, "speed": "x"}, {**old, "kills": -2}):
    try:
        p = W.stored_pace(bad)
        print(bad, "->", tuple(p), W.budget(p, 15.0, ""))
    except Exception as e:
        print(bad, "RAISED", repr(e))
p = W.stored_pace(old)
print("round trip is not taken for an old one:", W.stored_pace(p._replace(kills=3)._asdict()).kills)
n = 0
while W.budget(p, 15.0, "") is not None:
    p = W.after_solve(p, 100.0, 1000.0, 10.0); n += 1
print("old store, slow machine: shortened plans before the first full try", n)
