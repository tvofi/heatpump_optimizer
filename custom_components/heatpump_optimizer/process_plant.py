"""The configured plant as parts, ports and pipes: the process view's vocabulary.

R11-OWNER-SETUP-PROCESS-VIEW, P1. ``describe_setup`` publishes this as its
``plant`` key, so the card's process view draws the hydraulic plant from one
description instead of re-deriving it. Pure over the config and the model's
own ``ThermalParameters``, free of Home Assistant imports, and holding no
prose: every caption is the card's to translate.

Every pipe implements one ``layout_edges`` edge, so the plant can never draw
a connection the model does not run. A part no edge names (the diverter, a
pump, the hybrid source) sits on a pipe of an edge that exists, or is hosted
by a part that does.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping, Sequence
from typing import Any, NamedTuple

from . import hybrid_source, pump_mode, room_source
from .const import (
    CONF_DHW_EXCHANGER,
    TANK_COUPLING_SEPARATE,
    BUFFER_STORE_MIN_VOLUME,
    COMBI_STORE_TANK_IN_TANK,
    COMBI_TANK_CUSTOM,
    COMBI_TANK_PRESETS,
    CONF_BUFFER_TANK_TEMP_ENTITY,
    CONF_COMBI_STORE,
    CONF_DHW_COMBI_TANK_TYPE,
    CONF_DHW_ENABLED,
    CONF_EXTERNAL_HEAT_ENABLED,
    CONF_HEAT_METER_SEES_DHW,
    CONF_HEAT_PUMP_MODE_ENTITY,
    CONF_NO_COOLING_CIRCUIT,
    CONF_PV_ENABLED,
    CONF_VVC_PUMP_ENTITY,
    DEFAULT_BUFFER_TANK_VOLUME,
    DEFAULT_DHW_COMBI_TANK_TYPE,
    PUMP_INLET_BUFFER_BOTTOM,
    PUMP_INLET_JOINING_PIPE,
    TOPOLOGY_TWO_TANK_4WAY,
    WATER_CP_KJ_PER_KG_K,
    WATER_KG_PER_L,
)
from .entry_config import EntryConfig
from .mixing_valve import is_throttling
from .thermal_model import ThermalParameters
from .zone_groups import is_zone_place, zone_place

#: The four buffer presences, by the predicates of ``buffer_presence``.
BUFFER_ABSENT = "absent"
BUFFER_SMALL = "small"
BUFFER_PASS_THROUGH = "pass_through"
BUFFER_STORE = "store"

_VALVES = ("mixing_valve", "slab_shunt")


class Apart(NamedTuple):
    """Whether the entries prove two waters between the pump's pair and the house's; False: one water, or not known."""

    supply: bool
    ret: bool


def waters_apart(config: Mapping[str, Any], p: ThermalParameters) -> Apart:
    """Which of the pump's two pipes holds other water than the house's (the pre-fill's and the setup check's one answer).

    A probed tank stands between both. A valve blends the supply of every circuit behind it and none beside it
    (``valve_upper_direct_slab``), and what it sends back is the loops' own return water. A volume says that a tank
    exists, not which pipe it sits in.
    """
    tank = bool(config.get(CONF_BUFFER_TANK_TEMP_ENTITY))
    return Apart(tank or (is_throttling(p.mixing_valve_mode) and not p.slab_fed_direct), tank)


def buffer_presence(config: Mapping[str, Any], p: ThermalParameters) -> str:
    """How the buffer exists on this install.

    Absent when no probe is configured and the volume is the model's
    default. The quick setup's "no buffer" writes no volume, and the options
    flow stores no default it was not given. So an unset volume and the
    default one are the same stored state (``config_flow._ABSENT_FALLBACKS``).
    A probe means a tank, which at that volume reads as small.
    """
    if p.buffer_tank_volume == DEFAULT_BUFFER_TANK_VOLUME and not config.get(CONF_BUFFER_TANK_TEMP_ENTITY):
        return BUFFER_ABSENT
    if p.buffer_tank_volume < BUFFER_STORE_MIN_VOLUME:
        return BUFFER_SMALL
    return BUFFER_STORE if p.buffer_is_store else BUFFER_PASS_THROUGH


class _Builder:
    """Accumulates parts, pipes and junctions in a stable order."""

    def __init__(self, layout: str, edges: Sequence[Sequence[str]], pump_inlet: str | None = None) -> None:
        self.layout = layout
        self.edges = [(str(src), str(dst)) for src, dst in edges]
        self.pump_inlet = pump_inlet
        self.parts: dict[str, dict[str, Any]] = {}
        self.pipes: list[dict[str, Any]] = []
        self.junctions: list[dict[str, str]] = []

    def part(self, part_id: str, kind: str, ports: Sequence[str], **fields: Any) -> None:
        self.parts[part_id] = {"id": part_id, "kind": kind, "ports": list(ports), **fields}

    def pipe(self, edge: tuple[str, str], side: str, start: str, end: str, via: Sequence[str] = (), **fields: Any) -> None:
        self.pipes.append({"edge": list(edge), "side": side, "from_port": start, "to_port": end, "via": list(via), **fields})

    def tee(self, edge: tuple[str, str], side: str, tee_id: str, first: Sequence[tuple[str, str, Sequence[str]]] = (),
            every: Sequence[tuple[str, str, Sequence[str]]] = ()) -> None:
        """A T on ``side``: its ``first`` pipes when this call creates it, its ``every`` pipes on each call."""
        new = all(j["id"] != tee_id for j in self.junctions)
        if new:
            self.junctions.append({"id": tee_id, "side": side})
        for start, end, via in (*(first if new else ()), *every):
            self.pipe(edge, side, start, end, via)


def _tank_port(b: _Builder, tank: str, side: str) -> str:
    """The port a tank's water leaves by (supply) or returns to; the 4-way draws at mid."""
    if b.parts[tank]["kind"] == "buffer" and b.parts[tank]["presence"] == BUFFER_ABSENT:
        return f"{tank}.{side}"
    if side == "return":
        return f"{tank}.bottom"
    if b.layout == TOPOLOGY_TWO_TANK_4WAY and any(dst == "mixing_valve" for src, dst in b.edges if src == tank):
        return f"{tank}.mid"
    return f"{tank}.top"


def _valve_inlet(b: _Builder, valve: str, src: str) -> str:
    """The valve port a source enters by: the 4-way takes wood on A, buffer on B."""
    if b.parts[valve].get("ways") == 4:
        return f"{valve}.a" if src == "wood_tank" else f"{valve}.b"
    return f"{valve}.a"


def _valve_return(b: _Builder, valve: str) -> str:
    return f"{valve}.c" if b.parts[valve].get("ways") == 4 else f"{valve}.b"


def _source_ports(b: _Builder, src: str) -> tuple[str, str]:
    """(supply out, return in) of the part an edge leaves."""
    if src == "heat_pump":
        return "heat_pump.out", "heat_pump.in"
    if src in _VALVES:
        return f"{src}.ab", f"{src}.ab"
    return _tank_port(b, src, "supply"), _tank_port(b, src, "return")


def _sink_ports(b: _Builder, src: str, dst: str) -> tuple[str, str]:
    """(supply in, return out) of the part an edge enters."""
    if is_zone_place(dst):
        return f"{dst}.in", f"{dst}.out"
    if dst == "dhw_tank":
        return "dhw_tank.coil_in", "dhw_tank.coil_out"
    if dst in _VALVES:
        return _valve_inlet(b, dst, src), _valve_return(b, dst)
    port = "supply" if b.parts[dst].get("presence") == BUFFER_ABSENT else "top"
    return f"{dst}.{port}", _tank_port(b, dst, "return")


def _add_sources(b: _Builder, config: Mapping[str, Any], p: ThermalParameters, places: set[str]) -> None:
    """The heat pump, its series source, the buffer and the wood tank with its boiler."""
    # The mode words that mean cooling, so the card reads the entity by the mode table's own vocabulary.
    words = {"cooling_modes": pump_mode.cooling_spellings()} if config.get(CONF_HEAT_PUMP_MODE_ENTITY) else {}
    b.part("heat_pump", "heat_pump", ("out", "in"), **words)
    if hybrid_source.configured(config):
        b.part("hybrid_source", "hybrid_source", ("in", "out"))
    presence = buffer_presence(config, p)
    if presence == BUFFER_ABSENT:
        b.part("buffer_tank", "buffer", ("supply", "return"), presence=presence)
    else:
        b.part("buffer_tank", "buffer", ("top", "mid", "bottom"), presence=presence, volume_l=p.buffer_tank_volume)
    if "wood_tank" in places:
        coil = ("coil_in", "coil_out") if ("wood_tank", "dhw_tank") in b.edges else ()
        b.part("wood_tank", "wood_tank", ("top", "mid", "bottom", "back_top", "back_bottom", *coil), volume_l=EntryConfig.from_mapping(config).wood_tank_volume)
        b.part("wood_boiler", "wood_boiler", ("out", "in"), host="wood_tank")
        b.part("pump_boiler", "pump", ("in", "out"), role="boiler_charging", host="wood_boiler")


def _add_valves(b: _Builder, places: set[str]) -> None:
    """The mixing valve (4-way on two tanks, else 3-way) and the slab shunt."""
    for valve in _VALVES:
        if valve in places:
            four_way = valve == "mixing_valve" and b.layout == TOPOLOGY_TWO_TANK_4WAY
            b.part(valve, valve, ("a", "b", "c", "ab") if four_way else ("a", "b", "ab"), ways=4 if four_way else 3)


#: The separate hot-water tank's heat exchanger, a setup-tab plumbing answer apply_topology stores
#: on any layout while hot water is a separate tank; unanswered, the first value, the typical coil.
DHW_EXCHANGERS = ("coil", "jacket")
DHW_ANSWERS: dict[str, tuple[str, ...]] = {CONF_DHW_EXCHANGER: DHW_EXCHANGERS}


def dhw_answers_refused(answers: Mapping[str, Any], config: Mapping[str, Any], dhw: bool | None) -> bool:
    """Whether ``answers`` hold a hot-water answer the tank cannot take, as a write switching
    hot water to ``dhw`` (None: unchanged) leaves it: a jacket or a coil is only a separate tank's."""
    if not DHW_ANSWERS.keys() & answers.keys():
        return False
    p = ThermalParameters.from_config(config if dhw is None else {**config, CONF_DHW_ENABLED: dhw})
    return not p.dhw_enabled or p.one_store


def _combi_type(config: Mapping[str, Any]) -> str:
    """The combi store's exchanger type; tank_in_tank from combi_store, else the stored type or default."""
    if config.get(CONF_COMBI_STORE) == COMBI_STORE_TANK_IN_TANK:
        return COMBI_STORE_TANK_IN_TANK
    value = config.get(CONF_DHW_COMBI_TANK_TYPE, DEFAULT_DHW_COMBI_TANK_TYPE)
    return value if value in COMBI_TANK_PRESETS or value == COMBI_TANK_CUSTOM else DEFAULT_DHW_COMBI_TANK_TYPE


def _add_dhw(b: _Builder, config: Mapping[str, Any], p: ThermalParameters) -> None:
    """The hot water tank, and the diverter a separate one is charged through."""
    separate = not p.one_store
    answered = separate and config.get(CONF_DHW_EXCHANGER) in DHW_EXCHANGERS
    has_vvc = bool(config.get(CONF_VVC_PUMP_ENTITY))
    recirc = ("recirc_in",) if has_vvc else ()
    if separate:
        b.part("diverter", "diverter", ("ab", "a", "b"))
    b.part(
        "dhw_tank", "dhw_tank", ("coil_in", "coil_out", "cold_in", "hot_out", *recirc),
        variant="separate" if separate else _combi_type(config),
        # apply_topology's stored answer; unanswered, the typical coil, and says so.
        exchanger=(config[CONF_DHW_EXCHANGER] if answered else DHW_EXCHANGERS[0]) if separate else None,
        typical=separate and not answered,
        wood_coil=p.dhw_coil_active,
        volume_l=p.dhw_tank_volume,
    )
    if has_vvc:
        b.part("pump_dhw", "pump", ("in", "out"), role="dhw_circulation", host="dhw_tank")


def _drawn_zones(b: _Builder) -> list[str]:
    return list(dict.fromkeys(dst for _, dst in b.edges if is_zone_place(dst)))


def _room_host(b: _Builder, zone: str) -> str:
    """The zone a room's own heat source is drawn in: the one every source
    names, by its group or as the lower floor, which is the second zone; else the first."""
    zones = _drawn_zones(b)
    if zone_place(zone) in zones:
        return zone_place(zone)
    return zones[1] if zone == "lower" and len(zones) > 1 else (zones or ["upper_zone"])[0]


def _add_hosted(b: _Builder, config: Mapping[str, Any], places: set[str]) -> None:
    """Parts drawn at a host, with no pipe of their own."""
    rooms = room_source.specs(config)
    if rooms or (config.get(CONF_EXTERNAL_HEAT_ENABLED) and "wood_tank" not in places):
        named = {spec.zone for spec in rooms}
        b.part("room_heat_source", "room_heat_source", (), host=_room_host(b, named.pop() if len(named) == 1 else ""))
    if config.get(CONF_PV_ENABLED):
        b.part("pv", "pv", (), host="heat_pump")
    if config.get(CONF_HEAT_PUMP_MODE_ENTITY) and not config.get(CONF_NO_COOLING_CIRCUIT):
        b.part("cooling", "cooling", (), host="heat_pump")


def _add_parts(b: _Builder, config: Mapping[str, Any], p: ThermalParameters, zone_emitters: Mapping[str, str | None]) -> None:
    places = {place for edge in b.edges for place in edge}
    _add_sources(b, config, p, places)
    _add_valves(b, places)
    if "dhw_tank" in places:
        _add_dhw(b, config, p)
    for zone in _drawn_zones(b):
        b.part(zone, "zone", ("in", "out"), emitter=zone_emitters.get(zone))
    b.part("pump_space", "pump", ("in", "out"), role="space_circulation")
    _add_hosted(b, config, places)


def _add_parallel_zone(b: _Builder, edge: tuple[str, str], ports: tuple[str, str, str, str], via: list[str]) -> None:
    """Parallel zones: one T splits the feeder's supply, one T joins the returns."""
    src = edge[0]
    out_port, return_in, in_port, return_out = ports
    supply_tee, return_tee = f"j_supply_{src}", f"j_return_{src}"
    b.tee(edge, "supply", supply_tee, first=[(out_port, supply_tee, via)], every=[(supply_tee, in_port, ())])
    b.tee(edge, "return", return_tee, first=[] if src in _VALVES else [(return_tee, return_in, ())],
          every=[(return_out, return_tee, ())])


def _add_return(b: _Builder, edge: tuple[str, str], ports: tuple[str, str, str, str], leg: dict[str, str]) -> None:
    """An edge's return; returns bypass a valve through its one return T."""
    src, dst = edge
    _out_port, return_in, _in_port, return_out = ports
    if src in _VALVES:
        b.tee(edge, "return", f"j_return_{src}", every=[(return_out, f"j_return_{src}", ())])
    elif dst in _VALVES:
        # The valve's zones return to one T, which feeds the valve's return
        # port and every source tank's bottom.
        tee = f"j_return_{dst}"
        b.tee(edge, "return", tee, first=[(tee, return_out, ())], every=[(tee, return_in, ())])
    else:
        b.pipe(edge, "return", return_out, return_in, **leg)


def _diverter_leg(dst: str, via: Sequence[str]) -> dict[str, str]:
    """The diverter leg tag (``b`` for hot water, ``a`` for space) when ``via`` crosses the diverter."""
    return {"leg": "b" if dst == "dhw_tank" else "a"} if "diverter" in via else {}


#: The pipes of ``two_tank_4way`` by the edge each implements, as ``(side, from, to)``: those both pump
#: inlets share, then each inlet's own. ``hp_tee`` is where hot water's return meets the heat pump's
#: (``_two_tank_names``); a pipe from a T to itself is none.
_TWO_TANK_PIPES: dict[tuple[str, str], list[tuple[str, str, str]]] = {
    ("heat_pump", "buffer_tank"): [("supply", "heat_pump.out", "j_buf_mid")],
    ("buffer_tank", "mixing_valve"): [("supply", "buffer_out", "j_buf_mid"), ("supply", "j_buf_mid", "mixing_valve.b")],
    ("wood_tank", "mixing_valve"): [("supply", "wood_tank.mid", "mixing_valve.a")],
    ("heat_pump", "dhw_tank"): [("supply", "heat_pump.out", "dhw_tank.coil_in"), ("return", "dhw_tank.coil_out", "hp_tee")],
    ("buffer_tank", "dhw_tank"): [
        ("supply", "j_buf_mid", "dhw_tank.coil_in"), ("return", "dhw_tank.coil_out", "j_return_mixing_valve")],
}
_PUMP_INLET_PIPES: dict[str, dict[tuple[str, str], list[tuple[str, str, str]]]] = {
    PUMP_INLET_BUFFER_BOTTOM: {
        ("heat_pump", "buffer_tank"): [("return", "hp_tee", "heat_pump.in"), ("return", "j_buf_bot", "hp_tee")],
        ("buffer_tank", "mixing_valve"): [
            ("return", "j_return_mixing_valve", "j_buf_bot"), ("return", "j_buf_bot", "buffer_in"),
            ("return", "j_return_mixing_valve", "mixing_valve.c")],
        ("wood_tank", "mixing_valve"): [("return", "j_return_mixing_valve", "wood_tank.bottom")],
    },
    PUMP_INLET_JOINING_PIPE: {
        ("heat_pump", "buffer_tank"): [("return", "j_inlet", "heat_pump.in"), ("return", "j_inlet", "j_bottom_buf")],
        ("buffer_tank", "mixing_valve"): [
            ("return", "j_return_mixing_valve", "hp_tee"), ("return", "hp_tee", "j_inlet"),
            ("return", "j_bottom_buf", "buffer_in"), ("return", "j_bottom_buf", "j_c"), ("return", "j_c", "mixing_valve.c")],
        ("wood_tank", "mixing_valve"): [("return", "j_c", "wood_tank.bottom")],
    },
}


def _two_tank_names(b: _Builder, inlet: str) -> dict[str, str]:
    """The table's named places: the buffer's own ports, and the T hot water returns to where it has its own charge."""
    tees = {PUMP_INLET_BUFFER_BOTTOM: ("j_hp_return", "j_buf_bot"), PUMP_INLET_JOINING_PIPE: ("j_ret_hp", "j_inlet")}[inlet]
    return {
        "hp_tee": tees[0] if ("heat_pump", "dhw_tank") in b.edges else tees[1],
        "buffer_out": _tank_port(b, "buffer_tank", "supply"), "buffer_in": _tank_port(b, "buffer_tank", "return"),
    }


def _add_two_tank_edge(b: _Builder, edge: tuple[str, str], hp_via: list[str]) -> bool:
    """Emit the table's pipes for a ``two_tank_4way`` edge (D-2 Option B); False where it holds none."""
    if b.layout != TOPOLOGY_TWO_TANK_4WAY or edge not in _TWO_TANK_PIPES:
        return False
    inlet = b.pump_inlet or PUMP_INLET_BUFFER_BOTTOM
    names = _two_tank_names(b, inlet)
    leg = _diverter_leg(edge[1], hp_via)
    for side, first, second in (*_TWO_TANK_PIPES[edge], *_PUMP_INLET_PIPES[inlet].get(edge, ())):
        start, end = names.get(first, first), names.get(second, second)
        if start == end:
            continue
        for tee in (start, end):
            if tee.startswith("j_"):
                b.tee(edge, side, tee)
        b.pipe(edge, side, start, end, hp_via if start == "heat_pump.out" else (),
               **(leg if start in ("heat_pump.out", "dhw_tank.coil_out") else {}))
    return True


def _add_pipes(b: _Builder) -> None:
    fed = Counter(src for src, dst in b.edges if is_zone_place(dst))
    first_zone_edge = next((edge for edge in b.edges if is_zone_place(edge[1])), None)
    for edge in b.edges:
        src, dst = edge
        if edge == ("wood_tank", "dhw_tank"):
            # The potable preheat coil: mains water through the wood tank's
            # coil into the hot water tank's cold inlet. One way, no return.
            b.pipe(edge, "potable", "wood_tank.coil_out", "dhw_tank.cold_in")
            continue
        via: list[str] = [part for part in ("hybrid_source", "diverter") if src == "heat_pump" and part in b.parts]
        if _add_two_tank_edge(b, edge, via):
            continue
        if edge == first_zone_edge:
            via.append("pump_space")
        leg = _diverter_leg(dst, via)
        # (supply out, return in) of the source, (supply in, return out) of the sink.
        ports = (*_source_ports(b, src), *_sink_ports(b, src, dst))
        if is_zone_place(dst) and fed[src] > 1:
            _add_parallel_zone(b, edge, ports, via)
            continue
        b.pipe(edge, "supply", ports[0], ports[2], via, **leg)
        _add_return(b, edge, ports, leg)


def describe_plant(
    config: Mapping[str, Any],
    p: ThermalParameters,
    edges: Sequence[Sequence[str]],
    zone_emitters: Mapping[str, str | None],
) -> dict[str, Any]:
    """The plant the process view draws, from the layout's drawn ``edges``."""
    b = _Builder(p.topology_layout, edges, p.pump_inlet)
    _add_parts(b, config, p, zone_emitters)
    _add_pipes(b)
    plant: dict[str, Any] = {
        "parts": list(b.parts.values()),
        "pipes": b.pipes,
        "junctions": b.junctions,
        "rooms": list(EntryConfig.from_mapping(config).room_temperature_entities),
        # The heat meter's leg: the common heat-pump supply when it sees hot
        # water, else the space (A) leg. Read from the key, never stored again.
        "meter_leg": "common" if config.get(CONF_HEAT_METER_SEES_DHW) else "a",
        "estimate": {
            "max_electrical_power_kw": p.max_electrical_power,
            "cop_nominal": p.cop_nominal_floored,
            "emitter_design_delta_t_k": p.emitter_design_delta_t_floored,
            "radiator_power_fraction": p.radiator_power_fraction,
            "water_cp_kj_per_kg_k": WATER_CP_KJ_PER_KG_K,
            "water_kg_per_l": WATER_KG_PER_L,
        },
        "templates": {},
    }
    if p.topology_layout == TOPOLOGY_TWO_TANK_4WAY:
        # The stored plumbing answers (R11-OWNER-TWO-TANK-COUPLING-COP): a
        # missing answer reads as separate tanks, and says it is typical.
        coupling: dict[str, Any] = {
            "tanks": p.tank_coupling or TANK_COUPLING_SEPARATE, "typical": p.tank_coupling is None}
        if p.pump_inlet is not None:
            coupling["inlet"] = p.pump_inlet
        # The other inlet's pipes, so the card can draw that answer before it is saved.
        other = _Builder(b.layout, edges, next(inlet for inlet in _PUMP_INLET_PIPES if inlet != (p.pump_inlet or PUMP_INLET_BUFFER_BOTTOM)))
        other.parts = b.parts
        _add_pipes(other)
        plant["other_inlet"] = {"pipes": other.pipes, "junctions": other.junctions}
        plant["templates"]["coupling"] = coupling
    return plant
