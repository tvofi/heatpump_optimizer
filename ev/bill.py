"""The reviewer's own: the bill plus comfort of a day-60 learned gains profile, base against head.
The learned scale and profile come from the audit's fabric_arms.py run at each end (A.json). The house is this file's own one-node room
and slab at the true loss and the true hourly gains, 5-minute steps, sharing no step code with the learner. The product's solver replans
every 3 h over 24 h on the learned model; two days are scored: kWh times price, the comfort terms at the product's weights, less the end heat
at the mean price over COP. RUN from the tree: python3 bill.py <base A.json> <head A.json> <part> <parts>"""
import sys,json,numpy as np
from dataclasses import replace
from datetime import datetime,timedelta,timezone
sys.path[:0]=['tests/hastub','tests','custom_components']
from profiles import solve_inputs
from heatpump_optimizer import optimizer as om, thermal_model as tm
A,B=(({(r['scale_true'],r['gains'],r['noise'],r['interval'],r['seed']):r['reads']['60'] for r in json.load(open(f))['rows']}) for f in sys.argv[1:3])
part,parts=map(int,sys.argv[3:5]); T0=datetime(2026,1,10,tzinfo=timezone.utc); H=48
hrs=np.arange(H+24); out=-2+4*np.sin(2*np.pi*(hrs-9)/24)
price=1.0+0.5*np.sin(2*np.pi*(hrs-8)/24)+0.8*np.isin(hrs%24,(17,18,19,20))
def true(g): return np.array([1.0 if 17<=h<22 else 0.2 for h in range(24)]) if g=='eve' else np.full(24,float(g[1:]))
def run(ts,g,scale,prof):
    p=replace(tm.ThermalParameters(),dhw_enabled=False,house_heat_loss_scale=scale,internal_gains_profile=list(prof))
    m=tm.ThermalModel(p); cfg=om.OptimizationConfig(horizon_hours=24.0,time_step_minutes=60.0); o=om.HeatPumpOptimizer(m,cfg)
    G=true(g); U=0.15*ts; Tr,Ts=20.5,24.0; bill=comf=0.0; lo=9.; over=0.; under=0.; cops=[m.compute_cop(float(x)) for x in out]
    for k in range(H):
        if k%3==0:
            r=o.optimize(inputs=solve_inputs(initial_state=om.ThermalState(room_temperature=Tr,upper_floor_temperature=Tr,lower_floor_temperature=Tr,slab_temperature=Ts,outdoor_temperature=float(out[k])),
              prices=price[k:k+24],outdoor_temps=out[k:k+24],start_time=T0+timedelta(hours=k))); plan=np.asarray(r.power_schedule)
        P=float(plan[k%3]); bill+=P*price[k]
        for _ in range(12):
            q=p.slab_heat_transfer*(Ts-Tr); Tr,Ts=Tr+(q-U*(Tr-out[k])+G[k%24])/10.0/12,Ts+(P*cops[k]-q)/5.0/12
        u,v=max(0,19-Tr),max(0,Tr-23); under+=u>0; over+=v>0; lo=min(lo,Tr) if k else Tr
        comf+=5*(10*u*u+5*v*v+2*u)+0.025*5*((Tr-21)/((23-19)/2))**2
    end=(10*(Tr-20.5)+5*(Ts-24.0))/np.mean(cops)*price[:H].mean()
    return bill+comf-end,bill,comf,-end,under,over,lo,Tr
cells=[k for k in A if k[3]==60 and k[4] in(1,2) and (k[1]=='eve' and k[2] in(0.0,0.05) or k[1]!='eve' and k[2]==0.05)]
print('part',part,'cells',len(cells),flush=True)
for i,k in enumerate(cells):
    if i%parts!=part: continue
    a=run(k[0],k[1],A[k]['learned_scale'],A[k]['profile']); b=run(k[0],k[1],B[k]['learned_scale'],B[k]['profile'])
    print('ROW',k,'base',np.round(a,3).tolist(),'head',np.round(b,3).tolist(),'d',round(b[0]-a[0],4),flush=True)
