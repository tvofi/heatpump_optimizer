from e1common import *
def drive(tank=True, block=True, duties="----", supply=None):
    c = _PaCoord(_PA_TUYA, duties=duties)
    c.device("select.pump_mode", "Heating"); c.device("number.dhw_set", "48")
    c._current_state = NS(outdoor_temperature=2.0, dhw_temperature=45.0, room_temperature=21.0)
    c._thermal_params = NS(dhw_setpoint=48.0, dhw_max_temp=48.0, dhw_cycle_temp=None, dhw_enabled=tank)
    if block: boost.held_for(c).set(boost.CHANNEL_SPACE, True, at(0), block=True)
    w = run(c, 60)
    return f"mode={state(c, 'select.pump_mode')} dhw_set={state(c, 'number.dhw_set')} writes={w}"
print("TARGET space block, idle, tank    :", drive())
print("TARGET space block, idle, NO tank :", drive(tank=False))
print("ORDINARY no block, idle, tank     :", drive(block=False))
print("ORDINARY no block, space step     :", drive(block=False, duties="ssss"))
