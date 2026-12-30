"""What the reference thermostat (the figure the saving is measured against) draws in a day, calm, -5 C, in houses the lone step got wrong."""
import numpy as np
from heatpump_optimizer import const as C, emitters as em, optimizer as op
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries
R_,F_=C.EMITTER_RADIATORS,C.EMITTER_FLOOR; both=lambda two: em.read_zone_emitters({z:[{"kind":"radiators","size":3.0},{"kind":"floor","size":30.0}] for z in em.zone_ids(two)})[0]
for n,f in {"one zone (null)":{}, "two zones (null)":dict(two_zone_enabled=True),"radiators on both floors":dict(two_zone_enabled=True,upper_floor_emitter=R_,lower_floor_emitter=R_),"one zone, radiators + floor":dict(zone_emitters=both(False)),"two zones, both + both":dict(two_zone_enabled=True,zone_emitters=both(True))}.items():
    p=ThermalParameters(**f,max_electrical_power=3.0); z=np.zeros(96); w=WeatherSeries(outdoor_temps=np.full(96,-5.),wind_speeds=z,precipitation=z,solar_radiation=z)
    o=op.HeatPumpOptimizer(ThermalModel(p),op.OptimizationConfig(horizon_hours=24,time_step_minutes=15,target_temp=21.,min_temp=19.,max_temp=23.))
    r=o._compute_baseline_power(w,ThermalState(room_temperature=21.,upper_floor_temperature=21.,lower_floor_temperature=21.,slab_temperature=24.,upper_slab_temperature=24.,outdoor_temperature=-5.),.25)
    e=r[1]; print(f"{n:30s} {float(np.sum(r[0]))*.25:7.2f} kWh electric a day, ends at {e.upper_floor_temperature:.2f} / {e.lower_floor_temperature:.2f} C")
