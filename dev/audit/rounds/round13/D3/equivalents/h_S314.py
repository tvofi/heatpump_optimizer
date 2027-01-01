# The power-feedback loop on a return target (0.1 K step). One service call fails (pump gateway not answering),
# the loop's next target is the earlier one again, and the controller then cuts that write to exactly 0.3 K under it.
import random, logging, sys
from datetime import timedelta
from custom_components.heatpump_optimizer import pump_arbiter
from plants import _FbCoord,_FB_T0,_FB_SET,_FB_RETURN,_fb_pa,_fb_aio
logging.disable(logging.CRITICAL)
def run(seed, show=False):
    rng=random.Random(seed); c=_FbCoord(feedback=True,plan_kw=1.0,ceiling=32.0); held=_fb_pa.state_for(c); held.loaded=True
    fail={"on":False}; real=c.hass.services.async_call
    async def call(*a,**k):
        if fail["on"]: raise RuntimeError("gateway timeout")
        return await real(*a,**k)
    c.hass.services.async_call=call
    log=[]; hit=None
    for m in range(40):
        c.power=round(rng.choice([0.7,0.8,0.9,1.0,1.1,1.2]),3); c.hass.states.get(_FB_RETURN).state="25.9"
        fail["on"]= hit is None and m>6 and rng.random()<0.3
        n=len(c.hass.services.calls); _fb_aio.run(_fb_pa._arbitrate(c,held,c.arbiter_inputs(),"control",_FB_T0+timedelta(minutes=m)))
        new=[d["value"] for _,_,d in c.hass.services.calls[n:] if d.get("entity_id")==_FB_SET]
        r=held.feedback
        if new: c.hass.states.get(_FB_SET).state=str(new[-1])
        log.append((m,new,None if r is None else (r.prev_c,r.sent_c,r.cut_lo_c,r.cut_hi_c)))
        if hit is None and new and r and r.sent_c is not None and r.sent_c==r.prev_c:
            o=round(r.sent_c-0.3,1)
            if abs(o-r.sent_c)>0.3 and r.sent_c-0.3<=o: hit=m; c.hass.states.get(_FB_SET).state=str(o); log.append(("controller holds",o))
        if hit is not None and m>hit+6: break
    return hit,log
for s in range(400):
    hit,log=run(s)
    if hit is not None: break
print("seed",s,"hit",hit)
if hit is not None:
    for l in log:
        if l[0]=="controller holds" or l[0]>=hit-3: print(l)
