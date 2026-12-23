"""D6-s8-02, two change notes run at their own tags.
Metric: (boost) hours left after boost.restore on a stored 8 h boost one hour in, note says two; (leg) learned approach 20 min on a
10 min configured minimum, an addition would give 30.
Run: python3 rn_notes.py <export of v10.1.16> boost ; python3 rn_notes.py <export of v10.4.2> leg
"""
import asyncio, sys, types, inspect
R=sys.argv[1]; sys.path[:0]=[R+"/tests/hastub",R+"/tests",R+"/custom_components"]
from datetime import datetime, timedelta, timezone
from homeassistant.util import dt as d
T=datetime(2026,2,3,12,tzinfo=timezone.utc); d.now=lambda *a,**k:T; d.utcnow=lambda *a,**k:T
if sys.argv[2]=="boost":
    from heatpump_optimizer import boost as b
    coord=types.SimpleNamespace(entry=types.SimpleNamespace(entry_id="e"),hass=types.SimpleNamespace())
    held=b.BoostState()
    for name,hours,left in (("8 h",8.0,7.0),("no length stored",None,1.5)):
        payload={"until":(T+timedelta(hours=left)).isoformat()}; payload.update({"hours":hours} if hours else {})
        async def load(*a,**k): return {"space":payload}
        b.load_mapping=load; b._store=lambda c:None; held=b.BoostState(); b.held_for=lambda c:held
        asyncio.run(b.restore(coord)); u=held.until.get("space")
        print(f"RESULT boost_hours_left[{name}]={(d.as_utc(u)-T).total_seconds()/3600 if u else None}")
else:
    from heatpump_optimizer import duty_legs as L
    fn=next(f for n,f in vars(L).items() if inspect.isfunction(f) and "max(dhw_min, approach)" in inspect.getsource(f))
    names=list(inspect.signature(fn).parameters); print(fn.__name__,names)
    from heatpump_optimizer.entry_config import EntryConfig
    cfg=EntryConfig.from_mapping({"mode_leg_dhw_min_minutes":10,"mode_leg_heat_min_minutes":10})
    for ap in (0.0,5.0,20.0):
        kw={}
        for n,p in inspect.signature(fn).parameters.items():
            if n=="approach": kw[n]=ap
            elif n in("cfg","config"): kw[n]=cfg
            elif p.default is inspect._empty: kw[n]=next(v for v in vars(L).values() if inspect.isclass(v) and hasattr(v,"_replace") and "dhw_min" in v._fields)(*[0.0]*99) if False else None
        if kw.get("split","x") is None:
            cls=next(v for v in vars(L).values() if inspect.isclass(v) and "dhw_min" in getattr(v,"_fields",()))
            kw["split"]=cls(**{f:0.0 for f in cls._fields})
        r=fn(**kw); print(f"RESULT dhw_min[approach {ap}]={getattr(r,'dhw_min',r)}")
