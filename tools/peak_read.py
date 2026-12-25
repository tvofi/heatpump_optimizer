"""peak_read.py <jsonl>: both arms on one judge: predicted cost + end heat + the exact billed peak"""
import json,sys,collections,numpy as np
R=collections.defaultdict(dict)
for l in open(sys.argv[1]):
    d=json.loads(l)
    if "err" not in d: b=list(map(float,d["bench"][:6])); R[d["row"],d["j"]][d["arm"]]=(b[0],b[1],b[2],d["peak"],b[3],b[4])
for a in ("exact_score","descent_plateau"):
    m=[]; print("ARM",a)
    rows=collections.defaultdict(list)
    for (r,j),v in R.items():
        if a in v and "base" in v: rows[r].append((v["base"],v[a]))
    for r,v in rows.items():
        t=lambda x:x[1]+x[2]+x[3]
        d=[100*(t(y)/t(x)-1) for x,y in v]; m.append(np.mean(d)); x,y=v[0]
        print(f"  {r:34s} n={len(v)} exact total % {np.mean(d):+.2f} [{min(d):+.2f} {max(d):+.2f}] first draw: obj {x[0]:.1f}->{y[0]:.1f} cost {x[1]:.1f}->{y[1]:.1f} end {x[2]:.1f}->{y[2]:.1f} peak {x[3]:.1f}->{y[3]:.1f} roomKh {x[5]:.2f}->{y[5]:.2f}")
    if m: print(f"  mean of rows {np.mean(m):+.3f} median {np.median(m):+.3f} worst {max(m):+.2f} best {min(m):+.2f}")
