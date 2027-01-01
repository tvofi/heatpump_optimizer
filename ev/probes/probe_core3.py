"""Reviewer's probe: own bit-equality matrix. usage: probe_core.py <part>/<parts>; cwd = tree. one JSON line per house."""
import os,sys,json,itertools
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
sys.path[:0]=["tests/hastub","tests","custom_components"]
import numpy as np
from dataclasses import replace, fields
from heatpump_optimizer import optimizer as om, emitters as em
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from profiles import solve_inputs
from heatpump_optimizer import const as K, thermal_model as tmod
from homeassistant.util import dt as dtu
from datetime import datetime,timezone
dtu.freeze(datetime(2026,1,15,6,0,tzinfo=timezone.utc))
N=16
wx=dict(outdoor_temps=np.linspace(-9,-2,N),wind_speeds=np.full(N,4.),precipitation=np.full(N,.2),solar_radiation=np.linspace(0,250,N))
class FD(datetime):
    @classmethod
    def now(cls,tz=None): return datetime(2026,1,15,6,0,tzinfo=tz)
    @classmethod
    def utcnow(cls): return datetime(2026,1,15,6,0)
import pkgutil,importlib,heatpump_optimizer as hp
for _n,_m in list(sys.modules.items()):
    if _n.startswith("heatpump_optimizer") and getattr(_m,"datetime",None) is datetime: _m.datetime=FD
F,R,G="floor","radiators","fan_convectors"
kinds1=[(F,),(R,),(G,),(F,R),(G,R)]
kinds2=[((R,),(F,)),((F,),(F,)),((R,),(R,)),((G,),(R,)),((G,R),(F,)),((R,),(F,R)),((F,R),(R,F)),((G,R),(G,R)),((F,F),(F,))]
tanks={"two_tank":{"_L":getattr(tmod,"TOPOLOGY_TWO_TANK_4WAY",None) or getattr(K,"TOPOLOGY_TWO_TANK_4WAY",None),"wood_tank_volume":750.0},"direct":{"_L":getattr(tmod,"TOPOLOGY_VALVE_UPPER_DIRECT_SLAB",None) or getattr(K,"TOPOLOGY_VALVE_UPPER_DIRECT_SLAB",None)},
 "combi_all":{"combi_store":K.COMBI_STORES[1] if hasattr(K,"COMBI_STORES") else "layered","_c":1},"buf_e1":{"_e":1.0}}
rows=[]
for v,(tn,t),dhw in itertools.product(("none","manual","smart_read","smart_write"),tanks.items(),(False,True)):
    for ks in kinds1: rows.append((f"1|{'+'.join(ks)}|{v}|{tn}|dhw{dhw:d}",dict(t,mixing_valve_mode=v,dhw_enabled=dhw),[ks],dhw))
    for ks in kinds2: rows.append((f"2|{'+'.join(ks[0])}/{'+'.join(ks[1])}|{v}|{tn}|dhw{dhw:d}",dict(t,mixing_valve_mode=v,dhw_enabled=dhw,two_zone_mode="on"),list(ks),dhw))
def flat(x):
    if isinstance(x,(list,tuple,np.ndarray)): return [flat(y) for y in x]
    return float(x).hex() if isinstance(x,(float,np.floating)) else repr(x)
if __name__=="__main__":
    k,n=map(int,sys.argv[1].split("/"))
    for name,cfg,lists,dhw in rows[k::n]:
        cfg=dict(cfg); L=cfg.pop("_L",None); ev=cfg.pop("_e",0.0); cfg.pop("_c",0); z=["house"] if len(lists)==1 else ["upper","lower"]
        cfg["zone_emitters"]={a:[{"kind":q} for q in l] for a,l in zip(z,lists)}
        an=["floor" if F in l else "radiators" for l in lists]; cfg.update(upper_floor_emitter=an[0],lower_floor_emitter=an[-1])
        try:
            p=replace(ThermalParameters.from_config(cfg),dhw_enabled=dhw,two_zone_enabled=len(lists)==2,emitter_evidence=ev,**({"topology_layout_override":L} if L else {}),**({"wood_tank_configured":True,"wood_tank_volume":750.0} if L and "two" in L else {}))
            m=ThermalModel(p); st=ThermalState(room_temperature=20.4,slab_temperature=23.,upper_floor_temperature=20.6,lower_floor_temperature=20.2,buffer_tank_temperature=33.,outdoor_temperature=-9.,dhw_temperature=48.)
            if "two_tank" in name: st.wood_tank_temperature=52.
            o=om.HeatPumpOptimizer(m,om.OptimizationConfig())
            r=o.optimize(inputs=solve_inputs(initial_state=st,prices=np.array([1.,2.,.5,1.4]*(N//4)),**wx))
            d={f.name:flat(getattr(r,f.name)) for f in fields(r) if "time" not in f.name.lower()}
            tt={f.name:[float(x) for x in np.ravel(getattr(r,f.name))] for f in fields(r) if "temp" in f.name and "traj" in f.name and getattr(r,f.name) is not None}
            print(json.dumps([name,d,dict(two=bool(p.two_tank_modelled),direct=bool(p.slab_fed_direct),one=bool(p.one_store),C=len(em.emitter_circuits(p)),cost=float(r.predicted_cost),base=float(getattr(r,"baseline_cost",float("nan")) or 0),temps={a:(min(b),max(b)) for a,b in tt.items() if b})]),flush=True)
        except Exception as e: print(json.dumps([name,"ERR "+type(e).__name__+": "+str(e)[:160],{}]),flush=True)
