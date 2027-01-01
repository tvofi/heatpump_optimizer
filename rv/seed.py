import os,sys
sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),"tests/hastub")]
from dataclasses import replace
from custom_components.heatpump_optimizer import emitters as E, mixing_valve, emitter_learning as L, emitters
from custom_components.heatpump_optimizer.thermal_model import ThermalModel,ThermalParameters,ThermalState
M=sorted(mixing_valve.THROTTLING_MODES)[0]
p=replace(ThermalParameters(),mixing_valve_mode=M,valve_flow_written=True,two_zone_enabled=False,lower_floor_emitter="radiators")
for pos in (None,.05,.1,.2,.4,.6,1.):
 x=L.EmitterLearner(); x.load(None,p,None if pos is None else {"position":pos}); u=x.in_use(p); d=x.as_dict(); ev=0.
 if "emitter_evidence" in p.__dataclass_fields__: u,ev=u; q=replace(p,emitter_output=u,emitter_evidence=ev)
 else: q=replace(p,emitter_output=u)
 y=L.EmitterLearner(); y.load(d,p); print("seed",pos,u,"count",d.get("count"),"again",y.in_use(p),"flow -15",round(float(ThermalModel(q).flow_target_for_indoor(21.,-15.)),1))
C=E.EMITTER_FAN_CONVECTORS; z=(("upper",(E.Emitter(C),)),("lower",(E.Emitter("floor"),)))
b=ThermalParameters(two_zone_enabled=True,upper_floor_emitter="radiators",lower_floor_emitter="floor",zone_emitters=z)
for n,k in (("plain",{}),("fans still",dict(still_fans=("upper",))),("part open",dict(emitter_open_part=.5))):
 for buf in (35.,750.):
  p=replace(b,**k); p.buffer_tank_volume=buf; st=ThermalState(room_temperature=20.5,upper_floor_temperature=20.5,lower_floor_temperature=20.5,slab_temperature=23.,buffer_tank_temperature=38.,outdoor_temperature=-5.)
  for i in range(40): st=ThermalModel(p).simulate_step(st,2.,-5.,dt_hours=.25)
  print("no valve",n,buf,round(st.upper_floor_temperature,6),round(st.lower_floor_temperature,6),round(st.buffer_tank_temperature,6), "flow",round(float(ThermalModel(p).flow_target_for_indoor(21.,-5.)),4))
