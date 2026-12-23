"""Which parity arms run per cell, and whether each arm notices production ignoring its input."""
import sys,os
R=os.environ['HOME']+'/wt'; sys.path[:0]=[R+'/tests/hastub',R+'/tests',R+'/custom_components']; os.chdir(R)
import numpy as np, io, contextlib, collections, physics_metamorphic as P
from harness import Results
T=P.tm_mod.ThermalModel; orig=T.simulate_step
cnt=collections.Counter()
def fails(drop=None):
    def w(self,*a,**k):
        for x in ('measured_heat_kw','house_heat_kw'):
            if k.get(x) is not None:
                cnt[(drop,x)]+=1
                if x==drop: k[x]=None
        return orig(self,*a,**k)
    T.simulate_step=w; b=io.StringIO()
    with contextlib.redirect_stdout(b): P._check_booked_vs_metered_parity(Results('x'),np.random.default_rng(0))
    T.simulate_step=orig
    return [l.strip()[:150] for l in b.getvalue().splitlines() if l.strip().startswith('FAIL')]
print('clean',fails()); print('calls',dict(cnt))
print('production ignores measured_heat_kw ->',fails('measured_heat_kw') or 'SURVIVED')
print('production ignores house_heat_kw ->',fails('house_heat_kw') or 'SURVIVED')
