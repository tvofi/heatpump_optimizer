import inspect, numpy as np
from heatpump_optimizer import const as C, emitters as em, slab_seed
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries
R_,F_=C.EMITTER_RADIATORS,C.EMITTER_FLOOR
for n,f in {"one zone radiators":dict(lower_floor_emitter=R_,slab_thermal_mass=.3),"one zone floor":dict(lower_floor_emitter=F_),"one zone unset":{}, "two zones rad/rad":dict(two_zone_enabled=True,upper_floor_emitter=R_,lower_floor_emitter=R_),"two zones floor/rad":dict(two_zone_enabled=True,upper_floor_emitter=F_,lower_floor_emitter=R_)}.items():
    p=ThermalParameters(**f); m=ThermalModel(p); s=ThermalState(slab_temperature=22.,room_temperature=21.,upper_slab_temperature=25.); b=m.simulate_trajectory_batch(s,np.full((1,8),1.),WeatherSeries(outdoor_temps=np.zeros(8)))
    m.update_slab_from_return_temp(s,38.0); hot=m.simulate_trajectory_batch(ThermalState(slab_temperature=34.,room_temperature=21.,upper_slab_temperature=25.),np.zeros((1,1)),WeatherSeries(outdoor_temps=np.zeros(1)))["room"][0,-1]; cold=m.simulate_trajectory_batch(ThermalState(slab_temperature=22.,room_temperature=21.,upper_slab_temperature=25.),np.zeros((1,1)),WeatherSeries(outdoor_temps=np.zeros(1)))["room"][0,-1]
    print(f"{n:20s} floor_slabs {em.floor_slabs(p)} read_fields {em.read_fields(p)} slab track {b['slab'][0][:4].round(2)} after a 38 C return {s.slab_temperature} room moved by a loop 12 K hotter {hot-cold:.3f}")
print(inspect.getsource(em.read_fields)); print(inspect.getsource(em.floor_slabs)); 
import subprocess
