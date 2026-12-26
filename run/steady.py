import numpy as np
from heatpump_optimizer import thermal_model as TM, valve_store as VS
from engines import arm, Fine
from population import problem
import json,dataclasses
R=json.load(open("BOX/dw/b.json"))
r=R[0]; p=problem(r[0],r[2])[0]
print("plant",r[1][:80],"target",p.mixing_valve_target,p.comfort_ceiling,"rad share",p.radiator_power_fraction)
# hold the tank at a fixed temperature: steady house mean under each curve, at several tank temperatures
from heatpump_optimizer.zone_groups import zone_arrays, legacy_zone_groups
g=legacy_zone_groups(p); z=zone_arrays(g); ua=VS.valve_ua(p)*z.emitter_share
q=arm(p,"one"); m=TM.ThermalModel(q); 
for out in (-15.,0.):
    loss=np.array([m._zone_loss(0.,0.)] if hasattr(m,'_zone_loss') else [q.zone_heat_losses])
    tgt=p.mixing_valve_target or p.comfort_ceiling
    new=VS.nzone_flow_set(q,loss,[out],None)[0]; old=VS.valve_flow_set(p,None,out,loss[0,0],VS.valve_ua(p),loss[0,1])
    M,series=VS._zone_balance(z,loss,ua)
    for tank in (new,35.,40.,45.,50.):
        res=[]
        for f in (old,new):
            top=np.array([min(tank,f),tank]); air=np.linalg.solve(M[0],loss[0]*out+series*top+z.area_share*p.internal_gains); res.append((round(float(f),2),air.round(2).tolist(),round(float(air@z.area_share),2)))
        print("out",out,"tank",round(tank,1),"target",tgt,"| today curve, [upper, lower], mean",res[0],"| zone law",res[1])
