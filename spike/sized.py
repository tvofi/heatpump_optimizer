"""A floor of a told size against the nameplate: the flow before any sample. python3 sized.py (root of the tree, PYTHONPATH=tests/hastub)"""
import os, sys
sys.path[:0] = [os.getcwd(), os.path.dirname(os.path.abspath(__file__))]
from dataclasses import replace
from first_figures import THROTTLING
from custom_components.heatpump_optimizer import emitters as E
from custom_components.heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
for m2 in (None, 80., 150.):
    for kw, loss in ((3., .2), (5., .3)):
        p = replace(ThermalParameters(), mixing_valve_mode=THROTTLING, two_zone_enabled=False, lower_floor_emitter=E.EMITTER_FLOOR, heat_loss_coefficient=loss,
                    max_electrical_power=kw, zone_emitters=(("house", (E.Emitter(E.EMITTER_FLOOR, m2),)),))
        a, b = E.emitter_ends(p)
        print(f"floor {m2} m2, {kw:.0f} kW, loss {loss}: nameplate {sum(a):.2f} first {sum(b):.2f} flow at -15 C {float(ThermalModel(p).flow_target_for_indoor(21., -15.)):.1f}")
