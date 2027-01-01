"""The plan's walk of a house whose pump feeds the emitters without a mixing valve and that has a wood-tank probe."""
import numpy as np
from custom_components.heatpump_optimizer import thermal_model as tm
p=tm.ThermalParameters.from_config({"wood_furnace_enabled":True,"wood_tank_top_entity":"sensor.wood_top"}); m=tm.ThermalModel(p); print("valve",p.mixing_valve_mode)
w=tm.WeatherSeries(outdoor_temps=np.full(8,-5.0))
for wood in(None,55.0):
    try:
        t=m.simulate_trajectory(tm.ThermalState(room_temperature=21.0,wood_tank_temperature=wood),np.full(8,2.0),w)
        print("wood probe",wood,"room",np.round(t[0],3).tolist())
    except Exception as e: print("wood probe",wood,type(e).__name__,e)
