"""Reviewer: a home that updates with stored samples. make: records written by the base learner, by kind, pump, true strength (x first figure), hours.
read: the flow this tree writes at -15 and -5 C from each record, and the strength in use."""
import os,sys,json
sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),"tests/hastub")]
from dataclasses import replace
from custom_components.heatpump_optimizer import emitters as E, mixing_valve, emitter_learning as L
from custom_components.heatpump_optimizer.thermal_model import ThermalModel,ThermalParameters
M=sorted(mixing_valve.THROTTLING_MODES)[0]
def house(kind,kw,loss):
 return replace(ThermalParameters(),mixing_valve_mode=M,valve_flow_written=True,max_electrical_power=kw,heat_loss_coefficient=loss,two_zone_enabled=False,lower_floor_emitter=kind)
def grid():
 for kind in ("radiators","floor"):
  for kw,loss in ((3.,.2),(5.,.15),(5.,.3)):
   for s in (.5,1.,2.,4.):
    for n in (1,2,6,24): yield kind,kw,loss,s,n
if sys.argv[1]=="make":
 out={}
 for kind,kw,loss,s,n in grid():
  p=house(kind,kw,loss); spec=L.zone_specs(p)[0]; lr=L.EmitterLearner(); lr.ensure_specs(p); load=E.configured_loss(p)*26.; slab=21.+load/spec.slab_transfer_kw_per_k if spec.has_slab else None
  lo,hi=21.,120.
  for _ in range(60):
   mid=(lo+hi)/2; lo,hi=(mid,hi) if s*L._zone_unit_draw(spec,mid,21.,slab,1.)[0]<load else (lo,mid)
  q=0
  while lr.count<n and q<400:
   lr.observe(p,L.make_sample(p,q/4,tank_c=hi,outlet_c=hi,rooms_c=(21.,),outdoor_c=-5.,pump_heat_kw=load+float(L.buffer_loss_kw(p,hi)),pump_on=True,has_heat_meter=True,has_outlet=True,room_frozen=True)); q+=1
  out[f"{kind} {kw} {loss} {s} {n}"]=lr.as_dict()
 json.dump(out,sys.stdout)
else:
 for k,raw in json.load(sys.stdin).items():
  kind,kw,loss,s,n=k.split(); p=house(kind,float(kw),float(loss)); x=L.EmitterLearner(); x.load(raw,p,metered=True); u=x.in_use(p); ev=0.
  if u and isinstance(u[0],tuple) and u[0] and isinstance(u[0][0],tuple): u,ev=u
  q=replace(p,emitter_output=u,**({"emitter_evidence":ev} if "emitter_evidence" in p.__dataclass_fields__ else {})); t=replace(p,emitter_output=(("house",float(s)),),**({"emitter_evidence":1.} if "emitter_evidence" in p.__dataclass_fields__ else {}))
  f=lambda a,o: float(ThermalModel(a).flow_target_for_indoor(21.,o))
  print(k,raw["count"],round(dict(u).get("house",0.),3),*(round(f(q,o),1) for o in (-15.,-5.)),round(f(t,-15.),1))
