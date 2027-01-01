# random plants with a source: trajectories incl. tanks exactly at the lift, at the curve, and large hot tanks
import hashlib, warnings, numpy as np
from custom_components.heatpump_optimizer import valve_store as vs, mixing_valve as mv
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters, ThermalModel, ThermalState, WeatherSeries
rng=np.random.default_rng(5); out=[]; hits=0
for k in range(400):
    p=ThermalParameters(two_zone_enabled=bool(k%2)); p.mixing_valve_mode=mv.MODE_MANUAL; p.mixing_valve_target=21.0
    p.buffer_tank_volume=float(rng.choice([35,100,300,750])); p.emitter_design_delta_t=float(rng.choice([10,15,25]))
    if k%3==0: p.emitter_evidence=0.5
    m=ThermalModel(p); o=float(rng.integers(-15,15)); f=m.flow_target_for_indoor(21.0,o)
    hold=[None,40.0,55.0][k%3]; lift=max(f,hold or 0)
    tank=float(rng.choice([lift,lift+1e-9,lift+0.5,lift+5,f,20.0,60.0])); r=float(rng.integers(18,24))
    s=ThermalState(room_temperature=r,upper_floor_temperature=r,lower_floor_temperature=r,slab_temperature=float(rng.choice([r,r+3,tank])),buffer_tank_temperature=tank,outdoor_temperature=o)
    cap=float(rng.choice([2.0,10.0,np.inf]))
    w=WeatherSeries(outdoor_temps=np.full(6,o),second_source=vs.SecondSource(capacity_kw=np.full(6,cap),hold_temp_c=hold,design_spread_k=5.0))
    t=m.simulate_trajectory_batch(s,np.vstack([np.zeros(6),np.full(6,1.0),np.full(6,3.0)]),w)
    out.append(np.concatenate([t[n].ravel() for n in ("room","buffer","source","upper","lower","slab")]))
a=np.concatenate(out); print("max decimals 9:",hashlib.md5((np.round(a,9)+0.0).tobytes()).hexdigest()); np.save("<tmp>" if False else "/dev/null",a) if False else None
print("exact:",hashlib.md5(a.tobytes()).hexdigest()); print("finite",bool(np.isfinite(a).all()))
