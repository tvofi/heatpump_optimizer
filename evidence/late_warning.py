import sys,asyncio,functools,logging,tempfile
sys.path.insert(0,sys.argv[1]+"/custom_components")
from homeassistant.core import HomeAssistant
from homeassistant.helpers.event import async_call_later
from heatpump_optimizer import solve_gate as g
said=[]
g._LOGGER=type("L",(),{"warning":staticmethod(lambda m,*a:said.append(m%a))})
class O:pass
async def main():
    hass=HomeAssistant(tempfile.mkdtemp()); keep=[]
    for name,landed,solving,at_arm,at_fire,cancel in [("waiting",0,1,"auto","auto",0),("idle",0,0,"economy","economy",0),("landed",1,0,"auto","auto",0),("turned off meanwhile",0,1,"auto","off",0),("turned on meanwhile",0,1,"off","auto",0),("unloaded",0,1,"auto","auto",1)]:
        o=O(); o._mode=at_arm; keep.append(o); said.clear()
        un=async_call_later(hass,0.05,functools.partial(g.async_warn_unplanned,g.gate_for(o),lambda o=o:o._mode,30.0))
        gate=g.gate_for(o); gate.landed,gate.solving=bool(landed),bool(solving); o._mode=at_fire
        if cancel: un()
        await asyncio.sleep(0.2); await hass.async_block_till_done()
        print("RESULT",name,said)
    await hass.async_stop(force=True)
asyncio.run(main())
