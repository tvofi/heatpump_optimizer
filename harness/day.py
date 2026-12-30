"""What the lone-step faults do to a house over a day of quarter-hour steps, calm weather, -10 C, against the batch of the same plan."""
import numpy as np
from heatpump_optimizer import const as C, emitters as em, zone_groups as zg
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries
R_=C.EMITTER_RADIATORS; both=lambda two: em.read_zone_emitters({z:[{"kind":"radiators","size":3.0},{"kind":"floor","size":30.0}] for z in em.zone_ids(two)})[0]
H={"default one zone (null)":{}, "default two zones (null)":dict(two_zone_enabled=True), "radiators on both floors":dict(two_zone_enabled=True,upper_floor_emitter=R_,lower_floor_emitter=R_),
   "one zone, radiators + floor":dict(zone_emitters=both(False)),"two zones, both + both":dict(two_zone_enabled=True,zone_emitters=both(True)),
   "one zone, radiators + floor, valve":dict(zone_emitters=both(False),mixing_valve_mode="manual")}
for n,f in H.items():
    m=ThermalModel(ThermalParameters(**f)); s0=s=ThermalState(room_temperature=21.,upper_floor_temperature=21.,lower_floor_temperature=21.,slab_temperature=24.,upper_slab_temperature=24.,buffer_tank_temperature=35.,outdoor_temperature=-10.)
    kw=1.0; b=m.simulate_trajectory_batch(s0,np.full((1,96),kw),WeatherSeries(outdoor_temps=np.full(96,-10.)))
    for _ in range(96): s=m.simulate_step(s,kw,-10.)
    g=lambda k: float(b[k][0,-1]); print(f"{n:36s} lone steps up/low/slab {s.upper_floor_temperature:6.2f} {s.lower_floor_temperature:6.2f} {s.slab_temperature:6.2f} | batch {g('upper'):6.2f} {g('lower'):6.2f} {g('slab'):6.2f}")
m=ThermalModel(ThermalParameters(two_zone_enabled=True,mixing_valve_mode="manual"))
for sf in (1.0,0.5,0.0):
    s=m.simulate_step(ThermalState(outdoor_temperature=-5.,buffer_tank_temperature=45.),0.,-5.,space_flow=sf)
    b=m.simulate_trajectory_batch(ThermalState(outdoor_temperature=-5.,buffer_tank_temperature=45.),np.zeros((1,1)),WeatherSeries(outdoor_temps=np.full(1,-5.),space_flow=np.full(1,sf)))
    print("space_flow",sf,"tank after one step, lone / batch",round(s.buffer_tank_temperature,3),round(float(b["buffer"][0,-1]),3))
