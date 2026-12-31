"""A field assigned at each executed line of _PreparedPlant.__init__ (sys.settrace), then the next step held against a fresh model."""
import sys; from common import *; load(sys.argv[1])
from heatpump_optimizer.thermal_model import ThermalModel
from heatpump_optimizer import zone_physics as zp
code=zp._PreparedPlant.__init__.__code__; F=("buffer_max_temp","buffer_tank_volume","slab_heat_transfer","radiator_power_fraction","max_electrical_power","tank_room_temp")
def run(mk,S,fld,k,late):
    p=mk(); m=ThermalModel(p); n=[0]; hit=[]
    def loc(fr,ev,a):
        if ev=="line":
            if n[0]==k: hit.append(1); setattr(p,fld,getattr(p,fld)*1.6)
            n[0]+=1
        return loc
    sys.settrace(lambda fr,ev,a: loc if fr.f_code is code else None)
    if late: o=zp._stamp
    try: m.simulate_step(S,1.0,0.0)
    finally: sys.settrace(None)
    if late: m._prepared_plant.stamp=zp._stamp(p)   # null control: stamp taken after the copy
    return bool(hit), out(m,S,False)==out(ThermalModel(copy.deepcopy(p)),S,False)
for late in (False,True):
    hits=stale=0
    for H,mk,S in houses():
        for fld in F:
            k=0
            while True:
                h,ok=run(mk,S,fld,k,late)
                if not h: break
                hits+=1; stale+=not ok; k+=1
    print("stamp late (null control)" if late else "head","edits placed",hits,"stale",stale)
