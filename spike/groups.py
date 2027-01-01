"""Zone groups behind a valve: each group's conductance before any sample, over pump size. python3 groups.py (root of the tree, PYTHONPATH=tests/hastub)"""
import os, sys
sys.path[:0] = [os.getcwd(), os.path.dirname(os.path.abspath(__file__))]
from dataclasses import replace
from first_figures import houses
from custom_components.heatpump_optimizer import emitters as E, zone_groups as Z
from custom_components.heatpump_optimizer.thermal_model import ThermalModel
for name, q in houses():
    if not q.two_zone_enabled: continue
    for kw, loss in ((5., .15), (3., .25)):
        g = replace(q, max_electrical_power=kw, heat_loss_coefficient=loss, upper_floor_heat_loss=loss / 2, lower_floor_heat_loss=loss / 2)
        g = replace(g, zone_groups=Z.legacy_zone_groups(g)); assert g.nzone_active
        print(f"{name:36} {kw:.0f} kW {loss}: nameplate {[round(x, 3) for x in E.nzone_nameplate_uas(g)]} first {[round(E.nzone_first_ua(g, z), 3) for z in g.zone_groups]} used {[round(x, 3) for x in E.zone_conductances(g)]} flow -15 C {float(ThermalModel(g).flow_target_for_indoor(21., -15.)):.1f}")
