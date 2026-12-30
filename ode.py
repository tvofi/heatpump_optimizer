import sys, math
sys.path[:0]=['custom_components','tests/hastub','tests']
import numpy as np
from heatpump_optimizer import valve_store as v, mixing_valve as mv
from heatpump_optimizer.thermal_model import ThermalParameters
def P(two=False, litres=750.):
    p=ThermalParameters(); p.mixing_valve_mode=mv.MODE_MANUAL; p.mixing_valve_target=21.; p.buffer_tank_volume=litres
    p.emitter_design_delta_t=15.; p.two_zone_enabled=two; return p
def ode(qz, flow, T0, pw, loss, C, h, n=200000):
    # own water balance: rate w=q/((flow-z)/3); store q = w*(min(T,flow)-ret); source is the rest
    T=T0; st=0.; dt=h/n; c=[(q/((flow-z)/3), flow-(flow-z)/3) for q,z in qz if q>0]
    for _ in range(n):
        s=sum(w*(min(T,flow)-r) for w,r in c); st+=s*dt; T+=(pw-loss-s)*dt/C
    return st/h, sum(q for q,_ in qz)-st/h, T
p=P(); ua=v.valve_ua(p); flow=v.valve_flow_set(p,None,-5.,p.heat_loss_coefficient,ua); ret=flow-(flow-22)/3
for pw in (3.,):
  for h in (.25,1/60,1e-4):
    (q,),dT,_,src=v.single_valve_rates(p,ret,[22.],pw,-5.,p.heat_loss_coefficient,None,h,v.SourceStep(math.inf,None,5.))
    C=v.buffer_capacity(p); loss=p.buffer_tank_heat_loss_coefficient*(ret-p.buffer_room_temp)
    print('single h',h,'emit',float(q),'src',float(src),'tank kW',float(dT)*C,'imbalance',pw+float(src)-float(q)-loss-float(dT)*C,'ODE',ode([(ua*(flow-22),22.)],flow,ret,pw,loss,C,h))
p=P(True,2.); C=v.buffer_capacity(p)
uas=[c.ua for c in v.emitter_circuits(p)]
b=[float(x) for x in v.two_zone_lift(p,(25.,20.,40.),30.,0.,0.,.25,v.SourceStep(math.inf,None,5.))]
print('tiny C',C,'uas',uas,'store',b[0]+b[1],'source',b[2]+b[3],'demand',uas[0]*5+uas[1]*10,'ODE',ode([(uas[0]*5,25.),(uas[1]*10,20.)],30.,40.,0.,0.,C,.25),'instant bound',C*20/.25)
