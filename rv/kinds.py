"""Reviewer: houses the designer did not run (combi, second source, several kinds, unanswered floors, fans, zone groups, one direct slab),
no samples, flow written: curve this tree writes, by pump, loss, learned loss, weather. kinds.py > out"""
import os,sys,itertools
sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),"tests/hastub")]
from dataclasses import replace
from custom_components.heatpump_optimizer import emitters as E, mixing_valve, zone_groups as Z
from custom_components.heatpump_optimizer.thermal_model import ThermalModel,ThermalParameters
M=sorted(mixing_valve.THROTTLING_MODES)[0]; R,F,C=E.EMITTER_RADIATORS,E.EMITTER_FLOOR,E.EMITTER_FAN_CONVECTORS
one=dict(two_zone_enabled=False,lower_floor_emitter=F); two=dict(two_zone_enabled=True,upper_floor_emitter=R,lower_floor_emitter=F)
def L(*k,z="house"): return (z,tuple(E.Emitter(*(x if isinstance(x,tuple) else (x,))) for x in k))
H={"combi 1F":dict(one,one_store=True),"combi 1R":dict(one,lower_floor_emitter=R,one_store=True),"combi RF":dict(two,one_store=True),
"second RF":dict(two,second_source=True),"1 R+F":dict(one,zone_emitters=(L(R,F),)),"1 C+F":dict(one,zone_emitters=(L(C,F),)),"1 R+C":dict(one,lower_floor_emitter=R,zone_emitters=(L(R,C),)),
"1 R5kW+F":dict(one,zone_emitters=(L((R,5.),F),)),"1 R+F60":dict(one,zone_emitters=(L(R,(F,60.)),)),"1 C":dict(one,lower_floor_emitter=R,zone_emitters=(L(C),)),
"R+F over F":dict(two,upper_floor_emitter=F,zone_emitters=(L(R,F,z="upper"),)),"R over R+F":dict(two,zone_emitters=(L(R,F,z="lower"),)),"2z unanswered":dict(two_zone_enabled=True,upper_floor_emitter=None,lower_floor_emitter=None),
"RF slab direct":dict(two,slab_fed_direct=True),"groups RF":dict(two,g=1),"groups FF":dict(two,upper_floor_emitter=F,g=1),"groups RR":dict(two,lower_floor_emitter=R,g=1)}
if __name__=="__main__":
 for n,h in H.items():
  for kw,l,s,o in itertools.product((1.5,3.,5.,8.),(.10,.20,.30),(.6,1.,1.5),(-20.,-10.,0.)):
   h2={k:v for k,v in h.items() if k!="g"}
   if l*s*(21-o)>kw*3.5: continue
   try:
    p=replace(ThermalParameters(),mixing_valve_mode=M,valve_flow_written=True,max_electrical_power=kw,heat_loss_coefficient=l,upper_floor_heat_loss=l*.5,lower_floor_heat_loss=l*.5,house_heat_loss_scale=s,**h2)
    if "g" in h: p=replace(p,zone_groups=Z.legacy_zone_groups(p)); assert p.nzone_active
    print(n.replace(" ","_"),kw,l,s,int(o),round(float(ThermalModel(p).flow_target_for_indoor(21.,o)),2))
   except Exception as e: print(n.replace(" ","_"),"ERR",type(e).__name__,str(e)[:80].replace(" ","_")); break
