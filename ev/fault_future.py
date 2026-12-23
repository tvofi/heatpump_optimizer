"""Reviewer's probe: fault_hold when the fault flag's stamp is ahead of the clock (a backward host-clock step)."""
import sys; sys.path.insert(0,"tests")
from datetime import datetime,timedelta,timezone
from harness import FakeHass,FakeState,FakeEntry
from heatpump_optimizer import const as c, fault_hold as fh
T=datetime.now(timezone.utc); cfg={c.CONF_HEAT_PUMP_FAULT_ENTITY:"b.f","fault_hold":True}
def st(v,changed,reported):
    s=FakeState(v,last_updated=changed,last_reported=reported); s.last_changed=changed; return s
m=lambda x: T+timedelta(minutes=x)
for lab,s in (("stamp 1 min old",st("on",m(-1),m(-1))),("stamp 60 min ahead, on change",st("on",m(60),m(60))),("changed 60 min ahead, re-polled",st("on",m(60),m(-1)))):
    e=FakeEntry(data=cfg); h=FakeHass({"b.f":s})
    print("RESULT raised",lab,[bool(fh.holding(e,h,cfg,off=False,now=m(k))) for k in (0,30,45)])
e=FakeEntry(data=cfg); h=FakeHass({"b.f":st("on",m(-90),m(-1))}); a=fh.holding(e,h,cfg,off=False,now=T)
h.states.set("b.f",st("off",m(60),m(60))); b=fh.holding(e,h,cfg,off=False,now=T)
h.states.set("b.f",st("off",m(-1),m(-1))); print("RESULT held, then off with a stamp ahead, then off once the clock passes:",a,b,fh.holding(e,h,cfg,off=False,now=T))
