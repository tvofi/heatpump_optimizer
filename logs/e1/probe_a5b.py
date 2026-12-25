from e1common import *
def drive(space="none", block=True, duties="----"):
    c = _PaCoord(_PA_TUYA, duties=duties, flow=(space == "flow"))
    if space == "none":
        c._config = EntryConfig.from_mapping({k: v for k, v in c._config.items() if k not in ("space_setpoint_entity", "space_setpoint_unit")})
    if space == "indoor":
        c.hass.states.set("number.water_set", FakeState("21", attributes={"min": 5, "max": 30}))
    c.device("select.pump_mode", "Heating"); c.device("number.dhw_set", "48")
    c._current_state = NS(outdoor_temperature=2.0, dhw_temperature=45.0, room_temperature=21.0)
    c._thermal_params = NS(dhw_setpoint=48.0, dhw_max_temp=48.0, dhw_cycle_temp=None, dhw_enabled=True)
    if block: boost.held_for(c).set(boost.CHANNEL_SPACE, True, at(0), block=True)
    w = run(c, 60)
    return f"mode={state(c, 'select.pump_mode')} writes={w}"
print("TARGET block, idle, no space entity :", drive())
print("TARGET block, idle, indoor entity   :", drive("indoor"))
print("ORDINARY no block, no space entity  :", drive(block=False))
print("ORDINARY no block, indoor entity    :", drive("indoor", block=False))
