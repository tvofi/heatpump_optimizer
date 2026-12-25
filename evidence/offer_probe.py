"""A reload inside Home Assistant's integration lookup: does the next run's lookup still answer?

The lookup is Home Assistant's own single flight (loader.async_get_integrations, the same in 2025.6.0 and 2026.12.3):
the first caller puts a future in the cache, awaits an executor job, then sets it; a later caller waits for that future.
usage: offer_probe.py <main|branch|fixed>
"""
import asyncio
import sys
import types

sys.path.insert(0, "custom_components")
from heatpump_optimizer import scenario_offer as so

arm = sys.argv[1]
cache: dict = {}


async def lookup(hass, domain):
    found = cache.get(domain)
    if found:
        await asyncio.wait([found])
        raise found.result()
    needed = cache[domain] = asyncio.get_running_loop().create_future()
    await asyncio.get_running_loop().run_in_executor(None, __import__("time").sleep, 0.3)
    cache.pop(domain)
    needed.set_result(LookupError(domain))
    raise LookupError(domain)


so.async_get_integration = lookup
if arm == "fixed":
    inner = so._external_installed

    async def shielded(hass):
        return await asyncio.shield(inner(hass))
    so._external_installed = shielded


class Hass:
    is_running, data, config, config_entries = True, {}, types.SimpleNamespace(components=set()), None

    def __init__(self):
        self.tasks = []

    def async_create_task(self, coro, name=None, **_):
        self.tasks.append(asyncio.get_running_loop().create_task(coro))
        return self.tasks[-1]


class Entry:
    def async_on_unload(self, _):
        pass


async def landed():
    return None


async def main():
    errors = []
    asyncio.get_running_loop().set_exception_handler(lambda _l, ctx: errors.append(ctx["message"]))
    hass, entry = Hass(), Entry()
    if arm == "main":
        so.schedule_offer_discovery(hass, entry)  # main's unload holds no handle on this task: nothing cancels it
        await asyncio.sleep(0.05)
        so.schedule_offer_discovery(hass, entry)
    else:
        from heatpump_optimizer.entry_tasks import EntryTasks
        run = EntryTasks(hass, entry)
        so.schedule_offer_discovery(hass, entry, run.spawn)
        await asyncio.sleep(0.05)
        await run.end(landed())
        so.schedule_offer_discovery(hass, entry, EntryTasks(hass, entry).spawn)
    await asyncio.wait(hass.tasks, timeout=5)
    left = [t for t in hass.tasks if not t.done()]
    print(f"{arm}: {len(left)} of {len(hass.tasks)} lookups still waiting after 5 s; loop errors {errors}")
    for t in left:
        t.cancel()

asyncio.run(main())
