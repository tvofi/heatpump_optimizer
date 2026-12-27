"""The process view's population: every install whose plant the card draws.

R11-OWNER-SETUP-PROCESS-VIEW. ``cells()`` yields ``(label, config)`` for each
install the D12 enumerator generates (``enumerate.py d12-installs``). Then
each selectable layout crossed with zones, wood, every hot-water kind, every
buffer presence and the valve. Then two bases crossed with each optional part
and the two-tank plumbing answers. ``tests/features_surface.py`` checks each cell's
``plant`` against its ``edges`` and its ``classification`` against production
predicates; ``tests/card.mjs`` draws each one, reading
``python3 tests/plant_cells.py`` (one JSON list of ``{label, config,
setup_topology, classification}``).
"""

from __future__ import annotations

from collections.abc import Mapping
import itertools
import json
import pathlib
import subprocess
import sys
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parent.parent
for _path in (ROOT / "tests" / "hastub", ROOT / "custom_components"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from heatpump_optimizer import const as c  # noqa: E402
from heatpump_optimizer import hybrid_source  # noqa: E402
from heatpump_optimizer import mixing_valve  # noqa: E402
from heatpump_optimizer import process_plant  # noqa: E402
from heatpump_optimizer import room_source  # noqa: E402
from heatpump_optimizer import thermal_model  # noqa: E402
from heatpump_optimizer import topology  # noqa: E402
from heatpump_optimizer.wood_fuel import wood_furnace_on  # noqa: E402

#: Axis A primary topology regimes (every selectable layout the model can resolve to).
REGIMES: tuple[str, ...] = tuple(
    key for key, item in topology.LAYOUTS.items() if item.selectable
)

BUFFER = {
    "absent": {},
    "probe only": {c.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.b"},
    "small": {c.CONF_BUFFER_TANK_VOLUME: 50.0},
    "large": {c.CONF_BUFFER_TANK_VOLUME: 300.0},
}
DHW = {
    "none": {},
    "separate": {c.CONF_DHW_ENABLED: True},
    "separate + wood coil": {c.CONF_DHW_ENABLED: True, c.CONF_DHW_WOOD_COIL_ENABLED: True},
    **{
        f"combi {kind}": {c.CONF_DHW_ENABLED: True, c.CONF_DHW_COMBI_TANK_ENABLED: True,
                          c.CONF_DHW_COMBI_TANK_TYPE: kind}
        for kind in (*c.COMBI_TANK_PRESETS, c.COMBI_TANK_CUSTOM)
    },
}
TOGGLES = {
    "hybrid": {c.CONF_HYBRID_SOURCE_ENABLED: True},
    "pv": {c.CONF_PV_ENABLED: True},
    "cooling": {c.CONF_HEAT_PUMP_MODE_ENTITY: "select.m", c.CONF_NO_COOLING_CIRCUIT: False},
    # Turns wood off so process_plant emits room_heat_source; on TWO_TANK this intentionally
    # leaves stored topology_layout="two_tank_4way" stale to exercise describe_setup fallback.
    "room heat": {c.CONF_EXTERNAL_HEAT_ENABLED: True, c.CONF_EXTERNAL_HEAT_ENTITY: "binary_sensor.s",
                  c.CONF_WOOD_FURNACE_ENABLED: False},
    "masonry heater": {c.CONF_ROOM_SOURCE_A_KIND: "masonry", c.CONF_ROOM_SOURCE_A_SURFACE_ENTITY: "sensor.m"},
    "masonry heater, lower zone": {c.CONF_ROOM_SOURCE_A_KIND: "masonry", c.CONF_ROOM_SOURCE_A_SURFACE_ENTITY: "sensor.m",
                                   c.CONF_ROOM_SOURCE_A_ZONE: "lower"},
    "meter sees dhw": {c.CONF_HEAT_METER_SEES_DHW: True},
    "rooms": {c.CONF_ROOM_TEMPERATURE_ENTITIES: ["sensor.r1", "sensor.r2"]},
    "wood coil": {c.CONF_DHW_WOOD_COIL_ENABLED: True},
    "dhw jacket": {c.CONF_DHW_ENABLED: True, process_plant.CONF_DHW_EXCHANGER: "jacket"},
    "valve smart_read": {c.CONF_MIXING_VALVE_MODE: mixing_valve.MODE_SMART_READ},
    "valve smart_write": {c.CONF_MIXING_VALVE_MODE: mixing_valve.MODE_SMART_WRITE},
    **{
        f"tanks {name}": {c.CONF_BUFFER_TANK_VOLUME: buffer, c.CONF_WOOD_TANK_VOLUME: wood, c.CONF_DHW_TANK_VOLUME: dhw}
        for name, buffer, wood, dhw in (
            ("750/750/300 L", 750.0, 750.0, 300.0), ("120/120/60 L", 120.0, 120.0, 60.0), ("3000/3000/1500 L", 3000.0, 3000.0, 1500.0))
    },
    "every part at 3000 L": {
        c.CONF_BUFFER_TANK_VOLUME: 3000.0, c.CONF_WOOD_TANK_VOLUME: 3000.0, c.CONF_DHW_TANK_VOLUME: 1500.0, c.CONF_VVC_PUMP_ENTITY: "switch.vvc",
        c.CONF_HYBRID_SOURCE_ENABLED: True, c.CONF_PV_ENABLED: True, c.CONF_HEAT_PUMP_MODE_ENTITY: "select.m", c.CONF_NO_COOLING_CIRCUIT: False,
        c.CONF_ROOM_SOURCE_A_KIND: "masonry", c.CONF_ROOM_SOURCE_A_SURFACE_ENTITY: "sensor.m"},
    # R12-SEAM-plant-shape-F: each set-up its findings differ on.
    "pump outlet 55 C": {c.CONF_HEAT_PUMP_MAX_OUTLET_TEMP: 55.0, c.CONF_MIXING_VALVE_MODE: "manual", c.CONF_BUFFER_TANK_VOLUME: 100.0},
    "pump outlet 55 C, combi": {
        c.CONF_HEAT_PUMP_MAX_OUTLET_TEMP: 55.0, c.CONF_MIXING_VALVE_MODE: "manual", c.CONF_BUFFER_TANK_VOLUME: 100.0,
        c.CONF_DHW_ENABLED: True, c.CONF_DHW_COMBI_TANK_ENABLED: True},
    "wood coil, 100 L wood tank": {c.CONF_DHW_WOOD_COIL_ENABLED: True, c.CONF_WOOD_TANK_VOLUME: 100.0},
    "joined tanks, supply probe": {
        c.CONF_TANK_COUPLING: c.TANK_COUPLING_JOINED, c.CONF_PUMP_INLET: c.PUMP_INLET_JOINING_PIPE,
        c.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.supply"},
    "floor area share": {c.CONF_UPPER_FLOOR_AREA_RATIO: 0.5},
    "solar orientation": {c.CONF_SOLAR_ORIENTATION_FACTOR: 0.7},
    "vvc pump": {c.CONF_VVC_PUMP_ENTITY: "switch.vvc"},
    "cop sensor": {c.CONF_COP_ENTITY: "sensor.cop"},
    **{
        f"emitters {upper}/{lower}": {c.CONF_UPPER_EMITTER: upper, c.CONF_LOWER_EMITTER: lower}
        for upper, lower in (
            ("radiators", "floor"),
            ("floor", "radiators"),
            ("floor", "floor"),
            ("radiators", "radiators"),
        )
    },
    **{
        f"tanks {tanks}, inlet {inlet}{', wood coil' if coil else ''}": {
            c.CONF_TANK_COUPLING: tanks, c.CONF_PUMP_INLET: inlet, **({c.CONF_DHW_WOOD_COIL_ENABLED: True} if coil else {})}
        for tanks in c.TANK_COUPLINGS for inlet in c.PUMP_INLETS for coil in (False, True)
    },
}
TWO_TANK = {
    c.CONF_TOPOLOGY_LAYOUT: "two_tank_4way", c.CONF_TWO_ZONE_MODE: "on",
    c.CONF_MIXING_VALVE_MODE: "manual", c.CONF_WOOD_FURNACE_ENABLED: True,
    c.CONF_WOOD_TANK_TOP_ENTITY: "sensor.w", c.CONF_BUFFER_TANK_VOLUME: 300.0,
    c.CONF_DHW_ENABLED: True,
}


def installs() -> list[dict]:
    return json.loads(subprocess.run(
        [sys.executable, "tools/audit/enumerate.py", "d12-installs", "--installs"],
        capture_output=True, text=True, check=True, cwd=ROOT,
    ).stdout)


def cells():
    """``(label, config)`` for every cell of the population, in a stable order."""
    for install in installs():
        yield f"d12-installs {install['name']}", dict(install["config"])
    for layout, zones, wood, dhw, buffer, valve in itertools.product(
        REGIMES, (False, True), (False, True), DHW, BUFFER, (False, True),
    ):
        config = {c.CONF_TOPOLOGY_LAYOUT: layout, **BUFFER[buffer], **DHW[dhw]}
        if zones:
            config[c.CONF_TWO_ZONE_MODE] = "on"
        if valve:
            config[c.CONF_MIXING_VALVE_MODE] = "manual"
        if wood:
            config.update({c.CONF_WOOD_FURNACE_ENABLED: True, c.CONF_WOOD_TANK_TOP_ENTITY: "sensor.w"})
        yield f"{layout}/zones={zones}/wood={wood}/dhw={dhw}/buffer={buffer}/valve={valve}", config
    for base_label, base in (("minimal", {}), ("two tank", TWO_TANK)):
        yield base_label, dict(base)
        for toggle, keys in TOGGLES.items():
            yield f"{base_label} + {toggle}", {**base, **keys}


def classify_cell(
    config: Mapping[str, Any], *, setup: Mapping[str, Any] | None = None
) -> dict[str, Any]:
    """Mechanical two-axis tags and validity classification for one cell config.

    Axis A (``regime``) is the single resolved layout from
    ``ThermalParameters.topology_layout``. Axis B (``tags``) holds sorted
    multi-label tags derived purely from ``config``, ``ThermalParameters``, and
    ``describe_setup`` — never from label strings. ``valid`` /
    ``invalid_reasons`` capture plant/combi validity (``layout_invalid_for_plant``
    and ``combi_needs_store``); ``options_valid`` / ``options_invalid_reasons``
    additionally include ``hybrid_source.refusal`` and ``room_source.refusal``.
    """
    cfg = dict(config)
    st = setup if setup is not None else topology.describe_setup(cfg)
    p = thermal_model.ThermalParameters.from_config(cfg)
    stored_layout = cfg.get(c.CONF_TOPOLOGY_LAYOUT)
    stored_key = str(stored_layout) if stored_layout is not None else None
    catalog_valid = {item["key"]: bool(item["valid"]) for item in st["catalog"]}
    layout_valid = True if stored_key is None else catalog_valid.get(stored_key, False)
    combi_requested = bool(cfg.get(c.CONF_DHW_COMBI_TANK_ENABLED))
    combi_invalid = combi_requested and not p.combi_tank_active
    invalid_reasons = [
        *(["layout_invalid_for_plant"] if not layout_valid else []),
        *(["combi_needs_store"] if combi_invalid else []),
    ]
    hybrid_refusal = hybrid_source.refusal(cfg)
    room_refusals = room_source.refusal(cfg)
    options_reasons = [
        *invalid_reasons,
        *([hybrid_refusal] if hybrid_refusal is not None else []),
        *sorted(room_refusals.values()),
    ]
    tags = {
        "two_zone" if p.two_zone_enabled else "single_zone",
        f"buffer_{process_plant.buffer_presence(cfg, p)}",
        f"valve_{p.mixing_valve_mode}",
    }
    if mixing_valve.is_throttling(p.mixing_valve_mode):
        tags.add("throttling_valve")
    if wood_furnace_on(cfg):
        tags.add("wood_furnace")
    if p.wood_tank_configured:
        tags.add("wood_probe")
    if p.two_tank_modelled:
        tags.add("two_tank_modelled")
        if p.tank_coupling == c.TANK_COUPLING_JOINED:
            tags.add("tanks_joined")
        if p.pump_inlet == c.PUMP_INLET_JOINING_PIPE:
            tags.add("inlet_joining_pipe")
    if p.dhw_enabled:
        tags.add("dhw")
        if cfg.get(process_plant.CONF_DHW_EXCHANGER) == "jacket" and not p.combi_tank_active:
            tags.add("dhw_jacket")
    if combi_requested:
        tags.add("combi_requested")
    if p.combi_tank_active:
        tags.add("combi_active")
    if p.dhw_wood_coil_enabled:
        tags.add("dhw_wood_coil_requested")
    if p.dhw_coil_active:
        tags.add("dhw_wood_coil")
    if cfg.get(c.CONF_VVC_PUMP_ENTITY):
        tags.add("vvc_pump")
    if cfg.get(c.CONF_HYBRID_SOURCE_ENABLED):
        tags.add("hybrid_source")
    if cfg.get(c.CONF_PV_ENABLED):
        tags.add("pv")
    if cfg.get(c.CONF_HEAT_PUMP_MODE_ENTITY) and not cfg.get(c.CONF_NO_COOLING_CIRCUIT):
        tags.add("cooling")
    if any(part["id"] == "room_heat_source" for part in st["plant"]["parts"]):
        tags.add("room_heat")
    if cfg.get(c.CONF_HEAT_METER_SEES_DHW):
        tags.add("meter_sees_dhw")
    if cfg.get(c.CONF_ROOM_TEMPERATURE_ENTITIES):
        tags.add("rooms")
    if cfg.get(c.CONF_COP_ENTITY):
        tags.add("cop_sensor")
    if p.pump_max_outlet_c is not None:
        tags.add("pump_max_outlet")
    for place, emitter in (st.get("zone_emitters") or {}).items():
        if emitter:
            tags.add(f"{place}_{emitter}")
    if not layout_valid:
        tags.add("stale_stored_layout")
    if combi_invalid:
        tags.add("combi_needs_store")
    if hybrid_refusal is not None:
        tags.add("hybrid_refused")
    if room_refusals:
        tags.add("room_source_refused")
    return {
        "regime": p.topology_layout,
        "stored_layout": stored_key,
        "tags": sorted(tags),
        "valid": not invalid_reasons,
        "invalid_reasons": invalid_reasons,
        "hybrid_refusal": hybrid_refusal,
        "options_valid": not options_reasons,
        "options_invalid_reasons": options_reasons,
    }


def cell_plant(cell, base=None, **over):
    """The parameters of a ``TOGGLES`` cell on ``base``, with fields set over them."""
    p = thermal_model.ThermalParameters.from_config({**(base or {}), **TOGGLES[cell]})
    for key, value in over.items():
        assert hasattr(p, key), key
        setattr(p, key, value)
    return p


def cell_state(buffer_c, wood_c=None):
    """A 21 degC house at 0 degC outdoors with its tanks at the given temperatures."""
    return thermal_model.ThermalState(
        room_temperature=21.0, slab_temperature=24.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0,
        buffer_tank_temperature=buffer_c, dhw_temperature=buffer_c, wood_tank_temperature=wood_c, outdoor_temperature=0.0)


def main() -> int:
    out = []
    for label, config in cells():
        setup = topology.describe_setup(dict(config))
        out.append({
            "label": label,
            "config": config,
            "setup_topology": setup,
            "classification": classify_cell(config, setup=setup),
        })
    print(json.dumps(out, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
