#!/usr/bin/env python3
"""c4_idle_cap.py: is a stand booked as running where the learned standby is at or above the entered minimum?

The tree's own DrawRange learns the standby from readings it accepts as idle; then running_kw is asked about that same standby."""
import inspect
from dataclasses import replace
from types import SimpleNamespace as NS

from heatpump_optimizer import draw_range as D
from heatpump_optimizer.thermal_model import ThermalParameters

print("running_kw", inspect.signature(D.running_kw), "| is_idle_reading", inspect.signature(D.is_idle_reading) if hasattr(D, "is_idle_reading") else "absent")
for low in (0.0, 0.3, 0.4, 0.6, 1.0):
    params, row = replace(ThermalParameters(), min_electrical_power=low), []
    for idle in (0.1, 0.25, 0.35, 0.45, 0.6, 0.8):
        draw = NS(idle_kw=lambda idle=idle: idle)
        args = (draw, idle, params) if len(inspect.signature(D.running_kw).parameters) > 2 else (draw, idle)
        row.append(f"{idle:g}: {D.running_kw(*args):g}")
    print(f"entered minimum {low:g} kW; standby kW: booked as running ->", ", ".join(row))
