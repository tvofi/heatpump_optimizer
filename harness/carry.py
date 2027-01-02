"""The four carried cases of 2 January, and the joined hand-back while the switch is owed."""
import asyncio, rig, sys
from rig import OR, FakeState, P
from m1 import st, only
from heatpump_optimizer import boost
K="switch.hp"
def show(name,**k):
    try: r=asyncio.run(rig.run(**k))
    except Exception as e: print(name,"ERR",repr(e)[:200]); return
    c=[(l[0],l[1].split("_")[-1]+l[3].replace("{}","").strip()) for l in r["log"] if l[2]==K and l[0]>=k.get("frm0",25)]
    print(f"{name:52s} sw={r['switch']} calls={len(c)} stuck={r['stuck']} running={r['running']} armed={'pump_arbiter_supply' in r['armed']}",flush=True)
async def crashed(c,h):
    (await OR._armed_record(h,c.entry)).armed["pump_arbiter_supply"]=None
    h.states.set(K,FakeState("off"))
ALWAYS=set(range(2,99)); W=lambda a,b,h: only(K,lambda m,s:h if a<=m<b else None)
blk=lambda c,_h,_p: boost.set_block(c,"all",True)
for d in ("off","control"):
    print("##",d)
    show("1 pause: off 120, stale at 122, hang",duties="s"*8+"-"*40,duty=d,hours=3,hang="weather")
    show("1 pause: same, solves fail",duties="s"*8+"-"*40,duty=d,hours=3,fail_solves=ALWAYS)
    show("2 switch OFF call never returns (30)",duty=d,hours=5,behave=W(30,31,"hang"))
    show("2 switch ON call never returns (180)",duty=d,hours=5,behave=W(180,181,"hang"))
    show("2 switch OFF never returns, Off at 60",duty=d,hours=5,behave=W(30,31,"hang"),actions={60:[lambda c,h,p:c.async_set_mode("off")]})
    show("2 valve call never returns (60)",duty=d,hours=5,behave=lambda m,e,s,x:"hang" if e=="number.valve" and m<3 else None)
    show("3 comfort, both blocked at 45",duty=d,hours=6,mode="comfort",duties="-"*48,actions={45:[blk]})
    show("3 auto, both blocked at 45, to comfort at 60",duty=d,hours=6,duties="s"*48,actions={45:[blk],60:[lambda c,h,p:c.async_set_mode("comfort")]})
    show("4 crash off, first cycle hangs",duty=d,hours=8,tune=crashed,hang="weather",at=1)
    show("4 crash off, every solve fails",duty=d,hours=8,tune=crashed,fail_solves=set(range(1,99)))
    show("J owed OFF (away 28-130), cycle hangs at 61",duty=d,hours=4,hang="weather",actions={28:[st(K,"unavailable")],130:[st(K,"on")]})
    show("J raise+arrive OFF from 30, cycle hangs at 61",duty=d,hours=4,hang="weather",behave=W(30,70,"raise+arrive"))
    show("J restore ON refused 150-170, hang at 61",duty=d,hours=5,hang="weather",behave=W(145,175,"raise"))
    show("J restore ON away 140-170, hang at 61",duty=d,hours=5,hang="weather",actions={140:[st(K,"unavailable")],170:[st(K,"off")]})
    show("J owed ON 180-, cycle hangs at 181",duty=d,hours=5,hang="weather",at=181,behave=W(180,260,"raise"))
    show("J solves fail, OFF owed",duty=d,hours=4,fail_solves=ALWAYS,actions={28:[st(K,"unavailable")],140:[st(K,"on")]})
