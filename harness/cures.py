"""cures.py (cwd = tree): the round 2 findings that had only a table in a report, re-made from its words: F3 shift, F4 standing tank, N2 notice, F6 type, P6 target, mode without hot water."""
import numpy as np
from dataclasses import replace
from heatpump_optimizer import thermal_model as tm, legionella as lg, running_cycle as rc, const as C
W=lambda n,o=-5.: tm.WeatherSeries(outdoor_temps=np.full(n,o))
for name,f in (("one zone, floor",dict(lower_floor_emitter="floor")),("one zone, radiators (null)",dict(lower_floor_emitter="radiators")),("two zones, floor",dict(two_zone_enabled=True,upper_floor_emitter="floor",lower_floor_emitter="floor"))):
    r=[]
    for k in (0.,4.):
        p=tm.ThermalParameters(mixing_valve_mode="manual",mixing_valve_target=21.,buffer_tank_volume=500.,valve_curve_shift_k=k,**f); m=tm.ThermalModel(p)
        s=tm.ThermalState(room_temperature=19.,upper_floor_temperature=19.,lower_floor_temperature=19.,slab_temperature=23.,upper_slab_temperature=23.,buffer_tank_temperature=55.,outdoor_temperature=-5.)
        b=m.simulate_trajectory_batch(s,np.zeros((1,1)),W(1)); a=m.simulate_step(s,0.,-5.); r.append((round(55-float(b["buffer"][0,-1]),2),round(55-a.buffer_tank_temperature,2)))
    print("F3",name,"tank drop batch, step: no shift",r[0],"shift +4",r[1])
for n,two in (("one zone",False),("two zones",True)):
    p=tm.ThermalParameters(buffer_tank_volume=500.,two_zone_enabled=two); m=tm.ThermalModel(p); s=tm.ThermalState(buffer_tank_temperature=45.); b=m.simulate_trajectory_batch(s,np.zeros((1,192)),W(192)); print("F4",n,"no valve, 500 l from 45 C after 48 h",round(float(b["buffer"][0,-1]),2))
p=tm.ThermalParameters(one_store=True,dhw_enabled=True,mixing_valve_mode="manual",buffer_max_temp=55.,buffer_tank_volume=300.); fn=getattr(lg,"_cycle_limit_c",None)
for sw in (False,True):
    lim=fn(p,sw) if fn else (None if sw else p.pump_max_outlet_c); v=rc.judge(peak=55.,target=60.,why=None,cause='stopped',unhonoured=False,probe=True,pending=False,attempt_peak=None,margin_k=.5,outlet_limit_c=lim)
    print("N2 store max 55, no pump outlet limit entered, the pump's own programme",sw,"-> limit",lim,"notice",v.notice)
c={"dhw_enabled":True,"mixing_valve_mode":"manual","buffer_tank_volume":500.,"dhw_combi_tank_enabled":True,"dhw_combi_tank_type":"internal_coil"}
print("F6 type kept:",tm.store_as_two_tanks(c).get("dhw_combi_tank_type"),"| tank in tank:",{k:v for k,v in tm.store_as_two_tanks({**c,"dhw_combi_tank_type":"tank_in_tank"}).items() if k in("dhw_combi_tank_type","combi_store")}, "| again:",tm.store_as_two_tanks(tm.store_as_two_tanks(c))==tm.store_as_two_tanks(c))
