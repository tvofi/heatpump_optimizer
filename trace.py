import sys, re, types, numpy as np
from types import SimpleNamespace
sys.path[:0]=['tests/hastub','custom_components','tests','.']
src=open('tests/guard_pins.py').read()
a=src.index('# >>> R11-D3-PINS-solver E'); b=src.index('def _solver_pins_E')
from heatpump_optimizer import dhw_planner as dp, dhw_charges as dc
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from heatpump_optimizer.optimizer import OptimizationConfig
DhwPlanner=dp.DhwPlanner
exec(src[a:b])
w=dp.walk_to_shortfall
def tr(pl,ctx,temps,s,plan,*r):
    k=w(pl,ctx,temps,s,plan,*r); print('k',k,'T',None if k is None else repr(float(temps[k+1])),'T8',repr(float(temps[8])),'p7',repr(float(plan[7])),'plan',np.round(plan,3).tolist()); return k
dp.walk_to_shortfall=tr
for d in (1e-6,2e-6,1e-3,.5):
    print('--- 3 -',d); ip=np.zeros(12); ip[7]=3-d
    r=_sve_greedy([3.0]*7+[0.1]+[3.0]*4,{10:60.0},max_temp=70.0,ip=ip); print('RESULT p7=',repr(float(r[7])),'plan',np.round(r,3).tolist())
