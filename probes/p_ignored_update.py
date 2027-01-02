"""A notice the person ignored on the version before, over the update: the base and the head start from the same registry.

The rows are those Home Assistant loads after the restart an update needs: a notice that was not stored whole is back
inactive, its ignored mark kept (issue_registry.py, _data_to_save and async_load). Each house below raises the notice
again in its first cycle, because its cause is a setting or a sensor place the person has accepted.
"""
from lvbase import *  # noqa: F403
from homeassistant.helpers import storage


def remembered(issue_id, ignored):
    REG.issues[(DOMAIN, issue_id)] = reg.Row(False, None, "2026.12.0" if ignored else None, DOMAIN, None, False, issue_id, None, None, None)


async def case(label, key, cfg, states, ignored=True):
    storage._reset_store_disk()
    REG.issues.clear()
    dt_util.freeze(T0)
    hass = new_hass()
    for eid, (v, attrs) in states.items():
        hass.states.set(eid, FakeState(v, attributes=attrs))
    entry = FakeEntry(data=house(**cfg), entry_id="01HOUSE")
    hass.config_entries.entries.append(entry)
    remembered(key, ignored)
    coord = await setup(hass, entry)
    for m in (0, 30, 60):
        dt_util.freeze(T0 + timedelta(minutes=m))
        await whole_cycle(coord)
    mine = {i: r for i, r in REG.rows().items() if i.startswith(key)}
    shown = [i for i in REG.shown() if i.startswith(key)]
    print(f"[{label}] RESULT shown to the person: {shown or 'nothing'}; rows: {mine}")


async def main():
    print("tree has clear_unraised (head):", HEAD)
    number = {"min": 15, "max": 55, "step": 1, "unit_of_measurement": "°C"}
    wet = {"dhw_tank_volume": 200.0, "dhw_temp_entity": "sensor.tank"}
    quiet = {c.CONF_QUIET_SILENT_WINDOWS: "22:00-06:00"}
    duty = {c.CONF_PUMP_DUTY_MODE: "control"}
    cases = (
        ("hot water set-point whose own maximum is under the disinfection temperature", "dhw_setpoint_maximum_too_low",
         {**wet, **duty, c.CONF_DHW_SETPOINT_ENTITY: "number.dhw", "dhw_legionella_enabled": True},
         {"sensor.tank": ("48.0", {}), "number.dhw": ("50", number)}),
        ("silent windows with nothing to enforce them", "quiet_silent_not_enforced", quiet, {}),
        ("the pump's mode entity gone for good", "pump_mode_unreadable", {c.CONF_HEAT_PUMP_MODE_ENTITY: "select.mode"}, {}),
    )
    for row in cases:
        await case(row[0] + ", ignored before the update", *row[1:])
        await case(row[0] + ", null: not ignored", *row[1:], ignored=False)

asyncio.run(main())
