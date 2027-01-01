"""async_cycle on a stale plan while the step tick's switch-ON is in flight and nothing is armed."""
import asyncio, logging
from harness import FakeHass, FakeState, FakeEntry
import sys
import custom_components.heatpump_optimizer.off_restore as OR
import custom_components.heatpump_optimizer.pump_arbiter as PA
async def main():
    cfg={"heat_pump_switch_entity":"switch.hp"}
    hass=FakeHass({"switch.hp":FakeState("off")}); entry=FakeEntry(data=cfg,entry_id="e")
    answer=asyncio.Event(); calls=[]
    async def slow(domain,service,data=None,**kw):
        calls.append(service)
        if service=="turn_on": await answer.wait()       # a switch that has not answered yet
    hass.services.async_call=slow
    tick=asyncio.create_task(PA.switch_supply(hass,entry,cfg,"switch.hp",True,"step"))
    await asyncio.sleep(0)
    for _ in range(5): await asyncio.sleep(0)
    print("in flight",calls,"armed",OR.diagnostics(entry)["armed"])
    cyc=asyncio.create_task(OR.async_cycle(hass,entry,cfg,off=False,stale=True))
    done,_=await asyncio.wait({cyc},timeout=1.0)
    print("cycle hand-back returned while the switch is silent:",bool(done), cyc.result() if done else None)
    off=asyncio.create_task(PA.switch_supply(hass,entry,cfg,"switch.hp",False,"cut-off"))
    hass.states._states["switch.hp"]=FakeState("on")
    await asyncio.wait({off},timeout=.3); print("calls sent after an OFF command in that window:",calls)
    answer.set(); await asyncio.gather(tick,cyc,off); print("end",calls,OR.diagnostics(entry)["armed"])
asyncio.run(main())
