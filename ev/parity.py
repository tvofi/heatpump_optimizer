"""Bitwise walk of every drawn install and random houses WITHOUT zone groups: one digest per case."""
import sys,hashlib,random,json
sys.path[:0]=["tests","tests/hastub","custom_components"]
import numpy as np, plant_cells as pc
from heatpump_optimizer import const as c, thermal_model as tm
from heatpump_optimizer.valve_store import SecondSource
rng=random.Random(7); nr=np.random.default_rng(7)
def dig(*xs):
    h=hashlib.sha256()
    for x in xs:
        h.update(repr(x).encode() if not isinstance(x,np.ndarray) else x.astype(float).tobytes())
    return h.hexdigest()[:16]
cells=[(l,dict(cf)) for l,cf in pc.cells()]
rng.shuffle(cells)
kinds={}; out={}
for i,(label,cf) in enumerate(cells[:900]):
    p=tm.ThermalParameters.from_config(cf)
    if i%3: 
        p.two_zone_enabled=True
        p.upper_floor_thermal_mass=rng.uniform(.3,8); p.lower_floor_thermal_mass=rng.uniform(.3,8)
        p.inter_zone_transfer=rng.uniform(0,1.5); p.radiator_power_fraction=rng.uniform(0,1)
    if i%2: p.mixing_valve_mode=rng.choice(["none","manual","smart_write"])
    p.slab_thermal_mass=rng.uniform(.5,12); p.slab_heat_transfer=rng.uniform(.05,2)
    p.buffer_tank_volume=rng.choice([50.,100.,300.,750.])
    if i%4==0: p.pump_max_outlet_c=rng.choice([45.,55.])
    p.clamp(); m=tm.ThermalModel(p)
    wood=rng.choice([None,30.,55.,80.])
    st=tm.ThermalState(room_temperature=20.5,slab_temperature=rng.uniform(19,32),upper_floor_temperature=rng.uniform(17,24),lower_floor_temperature=rng.uniform(15,24),buffer_tank_temperature=rng.uniform(18,60),wood_tank_temperature=wood)
    n=12; two=p.two_zone_enabled
    w=tm.WeatherSeries(outdoor_temps=nr.uniform(-20,15,n),wind_speeds=nr.uniform(0,12,n),precipitation=nr.uniform(0,3,n),solar_radiation=nr.uniform(0,500,n),humidity=nr.uniform(40,100,n),
        external_heat_kw=nr.uniform(0,8,n) if i%2 else None, buffer_exo_kw=nr.uniform(-6,4,n) if i%5==0 else None,
        second_source=SecondSource(capacity_kw=nr.uniform(0,6,n),hold_temp_c=60.,design_spread_k=10.) if i%7==0 else None,
        room_heat_kw=nr.uniform(0,2,(n,2)) if i%6==0 and two else None)
    P=nr.uniform(0,p.max_electrical_power,(3,n)); P[:,::4]=0
    b=m.simulate_trajectory_batch(st,P,w,valve_targets=nr.uniform(20,24,n) if i%2 else None)
    s=m.simulate_trajectory(st,P[1],w)
    one=m.simulate_step(st,float(P[0,1]),-3.,4.,1.,120.,rng.choice([.25,1.]),external_heat_kw=2.,measured_heat_kw=rng.choice([None,3.]),hour_of_day=7.,house_heat_kw=rng.choice([None,None,2.]))
    names=("room_temperature","slab_temperature","upper_floor_temperature","lower_floor_temperature","buffer_tank_temperature","wood_tank_temperature")
    out[f"{i}|{label}"]=dig(*[b[k] if isinstance(b[k],np.ndarray) else repr(b[k]) for k in sorted(b)],*[x if isinstance(x,np.ndarray) else repr(x) for x in s],[float(getattr(one,k)) if getattr(one,k) is not None else None for k in names],m._step_buffer_refused,m._step_wood_refused,m._step_source_kw,m._step_emitter_kwh)
    k=(two,p.mixing_valve_mode!="none",p.topology_layout); kinds[str(k)]=kinds.get(str(k),0)+1
json.dump(out,open(sys.argv[1],"w")); print(len(out),len(set(out.values())),kinds)
