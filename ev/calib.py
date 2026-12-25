import sys; S=sys.argv.pop(1); sys.path.insert(0,S); sys.argv=['x',S+'/base/custom_components/heatpump_optimizer/fabric_learning.py']
from rows import *
for lay in LAY:
  for tr in ("eve","eve/mass0.7"):
    G,loss,mass=TRUTH[tr]; p=replace(LAY[lay],house_heat_loss_scale=loss,internal_gains_profile=list(G)); m=tm.ThermalModel(p); cfg=om.OptimizationConfig(horizon_hours=24.); o=om.HeatPumpOptimizer(m,cfg)
    pl=Plant(lay,loss,mass,20.5); t=time.time(); r=o.optimize(inputs=solve_inputs(initial_state=pl.state(OUT[0],pl.T),prices=PRICE[:96],outdoor_temps=OUT[:96],start_time=T0+timedelta(days=5))); w=time.time()-t
    P=np.asarray(r.power_schedule); st=pl.state(OUT[0],pl.T); q=Plant(lay,loss,mass,20.5); a=[];b=[]
    for k in range(96):
        c0=float(m.compute_cop(float(OUT[k]))); q.step(P[k]*c0,OUT[k],G[int(h[k])%24]); st=cm._replay_step(m,st,float(P[k]),float(OUT[k]),(0.,0.),.25,float(h[k])%24,None)
        a.append(q.T[:2].copy()); b.append([st.zone_temperatures[0],st.zone_temperatures[1]] if lay=='groups' else [st.upper_floor_temperature,st.lower_floor_temperature] if lay=='two' else [st.room_temperature,st.slab_temperature])
    a,b=np.array(a),np.array(b); d=a-b
    print(lay,tr,r.status,round(w,1),'s | plant-model mean',d.mean(0).round(3),'max',np.abs(d).max(0).round(3),'| plan kWh',(P.sum()/4).round(1),'max kW',P.max().round(2),'| model min T',b.min(0).round(2),'plant min T',a.min(0).round(2),'| loss terms',p.lower_floor_loss_ratio,q.U.round(3),'heat C',q.C)
print({k:getattr(P0,k) for k in ('radiator_power_fraction','upper_floor_area_ratio','upper_floor_heat_loss','lower_floor_heat_loss','inter_zone_transfer','slab_heat_transfer','mixing_valve_mode','max_flow_temperature') if hasattr(P0,k)}, 'cfg',cfg.min_temp,cfg.max_temp,cfg.target_temp,cfg.cycling_cost)
