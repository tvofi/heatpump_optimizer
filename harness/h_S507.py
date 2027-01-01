import logging,sys
logging.basicConfig(level=logging.WARNING,stream=sys.stdout,format="%(levelname)s %(name)s %(message)s"); logging.captureWarnings(True)
import numpy as np
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters, ThermalModel, ThermalState, WeatherSeries
from custom_components.heatpump_optimizer import valve_store as vs
# No valve, two floors, all of the pump's heat to the lower floor (stored share 0).
p=ThermalParameters(two_zone_enabled=True); p.radiator_power_fraction=0.0
m=ThermalModel(p); print("sure",vs.direct_limits(p,0.25).sure)
t=m.simulate_trajectory(ThermalState(outdoor_temperature=0.0),np.full(4,1.5),WeatherSeries(outdoor_temps=np.zeros(4)))
print("room",np.round(t[0],6).tolist())
