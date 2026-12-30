"""D2-s2-01: drift at the settlement cap, against the step length."""
import numpy as np, inspect
from dataclasses import replace
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from heatpump_optimizer import optimizer as O, thermal_model as T, valve_store as V
for two in (False, True):
    for sc in (.5, 1., 2.):
        p = ThermalParameters(two_zone_enabled=two, wind_sensitivity=0., house_heat_loss_scale=sc)
        cap = O.HeatPumpOptimizer(ThermalModel(p), O.OptimizationConfig(target_temp=21.))._settlement_caps(np.full(8, 5.))["slab"]
        cap = float(np.atleast_1d(cap)[0]); row = []
        for dt in (1/60, 1/120, 1/240, 1/480):
            z = ThermalModel(p).simulate_step(ThermalState(room_temperature=21., upper_floor_temperature=21., lower_floor_temperature=21., outdoor_temperature=5., slab_temperature=cap), electrical_power=0., outdoor_temp=5., dt_hours=dt)
            row.append(((z.lower_floor_temperature if two else z.room_temperature)-21)/dt)
        print(two, sc, f"cap {cap:.4f}", " ".join(f"{x:+.3e}" for x in row), "K/h at 60/30/15/7.5 s")
