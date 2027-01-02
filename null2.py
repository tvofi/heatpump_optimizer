"""null2.py <tree> <out>: kinds the builder's null did not run; a day's walk, a 12 h plan and the learner's stored record, each hashed."""
import os,sys,json,hashlib,warnings,dataclasses,datetime as D
for k in("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[k]="1"
warnings.filterwarnings("ignore"); tree,out=sys.argv[1:]; R=os.environ["WT"]+"/"+tree
sys.path[:0]=[R+"/tests",R+"/tests/hastub",R+"/custom_components"]
import numpy as np
from dataclasses import replace
from heatpump_optimizer.thermal_model import ThermalParameters as P,ThermalModel as M,ThermalState as S
from heatpump_optimizer.zone_groups import ZoneGroupSpec as G
from heatpump_optimizer import emitter_learning as EL, zone_learning as ZL, emitters as E
from heatpump_optimizer.optimizer import HeatPumpOptimizer as O,OptimizationConfig as C
from profiles import solve_inputs
def cfg(two,up,lo,**k):
    c={"two_zone_mode":"on" if two else "off","heat_pump_max_power":5.0,"buffer_tank_volume":500.,"dhw_enabled":False,"zone_emitters":{"upper":[{"kind":x} for x in up],"lower":[{"kind":x} for x in lo]} if two else {"house":[{"kind":x} for x in lo]}}
    if two and up[0]!="fan_convectors": c["upper_emitter"]=up[0]
    if lo[0]!="fan_convectors": c["lower_emitter"]=lo[0]
    c.update(k); return c
g=(G("a","A",ua_share=1,emitter_share=1),G("b","B",ua_share=1.5,emitter_share=2,emitter_kind="slab",slab_mass_kwh_per_k=6.,slab_transfer_kw_per_k=.6),G("c","C",ua_share=.5,emitter_share=.7))
H={}
for valve in("none","manual","smart_write"):
  for dhw in(False,True):
    b=dict(mixing_valve_mode=valve,dhw_enabled=dhw); t=f"{valve}/{'dhw' if dhw else '-'}"
    H[t+"/groups"]=(cfg(False,[],["floor"],**b),dict(zone_groups=g)); H[t+"/groups-tank"]=(cfg(False,[],["floor"],**{**b,"buffer_tank_volume":0.}),dict(zone_groups=g[:2]))
    H[t+"/fans-still"]=(cfg(True,["fan_convectors"],["floor"],**b),dict(still_fans=("upper",)))
    H[t+"/fans-still-1z"]=(cfg(False,[],["radiators","fan_convectors"],**b),dict(still_fans=("house",)))
    H[t+"/closed"]=(cfg(True,["radiators"],["floor"],**b),dict(zone_water_moves=(("upper",False),("lower",True))))
    H[t+"/half"]=(cfg(True,["radiators"],["floor"],**b),dict(emitter_open_part=.5))
    H[t+"/mixedzone"]=(cfg(True,["radiators","floor"],["floor","fan_convectors"],**b),{})
    H[t+"/strength"]=(cfg(True,["radiators"],["floor"],**b),dict(emitter_output=(("upper",1.3),("lower",.8))))
    H[t+"/combi"]=(cfg(True,["radiators"],["floor"],**b,heating_source_store="combi"),dict())
    H[t+"/wood"]=(cfg(True,["radiators"],["floor"],**{**b,"wood_furnace_enabled":True,"wood_tank_volume":500.,"wood_tank_top_entity":"sensor.w"}),{})
    H[t+"/small"]=(cfg(True,["radiators"],["radiators"],**{**b,"buffer_tank_volume":20.}),{})
    H[t+"/direct"]=(cfg(True,["radiators"],["floor"],**b,topology_layout="valve_upper_direct_slab"),{})
    H[t+"/floorfits"]=(cfg(False,[],["floor"],**b),dict(max_electrical_power=3.,heat_loss_coefficient=.2))
h=lambda x:hashlib.sha256(json.dumps(x,default=str).encode()).hexdigest()[:12]
r={}
SH=int(os.environ.get("SH","0")); NS=int(os.environ.get("NS","1"))
for k,(c,o) in list(H.items())[SH::NS]:
    try:
        p=P.from_config(c)
        for a,v in o.items(): setattr(p,a,v)
        p=replace(p); m=M(p); s=S(room_temperature=20.,upper_floor_temperature=20.5,lower_floor_temperature=19.5,slab_temperature=23.,buffer_tank_temperature=38.,outdoor_temperature=-6.)
        if p.zone_groups and hasattr(s,"zone_temperatures"): pass
        w=[]; z=s
        for i in range(48):
            z=m.simulate_step(z,2.5 if i%8<5 else 0.,-6.+i*.05,dt_hours=.25); w.append([repr(float(v)) for v in(z.room_temperature,z.upper_floor_temperature,z.lower_floor_temperature,z.slab_temperature,z.buffer_tank_temperature)])
        u=m.update_slab_from_return_temp(dataclasses.replace(s),27.); ret=[repr(float(u.slab_temperature)),str(u.upper_slab_temperature)]
        calls=ZL.replay_params(p,(1.,.5,0.)[:len(p.zone_groups)]) if p.zone_groups else p
        cz=M(calls).simulate_step(s,2.5,-6.,dt_hours=.25); call=[repr(float(cz.room_temperature)),repr(float(cz.buffer_tank_temperature))]
        pl=None
        if "-" in k.split("/")[1] or k.startswith("none"):
            hz=np.arange(24)*.25
            x=O(M(p),C(horizon_hours=6,time_step_minutes=15,target_temp=20.,min_temp=18.,max_temp=22.)).optimize(inputs=solve_inputs(initial_state=s,prices=1+.5*np.sin(hz),outdoor_temps=-6+hz*.1,wind_speeds=np.zeros(24),precipitation=np.zeros(24),solar_radiation=np.zeros(24),start_time=D.datetime(2026,1,15,tzinfo=D.timezone.utc)))
            pl=[repr(float(v)) for v in x.power_schedule]
        r[k]=dict(walk=h(w),ret=h(ret),call=h(call),plan=h(pl),valve=E.mixing_valve.is_throttling(p.mixing_valve_mode),end=w[-1][0][:6])
    except Exception as e: r[k]=dict(err=repr(e)[:200])
json.dump(r,open(out,"w"))
