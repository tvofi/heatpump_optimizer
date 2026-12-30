import sys; sys.path[:0]=['tests/hastub','tests','custom_components']
import numpy as np
from datetime import datetime
from profiles import solve_inputs
from heatpump_optimizer import dhw_planner as _sc_dp
from heatpump_optimizer.thermal_model import *
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
if not hasattr(_sc_dp,"owed_gaps"): _sc_dp.owed_gaps=_sc_dp.hot_water_gaps
_GWY_FAR = {
    "own tank": (1.0, 1, 38.0, 0.0, 0.0, {
        "dhw_tank_volume": 300.0, "dhw_setpoint": 50.0, "heat_pump_max_outlet_temp": 50.0, "buffer_tank_volume": 300.0,
        "topology_layout": "two_tank_4way", "wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.wood"},
        [1.97, 2.68, 1.84, 1.20, 2.59, 2.25, 2.25, 2.14, 1.24, 1.56, 1.90, 1.39, 2.31, 2.37, 1.67, 2.67,
         2.09, 2.76, 1.29, 1.68, 2.77, 2.00, 2.01, 1.93, 2.19, 2.21, 1.21, 0.82, 2.16, 1.88, 2.25, 1.90,
         2.20, 1.53, 1.30, 2.51, 1.19, 2.64, 1.92, 1.37, 1.79, 2.38, 2.01, 1.88, 1.39, 2.07, 2.72, 2.64]),
    "layered combi": (45.0, 8, 39.2, -9.1, 300.0, {
        "dhw_tank_volume": 80.0, "dhw_setpoint": 52.0, "heat_pump_max_outlet_temp": 55.0, "buffer_tank_volume": 50.0,
        "topology_layout": "valve_upper_direct_slab", "two_zone_mode": "on", "combi_store": "layered",
        "dhw_combi_tank_type": "internal_coil", "heat_loss_coefficient": 0.234, "slab_thermal_mass": 3.4, "room_thermal_mass": 7.9},
        [1.12, 2.69, 2.19, 2.11, 1.16, 2.37, 1.61, 1.33, 2.63, 2.10, 1.69, 1.64, 1.65, 2.75, 1.12, 0.85,
         1.20, 1.27, 2.53, 2.48, 1.74, 0.77, 2.18, 2.67, 1.95, 1.70, 1.37, 2.52, 1.50, 1.85, 2.69, 1.16,
         2.37, 1.60, 2.74, 2.57, 0.91, 2.67, 2.57, 1.85, 2.22, 2.08, 1.09, 1.06, 1.26, 0.97, 1.36, 1.73]),
}


def _gwy_far_missed(hour, start_c, mean_c, sun, config, prices):
    """24 h in half-hour steps with a pump that starts at 1.5 kW: the hot water one whole solve misses, K over its steps."""
    params = ThermalParameters.from_config({"dhw_enabled": True, "mixing_valve_mode": "manual", **config})
    params.min_electrical_power, params.max_electrical_power = 1.5, 6.0
    opt = HeatPumpOptimizer(ThermalModel(params), OptimizationConfig(horizon_hours=24, time_step_minutes=30))
    clock = np.arange(48) / 2
    res = opt.optimize(inputs=solve_inputs(
        initial_state=ThermalState(room_temperature=21.0, slab_temperature=24.0, dhw_temperature=start_c,
                                   buffer_tank_temperature=39.2, wood_tank_temperature=53.0),
        prices=np.array(prices), outdoor_temps=mean_c + 4.0 * np.sin(clock / 12 * np.pi), wind_speeds=np.zeros(48),
        precipitation=np.zeros(48), solar_radiation=np.maximum(0.0, sun * np.sin((clock - 6) / 12 * np.pi)),
        start_time=datetime(2026, 1, 15, hour)))
    return float(np.sum(np.maximum(_sc_dp.owed_gaps(opt._dhw_requirement, res.dhw_temp_trajectory), 0.0)))


_gwy_far = {name: (_gwy_far_missed(*house), most) for name, (most, *house) in _GWY_FAR.items()}
print(_gwy_far)
