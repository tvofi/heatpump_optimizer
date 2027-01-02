"""A notice kept over a reload, after the person did what its text asks for: does it ever go?

Each case raises the notice, saves the options that end its cause (a reload), and runs whole cycles for three days.
``ends`` False is the null: the cause stands, so the notice must too.
"""
from lvbase import *  # noqa: F403
from heatpump_optimizer import pump_arbiter, supply_hold
from homeassistant.helpers import storage

AFTER = (2, 32, 62, 92, 1440, 2880, 4320)


def rows(key):
    return {i: r for i, r in REG.rows().items() if i.startswith(key)}


async def at(coord, minutes):
    dt_util.freeze(T0 + timedelta(minutes=minutes))
    return await whole_cycle(coord)


def put(hass, states):
    for eid, v in states.items():
        attrs = {"options": ["Heat", "Cool", "DHW"]} if eid.startswith("select.") else (
            {"min": 15, "max": 65, "step": 1, "unit_of_measurement": "°C"} if eid.startswith("number.") else {})
        hass.states.set(eid, FakeState(v, attributes=attrs))


async def case(label, key, cfg, before, dead, raise_at, change, after_states=None, drop=(), by_hand=False):
    storage._reset_store_disk()
    REG.issues.clear()
    dt_util.freeze(T0)
    hass = new_hass()
    put(hass, before)
    entry = FakeEntry(data=house(**cfg), entry_id="01HOUSE")
    hass.config_entries.entries.append(entry)
    coord = await setup(hass, entry)
    await at(coord, 0)
    put(hass, dead)
    for m in raise_at:
        await at(coord, m)
    if by_hand == "asked":  # a boost or a plan asks for heat while the mode reads cooling: the supply gate's own call
        supply_hold.note_cooling(pump_arbiter.state_for(coord), coord.arbiter_inputs(), coord._pump_signals, True)
    elif by_hand in ("failed", "failed, no reload"):  # a boost's ON raised: what DisinfectionSwitch._write leaves behind
        coord._legionella.disinfect.failed, coord._legionella.disinfect.failed_entity = True, "switch.disinfect"
        await at(coord, raise_at[-1])
    elif by_hand:
        issues.set_issue(hass, key, True, placeholders={"entity_id": "switch.disinfect"}, entry_id="01HOUSE")
    up = rows(key)
    dt_util.freeze(T0 + timedelta(minutes=raise_at[-1] + 1))
    change = dict(change)
    wanted = change.pop("mode", None)
    if wanted is not None:  # the mode is a choice the integration stores itself, not an option
        await coord.async_set_mode(wanted, refresh=False)
    entry.data = {k: v for k, v in entry.data.items() if k not in drop}
    entry.options = {**{k: v for k, v in entry.options.items() if k not in drop}, **change}
    put(hass, after_states or {})
    if by_hand != "failed, no reload":
        coord = await reload(hass, entry)
    later = [] if wanted is None else [f"(mode after the reload: {coord._mode})"]
    for m in AFTER:
        await at(coord, raise_at[-1] + m)
        later.append(f"+{m} {'up' if rows(key) else '-'}")
    print(f"[{label}] RESULT raised: {up}; after the change and a reload: {' '.join(later)}")


async def main():
    only = [a for a in sys.argv[1:] if not a.startswith("-")]
    duty = {c.CONF_PUMP_DUTY_MODE: "control", c.CONF_SPACE_SETPOINT_ENTITY: "number.space"}
    takes_none = ({"number.space": "30"}, {}, (30, 60, 90, 120))
    cool = {c.CONF_HEAT_PUMP_MODE_ENTITY: "select.mode", c.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.pump"}
    bare = {**cool, c.CONF_NO_COOLING_CIRCUIT: True}
    tank = {"dhw_tank_volume": 200.0, "dhw_temp_entity": "sensor.tank",
            c.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.disinfect", c.CONF_DHW_DISINFECTION_MODE: "control"}
    wet = ({"sensor.tank": "48.0", "switch.disinfect": "off"}, {}, (30,))
    cases = {
        "ignored-null": ("the pump ignores a write, nothing changed (null: must stay)", "pump_write_ignored", duty, *takes_none, {}),
        "ignored-cleared": ("the pump ignores a write; the person clears the set-point slot", "pump_write_ignored", duty, *takes_none, {}, None, (c.CONF_SPACE_SETPOINT_ENTITY,)),
        "ignored-observe": ("the pump ignores a write; the person sets duty to observe", "pump_write_ignored", duty, *takes_none, {c.CONF_PUMP_DUTY_MODE: "observe"}),
        "ignored-off": ("the pump ignores a write; the person sets duty off", "pump_write_ignored", duty, *takes_none, {c.CONF_PUMP_DUTY_MODE: "off"}),
        "ignored-off-mode": ("the pump ignores a write; the person turns the optimizer off", "pump_write_ignored", duty, *takes_none, {"mode": "off"}),
        "refused-off-mode": ("the pump refuses the disinfection switch; the person turns the optimizer off", "dhw_disinfection_reverted", tank, *wet,
                             {"mode": "off"}, None, (), True),
        "refused-swapped": ("the pump refuses the disinfection switch; the person picks another switch", "dhw_disinfection_reverted", tank, *wet,
                            {c.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.other"}, {"switch.other": "off"}, (), True),
        "failed-swapped": ("a boost's write raised; the person picks the switch's new name", "dhw_disinfection_write_failed", tank, *wet,
                           {c.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.other"}, {"switch.other": "off"}, (), "failed"),
        "silent-null": ("the pump ignores its silent switch, nothing changed (null: must stay)", "pump_write_ignored",
                        {c.CONF_PUMP_DUTY_MODE: "control", c.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.silent", c.CONF_QUIET_SILENT_WINDOWS: "00:00-23:59"},
                        {"switch.silent": "off"}, {}, (30, 60, 90, 120), {}),
        "silent-removed": ("the pump ignores its silent switch; the person removes the silent windows", "pump_write_ignored",
                           {c.CONF_PUMP_DUTY_MODE: "control", c.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.silent", c.CONF_QUIET_SILENT_WINDOWS: "00:00-23:59"},
                           {"switch.silent": "off"}, {}, (30, 60, 90, 120), {c.CONF_QUIET_SILENT_WINDOWS: ""}),
        "ignored-swapped": ("the pump ignores a write; the person picks another set-point entity that takes it", "pump_write_ignored", duty, *takes_none,
                            {c.CONF_SPACE_SETPOINT_ENTITY: "number.other"}),
        "cooling-declared": ("mode left on Cool; the person declares no cooling circuit", "pump_mode_cooling", cool,
                             {"select.mode": "Cool", "switch.pump": "off"}, {"sensor.indoor": "19.1"}, (30, 60), {c.CONF_NO_COOLING_CIRCUIT: True}, None, (), "asked"),
        "cooling-null": ("mode left on Cool, nothing changed (null: must stay)", "pump_mode_cooling", cool,
                         {"select.mode": "Cool", "switch.pump": "off"}, {"sensor.indoor": "19.1"}, (30, 60), {}, None, (), "asked"),
        "cooling-off": ("mode left on Cool; the person turns the optimizer off", "pump_mode_cooling", cool,
                        {"select.mode": "Cool", "switch.pump": "off"}, {"sensor.indoor": "19.1"}, (30, 60), {"mode": "off"}, None, (), "asked"),
        "cooling-back": ("mode left on Cool; set to Heat", "pump_mode_cooling", cool,
                         {"select.mode": "Cool", "switch.pump": "off"}, {"sensor.indoor": "19.1"}, (30, 60), {}, {"select.mode": "Heat"}, (), "asked"),
        "kept-null": ("no cooling circuit, the written heating mode does not hold (null: must stay)", "pump_mode_cooling_kept", bare,
                      {"select.mode": "Cool", "switch.pump": "off"}, {"sensor.indoor": "19.1"}, (30, 60, 90), {}),
        "kept-option-off": ("the written heating mode does not hold; the no-cooling-circuit answer is taken back", "pump_mode_cooling_kept", bare,
                            {"select.mode": "Cool", "switch.pump": "off"}, {"sensor.indoor": "19.1"}, (30, 60, 90), {c.CONF_NO_COOLING_CIRCUIT: False}),
        "kept-cleared": ("the written heating mode does not hold; the person clears the mode slot", "pump_mode_cooling_kept", bare,
                         {"select.mode": "Cool", "switch.pump": "off"}, {"sensor.indoor": "19.1"}, (30, 60, 90), {}, None, (c.CONF_HEAT_PUMP_MODE_ENTITY,)),
        "kept-off": ("the written heating mode does not hold; the person turns the optimizer off", "pump_mode_cooling_kept", bare,
                     {"select.mode": "Cool", "switch.pump": "off"}, {"sensor.indoor": "19.1"}, (30, 60, 90), {"mode": "off"}),
        "cooling-cleared": ("mode left on Cool; the person clears the mode slot", "pump_mode_cooling", cool,
                            {"select.mode": "Cool", "switch.pump": "off"}, {"sensor.indoor": "19.1"}, (30, 60), {}, None, (c.CONF_HEAT_PUMP_MODE_ENTITY,), "asked"),
        "mode-cleared": ("mode entity dead; the person clears the slot", "pump_mode_unreadable", {c.CONF_HEAT_PUMP_MODE_ENTITY: "select.mode"},
                         {"select.mode": "Heat"}, {"select.mode": "unavailable"}, (30, 190), {}, None, (c.CONF_HEAT_PUMP_MODE_ENTITY,)),
        "mode-back": ("mode entity dead; it is back after the reload", "pump_mode_unreadable", {c.CONF_HEAT_PUMP_MODE_ENTITY: "select.mode"},
                      {"select.mode": "Heat"}, {"select.mode": "unavailable"}, (30, 190), {}, {"select.mode": "Heat"}),
        "floor-cleared": ("floor return dead; the person clears the slot", "floor_return_silent", {c.CONF_FLOOR_RETURN_TEMP_ENTITY: "sensor.fr"},
                          {"sensor.fr": "28"}, {"sensor.fr": "unavailable"}, (1, 31, 62), {}, None, (c.CONF_FLOOR_RETURN_TEMP_ENTITY,)),
        "refused-null": ("the pump refuses the disinfection switch, nothing changed (null)", "dhw_disinfection_reverted", tank, *wet, {}, None, (), True),
        "refused-cycle-off": ("the pump refuses the disinfection switch; the person switches the cycle off", "dhw_disinfection_reverted", tank, *wet,
                              {"dhw_legionella_enabled": False}, None, (), True),
        "refused-observe": ("the pump refuses the disinfection switch; the person sets observe", "dhw_disinfection_reverted", tank, *wet,
                            {c.CONF_DHW_DISINFECTION_MODE: "observe"}, None, (), True),
        "refused-cleared": ("the pump refuses the disinfection switch; the person clears the slot", "dhw_disinfection_reverted", tank, *wet,
                            {}, None, (c.CONF_DHW_DISINFECTION_SWITCH_ENTITY,), True),
        "refused-no-tank": ("the pump refuses the disinfection switch; a tank volume of 0, read as the default, so hot water stays on (null: must stay)", "dhw_disinfection_reverted", tank, *wet,
                            {"dhw_tank_volume": 0.0}, None, (), True),
        "refused-no-water": ("the pump refuses the disinfection switch; the person switches hot water off", "dhw_disinfection_reverted", tank, *wet,
                             {"dhw_enabled": False}, None, (), True),
        "failed-null": ("a boost's write to the disinfection switch raised, then a reload (null: must stay)", "dhw_disinfection_write_failed",
                        tank, *wet, {}, None, (), "failed"),
        "failed-noreload": ("a boost's write to the disinfection switch raised, no reload", "dhw_disinfection_write_failed",
                            tank, *wet, {}, None, (), "failed, no reload"),
        "unplanned-off": ("no plan after the start; the person turns the optimizer off", "no_plan_after_start", {}, {}, {}, (30,),
                          {"mode": "off"}, None, (), True),
    }
    for name, args in cases.items():
        if not only or name in only:
            await case(*args)

asyncio.run(main())
