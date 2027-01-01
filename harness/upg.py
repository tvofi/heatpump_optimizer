"""Persisted v12.0.0 record (a climbed 55 C set-point) loaded into the tree under review; then the loop runs. Also null houses: the
pass write with no feedback loop in play is compared across trees by printing every service call."""
import sys,asyncio,hashlib,json
import rev_loop as R
from datetime import timedelta
P,PA=R.P,R.PA
from heatpump_optimizer import arbiter_record as AR
print("record keys loaded:", [k for k in ("written","dropped","night_before","log")], "new fields default:", getattr(AR.ArbiterState(),"stop_gap","absent"))
class St:
    async def async_load(self): return {"written":{"space_setpoint":[55.0,P._FB_T0.isoformat()]},"dropped":{"space_setpoint":44.0},"night_before":{},"log":[]}
held=AR.ArbiterState()
import inspect; print("load_record", inspect.signature(AR.load_record))
def calls(**kw):
    out=[]
    for unit in ("flow","return"):
      for fb in (False,True):
        for plan in (0.0,.53,1.0,2.2):
          for step in (.1,.5,1.):
            for rd in (25.9,33.3,38.0):
              c=P._FbCoord(unit=unit,feedback=fb,plan_kw=plan,step=step,ceiling=45.,**kw); h=PA.state_for(c); h.loaded=True
              c.hass.states.get(P._FB_RETURN).state=str(rd)
              for m,pw in enumerate((0.0,.9,.9,1.4)):
                c.power=pw; asyncio.run(PA._arbitrate(c,h,c.arbiter_inputs(),"control",P._FB_T0+timedelta(minutes=m)))
              out.append(((unit,fb,plan,step,rd),[d.get("value") for _a,_b,d in c.hass.services.calls if d and d.get("entity_id")==P._FB_SET]))
    return out
json.dump([calls(),calls(power_entity=False)],open(sys.argv[2],"w"))
