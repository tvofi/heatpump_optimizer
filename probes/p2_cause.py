#!/usr/bin/env python3
"""p2_cause.py (head only): the causes of the two decay faults, each by one perturbation.

room:   the mark re-expressed against the room of now (the tank's own degrees kept, not its height above a past room)
short:  a fall whose span is under min_hours leaves the mark where it was, instead of moving it
"""
import sys

import numpy as np
from heatpump_optimizer import const as c
from heatpump_optimizer import fabric_learning as fab

import p1_decay as p1

SPAN, FOLD = fab.StandbyDecay._span, fab.StandbyDecay.fold


def fold_abs(self, rate, previous_c, now_c, dt_h, bounds, room_c):
    was = getattr(self, "_room", room_c)
    if self.mark_k is not None:
        self.mark_k += was - room_c
    self._room = room_c
    return FOLD(self, rate, previous_c, now_c, dt_h, bounds, room_c)


def span_keep(self, previous_k, now_k, dt_h, high):
    mark, hours = self.mark_k, self.hours
    out = SPAN(self, previous_k, now_k, dt_h, high)
    if (self.coarse and out is None and mark is not None and now_k < previous_k and now_k >= self.min_delta
            and hours + dt_h < self.min_hours):
        self.mark_k, self.hours = mark, hours + dt_h
    return out


def show(label, cells):
    print(label, "  ".join(f"{k}: {r:.2f} (n={n})" for k, (r, n) in cells), flush=True)


if "room" in sys.argv:
    for name, f in (("as built  ", FOLD), ("mark in C ", fold_abs)):
        fab.StandbyDecay.fold = f
        for swing in (0.0, 3.0, 5.0, 8.0):
            show(f"buffer 300 l, 30 min, room 5+-{swing}: {name}", [(f"step{st}", p1.buf(1.0, 30, st, swing=swing, mean_room=5.0)) for st in (0.1, 0.5)])
    fab.StandbyDecay.fold = FOLD
if "short" in sys.argv:
    for name, f in (("as built  ", SPAN), ("mark kept ", span_keep)):
        fab.StandbyDecay._span = f
        for true in (0.3, 0.4, 0.6, 0.8):
            show(f"hot water 200 l, true {true}, 10 min: {name}", [(f"step{st}", p1.dhw(true, 10, st)) for st in (0.1, 0.25)])
    fab.StandbyDecay._span = SPAN
