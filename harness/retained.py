#!/usr/bin/env python3
"""D9 round 12 slice 2 -- retained bytes per coordinator cycle.

Metric: deep sys.getsizeof (numpy: nbytes) of every coordinator collection
(`python3 tools/audit/enumerate.py d9-collections`) and of every other
container attribute of the coordinator, sampled after each cycle of
`HeatPumpOptimizerCoordinator._async_update_data`; slope = (size at end -
size after warm-up) / measured cycles, bytes per cycle. Plus tracemalloc
current (after gc.collect) slope over the measured window, and ru_maxrss.
Key: the bytes the live coordinator object graph holds, not any input.
Clock: frozen, advanced 10 min per cycle (the shortest accepted interval).
Solves: real for the first --real cycles, then the recorded results replayed
(retained bytes concern the coordinator, not the solver).

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D9/retained.py \
        [--config all_features] [--warmup 200] [--measured 200] [--arm clean|leak1k|trim]
Expected (baseline 20d2f3a9e5, linux container): see SUMMARY.md of r12pre/find/D9-k2.
Arms: leak1k appends a 1 KiB bytes object per cycle to coordinator._immersion_events
(the slope of that collection and the total must rise by ~1 KiB/cycle).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d9drive  # noqa: E402  (thread pin first)

import argparse  # noqa: E402
import asyncio  # noqa: E402
import gc  # noqa: E402
import subprocess  # noqa: E402
import tracemalloc  # noqa: E402
from collections import deque  # noqa: E402

import numpy as np  # noqa: E402

from heatpump_optimizer import coordinator as cm  # noqa: E402

PRIM = (int, float, str, bytes, bool, type(None), complex)


def deep(o, seen, depth=0):
    i = id(o)
    if i in seen or depth > 40:
        return 0
    seen.add(i)
    if isinstance(o, np.ndarray):
        return sys.getsizeof(o) + (o.nbytes if o.base is None else 0)
    s = sys.getsizeof(o)
    if isinstance(o, PRIM):
        return s
    if isinstance(o, dict):
        for k, v in o.items():
            s += deep(k, seen, depth + 1) + deep(v, seen, depth + 1)
    elif isinstance(o, (list, tuple, set, frozenset, deque)):
        for v in o:
            s += deep(v, seen, depth + 1)
    elif hasattr(o, "__dict__") and type(o).__module__.startswith("heatpump_optimizer"):
        s += deep(vars(o), seen, depth + 1)
    elif hasattr(o, "__slots__") and type(o).__module__.startswith("heatpump_optimizer"):
        for a in o.__slots__:
            if hasattr(o, a):
                s += deep(getattr(o, a), seen, depth + 1)
    return s


def enumerated():
    out = subprocess.run([sys.executable, "tools/audit/enumerate.py", "d9-collections"],
                         capture_output=True, text=True, check=True).stdout.split("\n")
    return [l.split()[0].split(".", 1)[1] for l in out if l.strip()]


def snapshot(coord, names):
    """Per-attribute deep size. Shared objects are charged to the first
    attribute in sorted order (a fresh `seen` per attribute would double count)."""
    out = {}
    for n in sorted(vars(coord)):
        v = vars(coord)[n]
        if n in ("hass", "config_entry", "_listeners", "data", "logger"):
            continue
        if isinstance(v, (dict, list, set, deque, tuple)) or n in names or (
                hasattr(v, "__dict__") and type(v).__module__.startswith("heatpump_optimizer")):
            out[n] = deep(v, set())
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="all_features")
    ap.add_argument("--warmup", type=int, default=200)
    ap.add_argument("--measured", type=int, default=200)
    ap.add_argument("--real", type=int, default=6)
    ap.add_argument("--arm", default="clean", choices=("clean", "leak1k"))
    ap.add_argument("--top", type=int, default=15)
    ap.add_argument("--no-trace", action="store_true", help="deep sizes only (for real-solve runs)")
    a = ap.parse_args()
    names = enumerated()
    d = d9drive.Drive(a.config, replay_after=a.real)
    coord = d.coord
    if a.arm == "leak1k":
        orig = cm.HeatPumpOptimizerCoordinator._build_data_dict

        def build(self, *x, **k):
            self._immersion_events.append(bytes(1024))
            return orig(self, *x, **k)
        cm.HeatPumpOptimizerCoordinator._build_data_dict = build

    series = []
    mem = []

    async def go():
        await d.start()
        for i in range(a.warmup + a.measured):
            r = await d.step_once()
            del r
            if i + 1 == a.warmup:
                gc.collect()
                if not a.no_trace:
                    tracemalloc.start()
            if i + 1 >= a.warmup and ((i + 1 - a.warmup) % max(1, a.measured // 10) == 0
                                      or i + 1 == a.warmup + a.measured):
                gc.collect()
                series.append((i + 1, snapshot(coord, names)))
                mem.append((i + 1, tracemalloc.get_traced_memory()[0] if not a.no_trace else 0))
        if not a.no_trace:
            tracemalloc.stop()
    asyncio.run(go())
    d.close()
    (c0, s0), (c1, s1) = series[0], series[-1]
    n = c1 - c0
    print(f"# config={a.config} arm={a.arm} warmup={a.warmup} measured={n} step=10min")
    print(f"RESULT universe={len(names)} examined={sum(1 for x in names if x in s1)}")
    for x in names:
        if x not in s1:
            print(f"RESULT collection {x} NOT_BOUND")
            continue
        sl = (s1[x] - s0.get(x, 0)) / n
        print(f"RESULT collection {x} bytes_end={s1[x]} slope_b_per_cycle={sl:.1f}")
    others = sorted(((s1[k] - s0.get(k, 0)) / n, k) for k in s1 if k not in names)
    for sl, k in reversed(others[-a.top:]):
        print(f"RESULT other {k} bytes_end={s1[k]} slope_b_per_cycle={sl:.1f}")
    tot = (sum(s1.values()) - sum(s0.values())) / n
    print(f"RESULT coord_deep_slope_b_per_cycle={tot:.1f}")
    # mem[0] is taken the instant tracing starts: objects allocated before it
    # (the previous cycle's payload) are replaced by traced ones in the first
    # traced cycle, which reads as growth. The slope starts at mem[1].
    tm = (mem[-1][1] - mem[1][1]) / (mem[-1][0] - mem[1][0])
    print(f"RESULT tracemalloc_slope_b_per_cycle={tm:.1f}")
    print(f"RESULT tracemalloc_series={[m for _, m in mem]}")
    print(f"RESULT year_extrapolation_mib={tm * 52560 / 2**20:.2f} (B4 budget 10 MiB)")
    d9drive.footer()


if __name__ == "__main__":
    main()
