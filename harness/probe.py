"""usage: probe.py <tree> <stored.json> [write]  reviewer's own probe"""
import sys,json; sys.argv,A=[sys.argv[0],sys.argv[1]],sys.argv[1:]
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+"/h/5016/harness")
import learner_sim as L; EL,E=L.EL,L.E; import numpy as np
from dataclasses import replace
def plant(lr,p,days,hid=3.,share=.3,true=.3,h0=0.,sig=None):
    sp=EL.zone_specs(p)[0]; ua=sp.first_total; b=sp.first_values[0][2]; C=E.buffer_capacity(p); T=50.; h=h0; step=.25; on=False
    while h<h0+24*days:
        runs=(h%24)<24*share; on=(T<=38 or on) and T<50
        node=21.+(4.3/sp.slab_transfer_kw_per_k if sp.has_slab else 0)
        for _ in range(25):
            x=max(0,min(T,node+30*(4.3/(true*ua*30))**(1/(1+b)))-node); q=true*ua*x*((x/30)**b if x else 0)
            T+=.01*((9. if on else (hid if runs else 0))-q)/C
        h+=step
        lr.observe(p,EL.make_sample(p,h,tank_c=T,outlet_c=node+x,rooms_c=(21.,),outdoor_c=-8.,pump_heat_kw=None if sig is None else (None if on or runs else 0.),pump_on=on if sig is None else (on or runs),has_heat_meter=False,has_outlet=True,room_frozen=True))
for kind in (E.EMITTER_FLOOR,E.EMITTER_RADIATORS):
    p=L.house(kind); lr=EL.EmitterLearner(); lr.ensure_specs(p)
    f=A[1]+kind+".json"
    if len(A)>2: plant(lr,p,10); json.dump(lr.as_dict(),open(f,"w"),default=float)
    else: lr.load(json.load(open(f)),p); plant(lr,p,30,h0=240.)
    v=lr.diagnostics_view(p); q=replace(p,emitter_output=lr.strengths(p),emitter_evidence=0.0)
    print("STORED" if len(A)>2 else "30 DAYS AFTER UPGRADE",kind,"true 0.3 learned",round(float(lr.scales[0]),3),"windows",lr.count,"stands_still",v["stands_still"],"source",v["zones"][0]["source"],"plan UA",round(float(E.zone_conductances(q)[0]),4),"nameplate",round(float(E.zone_conductances(p)[0]),4))
    if len(A)<3:
        l2=EL.EmitterLearner(); l2.load(json.load(open(f)),p); plant(l2,p,30,h0=240.,sig=1); print("   with a running signal: learned",round(float(l2.scales[0]),3),"windows",l2.count,l2.reason)
        c=replace(p,dhw_combi_tank_enabled=True); vc=lr.diagnostics_view(c); print("   combi: reason",vc["stands_still"],"value",vc["zones"][0]["value"],"outputs_at_c",vc["outputs_at_c"])
# true disagreement: on and off windows draw differently; how many windows until it is named
p=L.house(E.EMITTER_RADIATORS); rng=np.random.default_rng(1)
for gap in (0.,.1,.2,.3,.5,.8):
    res=[]
    for run in range(20):
        lr=EL.EmitterLearner(); lr.ensure_specs(p); hit=None
        for i in range(400):
            on=i%2==0; d=20*.3*(1+gap/2 if on else 1-gap/2)*(1+rng.normal(0,.08))
            w=EL._StoreWindow(float(i),45.,np.array([20.]),on_kwh=d if on else 0.,off_seen=not on)
            s=EL.make_sample(p,float(i+1),tank_c=40.,outlet_c=38.,rooms_c=(21.,),outdoor_c=-8.,pump_heat_kw=0.,pump_on=on,has_heat_meter=True,has_outlet=True)
            lr._commit_store_window(s,w,1.,d)
            if lr.states_disagree: hit=i; break
        res.append(hit)
    ok=[r for r in res if r is not None]; print("DISAGREE gap",gap,"named",len(ok),"of 20, median window",int(np.median(ok)) if ok else None)
from custom_components.heatpump_optimizer import store_schema as SS
base={"t":"2026-01-15T00:00:00+00:00","mode":"auto","solve_wall_ms":12.0}
for n,x in (("old row",{}),("new row",{"work_budget":18750.0,"work_spent":14200.0,"work_dropped":{"starts":3,"evaluations":1}}),("negative spent",{"work_spent":-1.0}),("dropped not a dict",{"work_dropped":3})):
    print("STORE",n,"admitted",SS.admitted("debug",{"rows":[{**base,**x}]}))
