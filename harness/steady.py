"""The curve's promise: tank held at the curve, constant weather, the house settles at the target. Solved by the engine itself."""
import numpy as np, sys
from heatpump_optimizer import const as C, emitters as em, valve_store as vs, zone_groups as zg
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries
R_,F_=C.EMITTER_RADIATORS,C.EMITTER_FLOOR
both=lambda two: em.read_zone_emitters({z:[{"kind":"radiators","size":3.0},{"kind":"floor","size":30.0}] for z in em.zone_ids(two)})[0]
V=dict(mixing_valve_mode="manual",mixing_valve_target=21.0,buffer_tank_volume=5e6)
H={"one zone (null)":{}, "two zones (null)":dict(two_zone_enabled=True),"direct slab":dict(two_zone_enabled=True,topology_layout_override=C.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB),
   "one zone, radiators + floor":dict(zone_emitters=both(False)),"two zones, both + both":dict(two_zone_enabled=True,zone_emitters=both(True))}
for n,f in H.items():
    row=[]
    for out in (-15.,-5.,5.):
        m=ThermalModel(ThermalParameters(**V,**f)); p=m.params
        loss=vs.zone_loss(m,[0.],[0.]) if hasattr(vs,"zone_loss") else None
        if hasattr(vs,"nzone_flow_set") and loss is not None and loss.size: flow=float(np.ravel(vs.nzone_flow_set(p,np.asarray(loss),[out],None))[0])
        else: flow=float("nan")
        tank=flow if n=="direct slab" and flow==flow else 60.
        s=ThermalState(room_temperature=21.,upper_floor_temperature=21.,lower_floor_temperature=21.,slab_temperature=23.,upper_slab_temperature=23.,buffer_tank_temperature=tank,outdoor_temperature=out)
        N=4000; b=m.simulate_trajectory_batch(s,np.zeros((1,N)),WeatherSeries(outdoor_temps=np.full(N,out)))
        r=p.upper_floor_area_ratio if p.two_zone_enabled else 1.0
        row.append((round(flow,2),round(r*float(b["upper"][0,-1])+(1-r)*float(b["lower"][0,-1]),2)))
    print(f"{n:30s} (curve C, room C) at -15 / -5 / 5:",*row)
