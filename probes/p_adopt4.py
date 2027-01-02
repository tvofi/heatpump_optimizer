"""After the update from v12.0.0, two houses: pump one's two disinfection notices, given to a house two that has had
its OWN attempts. A house without a tank sensor books an attempt at the end of every cycle, so that is its usual state."""
from lvbase import *  # noqa: F403
from homeassistant.helpers import storage

WET = {"dhw_tank_volume": 200.0, "dhw_legionella_enabled": True}


async def case(label, two, attempt, peak=None):
    storage._reset_store_disk()
    REG.issues.clear()
    dt_util.freeze(T0 - timedelta(days=2))
    hass = new_hass()
    hass.bus.async_fire = lambda *_a, **_k: None
    hass.states.set("sensor.tank1", FakeState("48.0"))
    hass.states.set("sensor.tank2", FakeState("48.0"))
    one = FakeEntry(data=house(**WET, dhw_temp_entity="sensor.tank1"), entry_id="01PUMPONE")
    other = FakeEntry(data=house(**two), entry_id="01HOUSETWO")
    hass.config_entries.entries += [one, other]
    coord = await setup(hass, other)
    guard = coord._legionella
    if attempt:
        guard.attempt, guard.attempt_peak = dt_util.now(), peak
    await guard.async_save()
    REG.issues.clear()
    dt_util.freeze(T0)
    for key, text, place in (
            ("dhw_legionella_unreachable", "dhw_legionella_unreachable_stopped", {"reached": "51.0", "target": "60", "hours": "4", "entity_id": "switch.one"}),
            ("dhw_legionella_unverified", "dhw_legionella_unverified", {"target": "60"})):
        REG.create(hass, DOMAIN, key, is_fixable=False, severity="warning", is_persistent=True, translation_key=text, translation_placeholders=place)
    if HEAD:
        issues.adopt(hass)
    coord = await reload(hass, other)
    log = []
    for day in (0, 1, 4, 9, 30):
        for minute in (0, 30):
            dt_util.freeze(T0 + timedelta(days=day, minutes=minute))
            await whole_cycle(coord)
        up = sorted(i.replace("_01HOUSETWO", "").replace("dhw_legionella_", "") for i in REG.shown() if i.endswith("_01HOUSETWO"))
        log.append(f"day {day}: {up or '-'}")
    print(f"[{label}] stored attempt read back: {coord._legionella.attempt is not None}; RESULT house two shows: " + "; ".join(log))


async def main():
    print("tree has clear_unraised (head):", HEAD)
    await case("no tank sensor, its own cycle run two days ago", WET, True)
    await case("a tank sensor, its own cycle fell short two days ago", {**WET, "dhw_temp_entity": "sensor.tank2"}, True, 50.0)
    await case("null: no tank sensor, no cycle yet", WET, False)
    await case("null: a tank sensor, no cycle fell short", {**WET, "dhw_temp_entity": "sensor.tank2"}, False)

asyncio.run(main())
