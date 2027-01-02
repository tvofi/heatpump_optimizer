"""steer.py <tree with help_page>: does today's checklist row say the truth about what commands the pump, house by house."""
import sys; T = sys.argv[1]; sys.path[:0] = [T + "/tests", T + "/custom_components"]
try: import hastub  # noqa: F401
except Exception: sys.path.insert(0, T + "/tests/hastub")
sys.path.insert(0, T + "/tests/hastub")
from heatpump_optimizer import const as c, help_page
from heatpump_optimizer.entry_config import EntryConfig
import heatpump_optimizer.sensor as sensor
from heatpump_optimizer.thermal_model import ThermalParameters
probe = sensor.probe_install
H = {
 "nothing chosen": {},
 "on/off switch": {c.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.pump"},
 "heat curve, by an entity": {c.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.curve"},
 "heat curve, by MQTT": {c.CONF_ECL110_DISPLACE_SET_TOPIC: "ecl/displace/set"},
 "mixing valve the plan moves": {c.CONF_MIXING_VALVE_WRITE_ENTITY: "number.valve", c.CONF_MIXING_VALVE_MODE: "smart_write"},
 "space set-point": {c.CONF_SPACE_SETPOINT_ENTITY: "number.sp"},
 "compressor speed": {c.CONF_COMPRESSOR_FREQ_ENTITY: "number.hz", c.CONF_FREQ_CONTROL_MODE: "control"},
 "compressor speed, watched only": {c.CONF_COMPRESSOR_FREQ_ENTITY: "number.hz", c.CONF_FREQ_CONTROL_MODE: "observe"},
}
for name, cfg in H.items():
    cfg = {"price_source": "entity", "price_entity": "sensor.p", "weather_entity": "weather.w", **cfg}
    how, _ = help_page.paths(EntryConfig.from_mapping(cfg), ThermalParameters.from_config(cfg).mixing_valve_mode)
    row = probe(cfg).writes
    print(f"{name:32} checklist row today: {'ticked' if row else 'not ticked':11} | paths: {how or 'none'}")
