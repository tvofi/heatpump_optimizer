"""The zone table's exceptions for a house without groups, against the general form they stand beside.
usage: PYTHONPATH=tests/hastub:custom_components:tests python3 probe_forms.py   (from the head tree)"""
import itertools
import numpy as np
from heatpump_optimizer import optimizer as o, zone_solver as z
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
m = ThermalModel(ThermalParameters()); n = differ = order = 0; worst = big = 0.0
for out, room, slab, sun, wind, target in itertools.product((-15., 0., 8., 16., 24.), (18., 20., 22.), (20., 25., 32.), (0., 300.), (0., 6.), (20., 21.5)):
    s = ThermalState(room_temperature=room, slab_temperature=slab, outdoor_temperature=out)
    single = o._thermostat_demand_single(m, s, target, out, wind, 0.0, sun, 0.25, m.params.slab_heat_transfer_floored)
    table = z.thermostat_demand_kw(m, s, target, (out, wind, 0.0, sun), 0.25)
    n += 1; d = abs(max(0.0, single) - table); differ += d > 0; worst = max(worst, d)
    zones = z.zone_table(m.params); u, a, b = z.demand_terms(m, zones, wind, 0.0, sun)[0]
    e = abs((u * (target - out) - a - b) - (u * (target - out) - b - a)); order += e > 0; big = max(big, e)
print(f"RESULT points={n} single_vs_table_differ={differ} worst_kw={worst:.3g} | gain_order_differ={order} worst_kw={big:.3g}")
p = ThermalParameters(); print("RESULT combi tank off: combi_tank_active", p.combi_tank_active, "| enabled", p.dhw_combi_tank_enabled)
hits = 0
for en, dhw in itertools.product((True, False), repeat=2):
    q = ThermalParameters(); q.dhw_combi_tank_enabled = en; q.dhw_enabled = dhw
    for mode in ("off", "manual", "smart_write", "auto"):
        try: q.mixing_valve_mode = mode
        except Exception: continue
        hits += (en and q.combi_tank_active) != q.combi_tank_active
print("RESULT cells where `enabled and active` differs from `active`:", hits)
