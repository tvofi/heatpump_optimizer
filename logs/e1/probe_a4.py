from e1common import *
def drive(mode="DHW (Hot Water)", supply="on", duties="----", block=None, disinf=False):
    c = _PaCoord(_PA_TUYA, duties=duties)
    cfg(c, heat_pump_switch_entity="switch.hp")
    c.hass.states.set("switch.hp", FakeState(supply, last_updated=at(-3600)))
    c.device("select.pump_mode", mode); c.device("number.dhw_set", "48")
    c._current_state = NS(outdoor_temperature=2.0, dhw_temperature=45.0, room_temperature=21.0)
    c._thermal_params = NS(dhw_setpoint=48.0, dhw_max_temp=48.0, dhw_cycle_temp=None, dhw_enabled=True)
    if block: boost.held_for(c).set(block, True, at(0), block=True)
    if disinf: c._legionella = NS(disinfect=NS(memo=True))
    w = run(c, 60)
    return f"dhw_set={state(c, 'number.dhw_set')} writes={w}"
print("TARGET idle, supply held on, mode DHW      :", drive())
print("TARGET idle, supply held on, mode Heat+DHW :", drive(mode="Heating + DHW"))
print("OTHER  idle, dhw block, mode Heating       :", drive(mode="Heating", block=boost.CHANNEL_DHW))
print("OTHER  idle, space block, mode Heating     :", drive(mode="Heating", block=boost.CHANNEL_SPACE))
print("ORDINARY idle, mode Heating                :", drive(mode="Heating"))
print("ORDINARY hot-water step                    :", drive(duties="dddd"))
