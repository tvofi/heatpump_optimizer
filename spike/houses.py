"""Real coordinators of the integration in many house kinds, with readings and a real solve.

Run: python3 houses.py <tree>. Import: from houses import HOUSES, build, frozen, goldens
"""
import asyncio
import contextlib
import dataclasses
import json
import os
import sys

sys.dont_write_bytecode = True  # the source tree is read-only for this spike
TREE = sys.argv[1] if len(sys.argv) > 1 else os.environ["HELP_TREE"]
for part in ("custom_components", os.path.join("tests", "hastub"), "tests"):
    sys.path.insert(0, os.path.abspath(os.path.join(TREE, part)))

import stress  # first: it pins the BLAS threads before numpy loads
import golden
from harness import FakeEntry, FakeHass, FakeState

from homeassistant.util import dt as dt_util
from heatpump_optimizer import const as C
from heatpump_optimizer import coordinator as coordinator_module, rooms as rooms_module
import plan_start

T = "°C"
BASE = {**golden.coordinator_scenarios()["coord_minimal"],
        C.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", C.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"}
BASE_STATES = {"sensor.indoor": (21.0, T), "sensor.outdoor": (1.0, T)}


def house(config=None, states=None):
    return {"config": {**BASE, **(config or {})}, "states": {**BASE_STATES, **(states or {})}}


def extra(name):
    scenario = golden.coordinator_scenarios()[name]
    return {k: v for k, v in scenario.items() if k not in BASE}


TANK = {**extra("coord_dhw"), C.CONF_DHW_TEMP_ENTITY: "sensor.tank"}
TANK_STATE = {"sensor.tank": (50.0, T)}
SEPARATE = {**TANK, C.CONF_COMBI_STORE: C.COMBI_STORE_SEPARATE}


def combi(store, states=None, **config):
    # A combi store is only one store with a throttling valve and a buffer volume
    # (comfort_band.combi_store_fault), so the valve answers go with it.
    return house({**TANK, C.CONF_DHW_COMBI_TANK_ENABLED: True, C.CONF_COMBI_STORE: store,
                  C.CONF_COMBI_CHARGE_BELOW: C.COMBI_CHARGE_BELOW_UNIFORM if store == C.COMBI_STORE_UNIFORM else 0.0,
                  C.CONF_BUFFER_TANK_VOLUME: 300.0, C.CONF_MIXING_VALVE_MODE: "manual",
                  C.CONF_MIXING_VALVE_TARGET: 21.0, **config}, {**TANK_STATE, **(states or {})})


SWITCH = {C.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.pump"}
SWITCH_STATE = {"switch.pump": ("on", None)}
PEAK = {C.CONF_PEAK_TARIFF_ENABLED: True, C.CONF_PEAK_TARIFF_PRICE: 45.0}


PUMP_MODES = {"options": ["Cooling", "Heating", "DHW (Hot Water)", "Heating + DHW", "Cooling + DHW"]}
KEPT = {C.CONF_DHW_TANK_VOLUME: 1000.0, C.CONF_DHW_WINDOWS: [], C.CONF_DHW_IDLE_MIN_TEMP: 10.0, C.CONF_DHW_MIN_TEMP: 40.0}


def mode(label):
    return house({**SEPARATE, C.CONF_HEAT_PUMP_MODE_ENTITY: "select.pump_mode"},
                 {**TANK_STATE, "select.pump_mode": (label, None)})


HOUSES = {
    "radiators_no_tank": house({C.CONF_DHW_ENABLED: False}),
    "separate_tank": house(SEPARATE, TANK_STATE),
    "combi_layered": combi(C.COMBI_STORE_LAYERED, {"sensor.buffer": (40.0, T)},
                           **{C.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buffer"}),
    "combi_uniform": combi(C.COMBI_STORE_UNIFORM),
    "combi_tank_in_tank": combi(C.COMBI_STORE_TANK_IN_TANK),
    "combi_unasked": combi(C.COMBI_STORE_UNASKED),
    "two_zones": house({**extra("coord_two_zone"), C.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.lower"},
                       {"sensor.lower": (20.5, T)}),
    **{f"combi_two_zones_{store}": combi(store, {"sensor.lower": (20.5, T)}, **{
        **extra("coord_two_zone"), C.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.lower"})
       for store in (C.COMBI_STORE_LAYERED, C.COMBI_STORE_UNIFORM, C.COMBI_STORE_TANK_IN_TANK)},
    # one sensor, in the buffer's place: the store reads it as its hot water
    **{f"combi_{zones}one_sensor_{store}": combi(store, {"sensor.buffer": (48.0, T), **states}, **{
        C.CONF_DHW_TEMP_ENTITY: None, C.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buffer", **more})
       for zones, states, more in (("", {}, {}), ("two_zones_", {"sensor.lower": (20.5, T)},
                                                  {**extra("coord_two_zone"), C.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.lower"}))
       for store in (C.COMBI_STORE_LAYERED, C.COMBI_STORE_UNIFORM, C.COMBI_STORE_TANK_IN_TANK)},
    "wood_boiler": house({**SEPARATE, C.CONF_EXTERNAL_HEAT_ENABLED: True, C.CONF_WOOD_FURNACE_ENABLED: True,
                          C.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top",
                          C.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.wood_bottom"},
                         {**TANK_STATE, "sensor.wood_top": (60.0, T), "sensor.wood_bottom": (40.0, T)}),
    "onoff_switch": house({**SWITCH, C.CONF_PUMP_DUTY_MODE: "off"}, SWITCH_STATE),
    "duty_control": house({**SEPARATE, **SWITCH, C.CONF_PUMP_DUTY_MODE: "control",
                           C.CONF_SPACE_SETPOINT_ENTITY: "number.space_setpoint", C.CONF_SPACE_SETPOINT_UNIT: "flow",
                           C.CONF_DHW_SETPOINT_ENTITY: "number.dhw_setpoint"},
                          {**TANK_STATE, **SWITCH_STATE, "number.space_setpoint": (35.0, T),
                           "number.dhw_setpoint": (55.0, T)}),
    "mode_pump": mode("Heating + DHW"),
    "mode_dhw_only": mode("DHW (Hot Water)"),
    # "Heating" alone is believed only from a select that lists its options, as a pump's does; this is the hot-water block
    "mode_heat_only": mode("Heating"),
    # the same block with a full tank that stays above its floor for the whole plan: the figure is 0.0, "kept"
    "mode_heat_only_full": house({**SEPARATE, C.CONF_HEAT_PUMP_MODE_ENTITY: "select.pump_mode", **KEPT},
                                 {"sensor.tank": (60.0, T), "select.pump_mode": ("Heating", None)}),
    "peak_fee": house(PEAK),
    "peak_fee_meter": house({**PEAK, C.CONF_POWER_ENTITY: "sensor.pump_power",
                             C.CONF_HOUSE_POWER_ENTITY: "sensor.house_power"},
                            {"sensor.pump_power": (1.2, "kW"), "sensor.house_power": (3.5, "kW")}),
    "pv_house": house({C.CONF_PV_ENABLED: True, C.CONF_PV_PEAK_KW: 8.0, C.CONF_PV_EXPORT_PRICE: 0.3}),
    "price_sensor": house({C.CONF_PRICE_SOURCE: C.PRICE_SOURCE_ENTITY, C.CONF_PRICE_ENTITY: "sensor.price"},
                          {"sensor.price": (0.8, "SEK/kWh")}),
    "mixing_valve": house({C.CONF_MIXING_VALVE_MODE: "manual", C.CONF_MIXING_VALVE_TARGET: 21.0}),
    "no_optional_sensor": {"config": dict(golden.coordinator_scenarios()["coord_minimal"]), "states": {}},
}


@contextlib.contextmanager
def frozen():
    """The clock and zone golden.capture_coordinator uses; restores what was there."""
    saved_zone, saved_clock = dt_util.DEFAULT_TIME_ZONE, dt_util._FROZEN
    dt_util.DEFAULT_TIME_ZONE = golden.SCENARIO_ZONE
    dt_util.freeze(golden.START)
    try:
        yield
    finally:
        dt_util.freeze(saved_clock)
        dt_util.DEFAULT_TIME_ZONE = saved_zone


def seed(coord):
    """The price, weather and solar series of golden._capture_coordinator."""
    start, hour = golden.START, golden.timedelta(hours=1)
    coord._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12.0, 4), "starts_at": (start + h * hour).isoformat(),
                      "level": "NORMAL"} for h in range(48)]
    coord._weather_forecast = [{"datetime": (start + h * hour).isoformat(), "temperature": -5.0 + 3.0 * (h % 24) / 24.0,
                                "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for h in range(48)]
    coord._solar_radiation_forecast = [max(0.0, 200.0 * (1 - abs(12 - (h % 24)) / 12.0)) for h in range(48)]


def keep_start(coord):
    """The product's wiring: asked beside the solve's record, kept by the commit. In the product: a line of `SolveReads`, an argument of `commit`."""
    pipe, asked = coord._pipeline, []
    pipe.hub.start = None
    build_record, commit = pipe.reads.build_record, pipe.hub.commit
    def record(at, horizon):
        asked[:] = [plan_start.of(coord._input_health, coord._ctx._config, coord._ctx._thermal_params, rooms_module.readings_of(coord))]
        return build_record(at, horizon)
    def land(*args):
        commit(*args)
        pipe.hub.start = asked[0]
    pipe.reads, pipe.hub.commit = dataclasses.replace(pipe.reads, build_record=record), land


def answer(coord, name, entity, on):
    value, unit = HOUSES[name]["states"][entity]
    coord.hass.states.set(entity, FakeState(str(value), last_updated=golden.START, unit=unit) if on else FakeState("unavailable"))


async def published(coord):
    """The readings of a new cycle published before its solve, as the coordinator does it (`solve_gate.reads_ahead`)."""
    await coord._update_current_state()
    ahead = coordinator_module.solve_gate.reads_ahead(coord.data, coord._thermal_view()["reading_ok"])
    await coordinator_module._publish_uncycled(coord)
    return ahead


def build(name, live=True, solved=True, silent=()):
    """`silent`: entities that do not answer from before the solve on, the others live."""
    spec = HOUSES[name]
    with frozen():
        hass = FakeHass()
        for entity, (value, unit) in spec["states"].items():
            hass.states.set(entity, FakeState(str(value), last_updated=golden.START, unit=unit,
                                      attributes=PUMP_MODES if entity == "select.pump_mode" else None)
                            if live and entity not in silent else FakeState("unavailable"))
        coord = coordinator_module.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=dict(spec["config"])))
        coord._snapshots_loaded = True
        keep_start(coord)

        async def run():
            if solved:
                await coord._update_current_state()
            if solved:  # a coordinator that has not run has no forecast and no prices either
                seed(coord)
                await coord.async_run_optimization()
            data = coord._build_data_dict()
            coord.data = await coordinator_module._with_sensor_advisor(coord, dict(data))

        asyncio.run(run())
    return coord


def goldens():
    out = {}
    for name in golden.coordinator_scenarios():
        with open(os.path.join(TREE, "tests", "golden", name + ".json"), encoding="utf-8") as handle:
            out[name] = json.load(handle)["data"]
    return out


def main():
    for name in HOUSES:
        try:
            data = build(name).data
            read = ",".join(k for k, ok in (data.get("reading_ok") or {}).items() if ok) or "-"
            print(f"{name}: status={data.get('optimization_status')} "
                  f"space_slots={len((data.get('space_plan') or {}).get('slots') or [])} "
                  f"plan_age_minutes={data.get('plan_age_minutes')} reading_ok={read} "
                  f"input_health={data.get('input_health')}")
        except Exception as err:  # report, never hide
            print(f"{name}: FAILED {type(err).__name__}: {err}")
    print("goldens", len(goldens()))


if __name__ == "__main__":
    main()
