import sys
src=open("tail.py").read().split("kind=sys.argv[1]")[0]
V=sys.argv[1]; cs=[float(x) for x in sys.argv[2].split(",")]
exec(src)
late=lambda s,h:float(np.sum(np.asarray(s)[np.flatnonzero(np.asarray(h)>1e-6)[-1]+1:])/4)
nd=[0]; lb=O._lbfgsb_run
def cnt(*a,**k): nd[0]+=1; return lb(*a,**k)
O._lbfgsb_run=cnt
def dq(descend,starts,charges,lows):
    a=descend(starts); q=O.off_after_charges(a.x,charges,lows)
    if q is None: return a
    def cut(x):
        y=O.off_after_charges(np.asarray(x,float),charges,lows); return x if y is None else y
    if V=="head": more=[lambda g:[q]]
    if V=="starts": more=[lambda g:[q]+[cut(s) for s in starts]]
    if V=="separate": more=[lambda g:[q]]+[lambda g,s=s:[cut(s)] for s in starts]
    if V=="again": more=[lambda g:[q],lambda g:[cut(0.5*(q+g.x))]]
    if V=="scaled": more=[lambda g:[0.9*q]]
    got=[a]
    for m in more: got.append(descend(m(got[-1])))
    print("    ",len(starts),"starts;",[(round(float(g.fun),2),str(getattr(g,'message',''))[:12]) for g in got],flush=True)
    return min(got,key=lambda r:r.fun)
O.descend_quietened=dq
for c in cs:
    nd[0]=0; r,t=run(c); print(f"{V} {c} obj {r.objective_value:.3f} cost {r.predicted_cost:.2f} late {late(r.power_schedule,r.dhw_power_schedule):.2f} miss {r.dhw_breach_cost:.0f} descents {nd[0]} cpu {t:.1f}",flush=True)
