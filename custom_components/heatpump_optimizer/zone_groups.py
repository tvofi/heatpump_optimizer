"""The zone groups: how many heated zones a house has, and what each one is.

A ``ZoneGroupSpec`` is one thermal zone: the rooms it holds, its masses, its
shares of the house's loss, heat, sun and floor, and its own sensor and comfort
band. ``CONF_ZONE_GROUPS`` stores a list of them, whose order is the zones'
index in every matrix, and ``validate_zone_groups_payload`` reads that list. A
house that stores none is one zone, or the upper and lower floor, and
``legacy_zone_groups`` states it in the same shape.

Pure: no Home Assistant import and no state.
"""
from __future__ import annotations

import math
import re
from collections.abc import Collection, Mapping, Sequence
from dataclasses import asdict, dataclass, fields, replace
from functools import lru_cache, reduce
from itertools import combinations
from operator import add
from typing import TYPE_CHECKING, Any, Literal

import numpy as np

from .const import NIGHT_MIN_OFFSET_MAX, TOPOLOGY_VALVE_UPPER_DIRECT_SLAB, finite_float, topology_layout_valid
from .emitters import Floors, Slab, floor_slabs, heat_shares, with_upper_slab

if TYPE_CHECKING:
    from .thermal_model import ThermalModel, ThermalParameters, ThermalState

#: The most groups, and the most rooms over all of them. ``rooms.ROOMS_MAX``'s
#: value, held equal by a test: ``rooms`` imports the payload contract, which
#: the store must not reach through this module.
ZONE_GROUPS_MAX = 32

_GROUP_ID = re.compile(r"[a-z0-9][a-z0-9_-]{0,31}")
_ENTITY_ID = re.compile(r"[a-z0-9_]+\.[a-z0-9_]+")

_POSITIVE = ("thermal_mass_kwh_per_k", "area_share")
_NOT_NEGATIVE = (
    "ua_share", "emitter_share", "solar_share", "exposure_factor", "slab_mass_kwh_per_k", "slab_transfer_kw_per_k",
)
_COMFORT = ("comfort_day_c", "comfort_night_c", "comfort_min_c", "comfort_max_c")
#: What a ``from_house`` group never stores: the house's, read anew (``in_plant``, ``in_house``, ``zone_solver.with_house_band``).
_HOUSES_OWN = (
    "thermal_mass_kwh_per_k", "slab_mass_kwh_per_k", "slab_transfer_kw_per_k", "adjacency", "bypasses_valve",
    "comfort_min_c", "comfort_max_c",
)


def is_valid_group_id(value: object) -> bool:
    """Whether ``value`` is a group id: a lowercase slug of at most 32 characters."""
    return isinstance(value, str) and _GROUP_ID.fullmatch(value) is not None


def zone_place(group_id: str) -> str:
    return f"zone_{group_id}"


def is_zone_place(place: str) -> bool:
    """Whether the setup diagram's ``place`` is a heated zone: a floor, or a group."""
    return place in ("upper_zone", "lower_zone") or place.startswith("zone_")


@dataclass(frozen=True, slots=True)
class ZoneActuationSlot:
    """What drives one group's heat: kept as stored, and acted on by nothing yet. ``min_flow_share`` is 0 to 1.

    It lives in the entry's options alone, never in a ``.storage`` record.
    """

    climate_entities: tuple[str, ...] = ()
    valve_entities: tuple[str, ...] = ()
    control_mode: Literal["monitor", "valve", "climate"] = "monitor"
    min_flow_share: float = 0.0


@dataclass(frozen=True, slots=True)
class ZoneGroupSpec:
    """One thermal zone. ``group_id`` is its identity; ``label`` is free text and may change.

    ``rooms`` are of ``CONF_ROOM_TEMPERATURE_ENTITIES``. Every share is a weight,
    and ``exposure_factor`` is of the wind and rain the house stands in. The slab
    fields are above 0 for a slab and 0 without one. A circuit that
    ``bypasses_valve`` drinks raw tank water; the entry's plumbing layout says which
    do whenever it is read (``in_plant``), whatever was stored. A comfort temperature of ``None`` is
    the house's own. ``adjacency`` is ``(peer group id, kW/K)``. ``from_house``:
    ``_HOUSES_OWN`` are the house's and never stored, as in every group the zone editor saves.
    """

    group_id: str
    label: str
    rooms: tuple[str, ...] = ()
    thermal_mass_kwh_per_k: float = 2.0
    ua_share: float = 1.0
    emitter_share: float = 1.0
    emitter_kind: Literal["direct", "slab"] = "direct"
    slab_mass_kwh_per_k: float = 0.0
    slab_transfer_kw_per_k: float = 0.0
    bypasses_valve: bool = False
    solar_share: float = 1.0
    area_share: float = 1.0
    exposure_factor: float = 1.0
    sensor_entity: str | None = None
    comfort_day_c: float | None = None
    comfort_night_c: float | None = None
    comfort_min_c: float | None = None
    comfort_max_c: float | None = None
    adjacency: tuple[tuple[str, float], ...] = ()
    actuation_slot: ZoneActuationSlot | None = None
    from_house: bool = False


def bare_valved(group: ZoneGroupSpec) -> bool:
    """Whether a person chose this group's valves for control, and nothing else closes them: one room with a sensor, no thermostat in it."""
    slot = group.actuation_slot
    return (slot is not None and slot.control_mode == "valve" and bool(slot.valve_entities) and not slot.climate_entities
            and len(group.rooms) == 1 and not group.rooms[0].startswith("climate."))


#: Every key a stored group, and its actuation slot, may hold.
_KEYS = frozenset(one.name for spec in (ZoneGroupSpec, ZoneActuationSlot) for one in fields(spec))


def _number(item: Mapping[str, Any], key: str) -> float:
    value = item[key]
    number = None if isinstance(value, str) else finite_float(value)
    if number is None:
        raise ValueError(f"{key} is not a finite number")
    return number


def _entity(value: Any, key: str) -> str:
    if not isinstance(value, str) or _ENTITY_ID.fullmatch(value) is None:
        raise ValueError(f"{key} holds something other than an entity id")
    return value


def _entity_list(value: Any, key: str) -> tuple[str, ...]:
    if not isinstance(value, (list, tuple)):
        raise ValueError(f"{key} is not a list")
    return tuple(_entity(entity, key) for entity in value)


def _one_of(value: Any, key: str, allowed: tuple[str, ...]) -> Any:
    if value not in allowed:
        raise ValueError(f"{key} is none of {', '.join(allowed)}")
    return value


def _read_actuation_slot(value: Any) -> ZoneActuationSlot:
    if not isinstance(value, Mapping):
        raise ValueError("actuation_slot is not a mapping")
    read: dict[str, Any] = {
        key: _entity_list(value[key], key) for key in ("climate_entities", "valve_entities") if key in value
    }
    if "control_mode" in value:
        read["control_mode"] = _one_of(value["control_mode"], "control_mode", ("monitor", "valve", "climate"))
    if "min_flow_share" in value:
        read["min_flow_share"] = _number(value, "min_flow_share")
        if not 0.0 <= read["min_flow_share"] <= 1.0:
            raise ValueError("min_flow_share is outside 0 to 1")
    return ZoneActuationSlot(**read)


def _adjacency(value: Any) -> tuple[tuple[str, float], ...]:
    if not isinstance(value, (list, tuple)):
        raise ValueError("adjacency is not a list")
    pairs = []
    for pair in value:
        if not isinstance(pair, (list, tuple)) or len(pair) != 2 or not is_valid_group_id(pair[0]):
            raise ValueError("adjacency holds something other than a (group id, kW/K) pair")
        pairs.append((pair[0], _number({"adjacency": pair[1]}, "adjacency")))
    return tuple(pairs)


def _read_numbers(item: Mapping[str, Any]) -> dict[str, float]:
    read = {key: _number(item, key) for key in (*_POSITIVE, *_NOT_NEGATIVE) if key in item}
    read.update({key: _number(item, key) for key in _COMFORT if item.get(key) is not None})
    for key in _POSITIVE:
        if key in read and read[key] <= 0.0:
            raise ValueError(f"{key} is not above 0")
    for key in _NOT_NEGATIVE:
        if key in read and read[key] < 0.0:
            raise ValueError(f"{key} is below 0")
    return read


def _read_group(item: Mapping[str, Any]) -> ZoneGroupSpec:
    """One stored group's fields, each parsed alone; an absent one is its default."""
    if not is_valid_group_id(item.get("group_id")):
        raise ValueError("group_id is not a lowercase slug of at most 32 characters")
    if not isinstance(item.get("label"), str):
        raise ValueError("label is not text")
    read: dict[str, Any] = {"group_id": item["group_id"], "label": item["label"], **_read_numbers(item)}
    if "rooms" in item:
        read["rooms"] = _entity_list(item["rooms"], "rooms")
    if "emitter_kind" in item:
        read["emitter_kind"] = _one_of(item["emitter_kind"], "emitter_kind", ("direct", "slab"))
    for key in ("bypasses_valve", "from_house"):
        if key in item:
            if not isinstance(item[key], bool):
                raise ValueError(f"{key} is not a flag")
            read[key] = item[key]
    if item.get("sensor_entity") is not None:
        read["sensor_entity"] = _entity(item["sensor_entity"], "sensor_entity")
    if "adjacency" in item:
        read["adjacency"] = _adjacency(item["adjacency"])
    if item.get("actuation_slot") is not None:
        read["actuation_slot"] = _read_actuation_slot(item["actuation_slot"])
    return ZoneGroupSpec(**read)


def _check_group(group: ZoneGroupSpec) -> None:
    slab = group.emitter_kind == "slab"
    for key, value in (
        ("slab_mass_kwh_per_k", group.slab_mass_kwh_per_k), ("slab_transfer_kw_per_k", group.slab_transfer_kw_per_k),
    ):
        if not group.from_house and (value > 0.0) is not slab:
            raise ValueError(f"{key} is above 0 for a slab emitter and 0 for a direct one")
    # The night may go as far under the minimum as the house's form lets it; the solve holds it to the allowance in force.
    night_low = None if group.comfort_min_c is None else group.comfort_min_c - NIGHT_MIN_OFFSET_MAX
    band = [c for c in (night_low, group.comfort_night_c, group.comfort_max_c) if c is not None]
    day = [c for c in (group.comfort_min_c, group.comfort_day_c, group.comfort_max_c) if c is not None]
    if band != sorted(band) or day != sorted(day):
        raise ValueError("the comfort temperatures are outside comfort_min_c to comfort_max_c")


def _stored(value: Any) -> Any:
    if isinstance(value, (list, tuple)):
        return [_stored(entry) for entry in value]
    if isinstance(value, dict):
        return {key: _stored(entry) for key, entry in value.items() if entry is not None}
    return value


def serialize_zone_groups(groups: Sequence[ZoneGroupSpec]) -> list[dict[str, Any]]:
    """``groups`` as ``CONF_ZONE_GROUPS`` stores them, which ``deserialize_zone_groups`` reads
    back equal, but for what a ``from_house`` group leaves to the house."""
    return [
        {key: value for key, value in _stored(asdict(group)).items() if not (group.from_house and key in _HOUSES_OWN)}
        for group in groups]


def _lost_keys(stored: Mapping[str, Any], back: Mapping[str, Any]) -> list[str]:
    """The keys of ``stored`` that ``back``, its own parse written out again, does not hold alike."""
    lost = []
    for key, value in stored.items():
        kept = back.get(key)
        if isinstance(value, Mapping) and isinstance(kept, Mapping):
            lost += [f"{key}.{inner}" for inner in _lost_keys(value, kept)]
        elif _stored(value) != kept or key not in _KEYS:
            lost.append(str(key))
    return lost


def build_inter_zone_matrix(groups: Sequence[ZoneGroupSpec]) -> np.ndarray:
    """The conductance between every two groups, kW/K: symmetric, zero on the diagonal.

    A pair both groups declare is the mean of the two; one that a single group
    declares is that figure; one that neither does is 0. An unknown peer, a
    group beside itself, a peer named twice and a conductance that is negative
    or not finite raise ``ValueError``.
    """
    index = {group.group_id: i for i, group in enumerate(groups)}
    declared: dict[tuple[int, int], float] = {}
    for i, group in enumerate(groups):
        for peer, conductance in group.adjacency:
            if peer not in index:
                raise ValueError(f"adjacency of {group.group_id} names the unknown group {peer}")
            pair = (i, index[peer])
            if pair[0] == pair[1]:
                raise ValueError(f"adjacency of {group.group_id} names the group itself")
            if pair in declared:
                raise ValueError(f"adjacency of {group.group_id} names {peer} twice")
            if not math.isfinite(conductance) or conductance < 0.0:
                raise ValueError(f"adjacency of {group.group_id} to {peer} is not a conductance")
            declared[pair] = conductance
    matrix = np.zeros((len(groups), len(groups)), dtype=np.float64)
    for (i, j), conductance in declared.items():
        matrix[i, j] = 0.5 * conductance + 0.5 * declared.get((j, i), conductance)
        matrix[j, i] = matrix[i, j]
    return matrix


def _check_house(groups: Sequence[ZoneGroupSpec]) -> None:
    """The rules between groups: one id, one place per room, shares of something."""
    if len({group.group_id for group in groups}) != len(groups):
        raise ValueError("two groups share a group_id")
    if len({group.from_house for group in groups}) > 1:
        raise ValueError("some groups split the house's own masses and some state theirs")
    rooms = [room for group in groups for room in group.rooms]
    if len(set(rooms)) != len(rooms):
        raise ValueError("a room is in two groups, or in one twice")
    if len(rooms) > ZONE_GROUPS_MAX:
        raise ValueError(f"more than {ZONE_GROUPS_MAX} rooms")
    for key, total in (
        ("ua_share", sum(group.ua_share for group in groups)),
        ("emitter_share", sum(group.emitter_share for group in groups)),
        ("solar_share", sum(group.solar_share for group in groups)),
        ("area_share", sum(group.area_share for group in groups)),
    ):
        if not 0.0 < total < math.inf:
            raise ValueError(f"the groups' {key} do not add up to a share of anything")
    build_inter_zone_matrix(groups)


def deserialize_zone_groups(payload: Any) -> tuple[ZoneGroupSpec, ...]:
    """The groups ``payload`` stores, in its order, or ``ValueError`` naming what it cannot hold.

    Whole or not at all, and lossless: a key this version does not know is
    refused rather than dropped, so writing the groups back never loses one.
    """
    if not isinstance(payload, (list, tuple)) or not 1 <= len(payload) <= ZONE_GROUPS_MAX:
        raise ValueError(f"zone groups are not a list of 1 to {ZONE_GROUPS_MAX}")
    groups = []
    for number, item in enumerate(payload, 1):
        if not isinstance(item, Mapping):
            raise ValueError(f"zone group {number} is not a mapping")
        try:
            group = _read_group(item)
            _check_group(group)
        except ValueError as err:
            raise ValueError(f"zone group {number}: {err}") from err
        groups.append(group)
    for item, back in zip(payload, serialize_zone_groups(groups)):
        if lost := _lost_keys(item, back):
            raise ValueError(f"zone group {back['group_id']}: unknown {', '.join(lost)}")
    _check_house(groups)
    return tuple(groups)


def validate_zone_groups_payload(
    payload: Any, *, wood_tank: bool = False, room_entities: Collection[str] | None = None,
) -> tuple[ZoneGroupSpec, ...]:
    """The groups ``payload`` stores, held to the plant a caller names; ``ValueError`` where they do not fit.

    A save names its plant: ``wood_tank``, whose two-tank layout has no circuit
    around the valve, and the configured room thermometers. A load names
    none, so an edit to the plant never drops the groups stored beside it.
    """
    groups = deserialize_zone_groups(payload)
    if wood_tank and any(group.bypasses_valve for group in groups):
        raise ValueError("a group bypasses the mixing valve in a plant with a wood tank")
    if room_entities is not None:
        unknown = [room for group in groups for room in group.rooms if room not in room_entities]
        if unknown:
            raise ValueError(f"not a configured room thermometer: {', '.join(unknown)}")
    return groups


def in_plant(
    groups: Sequence[ZoneGroupSpec], layout: str | None, *, throttling: bool, wood_tank: bool,
) -> tuple[ZoneGroupSpec, ...]:
    """``groups`` with ``bypasses_valve`` as the plant has it now: every slab where
    the stored ``layout`` feeds it direct and the plant can run that, else none.

    Never as the save had it: a layout, valve or wood tank changed since then
    would leave the plan on the old plumbing.
    """
    direct = layout == TOPOLOGY_VALVE_UPPER_DIRECT_SLAB and topology_layout_valid(
        layout, two_zone=len(groups) > 1, throttling=throttling, wood_probe=wood_tank)
    return tuple(replace(group, bypasses_valve=direct and group.emitter_kind == "slab") for group in groups)


def in_house(groups: tuple[ZoneGroupSpec, ...], p: ThermalParameters) -> tuple[ZoneGroupSpec, ...]:
    """``from_house`` groups with the figures ``p`` has now: its air mass and slab by
    floor area, and its one inter-zone conductance over the pairs of zones by the
    product of their areas, so two zones get exactly the two-floor model's.

    Read once ``p`` has floored its own figures. Groups that state theirs are
    returned as they are.
    """
    if not all(group.from_house for group in groups):
        return groups
    air = p.upper_floor_thermal_mass + p.lower_floor_thermal_mass if p.two_zone_enabled else p.room_thermal_mass
    area = sum(group.area_share for group in groups)
    slab_area = sum(group.area_share for group in groups if group.emitter_kind == "slab")
    pairs = {(a.group_id, b.group_id): a.area_share * b.area_share for a, b in combinations(groups, 2)}
    total = sum(pairs.values())

    slabs = tuple(filter(None, floor_slabs(p)))
    w_mass, w_xfer = (sum(one.mass for one in slabs) / slab_area, sum(one.transfer for one in slabs) / slab_area) if slab_area else (0.0, 0.0)
    return tuple(replace(
        group, thermal_mass_kwh_per_k=air * group.area_share / area,
        slab_mass_kwh_per_k=w_mass * group.area_share * (group.emitter_kind == "slab"),
        slab_transfer_kw_per_k=w_xfer * group.area_share * (group.emitter_kind == "slab"),
        adjacency=tuple((b, p.inter_zone_transfer * weight / total) for (a, b), weight in pairs.items() if a == group.group_id),
    ) for group in groups)


def legacy_zone_groups(p: ThermalParameters) -> tuple[ZoneGroupSpec, ...]:
    """The zones of a house that stores no groups: its single zone, or its two floors.

    Every figure is the parameter itself, unclamped and not normalised (except
    ``slab_transfer_kw_per_k``, which uses ``slab_heat_transfer_floored``), so
    nothing is lost: a loss coefficient is its own weight, in kW/K. The learned
    corrections are not here; they apply to these as to configured groups.
    """
    slabs = floor_slabs(p)
    if not p.two_zone_enabled:
        return (ZoneGroupSpec(
            group_id="house", label="house", thermal_mass_kwh_per_k=p.room_thermal_mass,
            ua_share=p.heat_loss_coefficient, **_emitter_fields(slabs[0]),
        ),)
    above, below = heat_shares(p)
    upper = ZoneGroupSpec(
        group_id="upper", label="upper", thermal_mass_kwh_per_k=p.upper_floor_thermal_mass,
        ua_share=p.upper_floor_heat_loss, emitter_share=above, **_emitter_fields(slabs[0], p.slab_fed_direct),
        solar_share=p.solar_upper_fraction, area_share=p.upper_floor_area_ratio,
        adjacency=(("lower", p.inter_zone_transfer),),
    )
    lower = ZoneGroupSpec(
        group_id="lower", label="lower", thermal_mass_kwh_per_k=p.lower_floor_thermal_mass,
        ua_share=p.lower_floor_heat_loss, emitter_share=below, **_emitter_fields(slabs[1], p.slab_fed_direct),
        solar_share=1.0 - p.solar_upper_fraction,
        area_share=1.0 - p.upper_floor_area_ratio,
        exposure_factor=0.5,  # partly underground: half the wind and rain
    )
    return upper, lower


def _emitter_fields(slab: Slab | None, fed_direct: bool = False) -> dict[str, Any]:
    """A group's emitter fields: its slab, fed around the valve where the layout does so, or radiators' none."""
    return {} if slab is None else {
        "emitter_kind": "slab", "slab_mass_kwh_per_k": slab.mass, "slab_transfer_kw_per_k": slab.transfer, "bypasses_valve": fed_direct}


@dataclass(frozen=True, slots=True, eq=False)
class ZoneArrays:
    """A house's groups as the arrays the zone physics runs on, in the groups' order.

    Every share is its part of the sum over the groups. A direct emitter's slab
    mass and transfer are 0. Masses are kWh/K, ``k_slab`` is kW/K from slab to air,
    and ``conductance`` is ``[K, K]`` kW/K from group to group. ``exposures`` are the distinct exposures to wind and rain and
    ``exposed`` each group's place among them. ``c_node`` is the mass each group's emitter heats and
    ``heated`` its place among the house's nodes: every group's air, then the slabs. Read-only: :func:`zone_arrays`
    hands one record to every caller of the same groups.
    """

    c_air: np.ndarray
    c_slab: np.ndarray
    k_slab: np.ndarray
    is_slab: np.ndarray
    bypasses_valve: np.ndarray
    ua_share: np.ndarray
    emitter_share: np.ndarray
    solar_share: np.ndarray
    area_share: np.ndarray
    exposures: tuple[float, ...]
    exposed: np.ndarray
    conductance: np.ndarray
    c_node: np.ndarray
    heated: np.ndarray


@lru_cache(maxsize=8)
def zone_arrays(groups: tuple[ZoneGroupSpec, ...]) -> ZoneArrays:
    """``groups`` as arrays, built once per configuration: a solve asks at every step."""

    def column(values: list[Any]) -> np.ndarray:
        array = np.array(values)
        array.setflags(write=False)
        return array

    def share(weights: list[float]) -> np.ndarray:
        total = sum(weights)
        return column([weight / total for weight in weights] if total > 0.0 else [0.0 for _ in weights])

    slabs = np.array([group.emitter_kind == "slab" for group in groups])
    exposures = tuple(sorted({group.exposure_factor for group in groups}))
    conductance = build_inter_zone_matrix(groups)
    conductance.setflags(write=False)
    return ZoneArrays(
        c_air=column([group.thermal_mass_kwh_per_k for group in groups]),
        c_slab=column([group.slab_mass_kwh_per_k for group in groups]),
        k_slab=column([group.slab_transfer_kw_per_k for group in groups]),
        is_slab=column(slabs.tolist()),
        bypasses_valve=column([group.bypasses_valve for group in groups]),
        ua_share=share([group.ua_share for group in groups]),
        emitter_share=share([group.emitter_share for group in groups]),
        solar_share=share([group.solar_share for group in groups]),
        area_share=share([group.area_share for group in groups]),
        exposures=exposures, exposed=column([exposures.index(group.exposure_factor) for group in groups]), conductance=conductance,
        c_node=column([group.slab_mass_kwh_per_k if slab else group.thermal_mass_kwh_per_k for group, slab in zip(groups, slabs)]),
        heated=column(np.where(slabs, len(groups) - 1 + np.cumsum(slabs), np.arange(len(groups))).tolist()),
    )


def sum_circuits(values: np.ndarray) -> Any:
    """``values``, ``[K, ...]``, summed over the groups, strictly in their order.

    ``np.sum`` pairs its terms by the array's memory layout, so one row would
    sum to another float alone than inside a batch.
    """
    return values[0] + values[1] if len(values) == 2 else reduce(add, values)


def sum_groups(values: np.ndarray) -> Any:
    """:func:`sum_circuits` of ``values`` whose groups are the last axis."""
    return reduce(add, [values[..., k] for k in range(values.shape[-1])])


def zone_loss(model: ThermalModel, wind_speeds: Sequence[float], precipitation: Sequence[float]) -> np.ndarray:
    """Each group's weather-adjusted loss coefficient, ``[n, K]`` kW/K, over ``n`` steps.

    The weather factor is ``effective_heat_loss_coefficient`` of 1 kW/K, taken
    once per step for each exposure the groups have.
    """
    p = model.params
    zones = zone_arrays(p.zones)
    if len(wind_speeds) == 0:
        return np.empty((0, len(zones.c_air)))
    factor = np.array([
        [model.effective_heat_loss_coefficient(1.0, wind * e, rain * e) for e in zones.exposures]
        for wind, rain in zip(wind_speeds, precipitation)
    ])
    losses: np.ndarray = factor[:, zones.exposed] * np.array(p.zone_heat_losses)
    return losses


#: ``(first zone, the others)``: one configured loss each, kW/K.
Losses = tuple[float, Sequence[float]]


def zone_anchor_pair(
    stored: Losses, live: Losses, ratios: Sequence[float], *, void: bool, step: float,
) -> tuple[Losses, Losses] | None:
    """The ``(then, now)`` losses ``reanchor_zone_losses`` re-expresses against.

    ``stored`` and ``live`` are ``(house total, the zones after the first)`` as
    saved and as configured now, a zone the store does not know at 0. A ratio
    multiplies its zone's configured loss. So the ratios are re-anchored only
    when a known zone's loss moved past ``step`` against the first zone's (or
    the evidence is ``void``). Otherwise the total is re-expressed as one zone,
    the ratios kept. The law blends toward the configuration at partial
    confidence, so re-anchoring an unmoved split would pull a zone off its
    measurement. ``None``: below ``step`` everywhere, or a total not positive
    on either side (a store with no anchor), keep the store: a small edit the learner closes on its own.
    """
    (total_then, zones_then), (total_now, zones_now) = stored, live
    if min(total_then, total_now) <= 1e-9:
        return None
    first_then, first_now = (
        total - sum(loss * r for loss, r in zip(zones, ratios))
        for total, zones in ((total_then, zones_then), (total_now, zones_now)))
    if min(first_then, first_now) > 1e-9 and any(
        was > 1e-9 and now and (void or abs(now * first_then / (first_now * was) - 1.0) > step)
        for was, now in zip(zones_then, zones_now)
    ):
        return (first_then, zones_then), (first_now, zones_now)
    if not void and abs(total_now / total_then - 1.0) <= step:
        return None
    none = (0.0,) * len(zones_now)
    return (total_then, none), (total_now, none)


def _reanchored_level(first: float, zones: Sequence[float], held: Sequence[float], total: float, a: float, phi: Sequence[float]) -> float:
    """The scale at which the house keeps ``total`` by the confidence ``a`` and each zone its ``held`` loss by its ``phi``."""
    prior = first + sum((1.0 - b) * loss for b, loss in zip(phi, zones))
    lin = sum(b * kw for b, kw in zip(phi, held)) - (1.0 - a) * prior - a * total
    const = sum(-(1.0 - a) * b * kw for b, kw in zip(phi, held))
    root = math.sqrt(lin * lin - 4.0 * prior * const)
    # The cancellation-free form of the one non-negative root on either sign of ``lin``.
    return (root - lin) / (2.0 * prior) if lin <= 0 else -2.0 * const / (lin + root)


def reanchor_zone_losses(
    then: Losses, now: Losses, scale: float, ratios: Sequence[float], confidence: Losses, *,
    scale_bounds: tuple[float, float], ratio_bounds: tuple[float, float],
) -> tuple[float, tuple[float, ...], bool, frozenset[int]]:
    """The learned scale and ratios against new losses: ``(scale, ratios, scale reset, the ratios reset)``.

    ``then`` and ``now`` are the losses the learners were fitted against and
    those configured now, the first zone's apart; ``confidence`` is the scale's
    and each ratio's ``house_loss_confidence``. The scale owns the level of all
    zones and a ratio its own zone's share. So a store of K ratios holds K + 1
    measurements: the house total ``scale * (U + sum(L * ratio))`` and each
    zone's ``scale * L * ratio``. The law, from the recorded decisions (issue
    #86), held on all at once (#2239):

    ``U_eff' = (1 - phi) * configured_new + phi * measured_UA``

    on the total with the scale's phi, and on each zone with its ratio's, whose
    prior is the zone's configured loss at the new scale (ratio 1). Every zone
    keeps its measurement at convergence and its configuration at zero
    evidence, where round 1 did its damage. Between them a chain of edits
    blends toward each intermediate configuration and lands elsewhere than the
    one edit (the #86 law's own property). The set solves one quadratic in the
    scale with one non-negative root, which is 1 at zero scale confidence.

    Clamp means reset, on any learner: a value outside its bounds cannot be
    expressed against the new losses, so its evidence is void, it lands at 1,
    and the rest are solved again at its zero confidence. Keeping the others
    solved beside the inexpressible one kept that one's share.

    A zone whose loss is now 0 can hold no loss of its own, so the others take
    what it held and the house keeps its measured total.
    """
    (first_then, zones_then), (first_now, zones_now) = then, now
    a, phi = confidence[0], [b * (loss > 0) for b, loss in zip(confidence[1], zones_now)]
    held = [scale * loss * r for loss, r in zip(zones_then, ratios)]
    total = scale * (first_then + sum(loss * r for loss, r in zip(zones_then, ratios)))
    scale_reset = False
    voided: set[int] = set()
    while True:
        level = _reanchored_level(first_now, zones_now, held, total, a, phi)
        if a and not scale_bounds[0] <= level <= scale_bounds[1]:
            a, scale_reset = 0.0, True
            continue
        new = tuple((1.0 - b) + b * kw / (loss * level) if loss > 0 else r
                    for b, kw, loss, r in zip(phi, held, zones_now, ratios))
        outside = {k for k, r in enumerate(new)
                   if phi[k] and not ratio_bounds[0] <= r <= ratio_bounds[1]}
        if not outside:
            return level, new, scale_reset, frozenset(voided)
        voided |= outside
        phi = [0.0 if k in outside else b for k, b in enumerate(phi)]


def zone_readings(state: ThermalState, groups: int, floors: Floors) -> tuple[tuple[float, ...], tuple[float, ...]]:
    """Each zone's air and slab temperature in ``state``: of ``groups`` zone groups, or with none of the one zone or two ``floors``.

    One zone and two floors stand in the house's own fields. A state that holds
    no group's, or holds them for another number of groups, puts every group at
    the house's one room and one slab temperature.
    """
    room, slab = float(state.room_temperature), float(state.slab_temperature)
    if groups:
        air, slabs = state.zone_temperatures, state.zone_slab_temperatures
        return (air if air is not None and len(air) == groups else (room,) * groups,
                slabs if slabs is not None and len(slabs) == groups else (slab,) * groups)
    if len(floors) < 2:
        return (room,), (slab,)
    above = with_upper_slab(floors, state).upper_slab_temperature if floors[0] is not None else None
    return (float(state.upper_floor_temperature), float(state.lower_floor_temperature)), (slab if above is None else float(above), slab)


def zone_temperatures(p: ThermalParameters, state: ThermalState) -> tuple[np.ndarray, np.ndarray]:
    """:func:`zone_readings` of ``p``'s zones, ``[K]`` each."""
    air, slab = zone_readings(state, len(p.zone_groups), floor_slabs(p))
    return np.array(air, dtype=np.float64), np.array(slab, dtype=np.float64)


def house_slabs(p: ThermalParameters, slab: np.ndarray, by_mass: Any) -> tuple[Any, Any]:
    """The upper slab and the house's own of ``[..., K]`` slabs, None where it has none. Two floors keep theirs apart,
    and an only slab above is the house's too; any other house has ``by_mass``, the groups' mean."""
    if not p.two_floors:
        return None, by_mass
    upper, lower = (None if one is None else slab[..., k] for k, one in enumerate(floor_slabs(p)))
    return upper, upper if lower is None else lower


def _weighted_sum_last(values: np.ndarray, weights: np.ndarray) -> Any:
    """``sum_groups(values * weights)`` without allocating a full ``values``-shaped product for batched arrays."""
    if values.ndim == 1:
        return sum_groups(values * weights)
    total = values[..., 0] * weights[0]
    if values.shape[-1] > 1:
        term = np.empty_like(total)
        for k in range(1, values.shape[-1]):
            np.multiply(values[..., k], weights[k], out=term)
            total += term
    return total


def house_temperatures(
    zones: ZoneArrays, air: np.ndarray, slab: np.ndarray,
) -> tuple[Any, Any, Any, Any | None]:
    """The house's room, upper and lower floor and slab, of ``[..., K]`` groups.

    The room is the groups by area and the slab the slabs by mass, ``None``
    where no group has one. The two floors are the first two groups, or the
    only one twice. A single group's slab is the house's as it stands: weighed
    and divided by its own mass it ends on another float.
    """
    slab_mass = zones.c_slab.sum()
    return (
        _weighted_sum_last(air, zones.area_share), air[..., 0], air[..., min(1, air.shape[-1] - 1)],
        None if slab_mass <= 0.0 else slab[..., 0] if slab.shape[-1] == 1 else _weighted_sum_last(slab, zones.c_slab) / slab_mass,
    )


def with_zone_temperatures(
    p: ThermalParameters, state: ThermalState, air: np.ndarray, slab: np.ndarray,
    *, zones: ZoneArrays | None = None, **changes: Any,
) -> ThermalState:
    """``state`` with its groups at ``air`` and ``slab``, and the house's own temperatures to match."""
    room, upper, lower, house_slab = house_temperatures(zone_arrays(p.zones) if zones is None else zones, air, slab)
    upper_slab_c, slab_c = (None if one is None else float(one) for one in house_slabs(p, slab, house_slab))
    return replace(
        state,
        zone_temperatures=tuple(air.tolist()) if p.nzone_active else None,
        zone_slab_temperatures=tuple(slab.tolist()) if p.nzone_active else None,
        room_temperature=float(room), upper_floor_temperature=float(upper), lower_floor_temperature=float(lower),
        slab_temperature=state.slab_temperature if slab_c is None else slab_c, upper_slab_temperature=upper_slab_c,
        **changes,
    )
