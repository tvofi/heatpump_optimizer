"""ablate.py OFF: CPU of whole solves with one of the speed commit's memories taken out: none | cop | horizon | both. cwd = speed tree. One process per arm, arms run one after another."""
import sys,time
sys.path[:0]=['tests/hastub','tests','custom_components']
import numpy as np
from datetime import datetime
from profiles import solve_inputs, prices, weather, house
from heatpump_optimizer import thermal_model as tm, optimizer as om, zone_physics as zp
off=sys.argv[1]
if off in("horizon","both"):
    r=zp._PreparedPlant.horizon_ops
    def f(self,*a): self.horizon_cache.clear(); return r(self,*a)
    zp._PreparedPlant.horizon_ops=f
if off in("cop","both"):
    r2=tm._nzone_pump_heat
    def g(model,*a): model._direct_cop_cache=None; return r2(model,*a)
    tm._nzone_pump_heat=g
t0=datetime(2026,1,15)
def one(tz,dhw):
    p=tm.ThermalParameters.from_config(house(two_zone=tz,dhw=dhw)); p.dhw_enabled=dhw
    o=om.HeatPumpOptimizer(tm.ThermalModel(p),om.OptimizationConfig(horizon_hours=24,time_step_minutes=15,target_temp=21.,min_temp=17.,max_temp=23.))
    pr=prices("winter_typical",t0); ot,wi,ra,so=weather("winter_cold",t0)
    s=tm.ThermalState(room_temperature=21.,slab_temperature=22.,outdoor_temperature=float(ot[0]),upper_floor_temperature=21.,lower_floor_temperature=21.,buffer_tank_temperature=40.,dhw_temperature=50.)
    c=time.process_time(); r=o.optimize(inputs=solve_inputs(initial_state=s,prices=pr,outdoor_temps=ot,wind_speeds=wi,precipitation=ra,solar_radiation=so,start_time=t0)); return time.process_time()-c,r.objective_value
for tz,dhw in((False,False),(True,False),(False,True)):
    v=[one(tz,dhw) for _ in range(4)]; print(f"{off:8s} {'two' if tz else 'one'} zone{', hot water' if dhw else '':12s} min {min(x[0] for x in v):.2f} s median {sorted(x[0] for x in v)[2]:.2f} objective {v[0][1]:.6f}",flush=True)
