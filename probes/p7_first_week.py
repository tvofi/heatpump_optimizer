#!/usr/bin/env python3
"""p7_first_week.py: a hot-water tank's standby rate in the first weeks after the update, and with a real day's draws.

House: 200 l, room 20 C, reheated to 55 C at 03:00 and 14:00, read every 30 minutes; the true standby is set per row.
  week    the store holds what main learned in the same home (main's own 60 days, draws included); days until the head's
          rate is inside 20 % of the truth, and where it stands after 1, 2 and 4 weeks. On the base tree: the same column.
  draws   60 days with showers and hand washing; learned over true.
  noise   the same without draws, reading noise of 0.05 and 0.1 C on fine probes.
"""
import math
import sys

import numpy as np
import p1_decay as p1
from types import SimpleNamespace as NS
from heatpump_optimizer import const as c, dhw_learning as dl

DAY = ((7.0, 4.0), (7.5, 0.8), (12.0, 0.5), (18.0, 0.8), (19.5, 0.5), (21.0, 3.0))   # (hour, K taken from the tank)


def run(true, step, *, start=None, draws=DAY, days=60, cadence=30, noise=0.0, seed=1, reheat=(3.0, 14.0)):
    rng = np.random.default_rng(seed)
    p = NS(dhw_cooling_rate=start or true, dhw_tank_volume=200.0, tank_room_temp=20.0)
    s = dl.StandbyCooling(lambda: p, lambda **k: None, p1.nosave)
    temp, prev, track = 55.0, None, []
    for i in range(int(days * 1440 / cadence)):
        h0, h1 = ((i - 1) * cadence / 60.0) % 24.0, (i * cadence / 60.0) % 24.0
        h1 = 24.0 if h1 == 0.0 else h1
        if i:
            temp = 20.0 + (temp - 20.0) * math.exp(-true / c.DHW_COOLING_REFERENCE_DELTA * cadence / 60.0)
        heated = False
        for hour, k in draws:
            if i and h0 < hour <= h1:
                temp -= k * float(rng.uniform(0.6, 1.4))
        for hour in reheat:
            if i and h0 < hour <= h1:
                temp, heated = 55.0, True
        read = p1.q(temp + (rng.normal(0, noise) if noise else 0.0), step)
        if prev is not None:
            if heated:
                if p1.HEAD:
                    s.decay.interrupt()
            else:
                p1.drive(s.async_learn(prev, read, cadence / 60.0))
        prev = read
        track.append(s.rate)
    return np.asarray(track) / true, s.samples


if __name__ == "__main__":
    per_day = 48
    print("tree", "head" if p1.HEAD else "base")
    if "week" in sys.argv:
        for true in (0.25, 0.4, 0.8):
            for step in (0.5, 1.0):
                # main's 60 days in this home, from its own default: read from the base tree's run of this same arm
                held = float(sys.argv[sys.argv.index("held") + 1]) if "held" in sys.argv else None
                track, n = run(true, step, start=(held * true if held else 0.5), days=60)
                inside = np.nonzero(np.abs(track - 1.0) > 0.2)[0]
                settled = 0.0 if inside.size == 0 else (inside[-1] + 1) / per_day
                print(f"true {true} step {step}: start {track[0]:.2f} x true; day 7 {track[7 * per_day]:.2f}, 14 {track[14 * per_day]:.2f}, "
                      f"28 {track[28 * per_day]:.2f}, 60 {track[-1]:.2f}; inside 20 % for good after {settled:.1f} days (n={n})")
    if "draws" in sys.argv:
        for true in (0.25, 0.4, 0.8):
            print(f"true {true}: " + "  ".join(
                f"step {step}: {np.mean(run(true, step)[0][30 * per_day:]):.2f} (no draws {np.mean(run(true, step, draws=())[0][30 * per_day:]):.2f})"
                for step in (0.0, 0.1, 0.25, 0.5, 1.0)))
    if "noise" in sys.argv:
        for true in (0.25, 0.8):
            for noise in (0.05, 0.1):
                print(f"true {true} noise {noise}: " + "  ".join(
                    f"step {step}: {np.mean([np.mean(run(true, step, draws=(), noise=noise, seed=s)[0][30 * per_day:]) for s in (1, 2, 3)]):.2f}"
                    for step in (0.0, 0.1, 0.25)))
