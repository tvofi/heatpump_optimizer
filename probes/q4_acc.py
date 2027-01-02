"""Real Home Assistant storage: a task cancelled while its save is being written; is the document on disk? argv: none."""
import asyncio, tempfile, json, os, time
from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store
async def main():
    hass = HomeAssistant(tempfile.mkdtemp()); await hass.async_start()
    for how in ("free", "lock_held", "left_alone"):
        lost = 0
        for i in range(40):
            s = Store(hass, 1, f"{how}{i}"); await s.async_save({"n": 0})
            other = asyncio.create_task(s.async_save({"n": 1})) if how == "lock_held" else None
            if other: await asyncio.sleep(0)
            t = asyncio.create_task(s.async_save({"n": 2})); await asyncio.sleep(0)
            if how != "left_alone": t.cancel()
            await asyncio.gather(t, *([other] if other else []), return_exceptions=True); await asyncio.sleep(0.02)
            lost += json.load(open(s.path))["data"]["n"] != 2
        print("RESULT", how, "lost", lost, "of 40")
    await hass.async_stop(force=True)
asyncio.run(main())
