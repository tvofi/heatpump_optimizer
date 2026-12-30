import sys; sys.path[:0]=["tests","custom_components"]
from dataclasses import replace
from plants import _br_slab,_br_rads,_br_two,_br_start
from heatpump_optimizer import thermal_model as tm, sysid as sy
house=tm.ThermalParameters(zone_groups=(_br_slab,_br_rads),mixing_valve_mode="manual",buffer_tank_volume=750.0)
fl=replace(_br_two,mixing_valve_mode="manual",buffer_tank_volume=750.0)
def s(p,**k):
    a=tm.ThermalModel(p).simulate_step(_br_start,outdoor_temp=-5.0,**k); return a.buffer_tank_temperature
for n,p in (("groups",house),("floors",fl)):
    for k in (dict(electrical_power=0.,measured_heat_kw=6.),dict(electrical_power=3.,measured_heat_kw=6.),dict(electrical_power=0.),dict(electrical_power=3.),dict(electrical_power=1.),dict(electrical_power=1.,external_heat_kw=-2.),dict(electrical_power=1.,external_heat_kw=2.)): print(n,k,s(p,**k))
one=replace(house,zone_groups=(_br_slab,),room_thermal_mass=7.0)
for n,p in (("two groups",house),("one group",one),("floors",_br_two)): print(n,sy.HousePlant.of_params(p).capacity)
