"""m08_read.py <jsonl>: per row and arm the objective, the hot-water penalty, the worst gap and degree-hours under the window's floor"""
import json,sys,collections,numpy as np
R=collections.defaultdict(dict)
for l in open(sys.argv[1]):
    d=json.loads(l)
    if "err" in d: print("ERR",d); continue
    b=d["bench"]; t=np.array(d["series"]["dhw_temp_trajectory"]); q=np.array(d["req"]); n=min(len(q),len(t)-1); g=np.maximum(0,q[:n]-t[1:n+1])
    R[d["row"],d["j"]][d["arm"]]=(float(b[0]),float(b[3]),g.max(),g.sum()*.25,t.min(),b[9],int((g>.01).sum()))
S=collections.defaultdict(list)
for (r,j),a in sorted(R.items()):
    if "base" not in a or "lp_unmapped" not in a: continue
    x,y,z=a["base"],a["lp_unmapped"],a.get("null"); S[r].append((x,y))
    if "-v" in sys.argv: print(f"{r:34s} j{j} obj {x[0]:9.2f}->{y[0]:9.2f} {100*(y[0]/x[0]-1):+6.2f}% | penalty {x[1]:8.1f}->{y[1]:8.1f} | worst gap K {x[2]:.3f}->{y[2]:.3f} | Kh {x[3]:.2f}->{y[3]:.2f} | min {x[4]:.2f}->{y[4]:.2f} null_same={z and z[5]==x[5]} moved={x[5]!=y[5]}")
for r,v in S.items():
    A=np.array([[*x[:5],*y[:5]] for x,y in v]); d=100*(A[:,5]/A[:,0]-1)
    print(f"{r:34s} n={len(v)} obj% mean {d.mean():+.2f} [{d.min():+.2f} {d.max():+.2f}] penalised {int((A[:,1]>0).sum())}->{int((A[:,6]>0).sum())} worst gap K {A[:,2].max():.2f}->{A[:,7].max():.2f} Kh {A[:,3].mean():.3f}->{A[:,8].mean():.3f} min {A[:,4].min():.2f}->{A[:,9].min():.2f}")
