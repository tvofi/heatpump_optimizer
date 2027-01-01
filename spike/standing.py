"""The valve's shift from a probe in standing water, no pump entity and no flow meter: python3 standing.py (root of the tree, PYTHONPATH=tests/hastub)"""
import os, sys
sys.path[:0] = [os.getcwd(), os.path.dirname(os.path.abspath(__file__))]
from dataclasses import replace
from first_figures import houses
from custom_components.heatpump_optimizer import mixing_valve, valve_store as V
from custom_components.heatpump_optimizer.thermal_model import ThermalModel
for name, p in houses():
    if name not in ("one zone, floor", "one zone, radiators", "two zones, radiators over floor"): continue
    p = replace(p, mixing_valve_mode=mixing_valve.MODE_MANUAL)
    for out in (-5., 5.):
        curve = float(ThermalModel(p).flow_target_for_indoor(21., out)); row = f"{name:32} {out:+.0f} C curve {curve:5.1f}"
        for water, what in ((22., "standing, cold"), (curve - 4., "valve set 4 K low"), (curve + 4., "valve set 4 K high")):
            s = V.ValveCurveShift()
            s.observe(water, 60., (20.5,), 21., curve, mode=p.mixing_valve_mode, max_flow_c=70., now_h=0.)
            row += f" | {what} {s.current(0.1):+5.1f}"
        print(row)
