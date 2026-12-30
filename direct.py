import sys
sys.path[:0]=['custom_components','tests/hastub','tests']
import numpy as np
from heatpump_optimizer import valve_store as v, mixing_valve as mv
from heatpump_optimizer.thermal_model import ThermalParameters
D='valve_upper_direct_slab'
def P(lay):
    p=ThermalParameters(); p.mixing_valve_mode=mv.MODE_MANUAL; p.mixing_valve_target=21.; p.two_zone_enabled=True
    if lay: p.topology_layout_override=lay
    return p
def steady(p,flow,tank,To,uu,ul,ua,split):
    # own balance; unknown Tu,Tl,Ts. radiator ua*split -> upper air at flow; floor ua*(1-split) -> slab at tank
    r,c,k,g=p.upper_floor_area_ratio,p.inter_zone_transfer,p.slab_heat_transfer,p.internal_gains
    a,b=ua*split,ua*(1-split)
    A=np.array([[uu+c+a,-c,0],[-c,ul+c+k,-k],[0,-k,k+b]]); y=np.array([uu*To+a*flow+r*g,ul*To+(1-r)*g,b*tank])
    Tu,Tl,Ts=np.linalg.solve(A,y); return r*Tu+(1-r)*Tl,Tu,Tl
p=P(D); print('split',p.radiator_power_fraction,'r',p.upper_floor_area_ratio,'c',p.inter_zone_transfer,'k',p.slab_heat_transfer,'losses',p.upper_floor_heat_loss,p.lower_floor_heat_loss,'ua',v.valve_ua(p))
for To in (-15.,-5.,5.):
  for uu,ul,ua in ((p.upper_floor_heat_loss,p.lower_floor_heat_loss,v.valve_ua(p)),(.1,.08,.5)):
    f=v.valve_flow_set(p,21.,To,uu,ua,ul)
    print('To',To,'u',uu,ul,'ua',round(ua,3),'flow %.3f'%f,*('| tank %s rooms avg/up/low %.3f %.3f %.3f'%((n,)+tuple(steady(p,f,t,To,uu,ul,ua,p.radiator_power_fraction))) for n,t in (('=flow',f),('+5',f+5))))
