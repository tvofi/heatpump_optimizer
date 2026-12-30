# usage: case.py  -- p7 per start temperature, under planner variants made from the tree's source text
import sys, numpy as np
sys.path[:0]=['tests/hastub','custom_components','tests','.']
from types import SimpleNamespace
from heatpump_optimizer import dhw_planner as dp
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from heatpump_optimizer.optimizer import OptimizationConfig
src=open('tests/guard_pins.py').read()
helpers=src[src.index('# >>> R11-D3-PINS-solver E'):src.index('def _solver_pins_E')]
code=open(dp.__file__).read()
A='if last is not None and k == last[0] and float(temps[k + 1]) <= last[3]:'
B='                    plan[j] < p_dhw_max - 1e-6\n'
assert code.count(B)==1
V={'tree':code}
if A in code: V['no take-back']=code.replace(A,'if False:')
for n in list(V): V[n+' + mutant <=']=V[n].replace(B,B.replace('<','<=',1))
for name,c in V.items():
    exec(compile(c,dp.__file__,'exec'),dp.__dict__)
    g=dict(globals(),DhwPlanner=dp.DhwPlanner); exec(helpers,g)
    print(f'{name:26s} old pin {g["_pin_5b123e9e"]()}',end='')
    for t0,need in ((45.,60.),(20.,50.),(15.,50.),(15.,55.)):
        def s7(kw):
            ip=np.zeros(12); ip[7]=kw
            return g['_sve_greedy']([3.0]*7+[0.1]+[3.0]*4,{10:need},t0=t0,max_temp=70.0,ip=ip)
        r=[s7(3-1e-6)[7],s7(3-2e-6)[7]]
        print(f' | t0={t0:.0f} need={need:.0f}: 1e-6 full={r[0]==3-1e-6} 2e-6 topped={r[1]>3-1.5e-6}',end='')
    print()
