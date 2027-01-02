#!/usr/bin/env python3
"""p12_tau.py: what decay time does a stove's surface teach, by sensor step and cycle length?

The sibling of D2-s4-02 (a tank's standby from two readings one cycle apart): room_source._fold_tau folds the decay time
from two surface readings one cycle apart and refuses a pair that shows no fall. Called through the production step, with a
reader that holds a surface sensor of a given step and a flag that is off. The stove's truth: a surface that cools towards a
21 C room with one time constant; fired every day to 60 C (38 C for the cool one), 60 days.
Printed: the learned hours over the true ones, and the share of the cycles that were used.
"""
import math
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS

from heatpump_optimizer import const, room_source as rs

CONFIG = {const.CONF_ROOM_SOURCE_A_KIND: "masonry", const.CONF_ROOM_SOURCE_A_SURFACE_ENTITY: "sensor.stove",
          const.CONF_ROOM_SOURCE_A_FLAG_ENTITY: "binary_sensor.fire"}
STEP_ALL = next(f for n, f in vars(rs).items() if callable(f) and getattr(f, "__code__", None) is not None
                and {"states", "reader", "now", "room_temp"} <= set(f.__code__.co_varnames[:f.__code__.co_argcount + f.__code__.co_kwonlyargcount]))


class Reader:
    surface = 60.0

    def read(self, *a, **k):
        return NS(ok=True, value=self.surface)

    def read_bool(self, *a, **k):
        return NS(ok=True, flag=False)

    def read_power_kw(self, *a, **k):
        return None


def learned(true_h, step, minutes, top, days=60):
    reader, states, start = Reader(), {}, datetime(2027, 1, 1, tzinfo=timezone.utc)
    for i in range(days * 1440 // minutes):
        at = (i * minutes % 1440) / 60.0
        t = 21.0 + (top - 21.0) * math.exp(-at / true_h)
        reader.surface = round(t / step) * step if step else t
        kw = dict(states=states, reader=reader, now=start + timedelta(minutes=i * minutes), room_temp=21.0, dt_h=minutes / 60.0)
        names = STEP_ALL.__code__.co_varnames[:STEP_ALL.__code__.co_argcount + STEP_ALL.__code__.co_kwonlyargcount]
        for n in names:
            if n not in kw:
                kw[n] = CONFIG
        STEP_ALL(**{n: kw[n] for n in names})
    st = states["a"]
    return (st.tau_h or float("nan")) / true_h, st.tau_samples / (days * 1440 // minutes)


print(f"through room_source.{STEP_ALL.__name__}; preset {rs.preset_defaults('masonry')['decay_hours']} h")
for true_h in (10.0, 20.0):
    for top in (60.0, 38.0):
        for minutes in (10, 30, 60):
            row = [learned(true_h, step, minutes, top) for step in (0.0, 0.1, 0.5, 1.0)]
            print(f"true {true_h:g} h, fired to {top:g} C, {minutes} min cycle: step none/0.1/0.5/1.0 C -> "
                  + ", ".join(f"{r:.2f} ({100 * u:.0f} %)" for r, u in row))
