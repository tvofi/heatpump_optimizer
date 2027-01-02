"""The person picks another disinfection switch and that one fails or is turned back too: which switch does the notice name?"""
from lvbase import *  # noqa: F403
from homeassistant.helpers import storage
from heatpump_optimizer import const as c

WET = {"dhw_tank_volume": 200.0, "dhw_legionella_enabled": True, "dhw_temp_entity": "sensor.tank",
       c.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.old", c.CONF_DHW_DISINFECTION_MODE: "control"}


def named(key):
    return [r.translation_placeholders.get("entity_id") for (_d, i), r in REG.issues.items() if i.startswith(key) and r.active]


async def case(label, key, spoil, swap):
    storage._reset_store_disk()
    REG.issues.clear()
    dt_util.freeze(T0)
    hass = new_hass()
    hass.bus.async_fire = lambda *_a, **_k: None
    hass.states.set("sensor.tank", FakeState("48.0"))
    hass.states.set("switch.old", FakeState("off"))
    hass.states.set("switch.new", FakeState("off"))
    entry = FakeEntry(data=house(**WET), entry_id="01HOUSE")
    hass.config_entries.entries.append(entry)
    coord = await setup(hass, entry)
    await whole_cycle(coord)
    spoil(coord._legionella.disinfect)
    await coord._legionella._drive_switch(False) if key.endswith("failed") else coord._legionella
    if not key.endswith("failed"):
        issues.set_issue(hass, key, True, placeholders={"entity_id": "switch.old"}, entry_id="01HOUSE")
    first = named(key)
    dt_util.freeze(T0 + timedelta(minutes=5))
    if swap:
        entry.options = {**entry.options, c.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.new"}
    coord = await reload(hass, entry)
    await whole_cycle(coord)
    after = named(key)
    dt_util.freeze(T0 + timedelta(days=7))
    switch = coord._legionella.disinfect
    spoil(switch)
    from heatpump_optimizer import legionella_notices as ln
    g = coord._legionella
    ahead = getattr(g, "_cycle_ahead", None) or True
    if key.endswith("failed"):
        g.write_failed_notice = ln.write_failed(*((hass, "01HOUSE", switch, g.write_failed_notice, ahead) if HEAD else (hass, "01HOUSE", switch, g.write_failed_notice)))
    else:
        g.reverted_notice = ln.reverted(*((hass, "01HOUSE", switch, g.reverted_notice, ahead) if HEAD else (hass, "01HOUSE", switch, g.reverted_notice)))
    print(f"[{label}] RESULT names at first {first}; after the save {after or '-'}; once the switch now configured ({switch.entity_id}) fails too {named(key)}")


def failed(switch):
    switch.failed, switch.failed_entity = True, switch.entity_id


def turned_back(switch):
    switch.reverted, switch.on_attempts, switch.memo = True, 2, None


async def main():
    print("tree has clear_unraised (head):", HEAD)
    await case("the write failed; another switch picked", "dhw_disinfection_write_failed", failed, True)
    await case("the pump turned it back; another switch picked", "dhw_disinfection_reverted", turned_back, True)
    await case("null: the write failed; the same switch", "dhw_disinfection_write_failed", failed, False)

asyncio.run(main())
