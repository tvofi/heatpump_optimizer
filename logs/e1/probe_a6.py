from e1common import *
def drive(mode="comfort", action=None, flow=True):
    c = _PaCoord(_PA_TUYA, duties="ssss", flow=flow)
    c._current_state = NS(outdoor_temperature=2.0, dhw_temperature=45.0, room_temperature=20.0)
    c._mode = mode
    c._current_action = action or {"mode": mode}
    c._thermal_model.params = NS(min_electrical_power=0.4, max_electrical_power=3.0)
    w = run(c, 60)
    held = pa.state_for(c)
    return f"last_duty={held.last_duty} writes={w}"
print("TARGET comfort, DHW pinned off :", drive(action={"mode": "comfort", "dhw_reason": "manual_plan"}))
print("OTHER  boost, DHW pinned off   :", drive("boost", {"mode": "boost", "dhw_reason": "manual_plan"}))
print("ORDINARY comfort, no pin       :", drive())
print("ORDINARY auto space step       :", drive("auto"))
