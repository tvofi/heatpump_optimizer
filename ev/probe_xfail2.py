"""Reviewer probe: 2z null with a consistent blended-room equilibrium; 1z valved with a refill priced along the charge."""
import sys,os
R=os.environ['HOME']+'/wt'; sys.path[:0]=[R+'/tests/hastub',R+'/tests',R+'/custom_components']; os.chdir(R)
import numpy as np, inspect, physics_metamorphic as P
from heatpump_optimizer import optimizer as O, thermal_model as T
from harness import Results
which=sys.argv[1]
if which=='2z':
    print(inspect.getsource(O._thermostat_held_state)[:3500]); print(inspect.getsource(O._thermostat_demand)[:3500])
    m=T.ThermalModel(T.ThermalParameters.from_config(P.house(two_zone=True,dhw=False,mixing_valve_mode='none'))); m.params.dhw_enabled=False
    print('area ratio',m.params.upper_floor_area_ratio)
    w=T.WeatherSeries(outdoor_temps=np.zeros(16),wind_speeds=np.zeros(16),precipitation=np.zeros(16),solar_radiation=np.zeros(16))
    a=m.params.upper_floor_area_ratio
    # upper target such that the blend is 21
    f=lambda u:(lambda e:a*u+(1-a)*e[1]-21.0)(P._two_zone_equilibrium(m,u,0.0))
    lo,hi=18.,22.
    for _ in range(60):
        mid=(lo+hi)/2; lo,hi=(mid,hi) if f(mid)<0 else (lo,mid)
    for name,u in (('PR: upper=21',21.0),('blend=21',lo)):
        q,tl,ts=P._two_zone_equilibrium(m,u,0.0)
        for buf in (40.0,):
          for lohi in ((21.,21.),(19.,23.)):
            for room in (21.0,a*u+(1-a)*tl):
                s=T.ThermalState(room_temperature=room,upper_floor_temperature=u,lower_floor_temperature=tl,slab_temperature=ts,outdoor_temperature=0.,buffer_tank_temperature=buf)
                o=O.HeatPumpOptimizer(m,O.OptimizationConfig(horizon_hours=8.,time_step_minutes=30.,target_temp=21.,comfort_temp_day=21.,comfort_temp_night=21.,min_temp=lohi[0],max_temp=lohi[1],comfort_weight=50.,cycling_cost=0.))
                r=o.optimize(inputs=P.solve_inputs(initial_state=s,prices=np.full(16,1.5),outdoor_temps=np.zeros(16),start_time=P.datetime(2026,1,15,tzinfo=P._STHLM)))
                print(f'{name} u={u:.3f} lo={tl:.3f} room_in={room:.3f} band={lohi} base={r.baseline_cost:.3f} pred={r.predicted_cost:.3f} def={r.deferred_energy_cost:.3f} sav={r.predicted_savings:.4f} ({r.savings_percentage:.2f}%)')
                h=O._thermostat_held_state(m,s,w,21.0); print('   held upper',h.upper_floor_temperature,'lower',h.lower_floor_temperature,'slab',h.slab_temperature,'room',h.room_temperature,'buf',h.buffer_tank_temperature)
else:
    orig=O.HeatPumpOptimizer._deferred_energy_cost
    def spy(self,b,o,*a,**k):
        v=orig(self,b,o,*a,**k); c=k.get('caps'); print('  settle caps',c,'ref buf',round(b.buffer_tank_temperature,2),'plan buf',round(o.buffer_tank_temperature,2),'room',round(b.room_temperature,3),round(o.room_temperature,3),'slab',round(b.slab_temperature,3),round(o.slab_temperature,3),'->',v); return v
    O.HeatPumpOptimizer._deferred_energy_cost=spy
    v=P._flat_solve(False,'smart_read',0.0,1.5,carnot=True)
    print('base',v.baseline_cost,'pred',v.predicted_cost,'def',v.deferred_energy_cost,'sav',v.predicted_savings,v.savings_percentage); print('pw',np.round(v.power_schedule,2)); print('buf',np.round(v.buffer_temp_trajectory,2)); print('room',np.round(v.room_temp_trajectory,2))
    p=T.ThermalParameters.from_config(P.house(two_zone=False,dhw=False,mixing_valve_mode='smart_read')); p.dhw_enabled=False;p.cop_flow_carnot=True;m=T.ThermalModel(p)
    print('mass',p.buffer_tank_thermal_mass,'COP by store temp',[(t,round(m.marginal_cop(0.0,'buffer',t),3)) for t in (26.6,30,35,40,45,48.2,55)])
    O.HeatPumpOptimizer._deferred_energy_cost=orig
    v=P._flat_solve(False,'smart_read',0.0,1.5,carnot=False); print('carnot=False sav',v.predicted_savings,'def',v.deferred_energy_cost,'buf end',v.buffer_temp_trajectory[-1])
