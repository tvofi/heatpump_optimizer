import sys, math, inspect
sys.path[:0]=['custom_components','tests/hastub','tests']
import numpy as np
from dataclasses import replace
from heatpump_optimizer import valve_store as v, mixing_valve as mv, thermal_model as tm, const
from heatpump_optimizer.thermal_model import *
from heatpump_optimizer.thermal_model import WeatherSeries
print('sig',inspect.signature(ThermalModel.simulate_trajectory))
def P(two,lay=None,frac=.5,**k):
    p=ThermalParameters(); p.mixing_valve_mode=mv.MODE_MANUAL; p.mixing_valve_target=21.; p.buffer_tank_volume=750.
    p.two_zone_enabled=two; p.radiator_power_fraction=frac
    if lay: p.topology_layout_override=lay
    for a,b in k.items(): setattr(p,a,b)
    return p
D='valve_upper_direct_slab'
for f in ((.3,.5,.7,.9) if hasattr(v,"valve_flow_set") else ()):
    print('flow frac',f,{n:[v.valve_flow_set(P(True,l,f),21.,-5.,a,ua,b) for a,ua,b in ((.1,.5,.08),(.18,1.,.08))] for n,l in (('direct',D),('fed',None))})
def ledger(two,lay,hyb,dt,leak=True,hours=24.):
    kw={} if leak else dict(internal_gains=0.,heat_loss_coefficient=0.,upper_floor_heat_loss=0.,lower_floor_heat_loss=0.,buffer_tank_heat_loss_coefficient=0.)
    p=P(two,lay,**kw); m=ThermalModel(p); n=int(round(hours/dt))
    s=ThermalState(room_temperature=20.,slab_temperature=22.,upper_floor_temperature=20.,lower_floor_temperature=20.,buffer_tank_temperature=30.,outdoor_temperature=-5.)
    src=v.SecondSource(capacity_kw=np.full(n,6.),design_spread_k=5.) if hyb else None
    t=m.simulate_trajectory(s,np.full(n,1.),WeatherSeries(outdoor_temps=np.full(n,-5.),second_source=src),dt_hours=dt)
    room,slab,up,lo,buf,ref=[np.asarray(x) for x in t[:6]]; q=np.asarray(t[7]) if t[7] is not None else np.zeros(n)
    try: cop=m.calculate_cop(-5.)
    except Exception as e: cop=None
    mid=lambda x:(x[:-1])
    h=lambda x:float(x[-1]-x[0])
    if two:
        u1,u2=(p.upper_floor_heat_loss,p.lower_floor_heat_loss)
        store=p.upper_floor_thermal_mass*h(up)+p.lower_floor_thermal_mass*h(lo)
        loss=float((u1*(mid(up)+5)+u2*(mid(lo)+5)).sum()*dt)
    else:
        store=p.room_thermal_mass*h(room); loss=float((p.heat_loss_coefficient*(mid(room)+5)).sum()*dt)
    store+=p.slab_thermal_mass*h(slab)+v.buffer_capacity(p)*h(buf)
    loss+=float((p.buffer_tank_heat_loss_coefficient*(mid(buf)-p.buffer_room_temp)).sum()*dt)
    return dict(store=store,loss=loss,gains=p.internal_gains*hours,source=float(q.sum()*dt),refused=float(ref.sum()*dt),cop=cop,room=float(room[-1]))
for leak in (True,):
  for name,a in dict(null1=(False,None,False),null2=(True,None,False),hybrid1=(False,None,True),hybrid2=(True,None,True),direct=(True,D,False)).items():
    for dt in (.25,.05,.01):
      r=ledger(*a,dt,leak)
      need=r['store']+r['loss']-r['gains']-r['source']   # = pump heat - refused if nothing is lost
      print('leak' if leak else 'closed',name,dt,'implied pump kWh/day %.6f'%need,{k:(round(x,5) if x is not None else None) for k,x in r.items()})
