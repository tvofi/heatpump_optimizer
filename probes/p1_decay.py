#!/usr/bin/env python3
"""p1_decay.py: the standby laws of one tree, through StandbyCooling (hot water) and the buffer fold.

arms: dhw  -- pure decay, no draw, fixed room, cadence x sensor step x true rate
      room -- buffer with a live room reading (daily swing), cadence x step
"""
import math
import os
import sys

for n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(n, "1")
from types import SimpleNamespace as NS

import numpy as np
from heatpump_optimizer import const as c
from heatpump_optimizer import dhw_learning as dl
from heatpump_optimizer import fabric_learning as fab

HEAD = hasattr(fab, "StandbyDecay")


def drive(coro):
    try:
        while True:
            coro.send(None)
    except StopIteration as e:
        return e.value


async def nosave():
    return None


def q(x, step):
    return round(x / step) * step if step else x


def dhw(true, cadence, step, *, jitter=3.0, days=60, seed=1, configured=None, draws=(), reheat=(3.0,), noise=0.0):
    rng = np.random.default_rng(seed)
    p = NS(dhw_cooling_rate=configured or true, dhw_tank_volume=200.0, tank_room_temp=20.0)
    s = dl.StandbyCooling(lambda: p, lambda **k: None, nosave)
    temp, prev, tail, n = 55.0, None, [], int(days * 24 * 60 / cadence)
    last_t = 0.0
    for i in range(n):
        now = i * cadence / 60.0 + (rng.uniform(-jitter, jitter) / 3600.0 if jitter else 0.0)
        dt = now - last_t if i else 0.0
        if i:
            temp = 20.0 + (temp - 20.0) * math.exp(-true / c.DHW_COOLING_REFERENCE_DELTA * dt)
        h0, h1, last_t = last_t % 24.0, now % 24.0, now
        heated = False
        for r in reheat:
            if i and h1 >= r > h0:
                temp, heated = 55.0, True
        for hour, k in draws:
            if i and h1 >= hour > h0:
                temp -= k
        read = q(temp + (rng.normal(0, noise) if noise else 0.0), step)
        if prev is not None:
            if heated:
                if HEAD:
                    s.decay.interrupt()
            else:
                drive(s.async_learn(prev, read, dt))
        prev = read
        if now > days * 12:
            tail.append(s.rate)
    return float(np.mean(tail)) / true, s.samples


def buf(true_k, cadence, step, *, swing=5.0, mean_room=5.0, days=60, seed=1, noise_room=0.0):
    vol = 300.0
    bounds, true = c.buffer_cooling_rate_bounds(vol), c.default_buffer_cooling_rate(vol) * true_k
    rng = np.random.default_rng(seed)
    rate, temp, prev, tail, used = true, 45.0, None, [], 0
    dec = fab.StandbyDecay(fab.BUFFER_COOLING_MIN_SAMPLE_HOURS, fab.BUFFER_COOLING_MIN_DELTA) if HEAD else None
    h = cadence / 60.0

    def room(t):
        return mean_room + swing * math.sin(2 * math.pi * (t - 9.0) / 24.0)

    for i in range(int(days * 24 / h)):
        now = i * h
        r = q(room(now) + (rng.normal(0, noise_room) if noise_room else 0.0), 0.1)
        heated = False
        if temp < 30.0:
            temp, heated = 45.0, True
        read = q(temp, step)
        if prev is not None:
            if heated:
                if HEAD:
                    dec.interrupt()
            else:
                got = (dec.fold(rate, prev, read, h, bounds, r) if HEAD
                       else fab.fold_buffer_cooling(rate, prev, read, h, bounds, r, longest_h=2.5))
                if got is not None:
                    rate = float(np.clip(got[1], *bounds))
                    used += 1
        prev = read
        if now > days * 12:
            tail.append(rate)
        # the plant: decay toward the moving room over the coming interval, in 1-minute steps
        k = true / c.DHW_COOLING_REFERENCE_DELTA
        for m in range(cadence):
            temp += -k * (temp - room(now + m / 60.0)) / 60.0
    return float(np.mean(tail)) / true, used


if __name__ == "__main__":
    print("tree", "head" if HEAD else "base", "default", getattr(c, "DEFAULT_DHW_COOLING_RATE", None))
    if "dhw" in sys.argv:
        for true in (0.2, 0.4, 0.8):
            for cad in (10, 15, 20, 30, 60):
                cells = [(st, *dhw(true, cad, st)) for st in (0.0, 0.1, 0.25, 0.5, 1.0)]
                print(f"dhw true={true} cad={cad:3d} ", "  ".join(f"step{st}: {r:.2f} (n={n})" for st, r, n in cells), flush=True)
    if "room" in sys.argv:
        print("bounds", c.buffer_cooling_rate_bounds(300.0), "true", c.default_buffer_cooling_rate(300.0))
        for swing, mean in ((0.0, 5.0), (1.0, 20.0), (3.0, 5.0), (5.0, 5.0), (8.0, 5.0)):
            for cad in (10, 30, 60):
                cells = [(st, *buf(1.0, cad, st, swing=swing, mean_room=mean)) for st in (0.0, 0.1, 0.5, 1.0)]
                print(f"buffer room={mean}+-{swing} cad={cad:3d} ", "  ".join(f"step{st}: {r:.2f} (n={n})" for st, r, n in cells), flush=True)
