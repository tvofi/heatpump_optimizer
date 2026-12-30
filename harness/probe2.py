import sys; sys.path[:0]=["tests","custom_components"]
import numpy as np
from dataclasses import replace
from heatpump_optimizer.thermal_model import ThermalModel as M, ThermalParameters as P, ThermalState as S, WeatherSeries as W
from heatpump_optimizer import zone_groups as zg, sysid as sy
a=zg.ZoneGroupSpec("a","a",thermal_mass_kwh_per_k=3.,emitter_kind="slab",slab_mass_kwh_per_k=8.,slab_transfer_kw_per_k=.4,area_share=1.,emitter_share=1.)
b=zg.ZoneGroupSpec("b","b",thermal_mass_kwh_per_k=3.,emitter_kind="slab",slab_mass_kwh_per_k=1.,slab_transfer_kw_per_k=.4,area_share=3.,emitter_share=3.)
for v in ("none","manual"):
    m=M(P(zone_groups=(a,b),mixing_valve_mode=v,buffer_tank_volume=500.)); n=24
    run=m.simulate_trajectory(S(),np.full(n,3.),W(outdoor_temps=np.full(n,-5.))); st=S(); g=0
    for i in range(n):
        st=m.simulate_step(st,3.,-5.); g=max(g,abs(st.slab_temperature-run[1][i+1]))
    print("slab, two groups of 8 and 1 kWh/K, valve",v,": stepped",round(st.slab_temperature,3),"whole",round(float(run[1][-1]),3),"worst gap",round(float(g),3))
one=lambda room,mass: P(zone_groups=(replace(a,thermal_mass_kwh_per_k=mass),),room_thermal_mass=room)
air=lambda p: M(p).simulate_step(S(),0.,-5.,dt_hours=6.).room_temperature
print("one group after 6 h off: (room 7, group 3)",air(one(7.,3.)),"(room 3, group 3)",air(one(3.,3.)),"(room 7, group 7)",air(one(7.,7.)),"capacity read",sy.HousePlant.of_params(one(7.,3.)).capacity)
