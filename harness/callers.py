"""callers.py <label>...: who asks for the batches of a solve, by rows and time."""
import sys, time, collections
labels = sys.argv[1:]; sys.argv = sys.argv[:1]
from heatpump_optimizer import thermal_model as tm
real = tm.ThermalModel.simulate_trajectory_batch; C = collections.defaultdict(lambda: [0, 0, 0.0])
def f(self, st, *a, **k): return go(self, st, *a, **k)
def go(self, *a, **k):
    t = time.thread_time(); r = real(self, *a, **k); t = time.thread_time() - t
    fr = sys._getframe(1); names = []
    while fr and len(names) < 5:
        n = fr.f_code.co_name
        if n not in ("go", "f", "simulate_trajectory_batch", "wrapped", "<lambda>", "simulate_trajectory", "_wrapped", "timed", "wrapper"): names.append(n)
        fr = fr.f_back
    e = C[(len(r["buffer"]) == 1, " < ".join(names))]; e[0] += 1; e[1] += len(r["buffer"]); e[2] += t; return r
tm.ThermalModel.simulate_trajectory_batch = go
import stress
for l in labels:
    c = dict(next(c for c in stress.sweep_combinations() if c["label"] == l)); c.pop("label"); stress.build_case(**c); C.clear(); stress.build_case(**c)
    print("==", l)
    for k, e in sorted(C.items(), key=lambda x: -x[1][2]): print(f"{e[0]:4d} calls {e[1]:6d} rows {1e3*e[2]:7.1f} ms  {'one row' if k[0] else 'batch'}  {k[1]}")
