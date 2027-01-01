#!/usr/bin/env python3
"""D1-s3 repair_write (D1.M5, handed-over C21, C28, C29): fault the write behind the set-point Fix button.

Metric: per state of the set-point entity, delivered = calls the entity can receive (a state Home
Assistant delivers to), cleared = the notice was cleared, raised = the flow raised.
Run (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3/repair_write.py
Perturbation: --guard (write_setpoint refuses an entity delivers_to says cannot hear): cleared_undelivered -> 0.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: linux cloud container, 4 cpu.
"""
import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(_k,"1")
import asyncio, sys
sys.path[:0]=["tests","custom_components","tests/hastub"]
from harness import FakeHass, FakeState
from homeassistant.exceptions import HomeAssistantError
from heatpump_optimizer import repairs, wood_fuel, inputs
cleared=[]; repairs.clear_issue=lambda h,i:cleared.append(i)
if "--guard" in sys.argv:
    real=repairs.write_setpoint
    async def g(h,e,v,**k):
        if not inputs.delivers_to(h.states.get(e)): raise HomeAssistantError("entity unavailable")
        return await real(h,e,v,**k)
    repairs.write_setpoint=g
und=0
async def one(name,state,fail):
    global und
    cleared.clear(); hass=FakeHass()
    if state is not None: hass.states.set("number.sp",FakeState(state,attributes={"min":30,"max":65,"step":1}))
    calls=[]
    async def call(d,s,data=None,**k):
        calls.append((d,s,data)); 
        if fail: raise HomeAssistantError("offline")
    hass.services.async_call=call; f=repairs.DhwSetpointRepairFlow(); f.hass=hass; f.data={"entity_id":"number.sp","target":50.0,"value":50.0}; raised=""
    try: r=await f.async_step_confirm({})
    except Exception as e: raised=type(e).__name__
    ok=inputs.delivers_to(hass.states.get("number.sp")) and bool(calls) and not fail
    und+=bool(cleared) and not ok
    print(f"RESULT {name}: calls={len(calls)} delivered={int(ok)} cleared={int(bool(cleared))} raised={raised or 0}")
async def main():
    await one("healthy","45",False); await one("write_raises","45",True); await one("unavailable","unavailable",False); await one("missing",None,False)
asyncio.run(main()); print(f"RESULT cleared_undelivered={und}")
bad=0
import inspect
sig=inspect.signature(wood_fuel._wood_override_fuel); n=0
for v in (None,"x",float("nan"),float("inf"),-1,[],{}):
    for f in (wood_fuel.wood_fuel_ready,wood_fuel._wood_override_fuel):
        n+=1; cfg={"wood_furnace_enabled":True,"wood_type":v,"wood_packing":v,"wood_price_sek_m3":v,"wood_furnace_efficiency":v,"wood_tank_top_entity":"sensor.x","external_heat_detection_enabled":True}
        a=[cfg,cfg,cfg][:sum(p.default is p.empty and p.kind<2 for p in inspect.signature(f).parameters.values())]
        try: f(*a)
        except Exception as e: bad+=1; print("wood",f.__name__,repr(v),type(e).__name__,str(e)[:80])
print(f"RESULT wood_calls={n} wood_escapes={bad}  {sig}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}")
import time as _t, resource as _r
print(f"RESULT thread_factor={_t.process_time()/max(_t.thread_time(),1e-9):.3f}"); print(f"RESULT swapins={_r.getrusage(_r.RUSAGE_SELF).ru_nswap}")
