"""arm_read.py <jsonl>: per arm and row, the change against base (objective, objective without the hot-water penalty, cost, degree-hours short), base against null as the null"""
import json,sys,collections,numpy as np
R=collections.defaultdict(dict)
for l in open(sys.argv[1]):
    d=json.loads(l)
    if "err" in d: R[d["row"],d["j"]].setdefault("err",[]).append(d["arm"]); continue
    b=d["bench"]; t=np.array(d["series"].get("dhw_temp_trajectory",[])); q=np.array(d["req"] or []); n=min(len(q),max(len(t)-1,0)); g=np.maximum(0,q[:n]-t[1:n+1]) if n else np.zeros(1)
    R[d["row"],d["j"]][d["arm"]]=np.array([float(b[0]),float(b[0]),float(b[1])+float(b[2]),float(b[1]),g.max(),g.sum()*.25,float(b[4]),float(b[5])]+[0.0]),b[9]
arms=sorted({a for v in R.values() for a in v if a not in("base","err")})
for a in arms:
    rows=collections.defaultdict(list)
    for (r,j),v in R.items():
        if a in v and "base" in v: rows[r].append((v["base"],v[a]))
    if not rows: continue
    allm=[]
    print("ARM",a)
    for r,v in rows.items():
        B=np.array([x[0][0] for x in v]);A=np.array([x[1][0] for x in v]); mv=sum(x[0][1]!=x[1][1] for x in v)
        de=100*(A[:,2]-B[:,2])/np.maximum(np.abs(B[:,2]),1e-9); do=100*(A[:,0]/B[:,0]-1); allm.append(do.mean())
        if mv: print(f"  {r:38s} moved {mv}/{len(v)} obj% {do.mean():+.2f} [{do.min():+.2f} {do.max():+.2f}] energy+end% {de.mean():+.2f} [{de.min():+.2f} {de.max():+.2f}] gapK {B[:,4].max():.2f}->{A[:,4].max():.2f} dhwKh {B[:,5].mean():.3f}->{A[:,5].mean():.3f} roomKh {B[:,6].mean():.3f}->{A[:,6].mean():.3f}")
    print(f"  rows {len(rows)} mean of rows obj% {np.mean(allm):+.3f} median {np.median(allm):+.3f}")
