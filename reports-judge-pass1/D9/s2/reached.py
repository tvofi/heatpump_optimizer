#!/usr/bin/env python3
"""D9.M1 control for the features arm: the redispatched modules run in it, by calls of their own functions.

Metric: calls entered per module of the package while the features arm runs 48 cycles with state events
(retained.py --arm features --stress), from sys.setprofile; a module with 0 calls was not exercised.

    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/reached.py
    ... --arm synthetic   perturbation: the features unconfigured; power_guard's calls fall
Expected: every count above 0. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig
import argparse, asyncio, time
from collections import Counter

ap = argparse.ArgumentParser(); ap.add_argument("--arm", default="features"); a = ap.parse_args()


async def main():
    p0, th0 = time.process_time(), time.thread_time()
    r = rig.Rig(a.arm, stress=True)
    n = Counter()

    def prof(f, ev, arg):
        if ev == "call" and "heatpump_optimizer/" in f.f_code.co_filename and f.f_code.co_name[0] != "<":
            n[os.path.basename(f.f_code.co_filename)[:-3]] += 1
    sys.setprofile(prof)
    await r.setup()
    for _ in range(48):
        await r.cycle()
    sys.setprofile(None)
    for m in ("power_guard", "pump_schedule", "open_meteo", "notifier"):
        print(f"RESULT {a.arm}_calls[{m}]={n[m]} count")
    print(f"RESULT {a.arm}_modules_called={len(n)} count")
    print(f"RESULT {a.arm}_events_fired={r.fired} count; state events {r.events}; errors {len(r.errors)}")
    rig.epilogue(p0, th0)

asyncio.run(main())
