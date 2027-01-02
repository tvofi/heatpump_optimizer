#!/usr/bin/env python3
"""p14_thresholds.py: from which metered draw is a start counted, and from which is heat booked, by minimum and learned idle?

Run on both trees and compare the rows: "counts from" is draw_range.meter_on_kw, "heats from" the least draw on a 0.01 kW
grid that running_kw books (the merge base has its own floor in that place).
"""
from heatpump_optimizer import draw_range as dr
from heatpump_optimizer.thermal_model import ThermalParameters

for low in (0.0, 0.2, 0.3, 0.5, 0.8, 1.0, 1.5, 2.0):
    row = []
    for idle in (None, 0.05, 0.15, 0.3, 0.45, 2.0):
        d = dr.DrawRange()
        if idle is not None:
            d.idle.extend([idle] * dr.MIN_IDLE)
        p = ThermalParameters(min_electrical_power=low, max_electrical_power=5.0)
        heats = next((k / 100 for k in range(1, 500) if dr.running_kw(d, k / 100, p) > 0.0), None)
        row.append(f"{dr.meter_on_kw(d, p):.3f}/{heats:.2f}")
    print(f"minimum {low:g}: counts from / heats from, idle none .05 .15 .3 .45 2.0: " + "  ".join(row))
