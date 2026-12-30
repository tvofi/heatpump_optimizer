import sys,dataclasses,inspect,typing,math
sys.path[:0]=['custom_components','tests/hastub','tests']
import numpy as np
from datetime import datetime,timezone
from heatpump_optimizer import optimizer as o, valve_store as v, mixing_valve as mv, thermal_model as tm, emitters
from heatpump_optimizer.thermal_model import ThermalModel,ThermalParameters,ThermalState
FT=[c for n,c in vars(o).items() if inspect.isclass(c) and 'orecast' in n]
if len(sys.argv)<2:
    print(o.SolveInputs.__annotations__)
    for c in FT: print(c.__name__,[(f.name,f.default if f.default is not dataclasses.MISSING else 'REQ/fac') for f in dataclasses.fields(c)] if dataclasses.is_dataclass(c) else inspect.signature(c))
    print([ (n,m.__name__) for n,m in sys.modules.items() if n.startswith('heatpump_optimizer') and getattr(m,'valve_flow_set',None) is v.valve_flow_set]); sys.exit()
kind=sys.argv[1]; arm=sys.argv[2]
p=ThermalParameters(); p.mixing_valve_mode=mv.MODE_MANUAL; p.mixing_valve_target=21.; p.two_zone_enabled=True; p.buffer_tank_volume=750.
if kind=='direct': p.topology_layout_override='valve_upper_direct_slab'
new=v.valve_flow_set
def old(p,valve_target,outdoor_temp,heat_loss_coefficient,emitter_ua,lower_heat_loss_coefficient=0.,room_heat_kw=None,house=None):
    if not (p.two_zone_enabled and p.slab_fed_direct): return new(p,valve_target,outdoor_temp,heat_loss_coefficient,emitter_ua,lower_heat_loss_coefficient,room_heat_kw,house)
    t=(p.mixing_valve_target or p.comfort_ceiling) if valve_target is None else float(valve_target)
    return mv.flow_setpoint(target_temp=t,outdoor_temp=outdoor_temp,heat_loss_coefficient=heat_loss_coefficient+lower_heat_loss_coefficient,emitter_ua=emitter_ua,free_heat_kw=(sum(room_heat_kw) if room_heat_kw else 0.))
from heatpump_optimizer import zone_physics
if arm=='old':
    for m in (v,zone_physics,tm): m.valve_flow_set=old
m=ThermalModel(p); n=96; h=np.arange(n)/4
prices=1.+.6*np.sin(2*np.pi*(h-13)/24)+.4*((h%24>=17)&(h%24<20))
f=o.ForecastSeries(prices=prices,outdoor_temps=-5+3*np.sin(2*np.pi*(h-9)/24))
s=ThermalState(room_temperature=21.,slab_temperature=23.,upper_floor_temperature=21.,lower_floor_temperature=21.,buffer_tank_temperature=30.,outdoor_temperature=-5.)
r=o.HeatPumpOptimizer(m,o.OptimizationConfig()).optimize(inputs=o.SolveInputs(state=s,forecast=f,start_time=datetime(2026,1,10,tzinfo=timezone.utc)))
P=np.asarray(r.power_schedule); np.save(f'{sys.argv[3]}/{kind}-{arm}.npy',P)
print(kind,arm,'flow@-5 %.3f'%v.valve_flow_set(p,None,-5.,p.upper_floor_heat_loss,v.valve_ua(p),p.lower_floor_heat_loss),r.status,'kWh el %.3f cost %.3f'%(P.sum()/4,float((P*prices).sum()/4)),'room mean %.3f min %.3f end %.3f'%(np.mean(r.room_temp_trajectory),np.min(r.room_temp_trajectory),r.room_temp_trajectory[-1]),'tank end %.2f'%r.buffer_temp_trajectory[-1])
