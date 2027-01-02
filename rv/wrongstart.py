"""A house with a small emitter: how long does a wrong quick start cost? Closed chain, a plan every 6 h, in the product's physics.
arms: first run quick or whole, later runs from the last plan alone ("one") or with the best usual start beside it ("few", as handoff-wip/r13-quick-solve-wip builds it)."""
import sys, json, time
argv=sys.argv[:]
import days as D
from days import *
def starts_few(s,x,c,whole):
    s.on(c); keep=om._space_only_starts
    def pick(*a,**k):
        u=keep(*a,**k); b=np.asarray(a[6],float).T; rows=np.clip(np.stack([*u,b[0]]),b[0],b[1]); return [np.asarray(x,float),rows[int(np.argmin(s.ref.objective_batch(rows)))]]
    om._space_only_starts=pick; t=time.process_time()
    try: r=s.o._solve_space_only(replace(s.h,extra_starts=None),s.ref)
    finally: om._space_only_starts=keep; s.on()
    return np.asarray(r.plan.space),float(r.plan.objective_value),time.process_time()-t
def chain(first,later,runs=8):
    st,plan,last,out,sec=b["state"],base.today,None,[],[]; heat,airs=[],[]
    for n in range(runs):
        i0=n*24%96; s=At(st,i0,np.roll(plan,-24) if n else plan); D.at=s
        how=first if n==0 else later; t=0.
        go=(lambda x,c: s.quick(x,c,whole=True)) if how=="whole" else (lambda x,c: starts_few(s,x,c,False)) if how=="few" else (lambda x,c: s.quick(x,c))
        x,P,c1=go(s.today if last is None else last[0],s.free); A=s.air(x,s.free)[:,1:]
        z=np.stack([A[:,s.blk==q].max(1) for q in range(4)]) if last is None or last[1] is None else last[1]
        q={}; cc,_=s.ceilings(x if last is None else last[0],z,stat=q); x2,J,c2=go(x if last is None else last[0],cc)
        ok=J<P-.01*abs(P); use,c=(x2,cc) if ok else (x,s.free); out.append([round(P,2),round(min(J,P),2)]); sec.append(round(s.clk.pi(c1+c2+q["cpu"]),1))
        plan=x; last=(np.roll(use,-24),np.roll(c,-1,axis=0) if ok else None); a,sb=D.real(use,c[s.blk],st); heat.append(use[:24]); airs.append(a[:,1:25]); st=with_zone_temperatures(p,b["state"],a[:,24],sb[:,min(24,sb.shape[1]-1)])
    X,A=np.concatenate(heat),np.concatenate(airs,axis=1); T=[]
    for d in range(runs//4):                                 # the real day: bill and the objective's own comfort
        h=base.h; e=max(d*96-1,0); AA=np.concatenate([A[:,e:e+1],A[:,d*96:d*96+96]],axis=1)[None]; tg=(h.comfort_targets,h.temp_min_bounds,h.temp_max_bounds,np.maximum(h.comfort_targets-h.temp_min_bounds,1.)); pen,com=o._comfort_terms_batch(AA,*tg)
        T.append(round(float(pen[0]+com[0])+float(base.ref.paid_cost_of(X[d*96:d*96+96])),2))
    return out,sec,T
if __name__=="__main__":
    for f,l in [a.split("+") for a in kw["arms"].split(",")]:
        oo,t,T=chain(f,l); print(json.dumps(dict(K=K,kind=kind,w=w,slab=kw.get("slab"),first=f,later=l,real_days=T,PJ=oo,pi=t)),flush=True)
