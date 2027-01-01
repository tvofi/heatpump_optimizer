"""Does every kind of house still learn? House-loss folds and scale, COP folds, over 200 half-hours, by what the house can read.
COMMAND: PYTHONPATH=tests/hastub python3 houses.py <house>   (run on the base and on the prototype)"""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D7/s2")
import m3_learner_freeze as M
from datetime import timedelta
OFF = {k: None for k in ("outdoor_temp_entity", "heat_pump_power_entity", "solar_radiation_entity", "heat_pump_defrost_entity", "heat_pump_online_entity", "heat_pump_fault_entity", "heat_pump_mode_entity", "external_heat_entity", "away_presence_entity", "dhw_temp_entity", "buffer_tank_temp_entity")}
H = {"indoor_only": {**OFF, "external_heat_detection_enabled": False, "away_enabled": False}, "no_mode": {"heat_pump_mode_entity": None},
     "mode_steady": {}, "mode_flaps": {}, "mode_half_flaps": {}, "mode_combined": {}, "no_power": {"heat_pump_power_entity": None}, "no_hot_water": {"dhw_enabled": False, "dhw_temp_entity": None},
     "two_zone": {"two_zone_mode": "on", "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0, "upper_floor_heat_loss": .08, "lower_floor_heat_loss": .07, "lower_floor_temp_entity": "sensor.lower"},
     "two_zone_lower_dead": {"two_zone_mode": "on", "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0, "upper_floor_heat_loss": .08, "lower_floor_heat_loss": .07, "lower_floor_temp_entity": "sensor.gone"},
     "heat_meter": {"heat_pump_supply_temp_entity": "sensor.supply", "heat_pump_thermal_power_entity": "sensor.heat"}}
name = sys.argv[1]; r = M.Rig(**H[name]); r.co._ctx._config  # the delivered coordinator
put = r.put
def fixed(t):
    put(t); s = r.co.hass.states.get("select.mode")
    flap = name == "mode_flaps" or name == "mode_half_flaps" and r.i % 2
    if name == "mode_combined": r.co.hass.states.set("select.mode", M.FakeState("Heat+DHW", last_updated=t)); s = r.co.hass.states.get("select.mode")
    s.last_changed = t - timedelta(minutes=5) if flap else M.START - timedelta(days=2)
r.put = fixed
for i in range(200): r.cycle(); r.interval(r.hold())
L = r.co._learned
print(f"HOUSE {name}: house folds {L.house_heat_loss_samples} scale {L.house_heat_loss_scale:.6f}; lower folds {L.splits['lower'].samples if 'lower' in L.splits else 0}; cop folds {L.cop_samples} scale {L.cop_scale:.6f}; buffer {L.buffer_cooling_samples} {L.buffer_cooling_rate:.5f}")
