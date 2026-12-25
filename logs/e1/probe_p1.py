from e1common import *
def drive(mode, duties, dhw_on, boost_ch=None, stale=False):
    c = _PaCoord(_PA_TUYA, duties=duties)
    c._mode, c.stale = mode, stale
    c._current_state = NS(outdoor_temperature=2.0, dhw_temperature=45.0, room_temperature=20.0)
    c._thermal_params = NS(dhw_setpoint=48.0, dhw_max_temp=48.0, dhw_cycle_temp=None, dhw_enabled=dhw_on)
    if boost_ch: boost.held_for(c).set(boost_ch, True, at(0))
    d = pa._planned_duty(c, c.arbiter_inputs(), at(60))
    return d, run(c, 60)
rows = [drive("economy", d, True, b, s) for d in ("ssss", "dddd", "bbbb", "----") for b in (None, boost.CHANNEL_SPACE, boost.CHANNEL_DHW) for s in (False, True)]
print("TARGET economy+tank (24 states):", rows)
print("ORDINARY auto/no tank:", [drive("auto", d, True) for d in ("ssss", "dddd")], [drive("economy", d, False) for d in ("ssss", "dddd")])
