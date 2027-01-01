"""The way to the worker and back, without the solve: way.py <letters>. REPO is the solve-inputs head.

Pi seconds: this machine's time by reference_solve's, times 0.115 s. Medians of five.
  build: readings, hubs and arrays of one ask, on the event loop
  cold : a job that does nothing, its worker started for it. This is what stopping a running solve costs the next ask
  warm : the same job with the worker up
  send : the whole question of this house to a warm worker and its plan back, no solve
"""
import os
import statistics as st
import sys
import time

sys.path.insert(0, os.environ["STUDY"])
from wlib import *
import stress_ref
from heatpump_optimizer import whatif
from heatpump_optimizer.optimizer import optimize_in_process
from saved import inline, ready


def pi(fn, n=5):
    got = []
    for _ in range(n):
        ref = st.median(stress_ref.reference() for _ in range(3))
        t = time.perf_counter()
        fn()
        got.append((time.perf_counter() - t) * 1e3 / ref * 0.115)
    return round(st.median(got), 3)


def nothing():
    cm._run_in_process(whatif.can_bind, ({}, 1.0))


def cold():
    cm._shutdown_process_pool()
    nothing()


for letter in sys.argv[1]:
    h = next(x for x in HOUSES if x.startswith(letter))
    coord = coordinator(h)
    with inline():
        asyncio.run(ready(coord, "plain"))
    from homeassistant.util import dt as du

    def build():
        now = du.now()
        hz = coord._forecast_arrays(now)
        c, p, s = coord._solve_hubs(len(hz.prices))
        snap = cm._capture_whatif(coord, hz, p)
        return coord._whatif_solve({}, c, p, s, hz, cm.plan_step_start(now), False, snap)

    o, i, _ = build()
    plan = coord._optimization_result
    nothing()
    print(h, "build", pi(build), "cold", pi(cold, 3), "warm", pi(nothing),
          "send", pi(lambda: cm._run_in_process(whatif.can_bind, ({"q": (o, i), "a": plan}, 1.0))), "bytes", len(pickle.dumps((o, i))), len(pickle.dumps(plan)), flush=True)
cm._shutdown_process_pool()
