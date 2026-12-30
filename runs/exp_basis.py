"""How far the booked reference moves: the reference's energy a day per pinned install."""
import numpy as np
from profiles import house, replay_install
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries
def one():
    p = ThermalParameters.from_config(house(dhw=False)); p.dhw_enabled = False; p.mixing_valve_mode = "manual"; p.wood_tank_configured, p.wood_tank_volume = True, 500.; return p
n = 96
for nm, p in (("install", ThermalParameters.from_config(replay_install())), ("one-tank", one()), ("no valve", ThermalParameters.from_config(house(dhw=False)))):
    for o in (5., -15.):
        w = WeatherSeries(outdoor_temps=o+3*np.sin(2*np.pi*np.arange(n)/n), wind_speeds=np.full(n, 3.), precipitation=np.zeros(n), solar_radiation=np.zeros(n))
        q, e = HeatPumpOptimizer(ThermalModel(p), OptimizationConfig(horizon_hours=24, time_step_minutes=15, target_temp=21.))._compute_baseline_power(w, ThermalState(room_temperature=21., slab_temperature=22., outdoor_temperature=o, upper_floor_temperature=21., lower_floor_temperature=21., buffer_tank_temperature=40., wood_tank_temperature=20.), .25, np.full(n, 21.))
        print(f"{nm} {o:+.0f}: {np.sum(q)*.25:.4f} kWh a day, end room {e.room_temperature:.4f} tank {e.buffer_tank_temperature:.4f}")
