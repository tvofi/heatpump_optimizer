import hashlib, sys, numpy as np
from datetime import datetime
from golden import make
from profiles import solve_inputs
from heatpump_optimizer.optimizer import HeatPumpOptimizer
for two in (False, True):
    for dhw in (False, True):
        for price in ("flat", "winter_typical"):
            s = make(price_profile=price, two_zone=two, dhw=dhw)
            r = s["optimizer"].optimize(inputs=solve_inputs(initial_state=s["state"], prices=s["prices"], outdoor_temps=s["outdoor"], wind_speeds=s["wind"], precipitation=s["rain"], solar_radiation=s["solar"], start_time=datetime(2026, 1, 15)))
            print(two, dhw, price, hashlib.sha256(np.asarray(r.power_schedule).tobytes()+np.asarray(r.dhw_power_schedule).tobytes()).hexdigest()[:16])
from profiles import replay_install
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries
m = ThermalModel(ThermalParameters.from_config(replay_install())); n = 96
rows = m.simulate_trajectory(ThermalState(room_temperature=21., slab_temperature=22., outdoor_temperature=-5., upper_floor_temperature=21., lower_floor_temperature=21., buffer_tank_temperature=40., wood_tank_temperature=20.), np.full(n, 2.), WeatherSeries(outdoor_temps=np.full(n, -5.), wind_speeds=np.full(n, 3.), precipitation=np.zeros(n), solar_radiation=np.zeros(n)), dt_hours=.25)
print("replay install, valve", hashlib.sha256(np.asarray(rows.room).tobytes()).hexdigest()[:16])
