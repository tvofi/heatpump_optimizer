"""Cycles the real coordinator runs by itself after a limit of 0 kW, in a fixed mode, after failed solves, and in the null case.
Run: PYTHONPATH=tests/hastub python3 loop.py REPO"""
import sys, asyncio, logging
from datetime import timedelta
REPO=sys.argv[1]
sys.path[:0]=[f"{REPO}/{d}" for d in ("tests","tests/hastub","custom_components")]
logging.disable(logging.CRITICAL)
from unittest import mock
from harness import FakeState
from homeassistant.util import dt as dt_util
from plants import _R9F13_NOW as NOW, _r9f13_make as make
from heatpump_optimizer import coordinator as cm
ON={"compressor_modulation":"on_off","heat_pump_min_power":3.0,"heat_pump_max_power":3.0,"power_limit_entity":"input_number.limit","optimization_interval":30}
async def run(name, case, kw):
    dt_util.freeze(NOW)
    hass,entry,c=make("loop"+name,ON)
    def lim(v): hass.states.set("input_number.limit",FakeState(v,attributes={"unit_of_measurement":"kW"}))
    lim("unavailable")
    hass.states.set("sensor.indoor",FakeState("19.6")); 
    jobs=[]
    def bg(_h,job,name=None,**k): jobs.append((name,job))
    entry.async_create_background_task=bg
    solves=[0]; fail=[False]
    async def solve(_h,o,i):
        solves[0]+=1
        if fail[0]: raise RuntimeError("no")
        return cm.optimize_in_process(o,i)
    with mock.patch.object(cm,"_await_optimize",solve):
        await c._async_update_data()
        for n,j in jobs: j.close()
        jobs.clear()
        p=c._optimization_result
        first=[round(a+b,1) for a,b in zip(p.power_schedule,p.dhw_power_schedule or [0]*99)][:4]
        solves[0]=0
        if case in ("comfort","boost","off"): c._mode=case
        if case=="fail": fail[0]=True
        lim(kw); cycles=0; t=NOW
        cbs=[cb for ids,cb in hass.state_listeners if "input_number.limit" in ids]
        for _ in range(40):
            t+=timedelta(seconds=5); dt_util.freeze(t)
            if _==0:
                for cb in cbs: cb(None)
            ref=[(n,j) for n,j in jobs if "refresh" in (n or "")]
            for n,j in jobs:
                if "refresh" not in (n or ""): j.close()
            jobs.clear()
            if not ref: break
            for n,j in ref: j.close()
            cycles+=1
            await c._async_update_data()
    print(f"LOOP {name}: plan {first}; one write of {kw} kW; refreshes before it rests: {cycles}{' (stopped counting)' if cycles>=40 else ''}, solves {solves[0]}, plan limit {c._optimization_result.outside_kw}",flush=True)
which=sys.argv[2:] or ["auto","fail","comfort","boost","off"]
for m in which: asyncio.run(run(m,m,"0"))
asyncio.run(run("control, limit 5","auto","5"))
