# reviewer's null control: _scan_wood_night over seeded random all-finite plans; run at both ends and compare digests
import sys,random,hashlib,collections; sys.path[:0]=["custom_components","tests/hastub"]
from datetime import datetime,timedelta,timezone
from heatpump_optimizer.wood_fuel import _scan_wood_night as f
r=random.Random(20261223); h=hashlib.sha1(); c=collections.Counter()
for _ in range(20000):
    n=r.randint(1,96); now=datetime(2026,12,1,r.randint(0,23),r.choice((0,15,30,45)),tzinfo=timezone.utc)
    ts=[now+timedelta(minutes=r.choice((15,60))*0+30*i-60) for i in range(n)]
    p=[r.choice((r.uniform(-1,4),0.0,-0.2,str(round(r.uniform(0,3),2)))) for _ in range(n)]
    k=[r.choice((r.uniform(1,5),0.0,-1.0,3.0)) for _ in range(r.randint(0,n))]
    o=f(now,p,ts,k,r.uniform(.05,1.5),n); c[(o[0] is not None,o[1])]+=1; h.update(repr(o).encode())
print(h.hexdigest(),dict(c))
