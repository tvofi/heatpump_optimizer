"""Round 2: a setup that failed (the entry's own unload callback) with a cycle hanging, then ticks."""
import asyncio

from s1 import show


async def after(c, hass, entry, go, put):
    from heatpump_optimizer import coordinator as C

    async def nothing(_c):
        return None
    tick, n, real = getattr(C, "_async_owed_back", nothing), [], hass.services.async_call

    async def call(dom, svc, data=None, **kw):
        n.append((svc, (data or {}).get("entity_id")))
        return await real(dom, svc, data, **kw)
    hass.services.async_call = call
    go(tick(c))
    await asyncio.sleep(0)
    c._release_failed_setup()
    from rig import TICKS
    left = len(TICKS)
    for _ in range(40):
        go(tick(c))
        await asyncio.sleep(0)
    await asyncio.sleep(.2)
    return dict(ticks_left=left, calls=n, sw=hass.states.get("switch.hp").state, task=c._refresh_task is not None, rel=c._entry_released)

for hrs in (0.97, 1.01, 3):
    r = show(f"failed setup at {hrs}", hang="weather", hours=hrs, after=after)
    print("   ", r and r["after"])
