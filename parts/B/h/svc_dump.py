import sys,re
sys.path.insert(0,'.')
import voluptuous as vol
from custom_components.heatpump_optimizer import services as S
def rng(v):
    out=[]
    def walk(x):
        if isinstance(x,vol.Range): out.append((x.min,x.max))
        for a in ('validators',):
            for y in getattr(x,a,()) or (): walk(y)
    walk(v); return out
for n in sorted(dir(S)):
    if not n.startswith('SERVICE_SCHEMA_'): continue
    sch=getattr(S,n)
    s=getattr(sch,'schema',sch)
    if not isinstance(s,dict):
        # All()/wrapped
        inner=[v for v in getattr(sch,'validators',[]) if isinstance(getattr(v,'schema',None),dict)]
        s=inner[0].schema if inner else {}
    print(n, len(s))
    for k,v in s.items():
        print('   ', type(k).__name__, str(k), rng(v))
