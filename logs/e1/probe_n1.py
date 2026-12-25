from e1common import *
async def drive(race=True):
    """an early cut-off's switch-off is in flight (slow store save) when the unload restores the switch"""
    hass = FakeHass({"switch.hp": FakeState("on")})
    entry = FakeEntry(data={"heat_pump_switch_entity": "switch.hp"}, entry_id=f"e1n1_{race}")
    def svc(v):
        async def h(call):
            await asyncio.sleep(0.005); hass.states.set("switch.hp", FakeState(v))
        return h
    hass.services.async_register("switch", "turn_on", svc("on")); hass.services.async_register("switch", "turn_off", svc("off"))
    held = await off_restore._armed_record(hass, entry)
    save = held.store.async_save
    async def slow(d):
        await asyncio.sleep(0.01); return await save(d)
    held.store.async_save = slow
    cut = None
    if race:
        cut = asyncio.ensure_future(pa.switch_supply(hass, entry, entry.data, "switch.hp", False, "early_cutoff"))
        for _ in range(50):
            if pa.SUPPLY in held.armed: break
            await asyncio.sleep(0)
    await off_restore.async_unload(hass, entry, entry.data, final=True)
    if cut: await cut
    return f"switch={hass.states.get('switch.hp').state} armed={off_restore.diagnostics(entry)['armed']} calls={[s for _d, s, _x in hass.services.calls]}"
print("TARGET off write raced by unload:", asyncio.run(drive()))
print("ORDINARY no cut                 :", asyncio.run(drive(False)))
