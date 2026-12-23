"""Reviewer's probe, real Home Assistant core: does unload cancel or await the task behind circulation._send's
service call (blocking not passed)? Control: the same call with blocking=True leaves none alive.
usage: service_task.py <export root>"""
import asyncio, sys, tempfile, types
sys.path.insert(0, sys.argv[1])
import homeassistant.const as hc
from homeassistant.core import HomeAssistant
from homeassistant.config_entries import ConfigEntry
from custom_components.heatpump_optimizer import circulation

def entry():
    return ConfigEntry(version=1, minor_version=1, domain="heatpump_optimizer", title="t", data={}, options={}, source="user",
                       unique_id=None, discovery_keys=types.MappingProxyType({}), subentries_data=None)

async def one(blocking):
    hass = HomeAssistant(tempfile.mkdtemp()); e = entry(); done = []
    async def slow(call):
        await asyncio.sleep(1.0); done.append(call.service)
    hass.services.async_register("homeassistant", "turn_on", slow)
    before = set(asyncio.all_tasks())
    if blocking:
        await hass.services.async_call("homeassistant", "turn_on", {"entity_id": "switch.p"}, blocking=True)
    else:
        await circulation._send(hass, "switch.p", 1.0)     # the package's own line
    await e._async_process_on_unload(hass)                 # Home Assistant's unload of the entry
    alive = [t for t in asyncio.all_tasks() - before if not t.done()]
    landed = list(done); await asyncio.sleep(1.3)
    print(f"{'control blocking=True' if blocking else 'circulation._send'}: alive_after_unload={len(alive)} landed_before={landed} landed_after={done}", [t.get_name() + ' ' + t.get_coro().__qualname__ for t in alive])
    return len(alive)

async def main():
    a, c = await one(False), await one(True)
    print(f"RESULT ha={hc.__version__} alive_after_unload={a} control={c}")
asyncio.run(main())
