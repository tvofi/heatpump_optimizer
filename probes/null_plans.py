"""Plans of my own houses, nothing the change is for: nameplate and a right-way map, scales 1.0, 0.8, 1.2, with and without a heat meter slot. Output: one hash a house."""
import hashlib, itertools, json, sys
from datetime import datetime
import numpy as np
import homeassistant.util.dt  # noqa: F401
import profiles
from dataclasses import replace
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
MAP = "-20 -7 2 7 12\n30 2.2 2.9 3.8 4.7 5.3\n45 1.8 2.3 2.9 3.6 4.1\n60 1.4 1.8 2.2 2.7 3.0"
h, out = np.arange(18), {}
for two, dhw, law, scale, meter, temp in itertools.product((False, True), (False, True), ("plate", "map"), (0.8, 1.0, 1.2), ("none", "heat"), (-12.0, 4.0)):
    cfg = dict(profiles.house(two_zone=two, dhw=dhw), dhw_enabled=dhw)
    if law == "map": cfg["heat_pump_cop_map"] = MAP
    if meter == "heat": cfg["heat_pump_thermal_power_entity"] = "sensor.h"
    p = replace(ThermalParameters.from_config(cfg), cop_scale=scale)
    plan = HeatPumpOptimizer(ThermalModel(p), OptimizationConfig(horizon_hours=18, time_step_minutes=60)).optimize(inputs=profiles.solve_inputs(
        initial_state=ThermalState(room_temperature=20.6, slab_temperature=23.0, outdoor_temperature=temp, buffer_tank_temperature=37.0, dhw_temperature=49.0),
        prices=1.2 + 0.8 * np.cos(h / 9 * np.pi), outdoor_temps=temp + 3.0 * np.sin((h - 9) / 12 * np.pi), wind_speeds=np.full(18, 2.0), precipitation=np.zeros(18),
        solar_radiation=np.zeros(18), start_time=datetime(2027, 1, 9)))
    out["/".join(map(str, (two, dhw, law, scale, meter, temp)))] = hashlib.sha256(np.concatenate([np.asarray(plan.power_schedule, float), np.asarray(plan.dhw_power_schedule, float), np.asarray(plan.room_temp_trajectory, float)]).tobytes()).hexdigest()
json.dump(out, open(sys.argv[1], "w"))
