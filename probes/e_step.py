"""Each repaired limit, the clock stepped late in its run (not one minute after the stamp), and a forward step that is put right again.
Real minutes until it lets go. Arguments: <tree>. Steps are (real minute, hours the clock reads off from then on)."""
import os, sys, asyncio, logging; logging.disable(50)
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[v]="1"
root=sys.argv[1]
for p in ("tests","tests/hastub","custom_components"): sys.path.insert(0,f"{root}/{p}")
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
from unittest import mock
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import fault_hold, pump_arbiter as arb, disinfection as dis, running_cycle as rc
T0=datetime(2026,1,15,14,0,tzinfo=timezone.utc)
def clock(m,steps):
    off=0.0
    for at,h in steps:
        if m>=at: off=h
    return T0+timedelta(minutes=m)+timedelta(hours=off)
def first(fn,steps,start=1):
    for m in range(start,1400):
        n=clock(m,steps); dt_util.freeze(n)
        if fn(n): return m
def lease(s):
    held=arb.ArbiterState(); inp=NS(state=NS(outdoor_temperature=0.0),mode="auto",action={},plan=None)
    with mock.patch.object(arb,"_below_plan",lambda *a:True):
        arb._leased(inp,held,"dhw",clock(0,s)); return first(lambda n: arb._leased(inp,held,"dhw",n) is None,s)
def retry(s):
    held=arb.ArbiterState(); inp=NS(hass=FakeHass({}),entry_id="e",config={}); t=clock(0,s); dt_util.freeze(t)
    arb._not_held(inp,held,"mode",{"entity":"x","observed":"1","value":"2"},t)
    def go(n):
        if hasattr(held,"waiting"): return not held.waiting("mode",n,timedelta(minutes=arb.RETRY_MINUTES))
        return arb.utc_elapsed_seconds(n,held.retry["mode"])>=0
    return first(go,s)
def lost(s):
    with mock.patch.object(dis.DisinfectionSwitch,"entity_id",property(lambda _:"switch.new")):
        d=dis.DisinfectionSwitch.__new__(dis.DisinfectionSwitch); d.owned=["switch.old"]; d.lost=[]; d._readings={}; d._unreadable_since={}; d.hass=None
        def go(n): asyncio.run(d.release(n)); return bool(d.lost)
        go(clock(0,s)); return first(go,s)
def fault(s):
    hass=FakeHass({}); e=FakeEntry(data={},entry_id="e"); st=FakeState("on"); st.last_changed=clock(0,s); hass.states.set("binary_sensor.f",st)
    cfg={"heat_pump_fault_entity":"binary_sensor.f","fault_hold":True}
    return first(lambda n: fault_hold.holding(e,hass,cfg,off=False,now=n),s,0)
def holdgap(s):
    hass=FakeHass({}); e=FakeEntry(data={},entry_id="e"); st=FakeState("on"); st.last_changed=clock(0,s); hass.states.set("binary_sensor.f",st)
    cfg={"heat_pump_fault_entity":"binary_sensor.f","fault_hold":True}; gap=0; on=[]
    for m in range(0,600):
        if m==500: o=FakeState("off"); o.last_changed=clock(m,s); hass.states.set("binary_sensor.f",o)
        n=clock(m,s); dt_util.freeze(n); on.append(fault_hold.holding(e,hass,cfg,off=False,now=n))
    return {"let go while the alarm stood, min":sum(not x for x in on[20:500]),"held after it cleared, min":sum(on[500:])}
def bound(s):
    t=clock(0,s); cy=rc.RunningCycle(t,t)
    return first(lambda n: rc.utc_elapsed_seconds(n,cy.bound(n,t) if hasattr(cy,"bound") else t)>=12*3600.0,s)
LIMITS=(("ignored write",retry,5),("fault not yet held",fault,10),("lost switch",lost,30),("hot-water stretch",lease,90),("cycle bound",bound,720))
for name,fn,lim in LIMITS:
    k=max(1,int(lim*0.8)); back=lim*0.6/60
    print(f"{name}, limit {lim}:",{"none":fn(()),f"back {back*60:g} min at minute {k}":fn(((k,-back),)),f"back 2 h at minute {k}":fn(((k,-2.0),)),
      "forward 3 h at minute 1":fn(((1,3.0),)),"3 h ahead at the stamp, put right at minute 2":fn(((0,3.0),(2,0.0)))})
for s in ((),((30,-2.0),),((30,3.0),),((0,3.0),(30,0.0)),((30,-2.0),(200,0.0),(300,-5.0))): print("standing hold, steps",s,holdgap(s))
