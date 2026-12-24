import sys; sys.argv=["tail.py","none"]
src=open("tail.py").read().split("kind=sys.argv[1]")[0]
exec(src)
late=lambda s,h:(lambda k:float(np.sum(np.asarray(s)[k[-1]+1:])/4) if len(k) else -1)(np.flatnonzero(np.asarray(h)>1e-6))
real=O.descend_quietened
def dq(descend,starts,charges,lows):
    a=descend(starts); q=O.off_after_charges(a.x,charges,lows)
    line=f"   quieten: last charge {np.flatnonzero(np.asarray(charges)>1e-6)[-1:]} first fun {a.fun:.3f} late {late(a.x,charges):.2f}"
    if q is None: print(line,"already off",flush=True); return a
    b=descend([q]); print(line,f"second fun {b.fun:.3f} late {late(b.x,charges):.2f} msg {getattr(b,'message','')}",flush=True)
    return min(a,b,key=lambda r:r.fun)
O.descend_quietened=dq
cr=O._cap_round
def crr(solve,starts,unp):
    r=cr(solve,starts,unp); print(f"   round: serving {unp is not None} obj {r.objective_value:.3f} miss {r.dhw_breach_cost:.0f} late {late(r.power_schedule,r.dhw_power_schedule):.2f} last charge {np.flatnonzero(np.asarray(r.dhw_power_schedule)>1e-6)[-1:]} carries {r.unpriced_space is not None}",flush=True); return r
O._cap_round=crr
ranked=O._price_ranked_start
for sign in (0,1,-1):
    O._price_ranked_start=(lambda prices,*a,s=sign: ranked(prices+s*1e-9*np.arange(len(prices)),*a)) if sign else ranked
    r,t=run(21.3); show(f"21.3 tie order {sign}",r,t)
O._price_ranked_start=ranked
for c in (21.25,21.35,21.4,21.6,21.8,22.0,22.5):
    r,t=run(c); print(f"== {c} obj {r.objective_value:.3f} cost {r.predicted_cost:.2f} late {late(r.power_schedule,r.dhw_power_schedule):.2f} miss {r.dhw_breach_cost:.0f}",flush=True)
