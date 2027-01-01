"""The manual-plan notification through apply, release, replace, reload, off and back."""
import asyncio, os
from datetime import datetime, timedelta, timezone
from hx import *
HEAD=os.environ["HEAD_TREE"]+"/blueprints/automation/notify_on_manual_plan.yaml"
BASE=os.environ["BASE_TREE"]+"/blueprints/automation/notify_on_manual_plan.yaml"
S="sensor.heat_pump_optimizer_plan_space_heating"
now=datetime.now(timezone.utc); iso=lambda d:(now+d).isoformat()
def plan(created, ends, released=(), space=("x",), dhw=None, keep_created=True):
    p={"expires_at":iso(ends),"space_slots":list(space) if space is not None else None,"dhw_slots":dhw,"released":list(released)}
    if keep_created: p["created_at"]=iso(created)
    return {"manual_override":p}
H=timedelta(hours=1); M=timedelta(minutes=1)
A=plan(-60*M,10*H); AR=plan(-60*M,10*H,released=("s1",)); B=plan(-5*M,10*H); N={"manual_override":None}
async def go(title,f,first,seq):
    calls=[]; box=await boot(f,"plan",{},calls,{S:first} if first else {}); marks=[]
    for lab,v,a in seq:
        n=len(calls); await put(box.hass,S,v,a() if callable(a) else a)
        marks.append(f"{lab}:{len(calls)-n}")
    msgs=[c[2].get('message') for c in calls]
    print(f"   {title:10s} {' '.join(marks)}   {msgs[:1]}"); await end(box)
async def main():
    print("HOME ASSISTANT",VERSION)
    for title,first,seq in (
      ("apply, release, replace (same end), clear",("on",N),[("apply A",1,A),("released",1,AR),("replace B",1,B),("clear",1,N)]),
      ("reload with A in force",("on",A),[("unavailable","unavailable",{}),("back",1,A)]),
      ("reload, unknown with attributes between",("on",A),[("unavailable","unavailable",{}),("unknown+A","unknown",A),("value+A",1,A),("unknown+AR","unknown",AR),("value+A",1,A)]),
      ("applied during an outage",("on",N),[("unavailable","unavailable",{}),("back with new",1,lambda:{"manual_override":{**A["manual_override"],"created_at":datetime.now(timezone.utc).isoformat()}})]),
      ("restart, A in force",("unavailable",{}),[("first",1,A)]),
      ("mode off and back to auto",("on",A),[("off",1,N),("auto",1,A)]),
      ("integration of before the update (no created_at), reload",("on",plan(0*M,10*H,keep_created=False)),[("unavailable","unavailable",{}),("back",1,plan(0*M,10*H,keep_created=False))]),
      ("hot water only",("on",N),[("apply",1,plan(-1*M,10*H,space=None,dhw=["y"]))]),
    ):
        print(title)
        for t,f in (("old file",BASE),("new file",HEAD)): await go(t,f,first,seq)
asyncio.run(main())
