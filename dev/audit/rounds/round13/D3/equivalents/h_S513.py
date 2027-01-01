import logging,sys
logging.basicConfig(level=logging.WARNING,stream=sys.stdout,format="%(levelname)s %(name)s %(message)s"); logging.captureWarnings(True)
import numpy as np
from custom_components.heatpump_optimizer import valve_store as vs, mixing_valve as mv
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters, ThermalModel, ThermalState, WeatherSeries
# A house with a boiler behind a mixing valve, on a mild day: the slab is warmer than the curve, so no circuit draws.
p=ThermalParameters(); p.mixing_valve_mode=mv.MODE_MANUAL; p.mixing_valve_target=21.0; p.buffer_tank_volume=300.0; p.emitter_design_delta_t=15.0
m=ThermalModel(p)
s=ThermalState(room_temperature=22.0,slab_temperature=24.0,buffer_tank_temperature=20.5,outdoor_temperature=20.0)
w=WeatherSeries(outdoor_temps=np.full(8,20.0),second_source=vs.SecondSource(capacity_kw=np.full(8,10.0),design_spread_k=5.0))
t=m.simulate_trajectory(s,np.zeros(8),w)
print("room",np.round(t[0],6).tolist()); print("source",t[7].tolist())
