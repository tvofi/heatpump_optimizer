"""counters.py <tree> <label>: the two coordinator counters and params_over_10, by the metrics own functions."""
import sys,ast,time,pathlib
r=sys.argv[1]; sys.path[:0]=[r+'/tests',r+'/tools/audit']
t=time.time()
from archscore.metrics import footprint as F
m=F.measure(pathlib.Path(r))
import structure as S
pkg=S.Package([(p,ast.parse(p.read_text())) for p in sorted(S.PACKAGE_DIR.rglob('*.py'))])
w=S.coordinator_writers(S.CoordinatorRoles(pkg)); mm=sorted(a for a,x in w.items() if len(x)>1)
print(sys.argv[2],'footprint',m['coord_footprint'],'params_over_10',m['params_over_10'],'attrs',len(w),'multi',len(mm),'sec',round(time.time()-t),flush=True)
print('  charged',m['charged']); print('  multi',mm,flush=True)
