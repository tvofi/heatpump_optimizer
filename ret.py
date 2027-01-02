"""ret.py <tree>: one real coordinator cycle's judgement of a loop return 8 and 29 K over the room, by house and by answer: seeded?, the slabs after it"""
import sys,os; R=os.environ["WT"]+"/"+sys.argv[1]; sys.path[:0]=[R+"/tests",R+"/tests/hastub",R+"/custom_components"]
from types import SimpleNamespace as N
from heatpump_optimizer.thermal_model import ThermalParameters as P,ThermalModel as M,ThermalState as S
from heatpump_optimizer import slab_seed as Q, emitters as E
for two,up,lo in((0,None,"radiators"),(0,None,"floor"),(1,"radiators","floor"),(1,"floor","radiators"),(1,"floor","floor"),(1,"radiators","radiators"),(1,"fan_convectors","floor")):
  for ans in((None,"lower","upper") if two else (None,)):
    c={"two_zone_mode":"on" if two else "off","heat_pump_max_power":5.,"buffer_tank_volume":300.,"lower_emitter":lo,"zone_emitters":{"upper":[{"kind":up}],"lower":[{"kind":lo}]} if two else {"house":[{"kind":lo}]},"building_type":"1_plan_slab"}
    if two and up!="fan_convectors": c["upper_emitter"]=up
    if ans: c["floor_return_loop"]=ans
    p=P.from_config(c); out=[]
    for ret in(29.,50.):
        s=S(room_temperature=21.,upper_floor_temperature=21.,lower_floor_temperature=20.5,slab_temperature=24.,upper_slab_temperature=25. if up=="floor" else None)
        sig=N(defrosting=False,mode_observed=False,mode=None)
        lim=(False,) if not hasattr(Q,"loop_of") else (False,Q.above_room_limit(c,p))
        try: Q.seed(M(p),s,ret,sig,*lim)
        except AttributeError as e: print(e); raise
        out.append((ret,round(s.slab_temperature,1),s.upper_slab_temperature and round(s.upper_slab_temperature,1)))
    print(two,up,lo,ans,out,E.read_fields(p))
