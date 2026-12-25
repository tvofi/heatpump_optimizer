from e1common import *
import time
async def drive(inflight=True):
    """a switch-off is in flight on an executor thread when the entry's work is ended"""
    hass = FakeHass({"switch.hp": FakeState("on")})
    loop, landed = asyncio.get_running_loop(), []
    hass.async_create_task = lambda coro, **_k: loop.create_task(coro)
    entry = FakeEntry(data={"heat_pump_switch_entity": "switch.hp"}, entry_id=f"e1n3_{inflight}")
    def svc(v, slow):
        async def h(call):
            def job(): time.sleep(slow); landed.append(v); hass.states.set("switch.hp", FakeState(v))
            await loop.run_in_executor(None, job)
        return h
    hass.services.async_register("switch", "turn_on", svc("on", 0.0)); hass.services.async_register("switch", "turn_off", svc("off", 0.2))
    tasks = entry_tasks.EntryTasks(hass, entry)
    if inflight:
        tasks.spawn(pa.switch_supply(hass, entry, entry.data, "switch.hp", False, "cycle"), stop=True)
        await asyncio.sleep(0.03)
    await tasks.end(off_restore.async_close(hass, entry))
    at_end = list(landed)
    await off_restore.async_unload(hass, entry, entry.data, final=True)
    at_unload = list(landed)
    await asyncio.sleep(0.4)
    return f"landed_at_end={at_end} at_unload_return={at_unload} later={landed} switch={hass.states.get('switch.hp').state} armed={off_restore.diagnostics(entry)['armed']}"
print("TARGET write in flight  :", asyncio.run(drive()))
print("ORDINARY nothing flying :", asyncio.run(drive(False)))
