"""Property grid over pump_schedule.tank_stop on main. Run: PYTHONPATH=tests/hastub:custom_components python3 stop_grid.py"""
import itertools, math, random, sys
from datetime import datetime, timedelta, timezone
sys.path[:0] = ["tests/hastub", "custom_components", "tests"]
from heatpump_optimizer import pump_schedule as ps
T0 = datetime(2026, 12, 30, tzinfo=timezone.utc)
def house(temps, floor=20.0, target=21.0, top=23.0, out=5.0, fired=-math.inf, allowed=True, ceil=70.0):
    return ps.TankHouse(allowed, [(t, floor) for t in temps], top, target, out, fired, ceil)
bad = {}
def note(k, v): bad.setdefault(k, []).append(v)
rnd = random.Random(1); n = 0
for run in range(400):
    was, now, last, stood = ps.TankStop(), T0, None, None
    a, b = rnd.uniform(19, 24), rnd.uniform(19, 24)
    step = rnd.choice([1, 5, 15, 30])
    longest = 0.0
    for i in range(int(72 * 60 / step)):
        n += 1; now += timedelta(minutes=step)
        a += rnd.gauss(0, .05 * step ** .5); b += rnd.gauss(0, .05 * step ** .5)
        out = rnd.choice([5.0] * 60 + [-1.0, None]); fired = rnd.choice([-math.inf] * 60 + [66.9, 67.1, None])
        h = house([a, b], out=out, fired=fired)
        new = ps.tank_stop(h, was, now)
        if new.holds:
            if out is None or out < 0 or fired is None or fired > 67: note("holds against an end-at-once reason", (out, fired))
            if min(a, b) < 20.3: note("holds near the floor", (a, b))
            if not was.holds and not was.exercising and max(a, b) < 23.0: note("begins under the top", (a, b))
            if min(a, b) <= 21.0 and (was.since is None or (now - was.since) > timedelta(minutes=30)) : note("holds past the target and the wait", (a, b))
            stood = stood or now; longest = max(longest, (now - stood).total_seconds() / 3600)
        else: stood = None
        was = new
    if longest > 24.0 + step / 60: note("stands over 24 h", longest)
print("steps", n, "faults", {k: (len(v), v[:2]) for k, v in bad.items()} or "none")
# the longest stand and its exercise with warm rooms, by cycle length
for step in (1, 5, 15, 30, 60):
    was, now, ons = ps.TankStop(), T0, 0
    for i in range(int(96 * 60 / step)):
        now += timedelta(minutes=step); was = ps.tank_stop(house([23.5]), was, now); ons += not was.holds
    print(f"cycle {step} min: pump free {ons * step} min of 96 h")
