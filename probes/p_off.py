"""Slots of a function that is off, or of a thing the house has not: is a dead one named, and does its value reach anything?

Args: the tree. Uses p_table's house and its one cached solve per house; the sensor is dead, then live at another value.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p_table as t  # noqa: E402
from datetime import timedelta  # noqa: E402
from harness import FakeState  # noqa: E402
from heatpump_optimizer import const as c, zone_groups as zg  # noqa: E402
from heatpump_optimizer.zone_groups import ZoneGroupSpec  # noqa: E402

OTHER = {
    c.CONF_MIXING_VALVE_TARGET_ENTITY: "29", c.CONF_VALVE_OUTLET_TEMP_ENTITY: "48", c.CONF_BUFFER_ROOM_TEMP_ENTITY: "2", c.CONF_LOWER_FLOOR_TEMP_ENTITY: "17",
    c.CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY: "on", c.CONF_VVC_PUMP_ENTITY: "on", c.CONF_DHW_TEMP_ENTITY: "30", c.CONF_DHW_INLET_ENTITY: "18",
    c.CONF_WOOD_TANK_TOP_ENTITY: "85", c.CONF_WOOD_TANK_BOTTOM_ENTITY: "80", c.CONF_EXTERNAL_HEAT_ENTITY: "250", c.CONF_FLOOR_RETURN_TEMP_ENTITY: "38",
    c.CONF_PV_PRODUCTION_ENTITY: "9000", c.CONF_PV_EXPORT_PRICE_ENTITY: "3.0", c.CONF_GRID_FEE_ENTITY: "2.5", c.CONF_HYBRID_SOURCE_COST_ENTITY: "0.05",
    c.CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY: "off", c.CONF_ROOM_SOURCE_A_SURFACE_ENTITY: "20", c.CONF_ROOM_SOURCE_A_FLAG_ENTITY: "off",
    "room_source_b_power_entity": "0", "room_source_b_flag_entity": "off", c.CONF_COMPRESSOR_FREQ_ENTITY: "90", c.CONF_COMPRESSOR_FREQ_SENSOR: "90",
    c.CONF_BUFFER_TANK_TEMP_ENTITY: "55", c.CONF_SOLAR_RADIATION_ENTITY: "700",
}
ZONES = zg.serialize_zone_groups((
    ZoneGroupSpec("a", "A", rooms=("climate.r1",)), ZoneGroupSpec("b", "B", rooms=("climate.r2",)),
)) if hasattr(zg, "serialize_zone_groups") else None

#: (what is off, the settings, the entities left out of the house, the slots looked at)
HOUSES = (
    ("valve 'none'", {c.CONF_MIXING_VALVE_MODE: "none"}, (), (c.CONF_MIXING_VALVE_TARGET_ENTITY, c.CONF_VALVE_OUTLET_TEMP_ENTITY)),
    ("valve 'manual' (set by hand)", {c.CONF_MIXING_VALVE_MODE: "manual"}, (), (c.CONF_MIXING_VALVE_TARGET_ENTITY,)),
    ("no hot water, no fire detection", {"dhw_enabled": False, "external_heat_detection_enabled": False}, (),
     (c.CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY, c.CONF_VVC_PUMP_ENTITY, c.CONF_DHW_TEMP_ENTITY, c.CONF_DHW_INLET_ENTITY)),
    ("no furnace, no fire detection", {"wood_furnace_enabled": False, "external_heat_detection_enabled": False}, (),
     (c.CONF_WOOD_TANK_TOP_ENTITY, c.CONF_WOOD_TANK_BOTTOM_ENTITY, c.CONF_EXTERNAL_HEAT_ENTITY)),
    ("no furnace, no fire detection, no second tank", {"wood_furnace_enabled": False, "external_heat_detection_enabled": False, c.CONF_WOOD_TANK_VOLUME: 0.0}, (),
     (c.CONF_WOOD_TANK_TOP_ENTITY, c.CONF_WOOD_TANK_BOTTOM_ENTITY, c.CONF_VALVE_OUTLET_TEMP_ENTITY)),
    ("no panels", {"pv_enabled": False}, (), (c.CONF_PV_PRODUCTION_ENTITY, c.CONF_PV_EXPORT_PRICE_ENTITY)),
    ("no fee", {c.CONF_GRID_FEE_MODE: "none"}, (), (c.CONF_GRID_FEE_ENTITY,)),
    ("no second source", {c.CONF_HYBRID_SOURCE_ENABLED: False}, (), (c.CONF_HYBRID_SOURCE_COST_ENTITY, c.CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY)),
    ("no room sources", {c.CONF_ROOM_SOURCE_A_KIND: "none", "room_source_b_kind": "none"}, (),
     (c.CONF_ROOM_SOURCE_A_SURFACE_ENTITY, c.CONF_ROOM_SOURCE_A_FLAG_ENTITY, "room_source_b_power_entity", "room_source_b_flag_entity")),
    ("one zone, no valve, no buffer probe", {c.CONF_TWO_ZONE_MODE: "off", c.CONF_MIXING_VALVE_MODE: "none"}, (c.CONF_BUFFER_TANK_TEMP_ENTITY,),
     (c.CONF_BUFFER_ROOM_TEMP_ENTITY, c.CONF_LOWER_FLOOR_TEMP_ENTITY)),
    ("two zone groups, no valve, no buffer probe", {c.CONF_TWO_ZONE_MODE: "off", c.CONF_MIXING_VALVE_MODE: "none", c.CONF_ZONE_GROUPS: ZONES},
     (c.CONF_BUFFER_TANK_TEMP_ENTITY,), (c.CONF_BUFFER_ROOM_TEMP_ENTITY, c.CONF_LOWER_FLOOR_TEMP_ENTITY)),
    ("two zone groups, no valve, no buffer probe, two-zone mode on", {c.CONF_TWO_ZONE_MODE: "on", c.CONF_MIXING_VALVE_MODE: "none", c.CONF_ZONE_GROUPS: ZONES},
     (c.CONF_BUFFER_TANK_TEMP_ENTITY,), (c.CONF_BUFFER_ROOM_TEMP_ENTITY, c.CONF_LOWER_FLOOR_TEMP_ENTITY)),
    ("pump declared on/off", {c.CONF_COMPRESSOR_MODULATION: "on_off"}, (), (c.CONF_COMPRESSOR_FREQ_ENTITY, c.CONF_COMPRESSOR_FREQ_SENSOR)),
    ("one zone with radiators, no slab", {c.CONF_TWO_ZONE_MODE: "off", "emitter_type": "radiator", c.CONF_MIXING_VALVE_MODE: "none"}, (), (c.CONF_FLOOR_RETURN_TEMP_ENTITY,)),
)
#: What only shows the sensor itself, or counts the inputs.
ECHO = ("data.input_", "data.problem_", "data.stale_", "data.setup", "data.measured", "data.topology", "data.slots", "data.readings")


def main():
    features, rows = dict(t.FEATURES), dict(t.K)
    for what, settings, without, slots in HOUSES:
        t.FEATURES = {**features, **settings}
        t.K = {k: v for k, v in rows.items() if k not in without}
        t.CACHE[0] = None
        try:
            base = t.one({})
        except Exception as err:  # noqa: BLE001
            print(f"{what}: RAISED {type(err).__name__}: {str(err)[:200]}")
            continue
        for key in slots:
            if key not in t.K:
                continue
            eid, _v, unit, *_ = t.K[key]
            try:
                dead = t.one({key: FakeState("unavailable", attributes=t.attrs(eid, unit), last_updated=t.NOW - timedelta(minutes=1))})
                other = t.one({key: FakeState(OTHER[key], attributes=t.attrs(eid, unit), last_updated=t.NOW - timedelta(minutes=1))})
            except Exception as err:  # noqa: BLE001
                print(f"{what} | {key}: RAISED {type(err).__name__}: {str(err)[:200]}")
                continue
            named = [p for p in dead["problems"] if p[0] == key]
            given, state = t.moved(base["given"], other["given"]), t.moved(base["state"], other["state"])
            data = {f"data.{k}": v for k, v in t.moved(base["data"], other["data"]).items() if not f"data.{k}".startswith(ECHO)}
            lost = {**t.moved(base["given"], dead["given"]), **t.moved(base["state"], dead["state"])}
            show = lambda d: "; ".join(f"{k}: {str(v[0])[:24]} -> {str(v[1])[:24]}" for k, v in list(d.items())[:5])  # noqa: E731
            print(f"{what} | {key}: dead named={bool(named)}; another value moves given {len(given)} [{show(given)}] state {len(state)} [{show(state)}] "
                  f"data {len(data)} [{show(data)}]; lost moves {len(lost)} [{show(lost)}]", flush=True)


if __name__ == "__main__":
    main()
