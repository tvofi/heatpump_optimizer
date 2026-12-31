"""Estimated reheat against the tank model stepped at the plan's own hot-water power, per store."""
import sys; from dataclasses import replace
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import const
from cases import CASES
from heatpump_optimizer import away
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, dhw_charge_kw, store_step
for n in ("sep_weak", "sep_1kw_500", "layered_weak", "uniform", "uniform_below", "uniform_flow", "uniform_flow_big_pump", "combi_below_weak", "combi_real"):
    d = {const.CONF_DHW_ENABLED: True, **CASES[n]["data"]}; p = ThermalParameters.from_config(d); m = ThermalModel(p); s = p.dhw_store
    for out in (15.0, -10.0):
        need = s.store_temp_for_tap(p.dhw_min_temp); est = away.tank_recovery_hours(m, ThermalState(dhw_temperature=22.0, outdoor_temperature=out))
        real = []
        for kw in (p.max_electrical_power, getattr(p, "dhw_max_power", p.max_electrical_power * .8)):
            t, h = 22.0, 0.0
            while t < need and h < 40: t = store_step(s, t, dhw_charge_kw(m, t, kw, out), 0.0, 20.0, .05)[0]; h += .05
            real.append(round(h, 2))
        print("RESULT est", n, "out", out, "need", round(need, 1), "share", p.dhw_charge_below, "estimate_h", round(est, 2), "model_h at full power, at 0.8 of it", real)
