from e1common import *
def drive(late_s, duties="sb--", mins=10):
    """heating written at 00:00; the both step's hot-water leg (stretched to the minimum) begins 00:15"""
    c = _PaCoord(_PA_TUYA, duties=duties)
    cfg(c, mode_leg_heat_min_minutes=mins, mode_leg_dhw_min_minutes=mins)
    c._current_state = NS(outdoor_temperature=2.0, dhw_temperature=45.0, room_temperature=20.0)
    pa.duty_switch.record_for(c).loaded = True
    run(c, 0)
    first = run(c, 900 + late_s)
    seen = [(f"+{late_s}s", state(c, "select.pump_mode"))]
    for s in range(900 + late_s + 60, 1800, 60):
        run(c, s)
        if state(c, "select.pump_mode") != seen[-1][1]: seen.append((f"+{s-900}s", state(c, "select.pump_mode")))
    return seen
for late in (0, 1, 30, 40, 59, 60, 90):
    print(f"TARGET pass {late}s after the leg begins:", drive(late))
print("ORDINARY hot-water step 15 min, pass +40s:", drive(40, duties="sd--"))
print("ORDINARY no minimum, pass +40s           :", drive(40, mins=0))
