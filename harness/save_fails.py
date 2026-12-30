"""save_fails.py: two armed entities, the disk refuses the save (full disk) during the restore. Are both entities still handed back? Run from a checkout."""
import os, runpy, sys, asyncio
g = runpy.run_path(sys.argv[1]); o = g["o"]; g["LOG"].clear()
async def go(kind):
    g["reset"](); hass, entry = g["fresh"]({"number.a": 35, "number.b": 40})
    await g["opt_write"](hass, entry, g["KEY_A"], "number.a", 55); await g["opt_write"](hass, entry, g["KEY_B"], "number.b", 55)
    async def bad(self, d): raise kind("no space left on device")
    real = g["Store"].async_save; g["Store"].async_save = bad
    try: r = await o.async_restore(hass, entry, {}, "off")
    except BaseException as e: r = f"raised {type(e).__name__}"
    g["Store"].async_save = real
    print(kind.__name__, "->", r, "handed back:", list(g["LOG"]), "a", hass.states.get("number.a").state, "b", hass.states.get("number.b").state)
from homeassistant.exceptions import HomeAssistantError
print("=== save fails")
for k in (OSError, HomeAssistantError): asyncio.run(go(k))
