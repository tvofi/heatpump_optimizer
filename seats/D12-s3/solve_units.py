#!/usr/bin/env python3
"""Counted work (work.Work units) of the first full solve of a house, and whether a shortened plan is refused it (D12.M3).

Metric: units one full solve spends (contention-immune), the CPU seconds per unit, and work.refusal's reason.
A house whose units x seconds-per-unit pass work.DEADLINE_S and whose reason is not "" never publishes a plan.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3/solve_units.py HOUSE [key=json ...]
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Hooks work:begin and work:refusal. CPU figures provisional: true.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import json, sys, threading, time
sys.path[:0] = ["dev/audit/rounds/round13/D12/s3"]
import cycle_houses as ch
from heatpump_optimizer import work
H = ch.load_houses(); h = int(sys.argv[1]); cfg = dict(H["configs"][h])
for a in sys.argv[2:]:
    k, v = a.split("=", 1); v = json.loads(v)
    cfg.pop(k, None) if v is None else cfg.__setitem__(k, v)
real_begin, real_refusal, seen = work.begin, work.refusal, {}
def begin(b):
    seen["m"] = real_begin(b); seen["t"] = time.process_time(); return seen["m"]
work.begin = begin
def report(tag):
    m, t = seen["m"], time.process_time() - seen["t"]
    print(f"{tag} units={m.spent:.0f} cpu={t:.0f}s us_per_unit={1e6*t/max(m.spent,1):.1f}", flush=True)
def beat():
    while not seen.get("done"):
        time.sleep(30)
        if "m" in seen and not seen.get("done"): report("running")
threading.Thread(target=beat, daemon=True).start()
async def one(_h, o, i, *a, **k):
    p = o.model.params
    print("refusal:", repr(real_refusal(p, o.config, i, 30.0)), "steps", len(i.forecast.prices), "zones", p.several_zones, "store", p.buffer_is_store, flush=True)
    r = ch.optimize_in_process(o, i); seen["done"] = True; report("FINISHED " + r.status)
    print(f"RESULT solve_units_house_{h}={seen['m'].spent:.0f} count", flush=True)
    return r
ch.solve = one
print(ch.run_house(cfg, H["rows"][h], 1, extras=False)[0])
