"""Reviewer: one step of a second-source house with both floors answered: what leaves the books, by weather and tank. Uses the suite's own residual."""
import sys,os
sys.path[:0]=[os.path.join(os.getcwd(),"tests"),os.path.join(os.getcwd(),"tests/hastub")]
import harness, physics_metamorphic as M, numpy as np
from dataclasses import replace
from heatpump_optimizer import thermal_model as tm, valve_store as vs, const
for name,ans in (("floors unanswered",{}),("radiators over floor",dict(upper_floor_emitter="radiators",lower_floor_emitter="floor")),("floor over floor",dict(upper_floor_emitter="floor",lower_floor_emitter="floor"))):
 w=[]
 for out in (-15.,-5.,5.):
  for tank in np.arange(18.,60.,.5):
   for cap in (1.,4.,20.):
    p=replace(tm.ThermalParameters(),two_zone_enabled=True,mixing_valve_mode="smart_read",second_source=True,buffer_tank_volume=300.,dhw_enabled=False,**ans); m=tm.ThermalModel(p)
    st=tm.ThermalState(room_temperature=20.5,slab_temperature=24.,outdoor_temperature=out,upper_floor_temperature=20.5,lower_floor_temperature=20.5,upper_slab_temperature=24. if "floor"==ans.get("upper_floor_emitter") else None,buffer_tank_temperature=float(tank))
    src=vs.SecondSource(capacity_kw=np.array([cap]),hold_temp_c=45.,design_spread_k=5.).at(0)
    nx=m.simulate_step(st,1.,out,0.,0.,0.,dt_hours=.05,source=src)
    e=M._step_energy_residual(m,st,nx,electrical_power=1.,outdoor_temp=out,wind_speed=0.,precipitation=0.,solar_radiation=0.,dt_hours=.05)
    w.append((abs(e)/.05,out,float(tank),cap,float(m._step_source_kw)))
 b=max(w); print(name,"worst leak kW %.5f at out %.0f tank %.1f cap %.0f source %.2f kW"%b,"| cells above 1e-6:",sum(x[0]>1e-6 for x in w),"of",len(w))
