"""C10's evidence E3 on a room that has a plain thermometer and a valve without thermostat, by the tree's own functions. Run from the tree's root."""
import os, sys, datetime as dt
ROOT = os.getcwd(); sys.path[:0] = [ROOT, os.path.join(ROOT, "tests"), os.path.join(ROOT, "tests", "hastub")]
import numpy as np
from custom_components.heatpump_optimizer import room_history as rh
import inspect
src = inspect.getsource(rh.History); print(src[:900])
n = 24 * 4 * 14; rng = np.random.default_rng(1); out = 200 + 300 * np.sin(np.arange(n) / 96 * 2 * np.pi)
def room(call, k):
    """Hundredths of a degree; a room that follows its heat."""
    t = [2100.]; c = np.ones(n) if call is None else call
    for i in range(n - 1): t.append(t[-1] + (out[i] - t[-1]) * .004 + 9.2 * c[i] + rng.normal(0, 2))
    return [int(x) for x in t]
base = dt.datetime(2026, 12, 1, tzinfo=dt.timezone.utc)
duty = (rng.random(n // 4).repeat(4) < .6).astype(float)
def col(call): return [None] * n if call is None else [int(rh.FULL_SHARE * c) for c in call]
from types import SimpleNamespace as NS
times = [int(i * rh.PERIOD_MIN) for i in range(n)]
rooms = {"climate.liv": {"t": room(duty, 1), "call": col(duty)}, "sensor.bed": {"t": room(None, 2), "call": col(None)}, "sensor.bath (an open valve written down as calling)": {"t": room(None, 3), "call": col(np.ones(n))}}
house = {f: [None] * n for f in rh.HOUSE_FIELDS}; house["outdoor"] = [int(x) for x in out]
H = NS(times=times, rooms=rooms, house=house)
for e, v in rh.identifiability_report(H)["rooms"].items(): print(f"{e:55s}{v}")
