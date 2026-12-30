"""Reviewer's A/B: one solve per scenario in one tree; every plan is priced by ONE judge tree's own booking of its result.
usage: ab.py <tree> <group> <out.jsonl>   PYTHONPATH=<tree>/tests:<tree>/tests/hastub"""
import os,sys,json,time
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[v]="1"
T=sys.argv[1]; sys.path[:0]=[T+"/tests",T+"/tests/hastub",T+"/custom_components"]
import numpy as np
from datetime import datetime
from profiles import prices,weather,house,solve_inputs
from heatpump_optimizer.thermal_model import ThermalModel,ThermalParameters,ThermalState
from heatpump_optimizer.optimizer import HeatPumpOptimizer,OptimizationConfig
import heatpump_optimizer; assert heatpump_optimizer.__file__.startswith(os.path.realpath(T)) or T in heatpump_optimizer.__file__
S=datetime(2026,1,15)
COMBI=dict(buffer_tank_volume=750.0,mixing_valve_mode="smart_write",valve_write_configured=True,buffer_max_temp=70.0,cop_flow_carnot=True,
           max_electrical_power=6.0,dhw_tank_volume=200.0,dhw_combi_tank_enabled=True,combi_dhw_effectiveness=0.85)
def groups(n):
    from heatpump_optimizer.zone_groups import ZoneGroupSpec as G
    sh=[1/n]*n if n==2 else [0.5,0.3,0.2]
    return tuple(G(k,k,emitter_share=s,ua_share=s,area_share=s) for k,s in zip("abc",sh))
def params(topo,dhw):
    p=ThermalParameters.from_config(house(two_zone=topo in("two","direct"),dhw=dhw))
    if topo=="direct": p=ThermalParameters.from_config(house(two_zone=True,dhw=dhw,buffer_tank_volume=0,mixing_valve_mode="none"))
    if topo=="combi1": p=ThermalParameters(two_zone_enabled=False,dhw_enabled=True,**COMBI)
    if topo=="combi2": p=ThermalParameters(two_zone_enabled=True,dhw_enabled=True,**COMBI)
    if topo in("nz2","nz3"):
        import dataclasses; p=dataclasses.replace(p,zone_groups=groups(int(topo[2])))
    p.dhw_enabled=dhw or topo.startswith("combi"); return p
DAYS=[("winter_typical","winter_cold"),("winter_moderate","winter_cold"),("winter_extreme","winter_cold"),("winter_narrow","shoulder"),("shoulder","winter_cold")]
def run(topo,dhw,day,floor):
    p=params(topo,dhw); m=ThermalModel(p)
    o=HeatPumpOptimizer(m,OptimizationConfig(horizon_hours=24,time_step_minutes=15,target_temp=21.0,min_temp=floor,max_temp=23.0))
    pr=prices(day[0],S); ot,wi,ra,so=weather(day[1],S)
    st=ThermalState(room_temperature=21.0,slab_temperature=22.0,outdoor_temperature=float(ot[0]),upper_floor_temperature=21.0,lower_floor_temperature=21.0,
                    buffer_tank_temperature=40.0,**({"dhw_temperature":50.0} if p.dhw_enabled else {}))
    t=time.perf_counter()
    r=o.optimize(inputs=solve_inputs(initial_state=st,prices=pr,outdoor_temps=ot,wind_speeds=wi,precipitation=ra,solar_radiation=so,start_time=S))
    dt=time.perf_counter()-t
    pw=np.asarray(r.power_schedule,float); dw=np.asarray(r.dhw_power_schedule,float) if p.dhw_enabled else np.zeros(96)
    rooms=[np.asarray(x,float) for x in (r.zone_temps.values() if topo.startswith("nz") else (r.upper_temp_trajectory,r.lower_temp_trajectory) if p.several_zones else (r.room_temp_trajectory,))]
    kh=lambda lim: float(sum(np.maximum(0,lim-x[1:]).sum() for x in rooms)*.25)
    dt_=np.asarray(r.dhw_temp_trajectory,float) if p.dhw_enabled else np.array([np.nan])
    return dict(topo=topo,dhw=p.dhw_enabled,day="|".join(day),floor=floor,obj=float(r.objective_value),breach=float(getattr(r,"dhw_breach_cost",0) or 0),
        el=float(np.sum(pr*(pw+dw))*.25),space_kwh=float(pw.sum()*.25),dhw_kwh=float(dw.sum()*.25),deferred=float(getattr(r,"deferred_energy_cost",0) or 0),
        minroom=float(min(x.min() for x in rooms)),kh_floor=kh(floor),kh_target=kh(21.0),dhw_min=float(dt_.min()),dhw_end=float(dt_[-1]),
        cost=float(getattr(r,"predicted_cost",float("nan"))),saving=float(r.predicted_savings),status=str(getattr(r,"status","")),sec=dt,pw=pw.round(6).tolist(),dw=dw.round(6).tolist())
if __name__=="__main__":
    g=sys.argv[2]; cells={"two":("two",),"nz":("nz2","nz3"),"direct":("direct",),"combi":("combi1","combi2"),"one":("one",)}[g]
    with open(sys.argv[3],"w") as f:
        for topo in cells:
            for dhw in ((True,) if topo.startswith("combi") else (False,True)):
                for day in (DAYS if topo!="one" else DAYS[:3]):
                    for fl in ((17.0,20.0) if topo=="two" else (20.0,)):
                        try: x=run(topo,dhw,day,fl)
                        except Exception as e: x=dict(topo=topo,dhw=dhw,day="|".join(day),floor=fl,error=repr(e)[:300])
                        f.write(json.dumps(x)+"\n"); f.flush()
