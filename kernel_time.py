"""CPU time per step and per batch of 12 schedules x 48 steps: three standing workers on one core take short turns.

Workers: base, head, a second base. Command: python3 kernel_time.py <core> <pairs> <base tree> <head tree>"""
import json
import os
import statistics as st
import subprocess
import sys
import time
from pathlib import Path



def worker(hd):  # the folder of r13_step_kernel_equal.py
    for n in ("OMP", "OPENBLAS", "MKL"):
        os.environ[n + "_NUM_THREADS"] = "1"
    sys.path.insert(0, hd)
    import numpy as np
    import r13_step_kernel_equal as h
    rows = h.houses()
    sys.path[:0] = [str(Path.cwd() / p) for p in ("tests/hastub", "tests", "custom_components")]
    from heatpump_optimizer import valve_store as vs
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalState, WeatherSeries
    jobs = {}
    for name, ev, cfg in rows:
        if name not in h.TIMED:
            continue
        m = ThermalModel(h.built(cfg, ev, 0.0))
        for cap in (None, 1.0):
            if cap and "none" in name:
                continue
            lab = f"{name} {'capped' if cap else 'alone'}"

            def step(m=m, cap=cap):
                s, src = ThermalState(), vs.SourceStep(cap, None, 5.0) if cap else None
                for i in range(60):
                    s = m.simulate_step(s, 1.0 + i % 3, -3.0, 2.0, 0.0, 50.0, 0.25, source=src)

            power = np.random.default_rng(1).uniform(0, 4, (12, 48))
            w = WeatherSeries(outdoor_temps=np.full(48, -3.0), **({"second_source": vs.SecondSource(capacity_kw=np.full(48, 1.0), design_spread_k=5.0)} if cap else {}))

            def batch(m=m, w=w, power=power):
                m.simulate_trajectory_batch(ThermalState(), power, w, dt_hours=0.25)

            jobs["step  " + lab], jobs["batch " + lab] = step, batch
    for f in jobs.values():
        f()
        f()
    print(json.dumps(list(jobs)), flush=True)
    for line in sys.stdin:
        f = jobs[line.strip()]
        t = time.process_time()
        f()
        print(time.process_time() - t, flush=True)


if len(sys.argv) < 3:
    worker(sys.argv[1])
    raise SystemExit
core, pairs, base, head = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
W = [subprocess.Popen(["taskset", "-c", core, sys.executable, str(Path(__file__).resolve()), head + "/dev/audit/harnesses"],
                      cwd=t, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) for t in (base, head, base)]
names = [json.loads(w.stdout.readline()) for w in W][0]


def ask(w, n):
    w.stdin.write(n + "\n")
    w.stdin.flush()
    return float(w.stdout.readline())


for n in names:
    hb, bb, base = [], [], []
    for k in range(pairs):
        order = [0, 1, 2] if k % 2 else [2, 1, 0]
        t = dict((i, ask(W[i], n)) for i in order)
        hb.append(t[1] / ((t[0] + t[2]) / 2))
        bb.append(t[2] / t[0])
        base.append(t[0])
    q = [st.quantiles(v, n=4) for v in (hb, bb)]
    print(f"{n:50s} head/base {q[0][1]:.3f} [{q[0][0]:.3f} to {q[0][2]:.3f}]  base/base {q[1][1]:.3f} [{q[1][0]:.3f} to {q[1][2]:.3f}]  base {st.median(base) * 1e3:.2f} ms", flush=True)
for w in W:
    w.stdin.close()
print("PINGDONE", pairs, "pairs")
