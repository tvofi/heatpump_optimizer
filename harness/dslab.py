"""Steady balance of the two rooms and the slab, every circuit at the curve for 21 C, its tank there too (the waiting repair's own check)."""
import numpy as np
from heatpump_optimizer import const as C, valve_store as vs
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
for share in (.3,.5,.9):
  for out in (-15.,-5.,5.):
    p=ThermalParameters(two_zone_enabled=True,mixing_valve_mode="manual",mixing_valve_target=21.,topology_layout_override=C.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB,radiator_power_fraction=share)
    ul,ll=np.asarray(vs.zone_loss(ThermalModel(p),[0.],[0.]))[0]; ua=vs.valve_ua(p); flow=float(vs.nzone_flow_set(p,np.array([[ul,ll]]),[out],None)[0])
    up,part,link,slab=ua*p.radiator_power_fraction,p.upper_floor_area_ratio,p.inter_zone_transfer,p.slab_heat_transfer; low=ua-up
    x=np.linalg.solve([[ul+link+up,-link,0],[-link,ll+link+slab,-slab],[0,-slab,slab+low]],[ul*out+up*flow+part*p.internal_gains,ll*out+(1-part)*p.internal_gains,low*flow])
    print("share",share,"out",out,"curve",round(flow,2),"house",round(part*x[0]+(1-part)*x[1],6))
