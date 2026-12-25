from e1common import *
entry_tasks.END_WAIT_S = 0.05
async def drive(wedged=True, on=True):
    hass = FakeHass({"switch.hp": FakeState("off" if on else "on")})
    loop = asyncio.get_running_loop()
    hass.async_create_task = lambda coro, **_k: loop.create_task(coro)
    entry = FakeEntry(data={"heat_pump_switch_entity": "switch.hp"}, entry_id=f"e1a9_{wedged}_{on}")
    tasks, go = entry_tasks.EntryTasks(hass, entry), asyncio.Event()
    async def work():
        while not go.is_set():
            try: await go.wait()
            except asyncio.CancelledError: pass
        await pa.switch_supply(hass, entry, entry.data, "switch.hp", on, "cycle")
    task = tasks.spawn(work(), stop=True); await asyncio.sleep(0)
    if not wedged: go.set(); await task; before = len(hass.services.calls)
    await tasks.end(off_restore.async_close(hass, entry))
    await off_restore.async_unload(hass, entry, entry.data, final=True)
    await entry_tasks.settled(entry)
    await off_restore.async_setup(hass, entry, entry.data)
    before = len(hass.services.calls)
    go.set(); await task
    late = [(s, d["entity_id"]) for _x, s, d in hass.services.calls[before:]]
    return f"late writes by the old run={late} armed={off_restore.diagnostics(entry)['armed']}"
print("TARGET wedged task, switch-on :", asyncio.run(drive()))
print("TARGET wedged task, switch-off:", asyncio.run(drive(on=False)))
print("ORDINARY task ends in time    :", asyncio.run(drive(wedged=False)))
