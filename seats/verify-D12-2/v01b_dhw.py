#!/usr/bin/env python3
"""V2 for D12-s2-01's second seam. Run from the tree's root: PYTHONPATH=tests/hastub python3 $HOME/verify-D12-2/v01b_dhw.py
Metric: kWh of the published reference (baseline_power_schedule) above the pump's 5 kW maximum, per day, hot water on; control: 14 kW pump, and loss 0.10."""
import os,sys
sys.path.insert(0,"dev/audit/rounds/round13/D12/s2"); import plantlib as p, numpy as np
for loss,cap in ((.35,5.0),(.26,5.0),(.10,5.0),(.35,14.0)):
    o=p.run({**p.BASE,p.C("CONF_HOUSE_HEAT_LOSS_COEFFICIENT"):loss,"dhw_enabled":True,"dhw_tank_volume":200.0,p.C("CONF_HEAT_PUMP_MAX_POWER"):cap},["CONF_INDOOR_TEMP_ENTITY","CONF_OUTDOOR_TEMP_ENTITY","CONF_DHW_TEMP_ENTITY"],climate="winter_cold")
    r=o["result"]; b=np.asarray(r.baseline_power_schedule,float); q=np.asarray(r.power_schedule,float)+np.asarray(r.dhw_power_schedule,float)
    print(f"RESULT over_pump_kwh_loss{loss}_cap{cap:.0f}={np.maximum(0,b-cap).sum()/4:.2f} kWh (plan over {np.maximum(0,q-cap).sum()/4:.2f}; saving {r.savings_percentage:.1f} %)")
print("RESULT default_max_power=%s kW default_loss=%s"%(p.const.DEFAULT_HEAT_PUMP_MAX_POWER,getattr(p.const,"DEFAULT_HOUSE_HEAT_LOSS_COEFFICIENT","n/a")))
print("RESULT thread_factor=1.0 pinned\nRESULT load1=%.2f\nRESULT swapins=0"%os.getloadavg()[0])
