import sys; sys.path[:0]=["tests","custom_components"]
import numpy as np, itertools, time
from heatpump_optimizer.thermal_model import ThermalModel as M, ThermalParameters as P, ThermalState as S, WeatherSeries as W
from heatpump_optimizer import zone_groups as zg
rng=np.random.default_rng(12); n=12
w=W(outdoor_temps=np.linspace(-6,4,n),wind_speeds=rng.uniform(0,8,n),precipitation=rng.uniform(0,1.5,n),solar_radiation=rng.uniform(0,300,n),external_heat_kw=np.full(n,1.5))
pw=rng.uniform(0,3,(9,n)); worst={}
slab=zg.ZoneGroupSpec("s","s",thermal_mass_kwh_per_k=3.0,emitter_kind="slab",slab_mass_kwh_per_k=4.0,slab_transfer_kw_per_k=0.4)
houses={"one slab":P(),"one radiators":P(lower_floor_emitter="radiators",slab_thermal_mass=0.0),"two floors":P(two_zone_enabled=True),"one valved":P(mixing_valve_mode="manual",buffer_tank_volume=500.),"two valved":P(two_zone_enabled=True,mixing_valve_mode="manual",buffer_tank_volume=500.),"one slab group":P(zone_groups=(slab,))}
for name,p in houses.items():
    m=M(p); B=m.simulate_trajectory_batch(S(),pw,w); worst[name]=0
    for r in range(9):
        st=S()
        for i in range(n):
            st=m.simulate_step(st,pw[r,i],w.outdoor_temps[i],w.wind_speeds[i],w.precipitation[i],w.solar_radiation[i],external_heat_kw=1.5)
            worst[name]=max(worst[name],abs(st.room_temperature-B["room"][r,i+1]),abs(st.lower_floor_temperature-B["lower"][r,i+1]),abs(st.slab_temperature-B["slab"][r,i+1]) if B["slab"] is not None else 0)
    st=S(); best=1e9
    for _ in range(5):
        t=time.perf_counter()
        for _ in range(400): m.simulate_step(st,1.0,-3.0,2.0,0.0,50.0,external_heat_kw=1.5)
        best=min(best,(time.perf_counter()-t)/400*1e6)
    print(f"{name:16s} worst step-vs-batch gap {worst[name]:.2e} K   {best:6.1f} us/step")
