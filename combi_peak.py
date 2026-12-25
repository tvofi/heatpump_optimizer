"""combi_peak.py: the planned draw beside the pump's maximum on a combi store set up through the config key"""
import sys,importlib; sys.path[:0]=["tests","tests/hastub","."]
import numpy as np, golden as G
from profiles import solve_inputs
S={"mixing_valve_mode":"manual","buffer_tank_volume":750.0,"buffer_max_temperature":70.0}
for lab,cfg,par in (("config key",{**S,"dhw_combi_tank_enabled":True},{}),("plain store",S,{})):
  for t in (50.0,38.0):
    b=G.make(two_zone=True,config_overrides=cfg,param_overrides=par,state_overrides={"dhw_temperature":t,"buffer_tank_temperature":t}); o=b["optimizer"]; p=o.model.params
    r=o.optimize(inputs=solve_inputs(initial_state=b["state"],prices=b["prices"],outdoor_temps=b["outdoor"],wind_speeds=b["wind"],precipitation=b["rain"],solar_radiation=b["solar"],start_time=G.START))
    s,d=np.asarray(r.power_schedule),np.asarray(r.dhw_power_schedule); k=int((s+d).argmax())
    print(f"{lab} start {t:.0f} C: combi {p.combi_tank_active}, maximum {p.max_electrical_power:.2f} kW, highest planned sum {s[k]+d[k]:.2f} kW at step {k} (heating {s[k]:.2f}, hot water {d[k]:.2f}), steps over the maximum {int((s+d>p.max_electrical_power+1e-6).sum())}, tank lowest {min(r.dhw_temp_trajectory):.1f} C, floor {p.dhw_min_temp}, status {r.status}")
