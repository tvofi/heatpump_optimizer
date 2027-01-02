"""A disinfection cycle ended by a cut-off says so and books no attempt. Does that notice outlive a saved setting?"""
from lvbase import *  # noqa: F403
from homeassistant.helpers import storage

WET = {"dhw_tank_volume": 200.0, "dhw_legionella_enabled": True, "dhw_temp_entity": "sensor.tank"}


async def case(label, why):
    storage._reset_store_disk()
    REG.issues.clear()
    dt_util.freeze(T0)
    hass = new_hass()
    hass.bus.async_fire = lambda *_a, **_k: None
    hass.states.set("sensor.tank", FakeState("52.0"))
    entry = FakeEntry(data=house(**WET), entry_id="01HOUSE")
    hass.config_entries.entries.append(entry)
    coord = await setup(hass, entry)
    await whole_cycle(coord)
    guard, started = coord._legionella, dt_util.now() - timedelta(hours=2)
    guard._open(started, started)
    guard._note_peak(52.0, dt_util.now())
    cycle, guard.cycle = guard.cycle, None
    guard._carry_out(guard._judged(cycle, why, False, dt_util.now()), dt_util.now(), started)
    await guard.async_save()
    before = {i: r.translation_key for (_d, i), r in REG.issues.items() if "legionella_un" in i and r.active}
    dt_util.freeze(T0 + timedelta(minutes=10))
    coord = await reload(hass, entry)
    await whole_cycle(coord)
    after = {i: r.translation_key for (_d, i), r in REG.issues.items() if "legionella_un" in i and r.active}
    print(f"[{label}] RESULT before: {before}; attempt booked: {guard.attempt is not None}; after: {after or '-'}")


async def main():
    print("tree has clear_unraised (head):", HEAD)
    await case("the cycle cut off by an off window, then a saved setting", "cut_off")
    await case("null: the cycle fell short by itself, then a saved setting", None)

asyncio.run(main())
