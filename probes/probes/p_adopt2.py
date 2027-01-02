"""The hand-over of old notices: an entry disabled with a lost switch, and a notice ignored before the update."""
from lvbase import *  # noqa: F403
from homeassistant.helpers import storage

TANK = {"dhw_enabled": True, "dhw_tank_volume": 200.0, c.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.tank"}


async def disabled():
    storage._reset_store_disk()
    REG.issues.clear()
    dt_util.freeze(T0)
    hass = new_hass()
    a, b = FakeEntry(data=house(), entry_id="01PUMPONE"), FakeEntry(data=house(**TANK), entry_id="01PUMPTWO")
    hass.config_entries.entries += [a, b]
    await setup(hass, a)
    cb = await setup(hass, b)
    # pump two lost its switch: the production writer, a record it could not read for too long
    cb._legionella.disinfect.lost.append("switch.tank")
    await cb._legionella.async_save()
    issues.create_issue(hass, DOMAIN, "dhw_disinfection_switch_lost_switch.tank", is_fixable=False, is_persistent=True,
                        severity="warning", translation_key="dhw_disinfection_switch_lost",
                        translation_placeholders={"entity_id": "switch.tank"}, entry_id="01PUMPTWO")
    print("[disabled] 1 pump two lost its switch:", REG.rows())
    b.disabled_by = "user"
    assert await ha_unload_entry(integration, hass, b)
    await hass.settle()
    print("[disabled] 2 pump two switched off by the person:", REG.rows())
    await reload(hass, a)
    print("[disabled] 3 pump one reloaded:", REG.rows())
    b.disabled_by = None
    hass.states.set("switch.tank", FakeState("off"))
    cb = await setup(hass, b)
    for _ in range(3):
        await whole_cycle(cb)
    await whole_cycle(a.runtime_data)
    print("[disabled] 4 pump two enabled again, its switch readable and off, 3 cycles:", REG.rows(),
          "lost record:", cb._legionella.disinfect.lost)
    assert await ha_unload_entry(integration, hass, b)
    hass.config_entries.entries.remove(b)
    await integration.async_remove_entry(hass, b)
    await reload(hass, a)
    await whole_cycle(a.runtime_data)
    print("[disabled] RESULT 5 pump two removed:", REG.rows())


async def ignored():
    storage._reset_store_disk()
    REG.issues.clear()
    dt_util.freeze(T0)
    hass = new_hass()
    fee = {c.CONF_GRID_FEE_MODE: "rules", c.CONF_GRID_FEE_RULES: "Mon-Fri 06:00-22:00 = 0.25", c.CONF_GRID_FEE_FIXED: -0.05}
    entry = FakeEntry(data=house(**fee), entry_id="01HOUSE")
    hass.config_entries.entries.append(entry)
    old = "grid_fee_sign"
    REG.create(hass, DOMAIN, old, is_fixable=False, severity="warning", is_persistent=True, translation_key=old,
               translation_placeholders={})
    REG.ignore(DOMAIN, old)
    REG.restart()
    print("[ignored] before the update:", REG.rows(), "shown:", sorted(REG.shown()))
    coord = await setup(hass, entry)
    await whole_cycle(coord)
    print("[ignored] RESULT after the first start on the new version:", REG.rows(), "shown:", sorted(REG.shown()))


async def main():
    print("tree has clear_unraised (head):", HEAD)
    await ignored()
    await disabled()

asyncio.run(main())
