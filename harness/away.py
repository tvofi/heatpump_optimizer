"""away.py <tree>: a disinfection due while away (return in 60 h, or none known), layered combi and separate tanks"""
import sys
sys.argv=['limit.py',sys.argv[1],'none']; exec(open(__file__.replace('away.py','limit.py')).read().split("if what=='cap'")[0])
import dataclasses
from datetime import timedelta
from types import SimpleNamespace
from heatpump_optimizer import away as aw
print({f.name:(f.type,f.default) for f in dataclasses.fields(OptimizationConfig) if 'away' in f.name},'AwayState',[(f.name,f.type,f.default if f.default is not dataclasses.MISSING else '-') for f in dataclasses.fields(aw.AwayState)])
real=OptimizationConfig.from_mapping
for name,until in(('home',None),('away, back in 60 h',60.),('away, no return known',float('inf'))):
    def fm(d,until=until):
        c=real(d); 
        if until is None: return c
        if until==float('inf'): return replace(c,min_temp_day=16.,min_temp_night=16.) if hasattr(c,'min_temp_day') else replace(c,min_temperature=16.)
        return replace(c,away_until=datetime(2026,1,15)+timedelta(hours=until))
    globals()['OptimizationConfig']=SimpleNamespace(from_mapping=fm)
    for out in(0.,-15.):
        for n,x in(('combi',C),('separate',dict(dhw_tank_volume=200.,buffer_tank_volume=300.))):
            try: go(f'{name}, {n}, {out:.0f} C',x,out,336.,top=45.,low=35.)
            except Exception as e: print(name,n,out,repr(e)[:200])
