import sys; sys.path.insert(0, sys.argv[1])
from rig import *
from homeassistant.helpers.storage import _reset_store_disk
async def st(hass, a):
    try: return await hass.services.async_call("heatpump_optimizer","debug_collect",{"action":a})
    except Exception as e: return repr(e)[:200]
async def main():
    _reset_store_disk()
    hass, entry = make({})
    await setup(hass, entry); await cycle(entry)
    print("status0", await st(hass,"status"))
    print("start", await st(hass,"start"), "options", entry.options.get("debug_collect"))
    await integ.async_update_options(hass, entry); print("reload req", hass.config_entries.reloaded)
    await reload(hass, entry)
    for _ in range(3): await cycle(entry)
    print("status1", await st(hass,"status"))
    print("stop", await st(hass,"stop"))
    for _ in range(2): await cycle(entry)
    print("status2", await st(hass,"status"))
    await reload(hass, entry)
    for _ in range(2): await cycle(entry)
    print("status3 after reload", await st(hass,"status"))
    print("start again", await st(hass,"start"))
    for _ in range(2): await cycle(entry)
    print("status4", await st(hass,"status"))
asyncio.run(main())
