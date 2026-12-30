import sys; sys.path[:0]=["tests","custom_components"]
import numpy as np
from dataclasses import replace
from heatpump_optimizer.thermal_model import ThermalModel as M, ThermalParameters as P, ThermalState as S, WeatherSeries as W
from heatpump_optimizer import zone_groups as zg, valve_store as vs, emitters as em, zone_physics as zp
o=M(P(two_zone_enabled=True,mixing_valve_mode="manual",buffer_tank_volume=500.)); n=M(replace(o.params,zone_groups=zg.legacy_zone_groups(o.params)))
a,b=(vs.zone_circuits(m.params) for m in (o,n))
for k in ("ua","share","masses","c_buf"): print(k,np.array_equal(getattr(a,k),getattr(b,k)),np.array(getattr(a,k)).ravel().tolist(),np.array(getattr(b,k)).ravel().tolist())
la,lb=(zg.zone_loss(m,[0.],[0.]) for m in(o,n)); print("loss",np.array_equal(la,lb),la.tolist(),lb.tolist())
za,zb=(zg.zone_arrays(m.params.zones) for m in(o,n))
for f in za.__slots__ if hasattr(za,"__slots__") else za.__dict__:
    x,y=getattr(za,f),getattr(zb,f)
    if not np.array_equal(np.asarray(x),np.asarray(y)): print("zones differ",f,x,y)
print("flow_set",[vs.nzone_flow_set(m.params,l,[-3.],None,None) for m,l in((o,la),(n,lb))]); print("substeps",[zp.nzone_substeps(m.params,z,.25,False) for m,z in((o,za),(n,zb))])
print("zone_conductances",em.zone_conductances(o.params),em.zone_conductances(n.params))
print("params ratio", o.params.zone_heat_losses, n.params.zone_heat_losses, o.params.house_heat_loss_base, n.params.house_heat_loss_base)
