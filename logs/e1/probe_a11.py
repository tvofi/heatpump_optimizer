from e1common import *
def drive(frost=True):
    """hot water 00:00-00:40, frost hold 00:40-01:40 (production latch), hot water again at 01:45"""
    c = _PaCoord(_PA_TUYA, duties="d" * 16)
    cfg(c, heat_pump_switch_entity="switch.hp", frost_hold=True)
    c.hass.states.set("switch.hp", FakeState("on", last_updated=at(-3600)))
    c._current_state = NS(outdoor_temperature=2.0, dhw_temperature=45.0, room_temperature=18.0)
    held = pa.state_for(c)
    for m in range(0, 40): run(c, 60 * m)
    if frost:
        frost_hold.gate(held, c.arbiter_inputs, False, at(2400))
    latched = held.frost_holding
    for m in range(40, 100): run(c, 60 * m)
    during = (str(held.dhw_since and held.dhw_since.time()), state(c, "select.pump_mode"))
    if frost: frost_hold.gate(held, c.arbiter_inputs, True, at(6000))
    run(c, 6000)
    return f"latched={latched} during_hold(dhw_since,mode)={during} after: mode={state(c,'select.pump_mode')} dhw_since={held.dhw_since and held.dhw_since.time()}"
print("TARGET with a frost hold :", drive())
print("ORDINARY no frost hold   :", drive(False))
