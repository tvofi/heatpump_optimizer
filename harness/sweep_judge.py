"""Step 5: the head's rows judged against the base's by tests/stress.py's own work_drift_compare, solve_cpu_median. usage: sweep_judge.py base.txt head.txt"""
import sys, json; a=sys.argv[1:]; sys.argv=sys.argv[:1]
import plants, stress, statistics as st
R=[{r[0]:r for r in map(json.loads,(l for l in open(f) if l[0]=="["))} for f in a]
b,h=R; base={k:dict(evals=v[1],simulate=v[2],kernel_ms=v[3],solve_cpu_ms=v[4],objective=v[5]) for k,v in b.items()}
col=lambda i:{k:v[i] for k,v in h.items()}
w=stress.work_drift_compare(col(1),col(2),col(5),col(3),base)
print("scenarios",len(h),"replanned, so not judged",len(w.replanned),"cost_over",w.cost_over,"cost_doubt",w.cost_doubt)
cov=[k for k in h if stress.same_basin(h[k][5],b[k][5])]
print("judged:",cov); print("solve_cpu_median over the judged",stress.solve_cpu_median(col(4),col(1),col(2),base,cov))
print("scenario | kernel ms head/base | steps head/base | kernel per step x | solve CPU x")
g={"1z":[], "2z":[], "other":[]}
for k in h:
    x=h[k][3]/h[k][2]/(b[k][3]/b[k][2]); c=h[k][4]/b[k][4]
    g["1z" if "/1z" in k else "2z" if "/2z" in k else "other"].append((x,c))
    print(f"{k} | {h[k][3]:.0f}/{b[k][3]:.0f} | {h[k][2]}/{b[k][2]} | x{x:.2f} | x{c:.2f}")
for k,v in g.items(): print("median",k,len(v),"kernel per step x%.2f"%st.median(q[0] for q in v),"solve CPU x%.2f"%st.median(q[1] for q in v))
print("sum of solve CPU head/base x%.2f"%(sum(v[4] for v in h.values())/sum(v[4] for v in b.values())))
