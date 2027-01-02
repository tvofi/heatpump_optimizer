"""P22: a snapshot put back after the echo watch has found what it found. Real coordinator, real store document, real restore.
(A) a pump that draws the power it is asked for: the snapshot is from the walk (scale half way up); who mends the scale afterwards?
(B) a pump that delivers the heat (true scale 0.8 or 1.2): the snapshot holds another scale; does the learner come back?
(C) the same power-led pump when the entry is reloaded with a corrected nominal COP after the finding.
args: <gain of the power-led pump> <days after> [seeds]"""
import sys
GAIN, DAYS, SEEDS = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 1
sys.argv = ["m6.py", "maximum", "0.8", "0", "0", "0"]
import m6
from real_house import RealHouse
import heatpump_optimizer as pkg

name = pkg.__file__.split("/")[-4]
import numpy as np
from datetime import datetime, timedelta, timezone
T0 = datetime(2027, 1, 5, tzinfo=timezone.utc)


class Drive:
    def __init__(self, seed, **config):
        self.h, self.i, self.rng = RealHouse(seed, **config), 0, np.random.default_rng(seed + 50)

    def run(self, intervals, drawn):
        for _ in range(intervals):
            ask = float(self.rng.uniform(0.9, 2.2))
            self.h.cycle(T0 + timedelta(days=self.i // 30, minutes=30 * (self.i % 30)), ask, drawn(ask, self.h.scale))
            self.i += 1

    def watch(self):
        e = getattr(self.h.cop, "echo", None)
        return "" if e is None else f"; watch: echo {None if e.echo is None else round(e.echo, 3)}, reseeded {e.reseeded}"


power = lambda ask, scale: ask * GAIN
for seed in range(1, SEEDS + 1):
    d = Drive(seed)
    taken, found = [], None
    for day in range(60):
        d.run(30, power)
        if day % 7 == 6:
            taken.append((day + 1, round(d.h.scale, 3), d.h.L.payload()))
        echo = getattr(d.h.cop, "echo", None)
        if found is None and echo is not None and echo.echo is not None:
            found = day + 1
        if found is not None and day + 1 >= found + 2:
            break
    best = max(taken, key=lambda t: abs(t[1] - 1.0))
    before = round(d.h.scale, 3)
    d.h.L.restore(best[2])
    path = [round(d.h.scale, 3)]
    for _ in range(DAYS // 5):
        d.run(150, power)
        path.append(round(d.h.scale, 3))
    print(name, f"(A) power-led {GAIN}, seed {seed}: the watch found it on day {found}, scale {before}; the weekly snapshot of day {best[0]} (scale {best[1]}) put back: each 5 days {path}; folds {d.h.folds}, refusals {d.h.why}{d.watch()}", flush=True)
for true in (0.8, 1.2):
    d = Drive(3)
    led = lambda ask, scale: ask * scale / true
    d.run(900, led)
    doc = d.h.L.payload()
    learned = round(d.h.scale, 3)
    for other in (1.0, 1.4, 0.6):
        d.h.L.restore({**doc, "cop_scale": other})
        path = [round(d.h.scale, 3)]
        for _ in range(4):
            d.run(150, led)
            path.append(round(d.h.scale, 3))
        print(name, f"(B) heat-led, true {true}, learned {learned}: a snapshot with {other} put back: each 5 days {path}{d.watch()}", flush=True)
