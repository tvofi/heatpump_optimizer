"""Reviewer probe of the two strict-xfail cells: is the measured start really an equilibrium, and what is each cost?"""
import sys,os
R=os.environ['HOME']+'/wt'; sys.path[:0]=[R+'/tests/hastub',R+'/tests',R+'/custom_components']
os.chdir(R)
import numpy as np, physics_metamorphic as P
from heatpump_optimizer import optimizer as O, thermal_model as T
r=P._flat_solve(True,'none',0.0,1.5)
print('2z base',r.baseline_cost,'pred',r.predicted_cost,'def',r.deferred_energy_cost,'sav',r.predicted_savings)
for k in ('room_temp_trajectory','slab_temp_trajectory','buffer_temp_trajectory','power_schedule'): print(k,np.round(getattr(r,k),2))
m=T.ThermalModel(T.ThermalParameters.from_config({**P.house(two_zone=True,dhw=False,mixing_valve_mode='none')})); m.params.dhw_enabled=False
q,tl,ts=P._two_zone_equilibrium(m,21.0,0.0); cop=m.marginal_cop(0.0,'buffer',None)
print('eq q',q,'tl',tl,'ts',ts,'cop',cop,'eq cost 8h',q/cop*8*1.5, 'Cbuf',m.params.buffer_tank_thermal_mass)
for b in (40.0,30.0,35.0):
  s=T.ThermalState(room_temperature=21.,upper_floor_temperature=21.,lower_floor_temperature=tl,slab_temperature=ts,outdoor_temperature=0.,buffer_tank_temperature=b)
  w=T.WeatherSeries(outdoor_temps=np.zeros(16),wind_speeds=np.zeros(16),precipitation=np.zeros(16))
  t=m.simulate_trajectory(s,np.full(16,q/cop),w,dt_hours=.5)
  print('hold eq power, buf0',b,'room',t[0][[0,-1]],'slab',t[1][[0,-1]],'up',t[2][[0,-1]],'lo',t[3][[0,-1]],'buf',np.round(t[4],2)[[0,1,-1]])
h=O._thermostat_held_state(m,s,w,21.0); print('thermostat held',h)
v=P._flat_solve(False,'smart_read',0.0,1.5,carnot=True)
print('1z valved base',v.baseline_cost,'pred',v.predicted_cost,'def',v.deferred_energy_cost,'sav',v.predicted_savings,'pw',np.round(v.power_schedule,2),'room',np.round(v.room_temp_trajectory,2)); 
for c in (False,):
  v=P._flat_solve(False,'smart_read',0.0,1.5,carnot=c); print('carnot',c,'sav',v.predicted_savings,'def',v.deferred_energy_cost,'buf',v.buffer_temp_trajectory[-1])
