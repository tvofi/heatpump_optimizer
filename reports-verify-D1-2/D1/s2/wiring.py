"""Plain wiring data for rig.py: every one of the 71 entity inputs, a healthy
state for each, and the config groups under which a cycle reads it.

``GROUPS[g]`` goes on top of ``rig.BASE`` (``rig.build(now, cfg=GROUPS[g],
extra=states_for(g, now))``). ``INPUTS[name]["group"]`` is a group in which the
input is wired and read; some are wired in several.
"""
from heatpump_optimizer import const as K

INPUTS: dict = {}
NOT_READ_IN_CYCLE: dict = {
    "CONF_WEATHER_ENTITY": "coordinator.py:4586,4614 (both states.get calls sit in _fetch_weather_forecast, which "
                           "rig.py:46-47 replaces with a no-op; unstubbed, 4586 needs a get_forecasts reply and "
                           "4614 a raising call, and the stub service returns None)",
    "CONF_AWAY_RETURN_ENTITY": "away.py:602 (read only by the one-off helper migration, run from the away store "
                               "restore at construction, away.py:583-585)",
    "CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES": "fault_log.py:312,319 (read by async_setup and a state listener, set up "
                                          "from __init__.py:345; no coordinator cycle reads it)",
}

def _in(name, entity, state, unit=None, group="main", **attributes):
    INPUTS[name] = {"entity": entity, "state": state, "unit": unit,
                    "attributes": attributes, "group": group}

_PRICE_ROWS = [{"start": "2026-01-15T%02d:00:00+00:00" % h, "end": "2026-01-15T%02d:59:59+00:00" % h,
                "value": 0.5} for h in range(24)]
_PV_ROWS = [{"period_start": "2026-01-15T%02d:00:00+00:00" % h, "pv_estimate": 0.5 if 9 <= h <= 14 else 0.0}
            for h in range(24)]

# -- house, weather, price
_in("CONF_INDOOR_TEMP_ENTITY", "sensor.indoor", "21.0", "°C")
_in("CONF_OUTDOOR_TEMP_ENTITY", "sensor.outdoor", "-3.0", "°C")
_in("CONF_WEATHER_ENTITY", "weather.home", "cloudy", temperature=-3.0, temperature_unit="°C")
_in("CONF_PRICE_ENTITY", "sensor.prices", "0.55", "SEK/kWh", raw_today=_PRICE_ROWS)
_in("CONF_GRID_FEE_ENTITY", "sensor.grid_fee", "0.25", "SEK/kWh")
_in("CONF_SCENARIO_ENTITY", "sensor.scenario_price", "0.60", "SEK/kWh")
_in("CONF_PV_EXPORT_PRICE_ENTITY", "sensor.export_price", "0.30", "SEK/kWh")
_in("CONF_PV_PRODUCTION_ENTITY", "sensor.pv_power", "0.4", "kW")
_in("CONF_PV_FORECAST_ENTITIES", "sensor.pv_forecast", "3.0", "kWh", detailedForecast=_PV_ROWS)
_in("CONF_SOLAR_RADIATION_ENTITY", "sensor.solar", "50", "W/m²")
_in("CONF_HOUSE_POWER_ENTITY", "sensor.house_power", "2.5", "kW")
_in("CONF_INDOOR_HUMIDITY_ENTITY", "sensor.humidity", "40", "%")
_in("CONF_LOWER_FLOOR_TEMP_ENTITY", "sensor.lower", "20.5", "°C")
_in("CONF_FLOOR_RETURN_TEMP_ENTITY", "sensor.floor_return", "27.0", "°C")
_in("CONF_BUFFER_TANK_TEMP_ENTITY", "sensor.buffer", "35.0", "°C")
_in("CONF_BUFFER_ROOM_TEMP_ENTITY", "sensor.buffer_room", "18.0", "°C")
_in("CONF_VALVE_OUTLET_TEMP_ENTITY", "sensor.valve_outlet", "30.0", "°C")
_in("CONF_MIXING_VALVE_TARGET_ENTITY", "sensor.valve_target", "21.0", "°C")
_in("CONF_MIXING_VALVE_WRITE_ENTITY", "number.valve_write", "21.0", "°C", min=10, max=30, step=0.5)
_in("CONF_HEAT_CURVE_DISPLACE_ENTITY", "number.curve_displace", "0", "°C", min=-9, max=9, step=1)
_in("CONF_LOWER_FAN_ENTITY", "fan.lower", "off")
_in("CONF_UPPER_FAN_ENTITY", "fan.upper", "off")
_in("CONF_SPACE_PUMP_ENTITY", "switch.space_pump", "on")
_in("CONF_VVC_PUMP_ENTITY", "switch.vvc_pump", "off", group="rooms")
_in("CONF_HOUSE_FLOW_METER_ENTITY", "sensor.house_flow", "10.0", "L/min")
_in("CONF_HOUSE_SUPPLY_TEMP_ENTITY", "sensor.house_supply", "32.0", "°C")
_in("CONF_HOUSE_RETURN_TEMP_ENTITY", "sensor.house_return", "27.0", "°C")
_in("CONF_ROOM_TEMPERATURE_ENTITIES", "sensor.room_bed", "20.0", "°C", group="rooms")

# -- away / holiday
_in("CONF_AWAY_PRESENCE_ENTITY", "person.owner", "home")
_in("CONF_AWAY_RETURN_ENTITY", "input_datetime.return", "2026-01-20 12:00:00")
_in("CONF_HOLIDAY_CALENDAR_ENTITY", "calendar.holiday", "off")

# -- heat pump
_in("CONF_POWER_ENTITY", "sensor.hp_power", "1.2", "kW")
_in("CONF_THERMAL_POWER_ENTITY", "sensor.hp_thermal", "3.6", "kW", group="hybrid")
_in("CONF_ENERGY_ENTITY", "sensor.hp_energy", "1000", "kWh")
_in("CONF_HEAT_ENERGY_ENTITY", "sensor.hp_heat_energy", "3000", "kWh")
_in("CONF_COP_ENTITY", "sensor.hp_cop", "3.0")
_in("CONF_COMPRESSOR_FREQ_ENTITY", "number.compressor_freq", "40", "Hz", min=20, max=90, step=1)
_in("CONF_COMPRESSOR_FREQ_SENSOR", "sensor.compressor_freq", "40", "Hz")
_in("CONF_FLOW_METER_ENTITY", "sensor.hp_flow", "15.0", "L/min", group="rooms")
_in("CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY", "sensor.hp_supply", "33.0", "°C")
_in("CONF_HEAT_PUMP_RETURN_TEMP_ENTITY", "sensor.hp_return", "28.0", "°C")
_in("CONF_HEAT_PUMP_MODE_ENTITY", "select.pump_mode", "Heating + DHW",
    options=["Heating", "DHW (Hot Water)", "Heating + DHW"])
_in("CONF_HEAT_PUMP_DUTY_ENTITY", "sensor.hp_duty", "Heating")
_in("CONF_HEAT_PUMP_ONLINE_ENTITY", "binary_sensor.hp_online", "on")
_in("CONF_HEAT_PUMP_DEFROST_ENTITY", "binary_sensor.hp_defrost", "off")
_in("CONF_HEAT_PUMP_FAULT_ENTITY", "binary_sensor.hp_fault", "off")
_in("CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES", "sensor.hp_fault_text", "none")
_in("CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY", "binary_sensor.hp_backup", "off")
_in("CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY", "binary_sensor.hp_booster", "off")
_in("CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY", "switch.hp_silent", "off")
_in("CONF_HEAT_PUMP_SWITCH_ENTITY", "switch.hp_power", "on", group="arbiter")
_in("CONF_SPACE_SETPOINT_ENTITY", "number.water_set", "35", "°C", group="arbiter", min=25, max=63, step=1)
_in("CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY", "sensor.water_low", "25", "°C", group="arbiter")
_in("CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY", "sensor.water_high", "55", "°C", group="arbiter")
_in("CONF_SPACE_HYSTERESIS_ENTITY", "number.space_hyst", "3", "°C")

# -- hot water
_in("CONF_DHW_TEMP_ENTITY", "sensor.dhw", "50.0", "°C")
_in("CONF_DHW_INLET_ENTITY", "sensor.dhw_inlet", "8.0", "°C")
_in("CONF_DHW_SETPOINT_ENTITY", "number.dhw_set", "53", "°C", group="arbiter", min=40, max=63, step=1)
_in("CONF_DHW_HYSTERESIS_ENTITY", "number.dhw_hyst", "5", "°C")
_in("CONF_DHW_DISINFECTION_SWITCH_ENTITY", "binary_sensor.disinfection", "off")

# -- second sources
_in("CONF_EXTERNAL_HEAT_ENTITY", "sensor.external_heat", "25.0", "°C")
_in("CONF_WOOD_TANK_TOP_ENTITY", "sensor.wood_top", "45.0", "°C")
_in("CONF_WOOD_TANK_BOTTOM_ENTITY", "sensor.wood_bottom", "35.0", "°C")
_in("CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY", "binary_sensor.boiler_ok", "on", group="hybrid")
_in("CONF_HYBRID_SOURCE_COST_ENTITY", "sensor.boiler_cost", "1.1", "SEK/kWh", group="hybrid")
_in("CONF_ROOM_SOURCE_A_SURFACE_ENTITY", "sensor.stove_a", "25.0", "°C")
_in("CONF_ROOM_SOURCE_A_FLAG_ENTITY", "binary_sensor.stove_a", "off")
_in("CONF_ROOM_SOURCE_A_POWER_ENTITY", "sensor.aircon_a", "0.0", "kW", group="hybrid")
_in("CONF_ROOM_SOURCE_B_POWER_ENTITY", "sensor.aircon_b", "0.0", "kW")
_in("CONF_ROOM_SOURCE_B_FLAG_ENTITY", "binary_sensor.aircon_b", "off")
_in("CONF_ROOM_SOURCE_B_SURFACE_ENTITY", "sensor.stove_b", "25.0", "°C", group="hybrid")

_LISTS = ("CONF_PV_FORECAST_ENTITIES", "CONF_ROOM_TEMPERATURE_ENTITIES", "CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES")

def _wire(names, **options):
    """Config for the named inputs, plus ``options`` keyed by const names."""
    cfg = {}
    for n in names:
        eid = INPUTS[n]["entity"]
        cfg[getattr(K, n)] = [eid] if n in _LISTS else eid
    for n, v in options.items():
        cfg[getattr(K, n)] = v
    return cfg

_HYBRID_ONLY = ("CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY", "CONF_HYBRID_SOURCE_COST_ENTITY",
                "CONF_ROOM_SOURCE_A_POWER_ENTITY", "CONF_ROOM_SOURCE_B_SURFACE_ENTITY",
                "CONF_THERMAL_POWER_ENTITY")
_ARBITER_ONLY = ("CONF_HEAT_PUMP_SWITCH_ENTITY", "CONF_SPACE_SETPOINT_ENTITY", "CONF_DHW_SETPOINT_ENTITY",
                 "CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY", "CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY")

_WIRED = {
    "main": [n for n, v in INPUTS.items() if v["group"] == "main"],
    "hybrid": ["CONF_INDOOR_TEMP_ENTITY", "CONF_OUTDOOR_TEMP_ENTITY", "CONF_WEATHER_ENTITY", *_HYBRID_ONLY],
    "arbiter": ["CONF_INDOOR_TEMP_ENTITY", "CONF_OUTDOOR_TEMP_ENTITY", "CONF_WEATHER_ENTITY",
                "CONF_HEAT_PUMP_MODE_ENTITY", "CONF_DHW_TEMP_ENTITY", "CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY",
                "CONF_HEAT_PUMP_RETURN_TEMP_ENTITY", *_ARBITER_ONLY],
    "rooms": ["CONF_INDOOR_TEMP_ENTITY", "CONF_OUTDOOR_TEMP_ENTITY", "CONF_WEATHER_ENTITY",
              "CONF_ROOM_TEMPERATURE_ENTITIES", "CONF_FLOW_METER_ENTITY",
              "CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY", "CONF_HEAT_PUMP_RETURN_TEMP_ENTITY",
              "CONF_VVC_PUMP_ENTITY"],
}

GROUPS: dict = {
    "main": _wire(_WIRED["main"],
        CONF_PRICE_SOURCE="entity", CONF_TWO_ZONE_MODE="on", CONF_PV_ENABLED=True, CONF_AWAY_ENABLED=True,
        CONF_GRID_FEE_MODE="entity", CONF_WOOD_FURNACE_ENABLED=True, CONF_EXTERNAL_HEAT_ENABLED=True,
        CONF_ROOM_SOURCE_A_KIND="masonry", CONF_ROOM_SOURCE_B_KIND="air-to-air",
        CONF_MIXING_VALVE_MODE="smart_write",
        CONF_SCENARIO_SAVINGS_ENABLED=True, CONF_SCENARIO_TEMPLATE="price_entity",
        CONF_ZONE_EMITTERS={"upper": [{"kind": "fan_convectors"}], "lower": [{"kind": "fan_convectors"}]}),
    "hybrid": _wire(_WIRED["hybrid"],
        CONF_HYBRID_SOURCE_ENABLED=True, CONF_ROOM_SOURCE_A_KIND="air-to-air",
        CONF_ROOM_SOURCE_B_KIND="masonry"),
    "arbiter": _wire(_WIRED["arbiter"],
        CONF_PUMP_DUTY_MODE="control", CONF_SPACE_SETPOINT_UNIT="flow"),
    "rooms": _wire(_WIRED["rooms"]),
}

def states_for(group, now):
    """``{entity_id: FakeState}`` for the inputs wired in ``group``, stamped ``now``."""
    from harness import FakeState
    out = {}
    for n in _WIRED[group]:
        v = INPUTS[n]
        out[v["entity"]] = FakeState(v["state"], last_updated=now, unit=v["unit"], attributes=v["attributes"])
    return out
