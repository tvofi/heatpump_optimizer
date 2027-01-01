"""The valve curve and the coolest tank that still carries the house, per kind of house and weather.

python3 curves.py   (from the root of the tree to measure, PYTHONPATH=tests/hastub)"""
import os, sys
sys.path[:0] = [os.getcwd(), os.path.dirname(os.path.abspath(__file__))]
from first_figures import houses
from custom_components.heatpump_optimizer import emitters as E
from custom_components.heatpump_optimizer.thermal_model import ThermalModel, ThermalState
from custom_components.heatpump_optimizer.valve_store import valve_hold_temperature, _written_flow_cap

print(f"{'house':38}" + "".join(f"  curve/tank at {o:+3d}" for o in (-15, -5, 5)) + "   cap")
for name, p in houses():
    m, row = ThermalModel(p), ""
    for out in (-15.0, -5.0, 5.0):
        flow = m.flow_target_for_indoor(21.0, out)
        need = E.configured_loss(p) * (21.0 - out) - p.internal_gains
        slab = 21.0 + need / max(p.slab_heat_transfer_floored, 1e-6) * (0.5 if p.two_zone_enabled else 1.0)
        st = ThermalState(room_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0,
                          slab_temperature=slab, outdoor_temperature=out)
        hold = valve_hold_temperature(m, st, max(need, 0.0), out, 0.0, 0.0)
        row += f"  {flow:7.1f} /{hold:7.1f} "
    print(f"{name:38}{row}   {_written_flow_cap(p):.0f}")
