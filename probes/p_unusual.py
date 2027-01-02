"""Mine: true but unusual states, one line each: read or refused, at either tree. Then the sunset-second forecast and a house meter across a restart."""
import os, sys
sys.path[:0] = ["tests", "custom_components"]
from datetime import datetime, timedelta, timezone
from harness import FakeHass, FakeState
from heatpump_optimizer import const as c, inputs as I, pv_forecast as P
from heatpump_optimizer.entry_config import EntryConfig
N = datetime(2026, 12, 21, 12, tzinfo=timezone.utc); H = timedelta(hours=1)
CFG = {"dhw_enabled": True, "pv_enabled": True, "two_zone_mode": "on", "mixing_valve_mode": "smart_read", "mold_guard_enabled": True, "hybrid_source_enabled": True,
       "wood_furnace_enabled": True, "external_heat_detection_enabled": True, "grid_fee_mode": "entity"}
T = [(c.CONF_INDOOR_TEMP_ENTITY, "°F", "41", 5), (c.CONF_INDOOR_TEMP_ENTITY, "°C", "5.5", 5.5), (c.CONF_LOWER_FLOOR_TEMP_ENTITY, "°C", "6", 5), (c.CONF_LOWER_FLOOR_TEMP_ENTITY, "°F", "44", 1),
     (c.CONF_OUTDOOR_TEMP_ENTITY, "°F", "-40", 2.9), (c.CONF_BUFFER_ROOM_TEMP_ENTITY, "°C", "-8", 5), (c.CONF_DHW_INLET_ENTITY, "°F", "36", 23), (c.CONF_DHW_INLET_ENTITY, "°C", "3", 200),
     (c.CONF_DHW_TEMP_ENTITY, "°F", "122", 5.9), (c.CONF_BUFFER_TANK_TEMP_ENTITY, "°C", "9", 5), (c.CONF_MIXING_VALVE_TARGET_ENTITY, "°F", "70", 24 * 40), (c.CONF_MIXING_VALVE_TARGET_ENTITY, "°C", "20", 24 * 300),
     (c.CONF_INDOOR_HUMIDITY_ENTITY, "%", "31", 5.9), (c.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY, "°F", "59", 30), (c.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY, "°C", "1.5", 30), (c.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY, "°C", "-2", 1),
     (c.CONF_FLOOR_RETURN_TEMP_ENTITY, "°C", "12", 5), (c.CONF_COMPRESSOR_FREQ_SENSOR, "Hz", "30", 60), (c.CONF_COMPRESSOR_FREQ_ENTITY, "Hz", "30", 400), (c.CONF_COP_ENTITY, None, "3.1", 48),
     (c.CONF_GRID_FEE_ENTITY, "EUR/kWh", "0.05", 24 * 90), (c.CONF_GRID_FEE_ENTITY, "c/kWh", "5", 24 * 90), (c.CONF_PV_EXPORT_PRICE_ENTITY, "EUR/MWh", "42", 20), (c.CONF_WOOD_TANK_TOP_ENTITY, "°C", "14", .9)]
W = [(c.CONF_HOUSE_POWER_ENTITY, "W", "90", 400), (c.CONF_HOUSE_POWER_ENTITY, "kW", "-9", 20), (c.CONF_PV_PRODUCTION_ENTITY, "kW", "99.5", .1), (c.CONF_PV_PRODUCTION_ENTITY, "W", "120000", .1), (c.CONF_PV_PRODUCTION_ENTITY, "W", "0", 14),
     (c.CONF_PV_PRODUCTION_ENTITY, "W", "-4", 14), (c.CONF_PV_PRODUCTION_ENTITY, "kW", "180", .1), (c.CONF_POWER_ENTITY, "W", "1200", 50), (c.CONF_THERMAL_POWER_ENTITY, "W", "8000", 50), (c.CONF_ROOM_SOURCE_B_POWER_ENTITY, "W", "500", 50)]
def rd(key, unit, v, h, power):
    s = FakeState(v, unit=unit, last_updated=N - h * H, last_reported=N - h * H)
    r = I.InputReader(FakeHass({"sensor.x": s}), EntryConfig.from_mapping({**CFG, key: "sensor.x"}), now=lambda: N)
    g = r.read_power_kw(key) if power else r.read(key)
    return g.ok, None if g.value is None else round(g.value, 3), g.problem, [d["problem"] for d in r.health.details()]
for rows, power in ((T, False), (W, True)):
    for key, unit, v, h in rows: print(key, v, unit, f"{h} h old", *rd(key, unit, v, h, power))
D = N.replace(hour=0)
def grid(end_s, wh):
    rows = [(D + k * H, None, w) for k, w in ((10, 2000.0), (11, 2500.0), (12, 1500.0), (13, 800.0), (14, wh))] + [(D + 14 * H + timedelta(seconds=end_s), None, 0.0), (D + 34 * H, None, 0.0)]
    v, cov, why = P.map_to_grid(tuple(rows), "Wh", "period", [D + 10 * H + timedelta(minutes=15 * i) for i in range(20)], 15)
    return round(float(v.max()), 2), int(cov.sum()), why
for s in (600, 60, 10, 6, 5, 3): print("last hour's 300 Wh in a row", s, "s before sunset ->", grid(s, 300.0))
