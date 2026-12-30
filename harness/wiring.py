"""Store round trips, upgrade, seed, and changed settings. Usage: wiring.py <repo>"""
import sys, json, math, copy
from dataclasses import replace
R=sys.argv[1]; sys.argv=[sys.argv[0],R]; sys.path.insert(0,R)
import learner_sim as L; EL,E=L.EL,L.E
from custom_components.heatpump_optimizer import valve_store as V
p=L.house(E.EMITTER_RADIATORS); lr,_,_=L.run(p,.3,days=5)
raw=json.loads(json.dumps(lr.as_dict())); b=EL.EmitterLearner(); b.load(raw,p)
print("round trip",lr.scales,b.scales,b.count,b.reason)
q=replace(p,emitter_output=b.strengths(p)); print("published ua: nameplate",round(V.valve_ua(p),4),"learned",round(V.valve_ua(q),4),"true at 30K",round(.3*EL.zone_specs(p)[0].first_total,4))
for lab,ch in (("heat loss +10%",dict(heat_loss_coefficient=.165)),("learned house scale",dict(house_heat_loss_scale=1.2)),("cop",dict(cop_nominal=4.2)),("two zones",dict(two_zone_enabled=True))):
    c=EL.EmitterLearner(); c.load(raw,p)
    try:
        c.ensure_specs(replace(p,**ch)); print("change",lab,"scales",c.scales,"count",c.count,c.zone_counts,"publishes",bool(c.count>0 or any(c.zone_counts)))
    except TypeError as e: print(lab,e)
for pos in (0,.5,1,"x",None,float("nan")):
    c=EL.EmitterLearner(); c.load(None,p,{"position":pos}); pp=replace(p,emitter_output=c.strengths(p)) if c.seeded_from_evidence else p
    old=replace(p,emitter_evidence=pos if isinstance(pos,(int,float)) and pos==pos else 0.)
    print("upgrade from position",pos,"seeded",c.seeded_from_evidence,"scale",c.scales,"ua old",round(V.valve_ua(old),4),"ua new",round(V.valve_ua(pp),4))
for bad in ({},{"zones":3},{**raw,"precision":[[float("nan")]]},{**raw,"precision":[[-1e9]]},{**raw,"precision":[[0.0]]},{**raw,"rhs":["a"]},{**raw,"count":True},{**raw,"zones":{"house":None}},{**raw,"on_residuals":None}):
    c=EL.EmitterLearner()
    try: c.load(bad,p); print("bad store ok",c.scales,c.count,c.reason); c.diagnostics_view(p)
    except Exception as e: print("CRASH",type(e).__name__,e,str(bad)[:80])
