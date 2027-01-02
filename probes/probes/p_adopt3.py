"""After the update from v12.0.0, two houses: pump one's disinfection notices, given to house two as well.
House two never had the fault; how long does it show pump one's words, in each kind of house it may be?"""
from lvbase import *  # noqa: F403
from homeassistant.helpers import storage

WET = {"dhw_tank_volume": 200.0, "dhw_legionella_enabled": True}


def old_rows(hass):
    for key, text, place in (
            ("dhw_legionella_unreachable", "dhw_legionella_unreachable_stopped", {"reached": "51.0", "target": "60", "hours": "4", "entity_id": "switch.one"}),
            ("dhw_legionella_unverified", "dhw_legionella_unverified", {"target": "60"}),
            ("solve_worker_fallback", "solve_worker_fallback", {}), ("solve_failures", "solve_failures", {"count": "3"}),
            ("lower_floor_modelled", "lower_floor_modelled", {}), ("valve_target_above_comfort", "valve_target_above_comfort", {})):
        REG.create(hass, DOMAIN, key, is_fixable=False, severity="warning", is_persistent=True, translation_key=text, translation_placeholders=place)


async def case(label, two, tank="48.0", mode=None, hot_on_day=None):
    storage._reset_store_disk()
    REG.issues.clear()
    dt_util.freeze(T0)
    hass = new_hass()
    hass.bus.async_fire = lambda *_a, **_k: None
    hass.states.set("sensor.tank1", FakeState("48.0"))
    hass.states.set("sensor.tank2", FakeState(tank))
    one = FakeEntry(data=house(**WET, dhw_temp_entity="sensor.tank1"), entry_id="01PUMPONE")
    other = FakeEntry(data=house(**two), entry_id="01HOUSETWO")
    hass.config_entries.entries += [one, other]
    old_rows(hass)
    if HEAD:
        issues.adopt(hass)
    coord = await setup(hass, other)
    if mode:
        await coord.async_set_mode(mode)
    log = []
    for day in (0, 1, 2, 4, 7, 9, 15, 30):
        if hot_on_day is not None and day >= hot_on_day:
            hass.states.set("sensor.tank2", FakeState("61.0"))
        for minute in (0, 30):
            dt_util.freeze(T0 + timedelta(days=day, minutes=minute))
            await whole_cycle(coord)
        log.append(f"day {day}: {sorted(i.replace('_01HOUSETWO', '') for i in REG.shown() if i.endswith('_01HOUSETWO')) or '-'}")
    print(f"[{label}] RESULT house two shows: " + "; ".join(log))


async def main():
    print("tree has clear_unraised (head):", HEAD)
    await case("house two: hot water and a tank sensor, its own cycle hot on day 7", {**WET, "dhw_temp_entity": "sensor.tank2"}, hot_on_day=7)
    await case("house two: hot water, no tank sensor", WET)
    await case("house two: no hot water", {"dhw_enabled": False})
    await case("house two: hot water and a tank sensor, the optimizer Off", {**WET, "dhw_temp_entity": "sensor.tank2"}, mode="off")

asyncio.run(main())
