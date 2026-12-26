"""Effect check of the power switch "hold", through production off_restore / pump_arbiter.

Run from a tree root: PYTHONPATH=tests/hastub python3 <this file>

One RESULT line per scenario. writes = switch service calls the integration attempted during
setup/stop/removal, after the arranging steps. wait = time inside stop or removal, as a multiple
of the patched STOP_WAIT_S (W = 0.2 s). right=yes means what the user would want:

scenario                                                        wanted
 1 optimizer off, HA stops                                      on
 2 optimizer off, person on, person off, stop                   off
 3 optimizer off, person calls turn_off again, stop             on
     (the repeat publishes an attribute in the person's context; a truly identical write is no event)
 4 person off while optimizer had it on (it then writes off)    off
 5 optimizer off, automation (no user_id) on then off, stop     off (the automation is the user's own)
 6 unloaded with restore failed, person on+off, reload, stop    off
 7 as 6, entry removed without setup                            off
 8 as 6, HA restarted in between (context has no user)          off
 9 as 6, switch attribute updated after the person's off        off
10 switch service never returns, stop                           bounded: wait <= 1.25 W, call tried,
                                                                restore still armed (on is impossible)
11 first restore call raises, second works                      on
12 person on, unavailable, person off, stop                     off
13 optimizer never turned it off (switch off), stop             off, no write
"""
import asyncio
import logging
import os
import sys
from datetime import timedelta
from types import SimpleNamespace

sys.dont_write_bytecode = True
sys.path[:0] = [os.path.join(os.getcwd(), "tests"), os.path.join(os.getcwd(), "custom_components")]

from harness import UTC, FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.const import EVENT_HOMEASSISTANT_STOP  # noqa: E402
from homeassistant.core import Context  # noqa: E402
from heatpump_optimizer import off_restore, pump_arbiter  # noqa: E402  (the import registers the consumers)

logging.disable(logging.CRITICAL)
W = 0.2
off_restore.STOP_WAIT_S = W
SW, KEY = "switch.hp", pump_arbiter.SUPPLY
CFG = {"heat_pump_switch_entity": SW}
T0 = __import__("datetime").datetime(2026, 1, 10, 12, tzinfo=UTC)


class Runtime:
    def __init__(self):
        self.tasks = SimpleNamespace(spawn=lambda coro: asyncio.ensure_future(coro))


class World:
    def __init__(self, on=True, entry_id="eff"):
        self.clock, self.calls, self.fault = T0, [], None
        self.hass = FakeHass()
        self.hass.services.async_call = self.call
        self.hass.async_create_task = lambda coro, *a, **k: asyncio.ensure_future(coro)  # reviewer: Home Assistant runs an entry's task
        self.hass.states.set(SW, self.state("on" if on else "off", Context()))
        self.entry = FakeEntry(data=CFG, entry_id=entry_id)
        self.entry.runtime_data = Runtime()

    def state(self, value, context, **attributes):
        self.clock += timedelta(seconds=1)
        new = FakeState(value, last_updated=self.clock, attributes=attributes)
        new.context = context
        return new

    def put(self, value, context=None, **attributes):
        """A state write as Home Assistant makes it: identical is no event; last_changed follows the value."""
        old = self.hass.states.get(SW)
        merged = {**old.attributes, **attributes}
        if value == old.state and merged == old.attributes:
            return
        new = self.state(value, context or Context(), **merged)
        if value == old.state:
            new.last_changed = old.last_changed
        self.hass.states.set(SW, new)
        event = SimpleNamespace(data={"entity_id": SW, "old_state": old, "new_state": new})
        for ids, action in list(getattr(self.hass, "state_listeners", [])):
            if SW in ids:
                action(event)

    async def call(self, domain, service, data=None, **kw):
        self.calls.append(service)
        if self.fault is not None:
            await self.fault()
        self.put("on" if service == "turn_on" else "off")

    async def setup(self):
        await off_restore.async_setup(self.hass, self.entry, CFG)
        await spin()

    async def optimizer(self, on):
        await pump_arbiter.switch_supply(self.hass, self.entry, CFG, SW, on, "plan")
        await spin()

    async def person(self, *values, user="u"):
        for value in values:
            self.put(value, Context(user_id=user))
            await spin()

    async def unload(self):
        await off_restore.async_close(self.hass, self.entry)
        await off_restore.async_unload(self.hass, self.entry, CFG, final=False)
        while self.entry._on_unload:
            self.entry._on_unload.pop()()

    async def stop(self):
        return await timed(ha_stop_event(self.hass))

    async def remove(self):
        async def go():
            await off_restore.async_expire(self.hass, self.entry)
            if hasattr(off_restore, "async_let_go"):
                await off_restore.async_let_go(self.hass, self.entry, CFG, "remove")
            await off_restore.async_forget(self.hass, self.entry.entry_id)
        return await timed(go())

    def end(self):
        return self.hass.states.get(SW).state


async def ha_stop_event(hass):
    """Home Assistant's stop: the shutdown jobs together, then the stop event (no unload)."""
    jobs = list(getattr(hass, "shutdown_jobs", []))
    await asyncio.gather(*(job.target(*args) for job, args in jobs), return_exceptions=True)
    for listener in hass.bus.listeners_for(EVENT_HOMEASSISTANT_STOP):
        await listener(None)


async def spin():
    for _ in range(20):
        await asyncio.sleep(0)


async def timed(coro):
    loop = asyncio.get_running_loop()
    start = loop.time()
    await coro
    await spin()
    return (loop.time() - start) / W


async def up(n, on=True, held=True):
    world = World(on, f"eff{n}")
    await world.setup()
    if held:
        await world.optimizer(False)
    world.calls.clear()
    return world


def out(world, wait, want="off", extra=True):
    return world.end(), len(world.calls), wait, world.end() == want and extra


async def s1(n):
    w = await up(n)
    return out(w, await w.stop(), "on")


async def s2(n):
    w = await up(n)
    await w.person("on", "off")
    w.calls.clear()
    return out(w, await w.stop())


async def s3(n):
    w = await up(n)
    w.put("off", Context(user_id="u"), requested="off")
    await spin()
    return out(w, await w.stop(), "on")


async def s4(n):
    w = await up(n)
    await w.optimizer(True)
    await w.person("off")
    await w.optimizer(False)
    w.calls.clear()
    return out(w, await w.stop())


async def s5(n):
    w = await up(n)
    await w.person("on", "off", user=None)
    w.calls.clear()
    return out(w, await w.stop())


async def unloaded(n):
    w = await up(n)
    w.put("unavailable")
    await spin()
    await w.unload()
    await w.person("on", "off")
    w.calls.clear()
    return w


async def reload_stop(w):
    w.entry.runtime_data = Runtime()
    await w.setup()
    return out(w, await w.stop())


async def s6(n):
    return await reload_stop(await unloaded(n))


async def s7(n):
    w = await unloaded(n)
    return out(w, await w.remove())


async def s8(n):
    old = await unloaded(n)
    new = World(False, old.entry.entry_id)  # same store; the restored state names no user
    await new.setup()
    return out(new, await new.stop())


async def s9(n):
    w = await unloaded(n)
    w.put("off", power=1.0)
    return await reload_stop(w)


async def s10(n):
    w = await up(n)

    async def hang():
        await asyncio.Event().wait()

    w.fault = hang
    wait = await w.stop()
    armed = KEY in off_restore.diagnostics(w.entry)["armed"]
    return w.end(), len(w.calls), wait, wait <= 1.25 and len(w.calls) >= 1 and armed


async def s11(n):
    w = await up(n)

    async def once():
        w.fault = None
        raise RuntimeError("no answer")

    w.fault = once
    return out(w, await w.stop(), "on")


async def s12(n):
    w = await up(n)
    await w.person("on")
    w.put("unavailable")
    await spin()
    await w.person("off")
    w.calls.clear()
    return out(w, await w.stop())


async def s13(n):
    w = await up(n, on=False, held=False)
    wait = await w.stop()
    return out(w, wait, "off", not w.calls)


async def main():
    for n, scenario in enumerate((s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13), 1):
        try:
            end, writes, wait, right = await asyncio.wait_for(scenario(n), 3)
        except Exception as err:  # noqa: BLE001 - report it on the scenario's own line
            print(f"RESULT {n} switch_end=? writes=? wait_s=? right=no error={err!r}")
            continue
        print(f"RESULT {n} switch_end={end} writes={writes} wait_s={wait:.1f}xW right={'yes' if right else 'no'}")


asyncio.run(main())
