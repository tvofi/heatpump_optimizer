"""Does trying a steering value in the program's own model tell what happens in the house? usage: trysteer.py HOUSE_NO -> JSON lines.
"tried": planner and house are both the ENTERED model (heat loss 25 % too high), cold days. "outcome": the same plan settings, run in the TRUE house, milder days.
"tried_mild": the entered model on the outcome's own milder days, so a miss can be laid to the model or to the weather.
Three equal runs with tiny start differences give the noise of each.

PASS RULE, written before the run (judge_try.py applies it). noise = largest minus smallest net cost of the three equal runs.
A pair (house, value) COUNTS when its tried cost differs from "as is" by more than twice that house's tried noise.
Proposal 4 passes when at least 10 pairs in at least 5 houses count AND at least 80 % of them move the outcome cost the same way
AND no counted cheaper value brings more than 1 degree-hour a day extra too cold (room or tap) that the try did not show.
Fewer than 10 pairs: not shown. Read on tried -> outcome; tried_mild only explains a miss."""
import sys,json,os; from simrun import *; from houses import H; from concurrent.futures import ProcessPoolExecutor
def one(a):
    no,name,kind,e,t,cl,j=a
    try: r=loop(e,t,clim=cl,jit=j)
    except Exception as x: r={"error":repr(x)[:200]}
    return {"house":no,"value":name,"kind":kind,"jit":j,**{k:(float(v) if not isinstance(v,str) else v) for k,v in r.items()}}
if __name__=="__main__":
    no=sys.argv[1]; cfg=next(v for k,v in H.items() if k.split()[0]==no); p,o=mk(cfg)
    two={k:1.25*getattr(p,k) for k in("upper_floor_heat_loss","lower_floor_heat_loss")} if p.two_zone_enabled else {"house_heat_loss_coefficient":1.25*p.heat_loss_coefficient}
    V=[("as is",{},j) for j in(0.,.1,-.1)]+[(f"{k} x{f}",{k:getattr(o,k)*f},0.) for k in("price_weight","comfort_weight") for f in(.3,3)]
    if p.dhw_enabled: V+=[(f"dhw_setpoint {d:+}",{"dhw_setpoint":p.dhw_setpoint+d},0.) for d in(-5,5)]
    J=[]
    for n,ch,j in V: J+=[(no,n,"tried",{**cfg,**two,**ch},{**cfg,**two,**ch},"winter_cold",j),(no,n,"tried_mild",{**cfg,**two,**ch},{**cfg,**two,**ch},"winter_mild",j),(no,n,"outcome",{**cfg,**two,**ch},{**cfg,**ch},"winter_mild",j)]
    if "--count" in sys.argv: print(no,len(J)); sys.exit()
    with ProcessPoolExecutor(int(os.environ.get("JOBS","1"))) as ex:
        for r in ex.map(one,J): print(json.dumps(r),flush=True)
