#!/usr/bin/env python3
"""D9 round 12 slice 2 -- which leaf container of the coordinator grows.

Metric: len() of every container reachable from the coordinator (path-keyed,
depth <= 6, heatpump_optimizer objects and dicts/lists/deques descended),
sampled after --warmup cycles and after --warmup+--measured cycles of
`HeatPumpOptimizerCoordinator._async_update_data` (driver: d9drive.py, clock
advancing 10 min/cycle). Prints each path whose length grew, with its maxlen.
Key: the live container lengths.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D9/retained_drill.py \
        [--warmup 200] [--measured 2000] [--config all_features]
Baseline 20d2f3a9e5.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d9drive  # noqa: E402

import argparse  # noqa: E402
import asyncio  # noqa: E402
from collections import deque  # noqa: E402


def walk(o, path, out, seen, depth=0):
    if id(o) in seen or depth > 6:
        return
    seen.add(id(o))
    if isinstance(o, (list, deque, dict, set)):
        out[path] = (len(o), getattr(o, "maxlen", None))
        it = o.items() if isinstance(o, dict) else enumerate(o) if not isinstance(o, set) else ()
        if isinstance(o, dict):
            for k, v in list(it)[:64]:
                walk(v, f"{path}[{k!r}]" if not isinstance(k, (int, float)) else f"{path}[#]", out, seen, depth + 1)
        elif not isinstance(o, set) and len(o):
            walk(o[-1] if not isinstance(o, deque) else o[-1], f"{path}[-1]", out, seen, depth + 1)
    elif type(o).__module__.startswith("heatpump_optimizer"):
        attrs = vars(o) if hasattr(o, "__dict__") else {a: getattr(o, a) for a in getattr(o, "__slots__", ()) if hasattr(o, a)}
        for k, v in attrs.items():
            walk(v, f"{path}.{k}", out, seen, depth + 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="all_features")
    ap.add_argument("--warmup", type=int, default=200)
    ap.add_argument("--measured", type=int, default=2000)
    a = ap.parse_args()
    d = d9drive.Drive(a.config, replay_after=6)
    snaps = []

    async def go():
        await d.start()
        for i in range(a.warmup + a.measured):
            await d.step_once()
            if i + 1 in (a.warmup, a.warmup + a.measured):
                out = {}
                for k, v in vars(d.coord).items():
                    if k in ("hass", "config_entry", "data"):
                        continue
                    walk(v, k, out, set())
                snaps.append(out)
    asyncio.run(go())
    d.close()
    s0, s1 = snaps
    for p in sorted(s1):
        n1, ml = s1[p]
        n0 = s0.get(p, (0, None))[0]
        if n1 > n0:
            print(f"RESULT grew {p} len {n0}->{n1} maxlen={ml} per_cycle={(n1 - n0) / a.measured:.4f}")
    d9drive.footer()


if __name__ == "__main__":
    main()
