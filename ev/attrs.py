"""The climate entity's attributes over many payloads, as sorted JSON lines: run on two trees and compare."""
import json, random, sys
sys.path[:0] = ["tests/hastub", "custom_components"]
from types import SimpleNamespace as NS
from heatpump_optimizer import climate
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.thermal_model import ThermalParameters
rng = random.Random(7)
FLOAT = ["current_price", "predicted_savings", "savings_percentage", "ecl110_effective_displace", "ecl110_displace", "outdoor_temperature",
         "solar_heat_gain", "solar_radiation", "dhw_heating_cost", "dhw_setpoint", "slab_temperature", "upper_floor_temperature",
         "lower_floor_temperature", "floor_return_temperature", "dhw_temperature"]
OTHER = {"optimization_status": ["optimal", None], "ecl110_command_topic": ["a/b", None], "two_zone_enabled": [True, False],
         "dhw_enabled": [True, False, None], "dhw_heating_active": [True, False]}
def payload():
    d = {k: rng.choice([None, round(rng.uniform(-5, 60), 2)]) for k in FLOAT if rng.random() < .7}
    d.update({k: rng.choice(v) for k, v in OTHER.items() if rng.random() < .7})
    if rng.random() < .7: d["reading_ok"] = {k: rng.random() < .5 for k in FLOAT}
    if rng.random() < .8: d["current_action"] = {k: rng.choice([None, round(rng.uniform(0, 30), 2)]) for k in
        ("setpoint", "power", "upper_setpoint", "lower_setpoint", "upper_floor_setpoint", "lower_floor_setpoint", "displace") if rng.random() < .7} | {"mode": rng.choice(["heating", "off", None]), "heat_pump_on": rng.choice([True, False])}
    if rng.random() < .7: d["predictive_info"] = {k: rng.random() for k in ("solar_reduction_factor", "wind_anticipation_factor", "pre_heat_urgency") if rng.random() < .7}
    return d
for i in range(3000):
    e = object.__new__(climate.HeatPumpOptimizerClimate)
    cfg = EntryConfig.from_mapping(rng.choice([{}, {"heat_curve_control": True}, {"ecl110_enabled": True, "mqtt_enabled": True}]))
    e.coordinator = NS(data=rng.choice([None, {}]) if i % 50 == 0 else payload(), effective_config=cfg, thermal_params=rng.choice([None, ThermalParameters()]))
    print(json.dumps(e.extra_state_attributes, sort_keys=True, default=str))
