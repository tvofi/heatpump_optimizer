"""Zone groups and two zones: learner separates zones; closed groups; flow-meter-zero loop."""
import sys,types; import learner_sim as L; EL,E=L.EL,L.E; import numpy as np
from dataclasses import replace
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters
from custom_components.heatpump_optimizer import const as K, valve_store as V
def sim(p,true,days=21,day=True):
    lr=EL.EmitterLearner(); lr.ensure_specs(p); sp=EL.zone_specs(p); C=E.buffer_capacity(p); T=50.; on=False; h=0.; n=len(sp)
    ex=np.array(EL._exchange_matrix(p)); room=[21.]*n; slab=[24.]*n; w=36.; ds=.025
    for _ in range(days*96):
        out=-8+3*np.sin(2*np.pi*h/24); want=39.+3*np.sin(h/9)+4*(21-np.mean(room)); on=T<=44 or (on and T<54); ek=0.; tot=0.
        for _ in range(10):
            w=min(T,want); d=[]
            for k,z in enumerate(sp):
                x=max(0.,w-(slab[k] if z.has_slab else room[k])); d.append(true[k]*z.first_total*x*E.steepening(x,z.first_values[0][2]))
            hp=max(9.,1.6*sum(d)) if on else 0.; T+=ds*(hp-sum(d)-float(V.buffer_loss_kw(p,T)))/C; ek+=hp*ds; r0=list(room)
            for k,z in enumerate(sp):
                q=d[k]
                if z.has_slab: q=z.slab_transfer_kw_per_k*(slab[k]-r0[k]); slab[k]+=ds*(d[k]-q)/z.slab_mass_kwh_per_k
                room[k]+=ds*(q+z.internal_gain_kw-z.configured_loss_kw_per_k*(r0[k]-out)-sum(ex[k][j]*(r0[k]-r0[j]) for j in range(n)))/z.air_mass_kwh_per_k
        h+=.25
        lr.observe(p,EL.make_sample(p,h,tank_c=T,outlet_c=w,rooms_c=tuple(room),outdoor_c=out,pump_heat_kw=ek/.25,pump_on=on,has_heat_meter=True,has_outlet=True,room_frozen=not day))
    tot=sum(float(a)*z.first_total for a,z in zip(lr.scales,sp)); tt=sum(a*z.first_total for a,z in zip(true,sp))
    return [round(float(x),3) for x in lr.scales],lr.count,lr.zone_counts,lr.reason,round(100*(tot/tt-1),1),"rooms",[round(x,1) for x in room]
two=ThermalParameters(two_zone_enabled=True,upper_floor_emitter=E.EMITTER_RADIATORS,lower_floor_emitter=E.EMITTER_FLOOR,mixing_valve_mode="manual",buffer_tank_volume=500.,max_electrical_power=4.)
for t in ((.5,.5),(.4,1.2),(1.5,.6)):
  for dy in (True,False): print("two zones true",t,"day source",dy,"->",sim(two,t,day=dy),"(scales, windows, reason, total error %)")
class Rd:
    def read(s,k):
        v={K.CONF_VALVE_OUTLET_TEMP_ENTITY:22.,K.CONF_BUFFER_TANK_TEMP_ENTITY:45.,K.CONF_INDOOR_TEMP_ENTITY:20.6,K.CONF_LOWER_FLOOR_TEMP_ENTITY:20.6,K.CONF_HOUSE_FLOW_METER_ENTITY:0.}.get(k)
        return types.SimpleNamespace(ok=v is not None,ok_value=v,problem=None if v is not None else "not_configured")
    def read_bool(s,k): return types.SimpleNamespace(ok=False,flag=None)
st=types.SimpleNamespace(upper_floor_temperature=20.6,lower_floor_temperature=20.6,room_temperature=20.6)
print("house flow meter reads 0: water moves =",EL._read_zone_vectors(two,st,Rd(),types.SimpleNamespace(space_circulation_pump_entity=None),None)[2],"(the design voids the window)")
print("shift from the same reading:",V.observe_valve_shift(V.ValveCurveShift(),Rd(),V and __import__('custom_components.heatpump_optimizer.thermal_model',fromlist=['x']).ThermalModel(two),types.SimpleNamespace(**vars(st),outdoor_temperature=-8.),1.))
