# Options-page route: two-zone house without a valve, upper floor mass at the page's minimum (0.25) or a little above.
import numpy as np, warnings
from custom_components.heatpump_optimizer import valve_store as vs
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters, ThermalModel, ThermalState, WeatherSeries
for mass in (0.25,0.5,1.0,2.0):
  for frac in (0.4,0.7,1.0):
    for kw in (3.0,6.0,10.0,15.0):
      p=ThermalParameters.from_config({"two_zone_mode":"on","upper_floor_thermal_mass":mass,"lower_floor_thermal_mass":4.0,"radiator_power_fraction":frac,"max_electrical_power":kw})
      assert p.two_zone_enabled
      m=ThermalModel(p); s=ThermalState(room_temperature=21.0,upper_floor_temperature=21.0,lower_floor_temperature=21.0,outdoor_temperature=0.0)
      for dt in (0.25,1.0):
        t=m.simulate_trajectory(s,np.full(4,kw),WeatherSeries(outdoor_temps=np.zeros(4)),dt_hours=dt)
        l=vs.direct_limits(p,dt)
        print(mass,frac,kw,dt,"certified" if l.sure>=l.ua*.999 else "sure<ua","upper",np.round(t[0],3).tolist())
