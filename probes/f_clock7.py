"""Seventh windows: what one clock step back does to a fault hold, a retry, a frequency write and a hot-water lease."""
import os, sys, asyncio
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[v]="1"
root=sys.argv[1]
for p in ("tests","tests/hastub","custom_components"): sys.path.insert(0,f"{root}/{p}")
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from homeassistant.helpers import issue_registry as ir
from heatpump_optimizer import fault_hold, pump_arbiter as arb
T0=datetime(2026,1,15,14,0,tzinfo=timezone.utc)
live={}
ir.async_create_issue=lambda h,d,i,**k: live.__setitem__(i,1)
ir.async_delete_issue=lambda h,d,i: live.pop(i,None)
def fault(back):
    live.clear(); hass=FakeHass({}); e=FakeEntry(data={},entry_id="e")
    cfg={"heat_pump_fault_entity":"binary_sensor.f","fault_hold":True}
    st=FakeState("on"); st.last_changed=st.last_updated=st.last_reported=T0; hass.states.set("binary_sensor.f",st)
    seen=[]
    for real in range(0,24*60,1):
        now=T0+timedelta(minutes=real)-(timedelta(hours=back) if real>=30 else timedelta())
        dt_util.freeze(now); seen.append((fault_hold.holding(e,hass,cfg,off=False,released=False,now=now), any("fault_hold" in i for i in live)))
    gap=[m for m,(h,_) in enumerate(seen) if m>=30 and not h]; quiet=[m for m,(_,n) in enumerate(seen) if m>=30 and not n]
    print(f"alarm stands throughout; clock set back {back} h at minute 30: hold let go for {len(gap)} minutes, notice down for {len(quiet)}")
for b in (0,1,3): fault(b)
def retry(back):
    held=arb.ArbiterState(); inp=NS(hass=FakeHass({}),entry_id="e",config={})
    dt_util.freeze(T0); arb._not_held(inp,held,"mode",{"entity":"x","observed":"1","value":"2"},T0)
    async def run():
        for m in range(1,1000):
            now=T0+timedelta(minutes=m)-timedelta(hours=back)
            try: back_=await arb._held_back(inp,None,held,"mode","sensor.ro",now)
            except Exception as err: return f"{m} {err!r}"
            if arb.utc_elapsed_seconds(now,held.retry["mode"])>=0: return m
    print(f"ignored write, clock set back {back} h: sent again after {asyncio.run(run())} minutes")
for b in (0,1,3): retry(b)
