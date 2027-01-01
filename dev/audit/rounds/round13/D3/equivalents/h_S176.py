# two slabs, no upper-slab reading yet: the thermostat reference day and the identification rollouts that open the house
import numpy as np, itertools
from custom_components.heatpump_optimizer import emitters as em, sysid, optimizer as op
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters, ThermalModel, ThermalState, WeatherSeries
SHOW=False
for mode,o,r in itertools.product(("none","manual"),(-10.0,5.0,25.0),(19.0,21.0,23.0)):
    p=ThermalParameters(two_zone_enabled=True); p.upper_floor_emitter=p.lower_floor_emitter=em.EMITTER_FLOOR; p.mixing_valve_mode=mode; p.buffer_tank_volume=200.0; p.mixing_valve_target=21.0
    m=ThermalModel(p); s=ThermalState(room_temperature=r,upper_floor_temperature=r+0.5,lower_floor_temperature=r-0.5,slab_temperature=r+2,buffer_tank_temperature=30.0,outdoor_temperature=o)
    if SHOW: print("opened",em.opened_house(p,s)[1].upper_slab_temperature)
    o_=op.HeatPumpOptimizer(m,op.OptimizationConfig())
    for n in (1,12):
        w=WeatherSeries(outdoor_temps=np.full(n,o),wind_speeds=np.zeros(n),precipitation=np.zeros(n),solar_radiation=np.zeros(n))
        for st in (None,s):
            pw,e=o_._compute_baseline_power(w,s,0.25,start=st)
            print(mode,o,r,n,st is None,repr(pw.tolist()),e.upper_slab_temperature,e.room_temperature,e.slab_temperature)
    a=sysid._simulate_slab_path(0.3,8.0,0.4,(5.0,0.8),r,np.array([1.0]*6),np.full(6,o),np.full(6,0.25),p) if True else 0
    print(np.asarray(a).tolist())
    print(sysid._predict_step_excursion_plant(sysid.HousePlant(0.3,8.0,0.4,5.0,0.8),r,o,2.0,2.0,2.0,0.25,m))
