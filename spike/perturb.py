#!/usr/bin/env python3
"""Spike control: turn one green required name red, then waiting, at every head that passes; the door rule must refuse each time.
   python3 perturb.py <repository root>"""
import copy, replay
n = bad = 0
for pr in [4975] + replay.D["healthy"]:
    h = replay.D["heads"][str(pr)]
    for name in replay.names(h):
        for how in ("failure", "cancelled"):
            g = copy.deepcopy(h)
            for c in g["checks"]:
                if c[1] == name: c[3] = how
            n += 1; bad += replay.door(g, None)[0] != "REFUSE"
print(f"{n} perturbed heads, {bad} not refused")
