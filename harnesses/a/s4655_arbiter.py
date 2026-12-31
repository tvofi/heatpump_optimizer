"""What Control writes on a both step (space 5.38 kW, hot water 0.62 kW). Arg 'null': hot water 3.0 kW.
Exit 1 when the step books hot water and no pass selects a hot-water mode in the 15 minutes."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extract import load
ns = load("tests/features_actuation.py", ["_pa_both_dhw"])
d = 3.0 if "null" in sys.argv else 0.62
coord = ns["_PaCoord"](ns["_PA_TUYA"], duties="b" * 16, duty="control")
coord._optimization_result.power_schedule = [6.0 - d] * 16
coord._optimization_result.dhw_power_schedule = [d] * 16
coord._current_state.room_temperature = 20.0
modes = []
for m in range(15):
    ns["_pa_run"](coord, m)
    for _d, _sv, data in coord.hass.services.calls:
        coord.device(data["entity_id"], str(data.get("option", data.get("value"))))
        if "option" in data:
            modes.append((m, data["option"]))
    coord.hass.services.calls.clear()
print(f"booked hot water {d} kW ({d*0.25:.3f} kWh this step); mode writes {modes}")
sys.exit(1 if not any("DHW" in o for _, o in modes) else 0)
