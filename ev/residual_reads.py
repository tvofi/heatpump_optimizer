"""Reviewer's probe: raw reads M8-D --enumerate still returns at the head, against EntryConfig on one stored value."""
import sys
sys.path.insert(0, "custom_components"); sys.path.insert(0, "tests")
import harness  # noqa
from heatpump_optimizer import const as c, topology, away, scenario_offer as so, thermal_model as tm, modbus_prefill as mp
from heatpump_optimizer.entry_config import EntryConfig as E
TP = tm.ThermalParameters.from_config
R = [
 ("thermal_model mixing_valve_target", c.CONF_MIXING_VALVE_TARGET, lambda v: TP({c.CONF_MIXING_VALVE_TARGET: v}).mixing_valve_target),
 ("topology._slot_extras mixing_valve_target", c.CONF_MIXING_VALVE_TARGET, lambda v: topology._slot_extras(c.CONF_MIXING_VALVE_TARGET_ENTITY, {c.CONF_MIXING_VALVE_TARGET: v})["manual_setpoint"]),
 ("thermal_model wood_tank_volume", c.CONF_WOOD_TANK_VOLUME, lambda v: TP({c.CONF_WOOD_TANK_VOLUME: v, c.CONF_WOOD_FURNACE_ENABLED: True}).wood_tank_volume),
 ("thermal_model buffer_max_temp", c.CONF_BUFFER_MAX_TEMP, lambda v: TP({c.CONF_BUFFER_MAX_TEMP: v}).buffer_max_temp),
 ("thermal_model max_temperature", c.CONF_MAX_TEMP, lambda v: TP({c.CONF_MAX_TEMP: v}).comfort_ceiling),
 ("thermal_model max_outlet", c.CONF_HEAT_PUMP_MAX_OUTLET_TEMP, lambda v: TP({c.CONF_HEAT_PUMP_MAX_OUTLET_TEMP: v}).pump_max_outlet_c),
 ("away away_temperature", c.CONF_AWAY_TEMPERATURE, lambda v: away.config_from_mapping({c.CONF_AWAY_TEMPERATURE: v}).away_temperature),
 ("away dhw_min", c.CONF_AWAY_DHW_MIN_TEMP, lambda v: away.config_from_mapping({c.CONF_AWAY_DHW_MIN_TEMP: v}).away_dhw_min_temperature),
]
n = 0
for name, key, f in R:
    for v in (None, 0, 0.0, "", "abc", "12.5", True, -3.0, 45.0):
        try: got = f(v)
        except Exception as e: got = type(e).__name__
        want = getattr(E.from_mapping({key: v}), key)
        if got != want: n += 1; print(f"DISAGREE {name} stored={v!r} reader={got!r} EntryConfig={want!r}")
print(f"RESULT residual_disagreements={n} probes over {len(R)} reads")
