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
from dataclasses import asdict, dataclass, replace
from functools import lru_cache
from typing import TYPE_CHECKING, Any, Literal

import numpy as np

from .const import finite_float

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


def is_valid_group_id(value: object) -> bool:
    """Whether ``value`` is a group id: a lowercase slug of at most 32 characters."""
    return isinstance(value, str) and _GROUP_ID.fullmatch(value) is not None


def zone_place(group_id: str) -> str:
    """The setup diagram's place for a group."""
    return f"zone_{group_id}"


def is_zone_place(place: str) -> bool:
    """Whether the setup diagram's ``place`` is a heated zone: a floor, or a group."""
    return place in ("upper_zone", "lower_zone") or place.startswith("zone_")


@dataclass(frozen=True, slots=True)
class ZoneActuationSlot:
    """What drives one group's heat: kept as stored, and acted on by nothing yet.

    It lives in the entry's options alone, never in a ``.storage`` record.
    """

    climate_entities: tuple[str, ...] = ()
    valve_entities: tuple[str, ...] = ()
    control_mode: Literal["monitor", "valve", "climate"] = "monitor"
    min_flow_share: float = 0.0  # 0-1


@dataclass(frozen=True, slots=True)
class ZoneGroupSpec:
    """One thermal zone. ``group_id`` is its identity; ``label`` is free text and may change."""

    group_id: str
    label: str
    rooms: tuple[str, ...] = ()  # of CONF_ROOM_TEMPERATURE_ENTITIES
    thermal_mass_kwh_per_k: float = 2.0
    ua_share: float = 1.0  # a weight, as every share here is
    emitter_share: float = 1.0
    emitter_kind: Literal["direct", "slab"] = "direct"  # the node the emitter heats
    slab_mass_kwh_per_k: float = 0.0  # above 0 for a slab, 0 without one
    slab_transfer_kw_per_k: float = 0.0  # likewise
    bypasses_valve: bool = False  # the circuit drinks raw tank water
    solar_share: float = 1.0
    area_share: float = 1.0
    exposure_factor: float = 1.0  # of the wind and rain the house stands in
    sensor_entity: str | None = None
    comfort_day_c: float | None = None  # None: the house's own, as for the three below
    comfort_night_c: float | None = None
    comfort_min_c: float | None = None
    comfort_max_c: float | None = None
    adjacency: tuple[tuple[str, float], ...] = ()  # (peer group id, kW/K)
    actuation_slot: ZoneActuationSlot | None = None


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
    """The numeric fields ``item`` stores, each inside its own range."""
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
    if "bypasses_valve" in item:
        if not isinstance(item["bypasses_valve"], bool):
            raise ValueError("bypasses_valve is not a flag")
        read["bypasses_valve"] = item["bypasses_valve"]
    if item.get("sensor_entity") is not None:
        read["sensor_entity"] = _entity(item["sensor_entity"], "sensor_entity")
    if "adjacency" in item:
        read["adjacency"] = _adjacency(item["adjacency"])
    if item.get("actuation_slot") is not None:
        read["actuation_slot"] = _read_actuation_slot(item["actuation_slot"])
    return ZoneGroupSpec(**read)


def _check_group(group: ZoneGroupSpec) -> None:
    """The rules between one group's own fields."""
    slab = group.emitter_kind == "slab"
    for key, value in (
        ("slab_mass_kwh_per_k", group.slab_mass_kwh_per_k), ("slab_transfer_kw_per_k", group.slab_transfer_kw_per_k),
    ):
        if (value > 0.0) is not slab:
            raise ValueError(f"{key} is above 0 for a slab emitter and 0 for a direct one")
    band = [c for c in (group.comfort_min_c, group.comfort_night_c, group.comfort_max_c) if c is not None]
    day = [c for c in (group.comfort_min_c, group.comfort_day_c, group.comfort_max_c) if c is not None]
    if band != sorted(band) or day != sorted(day):
        raise ValueError("the comfort temperatures are outside comfort_min_c to comfort_max_c")


def _stored(value: Any) -> Any:
    """``value`` as JSON holds it: a list for a tuple, a mapping without its Nones."""
    if isinstance(value, (list, tuple)):
        return [_stored(entry) for entry in value]
    if isinstance(value, dict):
        return {key: _stored(entry) for key, entry in value.items() if entry is not None}
    return value


def serialize_zone_groups(groups: Sequence[ZoneGroupSpec]) -> list[dict[str, Any]]:
    """``groups`` as ``CONF_ZONE_GROUPS`` stores them, which ``deserialize_zone_groups`` reads back equal."""
    return [_stored(asdict(group)) for group in groups]


def _lost_keys(stored: Mapping[str, Any], back: Mapping[str, Any]) -> list[str]:
    """The keys of ``stored`` that ``back``, its own parse written out again, does not hold alike."""
    lost = []
    for key, value in stored.items():
        kept = back.get(key)
        if isinstance(value, Mapping) and isinstance(kept, Mapping):
            lost += [f"{key}.{inner}" for inner in _lost_keys(value, kept)]
        elif _stored(value) != kept:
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
    rooms = [room for group in groups for room in group.rooms]
    if len(set(rooms)) != len(rooms):
        raise ValueError("a room is in two groups, or in one twice")
    if len(rooms) > ZONE_GROUPS_MAX:
        raise ValueError(f"more than {ZONE_GROUPS_MAX} rooms")
    # A share is a relative weight: its part of the sum over the groups.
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


def legacy_zone_groups(p: ThermalParameters) -> tuple[ZoneGroupSpec, ...]:
    """The zones of a house that stores no groups: its single zone, or its two floors.

    Every figure is the parameter itself, unclamped and not normalised, so
    nothing is lost: a loss coefficient is its own weight, in kW/K. The learned
    corrections are not here; they apply to these as to configured groups.
    """
    if not p.two_zone_enabled:
        return (ZoneGroupSpec(
            group_id="house", label="house", thermal_mass_kwh_per_k=p.room_thermal_mass,
            ua_share=p.heat_loss_coefficient, emitter_kind="slab",
            slab_mass_kwh_per_k=p.slab_thermal_mass, slab_transfer_kw_per_k=p.slab_heat_transfer,
        ),)
    upper = ZoneGroupSpec(
        group_id="upper", label="upper", thermal_mass_kwh_per_k=p.upper_floor_thermal_mass,
        ua_share=p.upper_floor_heat_loss, emitter_share=p.radiator_power_fraction,
        solar_share=p.solar_upper_fraction, area_share=p.upper_floor_area_ratio,
        adjacency=(("lower", p.inter_zone_transfer),),
    )
    lower = ZoneGroupSpec(
        group_id="lower", label="lower", thermal_mass_kwh_per_k=p.lower_floor_thermal_mass,
        ua_share=p.lower_floor_heat_loss, emitter_share=1.0 - p.radiator_power_fraction, emitter_kind="slab",
        slab_mass_kwh_per_k=p.slab_thermal_mass, slab_transfer_kw_per_k=p.slab_heat_transfer,
        bypasses_valve=p.slab_fed_direct, solar_share=1.0 - p.solar_upper_fraction,
        area_share=1.0 - p.upper_floor_area_ratio,
        exposure_factor=0.5,  # partly underground: half the wind and rain, as ``_zone_loss`` takes it
    )
    return upper, lower


@dataclass(frozen=True, slots=True, eq=False)
class ZoneArrays:
    """A house's groups as the arrays the zone physics runs on, in the groups' order.

    Every share is its part of the sum over the groups. A direct emitter's slab
    mass and transfer are 0. Read-only: :func:`zone_arrays` hands one record to
    every caller of the same groups.
    """

    c_air: np.ndarray  # kWh/K
    c_slab: np.ndarray  # kWh/K
    k_slab: np.ndarray  # kW/K, slab to air
    is_slab: np.ndarray
    bypasses_valve: np.ndarray
    ua_share: np.ndarray
    emitter_share: np.ndarray
    solar_share: np.ndarray
    area_share: np.ndarray
    exposure: np.ndarray
    conductance: np.ndarray  # [K, K], kW/K, group to group

    @property
    def c_node(self) -> np.ndarray:
        """The mass each group's emitter heats: its slab, or its air."""
        return np.where(self.is_slab, self.c_slab, self.c_air)

    def node(self, air: np.ndarray, slab: np.ndarray) -> np.ndarray:
        """The temperature each group's emitter heats, of ``[..., K]`` air and slab."""
        return np.where(self.is_slab, slab, air)


@lru_cache(maxsize=8)
def zone_arrays(groups: tuple[ZoneGroupSpec, ...]) -> ZoneArrays:
    """``groups`` as arrays, built once per configuration: a solve asks at every step."""

    def column(values: list[Any]) -> np.ndarray:
        array = np.array(values)
        array.setflags(write=False)
        return array

    def share(weights: list[float]) -> np.ndarray:
        return column([weight / sum(weights) for weight in weights])

    conductance = build_inter_zone_matrix(groups)
    conductance.setflags(write=False)
    return ZoneArrays(
        c_air=column([group.thermal_mass_kwh_per_k for group in groups]),
        c_slab=column([group.slab_mass_kwh_per_k for group in groups]),
        k_slab=column([group.slab_transfer_kw_per_k for group in groups]),
        is_slab=column([group.emitter_kind == "slab" for group in groups]),
        bypasses_valve=column([group.bypasses_valve for group in groups]),
        ua_share=share([group.ua_share for group in groups]),
        emitter_share=share([group.emitter_share for group in groups]),
        solar_share=share([group.solar_share for group in groups]),
        area_share=share([group.area_share for group in groups]),
        exposure=column([group.exposure_factor for group in groups]), conductance=conductance,
    )


def sum_groups(values: np.ndarray) -> Any:
    """``values`` summed over its last axis, the groups, strictly left to right.

    ``np.sum`` pairs its terms by the array's memory layout, so one row would
    sum to another float alone than inside a batch.
    """
    return np.add.accumulate(values, axis=-1)[..., -1]


def zone_loss(model: ThermalModel, wind_speeds: Sequence[float], precipitation: Sequence[float]) -> np.ndarray:
    """Each group's weather-adjusted loss coefficient, ``[n, K]`` kW/K, over ``n`` steps.

    The weather factor is ``effective_heat_loss_coefficient`` of 1 kW/K, taken
    once per step for each exposure the groups have.
    """
    p = model.params
    zones = zone_arrays(p.zone_groups)
    exposures, group_exposure = np.unique(zones.exposure, return_inverse=True)
    factor = np.array([
        [model.effective_heat_loss_coefficient(1.0, wind * e, rain * e) for e in exposures.tolist()]
        for wind, rain in zip(wind_speeds, precipitation)
    ])
    losses: np.ndarray = factor[:, group_exposure] * np.array(p.zone_heat_losses)
    return losses


def zone_temperatures(p: ThermalParameters, state: ThermalState) -> tuple[np.ndarray, np.ndarray]:
    """Each group's air and slab temperature in ``state``, ``[K]`` each.

    A state that holds none, or holds them for another number of groups, puts
    every group at the house's one room and one slab temperature.
    """
    k = len(p.zone_groups)

    def read(values: tuple[float, ...] | None, house: float) -> np.ndarray:
        return np.full(k, house) if values is None or len(values) != k else np.array(values, dtype=np.float64)

    return read(state.zone_temperatures, state.room_temperature), read(
        state.zone_slab_temperatures, state.slab_temperature)


def house_temperatures(
    zones: ZoneArrays, air: np.ndarray, slab: np.ndarray,
) -> tuple[Any, Any, Any, Any | None]:
    """The house's room, upper and lower floor and slab, of ``[..., K]`` groups.

    The room is the groups by area and the slab the slabs by mass, ``None``
    where no group has one. The two floors are the first two groups, or the
    only one twice.
    """
    slab_mass = zones.c_slab.sum()
    return (
        sum_groups(air * zones.area_share), air[..., 0], air[..., min(1, air.shape[-1] - 1)],
        sum_groups(slab * zones.c_slab) / slab_mass if slab_mass > 0.0 else None,
    )


def with_zone_temperatures(
    p: ThermalParameters, state: ThermalState, air: np.ndarray, slab: np.ndarray, **changes: Any,
) -> ThermalState:
    """``state`` with its groups at ``air`` and ``slab``, and the house's own temperatures to match."""
    room, upper, lower, house_slab = house_temperatures(zone_arrays(p.zone_groups), air, slab)
    return replace(
        state,
        zone_temperatures=tuple(air.tolist()), zone_slab_temperatures=tuple(slab.tolist()),
        room_temperature=float(room), upper_floor_temperature=float(upper), lower_floor_temperature=float(lower),
        slab_temperature=state.slab_temperature if house_slab is None else float(house_slab),
        **changes,
    )
