import sys,random,time,warnings
sys.path[:0]=["tests","tests/hastub","custom_components"]
import numpy as np
from dataclasses import replace
from datetime import datetime
from heatpump_optimizer import thermal_model as tm, zone_groups as zg, zone_physics as zp, const as c, valve_store as vs
from heatpump_optimizer.valve_store import SecondSource
warnings.simplefilter("error")
rng=random.Random(3); nr=np.random.default_rng(3)
JOIN={c.CONF_TANK_COUPLING:c.TANK_COUPLING_JOINED,c.CONF_PUMP_INLET:c.PUMP_INLET_JOINING_PIPE}
def wx(n,cap=None):
    return tm.WeatherSeries(outdoor_temps=np.repeat(nr.uniform(-15,12,3),n//3),wind_speeds=np.repeat(nr.uniform(0,10,3),n//3),precipitation=np.zeros(n),solar_radiation=np.repeat(nr.uniform(0,300,3),n//3),humidity=np.full(n,80.),external_heat_kw=np.repeat(nr.uniform(0,4,3),n//3),second_source=cap)
def finer(w,f): return replace(w,**{k:(None if getattr(w,k) is None else np.repeat(getattr(w,k),f)) for k in("outdoor_temps","wind_speeds","precipitation","solar_radiation","humidity","external_heat_kw")})
# 1. two floors stated as groups against the older step, converging
bad=[];worst={}
for i in range(120):
    mode=("none","manual")[i%2]; wood=70. if i%4==1 else None
    p=tm.ThermalParameters.from_config({**(JOIN if i%8==1 else {}),c.CONF_MIXING_VALVE_MODE:mode,c.CONF_BUFFER_TANK_VOLUME:rng.choice([200.,500.]),**({c.CONF_WOOD_TANK_TOP_ENTITY:"sensor.w",c.CONF_WOOD_TANK_VOLUME:500.} if wood else {})})
    p.two_zone_enabled=True; p.upper_floor_thermal_mass=rng.uniform(2,8); p.lower_floor_thermal_mass=rng.uniform(2,8); p.inter_zone_transfer=rng.uniform(0,.5); p.radiator_power_fraction=rng.uniform(.2,.8); p.slab_thermal_mass=rng.uniform(3,10); p.clamp()
    g=replace(p,zone_groups=zg.legacy_zone_groups(p)); g.clamp(); 
    st=tm.ThermalState(room_temperature=21.,slab_temperature=25.,upper_floor_temperature=21.,lower_floor_temperature=21.,buffer_tank_temperature=38.,wood_tank_temperature=wood)
    n=12; w=wx(n); P=np.repeat(nr.uniform(0,p.max_electrical_power,3),4)[None]
    e=[]
    for f in (1,10):
        ww=finer(w,f); PP=np.repeat(P,f,axis=1)
        a=tm.ThermalModel(p).simulate_trajectory_batch(st,PP,ww,dt_hours=.25/f); b=tm.ThermalModel(g).simulate_trajectory_batch(st,PP,ww,dt_hours=.25/f)
        e.append(max(abs(float(a[k][0,-1]-b[k][0,-1])) for k in("upper","lower","slab","buffer")+(("wood",) if wood else ())))
    key=(mode,p.topology_layout,bool(p.zone_groups)); worst[p.topology_layout]=[max(x,y) for x,y in zip(worst.get(p.topology_layout,[0,0]),e)]
    if e[1]>max(.02,.25*e[0]): bad.append((i,p.topology_layout,[round(x,4) for x in e]))
print("1 convergence, worst K at 15 min and 1.5 min:",{k:[round(x,4) for x in v] for k,v in worst.items()},"not converging",bad[:5])
# 2. energy, envelope and scalar=batch on random K with every plumbing
res=0.; tres=0.; neq=0; cold=0; cnt={}
for i in range(240):
    K=rng.choice([1,2,3,5,9,16,32]); mode=("none","manual")[i%2]; wood=60. if i%4==1 else None
    gs=[]
    for k in range(K):
        slab=rng.random()<.5
        gs.append(zg.ZoneGroupSpec(f"g{k}",f"g{k}",thermal_mass_kwh_per_k=10**rng.uniform(-2,1),ua_share=rng.uniform(0.1,1),emitter_share=rng.uniform(0,1)+(k==0),emitter_kind="slab" if slab else "direct",slab_mass_kwh_per_k=rng.uniform(.5,5) if slab else 0.,slab_transfer_kw_per_k=rng.uniform(.05,1) if slab else 0.,bypasses_valve=(mode!="none" and wood is None and rng.random()<.3),solar_share=rng.random()+.01,area_share=rng.uniform(.1,1),exposure_factor=rng.choice([.5,1.]),adjacency=tuple((f"g{j}",10**rng.uniform(-2,.7)) for j in range(k) if rng.random()<.3)))
    p=tm.ThermalParameters.from_config({**(JOIN if i%8==1 else {}),c.CONF_MIXING_VALVE_MODE:mode,c.CONF_BUFFER_TANK_VOLUME:rng.choice([50.,300.]),**({c.CONF_WOOD_TANK_TOP_ENTITY:"sensor.w",c.CONF_WOOD_TANK_VOLUME:500.} if wood else {})})
    p=replace(p,zone_groups=tuple(gs)); p.clamp(); m=tm.ThermalModel(p); cnt[p.topology_layout]=cnt.get(p.topology_layout,0)+1
    st=tm.ThermalState(room_temperature=21.,slab_temperature=26.,buffer_tank_temperature=rng.uniform(20,60),wood_tank_temperature=wood,zone_temperatures=tuple(nr.uniform(12,26,K)),zone_slab_temperatures=tuple(nr.uniform(18,32,K)))
    n=12; cap=SecondSource(capacity_kw=np.full(n,3.),hold_temp_c=60.,design_spread_k=10.) if i%6==1 else None
    w=wx(n,cap); P=nr.uniform(0,p.max_electrical_power,(4,n))
    b=m.simulate_trajectory_batch(st,P,w)
    s=st
    for t in range(n):
        s=m.simulate_step(s,float(P[2,t]),float(w.outdoor_temps[t]),float(w.wind_speeds[t]),0.,float(w.solar_radiation[t]),external_heat_kw=float(w.external_heat_kw[t]),humidity=80.,source=None if cap is None else cap.at(t))
    if s.zone_temperatures!=tuple(b["zone_air"][2,:,-1].tolist()) or s.buffer_tank_temperature!=float(b["buffer"][2,-1]): neq+=1
    # house and tanks, one sub-step long steps
    z=zg.zone_arrays(p.zone_groups); d=.25/zp.nzone_substeps(p,z,.25,vs.two_tank_active(p,st)); L=zg.zone_loss(m,w.wind_speeds.tolist(),[0.]*n)
    ph=tm._nzone_pump_heat(m,P,P,w); run=zp.simulate_nzone(m,st,ph,w,(4,n),d,limits=None)
    if zp.nzone_substeps(p,z,d,vs.two_tank_active(p,st))==1:
        free,_=zp._free_heat(m,z,w.solar_radiation.tolist(),None,None)
        dE=(np.diff(run.air,axis=2)*z.c_air[None,:,None]).sum(1)+(np.diff(run.slab,axis=2)*z.c_slab[None,:,None]).sum(1)
        loss=((run.air[:,:,1:]-w.outdoor_temps)*L.T[None]).sum(1); pump=np.stack([ph(t,run.buffer[:,t]) for t in range(n)],1)
        if mode=="none": res=max(res,abs(dE-d*(pump+w.external_heat_kw+free.sum(1)-loss)).max())
        else:
            res=max(res,abs(dE-d*(run.emitted+free.sum(1)-loss)).max())
            tt=vs.two_tank_active(p,st); store=np.diff(run.buffer,axis=1)*vs.buffer_capacity(p)
            tin=pump+w.external_heat_kw-run.refused-(run.emitted-run.source)-vs.buffer_loss_kw(p,run.buffer[:,:-1])
            if tt: store=store+np.diff(run.wood,axis=1)*p.wood_tank_thermal_mass; tin=tin-run.wood_loss-run.wood_refused
            tres=max(tres,abs(store-d*tin).max())
    lo=min(float(np.min(w.outdoor_temps)),12.); cold+=bool(run.air.min()<lo-1e-9)
print("2 layouts",cnt,"| house balance kWh %.1e tank balance kWh %.1e | stepped differs from batch row: %d of 240 | below envelope: %d"%(res,tres,neq,cold))
# 3. a full solve on a grouped house
from profiles import solve_inputs
from heatpump_optimizer import optimizer as O
for K in (1,3,8):
    for mode in("none","manual"):
        p=tm.ThermalParameters.from_config({c.CONF_MIXING_VALVE_MODE:mode,c.CONF_BUFFER_TANK_VOLUME:300.})
        p=replace(p,zone_groups=tuple(zg.ZoneGroupSpec(f"g{k}",f"g{k}",thermal_mass_kwh_per_k=6./K) for k in range(K))); p.clamp()
        n=48; o=O.HeatPumpOptimizer(tm.ThermalModel(p),O.OptimizationConfig(horizon_hours=12,time_step_minutes=15)); t=time.process_time()
        try:
            r=o.optimize(inputs=solve_inputs(initial_state=tm.ThermalState(),prices=np.where(np.arange(n)<16,.5,1.5),outdoor_temps=np.zeros(n),wind_speeds=np.zeros(n),precipitation=np.zeros(n),solar_radiation=np.zeros(n),start_time=datetime(2026,1,15)))
            print("3 solve K",K,mode,"obj %.2f room %.2f..%.2f cpu %.1fs"%(r.objective_value,min(r.room_temp_trajectory),max(r.room_temp_trajectory),time.process_time()-t))
        except Exception as x: print("3 solve K",K,mode,repr(x)[:200])
