import asyncio
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
async def run(kind):
    hass = HomeAssistant("/tmp/hpo-probe")
    e = ConfigEntry(version=1, minor_version=1, domain="x", title="t", data={}, source="user", options={}, unique_id=None, discovery_keys={}, subentries_data=None)
    ran=[]
    e.async_on_unload(lambda: ran.append(1))
    async def c(): return None
    e.async_on_unload({"tuple":lambda:(None,None),"none":lambda:None,"coro":lambda:c()}[kind])
    try:
        await e._async_process_on_unload(hass); r="ok"
    except Exception as x: r=f"{type(x).__name__}: {x}"
    print(kind, r, "earlier ran=", bool(ran))
    await hass.async_stop(force=True) if hasattr(hass,"async_stop") else None
for k in ("tuple","none","coro"): asyncio.run(run(k))
