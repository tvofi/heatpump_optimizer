"""What each zone's emitters are, what they heat, and what they take from the store: one owner.

A zone has one kind of emitter or several (:func:`zone_entries`), and each is a
circuit of its own (:func:`emitter_circuits`). Radiators and fan convectors heat
that zone's air; floor heating heats that zone's slab (:func:`floor_slabs`).

A circuit gives ``ua * x * (x / 30 K) ** bend``, ``x`` being its flow less what it
heats: a straight line for floors and fan convectors, 1.3 as the whole power for radiators.

Two figures say how strong a circuit is before the house has shown it: its first figure, by its
told size or sized on the configured loss (:func:`emitter_ends`), and the pump's nameplate output
over 15 K. Behind a throttling valve the plan starts at the weaker (:func:`start_uas`), and
``emitter_learning``'s strengths carry it on from there (ADR-R13-008)."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import replace
from typing import TYPE_CHECKING, Any, Final, Literal, NamedTuple

import numpy as np

from . import mixing_valve
from .const import (
    CONF_HOUSE_FLOW_METER_ENTITY, CONF_SPACE_PUMP_ENTITY,
    CONF_LOWER_EMITTER, CONF_LOWER_FAN_ENTITY, CONF_MIXING_VALVE_MODE, CONF_UPPER_EMITTER,
    CONF_UPPER_FAN_ENTITY, CONF_ZONE_EMITTERS, EMITTER_FAN_CONVECTORS, EMITTER_FLOOR as EMITTER_FLOOR, EMITTER_RADIATORS as EMITTER_RADIATORS, CONF_FLOOR_RETURN_LOOP, LOOP_LOWER, LOOP_UPPER, finite_float,
)

if TYPE_CHECKING:
    from .entry_config import EntryConfig
    from .thermal_model import ThermalParameters, ThermalState

#: The design day the first value is sized on: 21 degC inside, -15 degC outside.
DESIGN_LIFT_K = 36.0
#: Flow over room on that day, K: radiators at a 55 degC flow, floors at 35 degC, fan convectors at 45 degC.
RADIATOR_DESIGN_DELTA_T_K = 34.0
FLOOR_DESIGN_DELTA_T_K = 14.0
FAN_DESIGN_DELTA_T_K = 24.0
#: The excess, K, a conductance is stated at where the output bends: EN 442's low-temperature point.
REFERENCE_EXCESS_K = 30.0
#: A radiator's output grows with the excess to the power 1.3 (EN 442), so this much past a straight line.
RADIATOR_BEND = 0.3
#: What a rated output at 75/65/20 degC, 50 K, gives at 30 K: (30 / 50) to the power 1.3, and to the power 1.
RADIATOR_AT_30_K = 0.515
FAN_AT_30_K = 0.6
#: A slab too weak for the wanted output is met by at most this many times that output.
SERIES_CAP = 4.0
#: The hottest flow the plan may ask of a valve with a floor circuit behind it, degC.
FLOOR_FLOW_MAX_C = 45.0
#: The hottest flow the plan may ask of a valve with only non-floor circuits behind it, degC.
RADIATOR_FLOW_MAX_C = 55.0
#: A heated floor per m2: its slab's mass, kWh/K, and what that passes on to the room, kW/K.
SLAB_MASS_PER_M2 = 0.045
SLAB_TRANSFER_PER_M2 = 0.010


class Law(NamedTuple):
    """How a kind of emitter gives off heat: the excess on the design day, K, the bend of its
    output, and the conductance, kW/K at 30 K, of one ``unit`` of size (kW rated, or m2 of heated floor)."""

    design_k: float
    bend: float
    per_size: float
    unit: str


#: Every kind there is. A kind added here is offered, read and simulated; nothing else names them all.
LAWS: dict[str, Law] = {
    EMITTER_RADIATORS: Law(RADIATOR_DESIGN_DELTA_T_K, RADIATOR_BEND, RADIATOR_AT_30_K / REFERENCE_EXCESS_K, "kW"),
    EMITTER_FLOOR: Law(FLOOR_DESIGN_DELTA_T_K, 0.0, SLAB_TRANSFER_PER_M2, "m²"),
    EMITTER_FAN_CONVECTORS: Law(FAN_DESIGN_DELTA_T_K, 0.0, FAN_AT_30_K / REFERENCE_EXCESS_K, "kW"),
}
#: The least mass a store may have, kWh/K: the steps divide by it.
THERMAL_MASS_FLOOR: float = 0.1


def steepening(excess: Any, bend: float) -> Any:
    """``(excess / 30 K) ** bend``, 0 without an excess: what a bent output is over the straight line.

    The one power, for a float and for a batch's rows alike: numpy's own differs from the C
    library's by an ulp on some processors, so both go through numpy's."""
    if isinstance(excess, np.ndarray):
        return np.power(np.maximum(excess, 0.0) / REFERENCE_EXCESS_K, bend)
    return float(np.power(max(excess, 0.0) / REFERENCE_EXCESS_K, bend))


def bent(kw: Any, excess: Any, bend: float) -> Any:
    """``kw``, a straight line's output at ``excess``, on the circuit's own law; itself where that is straight."""
    return kw * steepening(excess, bend) if bend else kw


def steepest_slope(ua: float, bend: float, hottest_c: float) -> float:
    """What a kelvin more changes a circuit's output by at its hottest, kW/K, over a room no colder than 10 degC."""
    return ua * (1.0 + bend) * steepening(hottest_c - 10.0, bend) if bend else ua


class Emitter(NamedTuple):
    """One kind of emitter in a zone, and its size where the owner gave one, in :class:`Law`'s unit."""

    kind: str
    size: float | None = None


#: Every configured zone's emitters, by zone id.
ZoneEmitters = tuple[tuple[str, tuple[Emitter, ...]], ...]


def read_zone_emitters(stored: Any) -> tuple[ZoneEmitters, tuple[str, ...]]:
    """``CONF_ZONE_EMITTERS`` as stored, and the kinds in it this version does not know.

    An unknown kind reads as radiators, without its size, whose unit is unknown too. A kind
    named twice in a zone is one, of both sizes. What is no list of kinds is no answer."""
    zones, unknown = [], []
    for zone, entries in stored.items() if isinstance(stored, Mapping) else ():
        read: dict[str, float | None] = {}
        for entry in entries if isinstance(entries, (list, tuple)) else ():
            if not isinstance(entry, Mapping):
                continue
            kind, size = str(entry.get("kind")), finite_float(entry.get("size"))
            if kind not in LAWS:
                unknown.append(kind)
                kind, size = EMITTER_RADIATORS, None
            size = size if size is not None and size > 0.0 else None
            before = read.get(kind, 0.0)
            read[kind] = None if size is None or before is None else before + size
        if read:
            zones.append((str(zone), tuple(Emitter(*item) for item in read.items())))
    return tuple(zones), tuple(dict.fromkeys(unknown))


def unknown_kinds(config: Mapping[str, Any]) -> tuple[str, ...]:
    """The stored kinds this version does not know, which setup names in a repair notice."""
    return read_zone_emitters(config.get(CONF_ZONE_EMITTERS))[1]


def zone_ids(two_zone: bool) -> tuple[str, ...]:
    """The ids ``CONF_ZONE_EMITTERS`` names a house's zones by, as ``legacy_zone_groups`` does."""
    return ("upper", "lower") if two_zone else ("house",)


#: Each zone's emitters, in zone order.
Told = tuple[tuple[Emitter, ...], ...]


def told_entries(p: ThermalParameters) -> Told:
    """What the house says each zone has: the configured list, else the one kind its floor's answer names.

    A house that never answered for both floors has radiators above and floor heating
    below; one zone without an answer has floor heating. So has a house of zone
    groups whatever it answered: each group carries its own kind."""
    kinds: tuple[str, ...] = (EMITTER_RADIATORS, EMITTER_FLOOR) if p.two_zone_enabled else (p.lower_floor_emitter or EMITTER_FLOOR,)
    if p.nzone_active:
        return tuple([(Emitter(kind),) for kind in kinds[:-1] + (EMITTER_FLOOR,)])
    if p.two_zone_enabled and p.upper_floor_emitter is not None and p.lower_floor_emitter is not None:
        kinds = p.upper_floor_emitter, p.lower_floor_emitter
    listed = dict(p.zone_emitters)
    return tuple([listed.get(zone) or (Emitter(kind),) for zone, kind in zip(zone_ids(p.two_zone_enabled), kinds)])


def floor_kinds(told: Told) -> Told:
    """What the model runs each zone on: every zone runs the emitters it is told."""
    return told


def zone_entries(p: ThermalParameters) -> Told:
    """Each zone's emitters as the model runs them (:func:`floor_kinds`)."""
    return floor_kinds(told_entries(p))


def _form_places(two_zone: bool) -> dict[str, str]:
    """The floor the form names each zone by: one zone is the lower floor's answer, as for its one kind."""
    return dict(zip(zone_ids(two_zone), ("upper", "lower") if two_zone else ("lower",)))


def emitter_form(config: Mapping[str, Any], two_zone: bool) -> tuple[dict[str, str | None], dict[str, Any]]:
    """The form's fields for a house's emitters, and what each filled one shows. Per floor the
    kinds, whose unit is None, and a size for each kind there is. What was just posted beats what is stored."""
    listed, units, shown = dict(read_zone_emitters(config.get(CONF_ZONE_EMITTERS))[0]), {}, {}
    for zone, floor in _form_places(two_zone).items():
        sizes = {one.kind: one.size for one in listed.get(zone, ())}
        units.update({f"{floor}_emitter_kinds": None, **{f"{floor}_{kind}_size": law.unit for kind, law in LAWS.items()}})
        shown.update({f"{floor}_emitter_kinds": list(sizes), **{f"{floor}_{kind}_size": size for kind, size in sizes.items()}})
    shown.update({field: config[field] for field in units if field in config})
    return units, {field: value for field, value in shown.items() if value}


def answered_emitters(
    posted: dict[str, Any], stored: Mapping[str, Any], two_zone: bool,
) -> tuple[dict[str, str], dict[str, Any]]:
    """``posted`` with the form's own fields turned into ``CONF_ZONE_EMITTERS``, or the fields it refuses.

    A floor with no kind picked is not listed, and its answer's one kind stands. The answer sizes the
    slab, so a list names floor heating exactly where the answer does; a size needs its kind. Where only
    an answer is posted, as by the quick setup, a list it contradicts gives way to it."""
    fields, stands = emitter_form(stored, two_zone)
    asked = any(field in posted for field in fields)
    answers = {**stored, **({} if asked else stands), **posted}
    floors = {zone: _answered_floor(floor, answers) for zone, floor in _form_places(two_zone).items()}
    if errors := {field: why for refused, _ in floors.values() for field, why in refused.items() if asked}:
        return errors, posted
    zones = {zone: entries for zone, (refused, entries) in floors.items() if entries and not refused}
    saved = {key: value for key, value in posted.items() if key not in fields}
    return {}, {**saved, CONF_ZONE_EMITTERS: zones} if zones or CONF_ZONE_EMITTERS in stored else saved


def _answered_floor(floor: str, answers: Mapping[str, Any]) -> tuple[dict[str, str], list[dict[str, Any]]]:
    """One floor's fields: what the form refuses of them, by field, and the entries they make."""
    kinds, sizes = answers.get(f"{floor}_emitter_kinds") or [], {kind: answers.get(f"{floor}_{kind}_size") for kind in LAWS}
    errors = {f"{floor}_{kind}_size": "emitter_size_without_kind" for kind, size in sizes.items() if size and kind not in kinds}
    answer = answers.get(CONF_UPPER_EMITTER if floor == "upper" else CONF_LOWER_EMITTER)
    if kinds and answer is not None and (EMITTER_FLOOR in kinds) is not (answer == EMITTER_FLOOR):
        errors[f"{floor}_emitter_kinds"] = "emitter_kinds_against_answer"
    return errors, [{"kind": kind, **({"size": sizes[kind]} if sizes[kind] else {})} for kind in LAWS if kind in kinds]


def _lists_fan(config: Mapping[str, Any], zones: tuple[str, ...]) -> bool:
    listed = dict(read_zone_emitters(config.get(CONF_ZONE_EMITTERS))[0])
    return any(one.kind == EMITTER_FAN_CONVECTORS for zone in zones for one in listed.get(zone, ()))


def lists_upper_fan(config: Mapping[str, Any]) -> bool:
    """Whether the form asks for the entity of the upper floor's fans."""
    return _lists_fan(config, ("upper",))


def lists_lower_fan(config: Mapping[str, Any]) -> bool:
    """The same of the lower floor's, which are one zone's too."""
    return _lists_fan(config, ("lower", "house"))


def _weights(entries: tuple[Emitter, ...]) -> list[float]:
    """Each entry's part of its zone's heat: by what the sizes give on the design day where all have one, else alike.

    A sized floor passes its heat on through a slab as strong as itself, so it gives half."""
    given = [0.0 if one.size is None else one.size * law.per_size * bent(law.design_k, law.design_k, law.bend) * (
        0.5 if one.kind == EMITTER_FLOOR else 1.0) for one in entries for law in (LAWS[one.kind],)]
    return [kw / sum(given) for kw in given] if all(given) else [1.0 / len(entries)] * len(entries)


class Slab(NamedTuple):
    """One heated slab: the zone it stands in, its mass, kWh/K, what it passes on to
    that zone's air, kW/K, the :class:`ThermalState` field it is kept in, and its settlement cap's key."""

    zone: int
    mass: float
    transfer: float
    field: Literal["slab_temperature", "upper_slab_temperature"]
    cap: str


#: Each zone's slab in zone order, None where radiators heat the air.
Floors = tuple[Slab | None, ...]


_FLOOR_SLABS_CACHE: dict[tuple[Any, ...], Floors] = {}
_HOUSE_CACHE: dict[tuple[Any, ...], House] = {}


def _cache_put[T](cache: dict[tuple[Any, ...], T], key: tuple[Any, ...], value: T) -> T:
    if len(cache) >= 64:
        cache.clear()
    cache[key] = value
    return value


def floor_slabs(p: ThermalParameters) -> Floors:
    """The one answer to which floor has a slab; zone groups carry their own."""
    key = (
        p.two_zone_enabled, p.nzone_active, p.upper_floor_emitter, p.lower_floor_emitter, p.zone_emitters,
        p.heated_area_m2, p.upper_floor_area_ratio, p.upper_slab_fit, p.slab_thermal_mass, p.slab_heat_transfer_floored,
    )
    if (hit := _FLOOR_SLABS_CACHE.get(key)) is not None:
        return hit
    zones = zone_entries(p)
    m2, (mass_fit, transfer_fit) = p.heated_area_m2 * p.upper_floor_area_ratio, p.upper_slab_fit
    every = (
        Slab(0, max(SLAB_MASS_PER_M2 * m2 * mass_fit, THERMAL_MASS_FLOOR), max(SLAB_TRANSFER_PER_M2 * m2 * transfer_fit, 1e-6),
             "upper_slab_temperature", "upper_slab"),
        Slab(len(zones) - 1, p.slab_thermal_mass, p.slab_heat_transfer_floored, "slab_temperature", "slab"))
    out = tuple([slab if any(one.kind == EMITTER_FLOOR for one in zone) else None for zone, slab in zip(zones, every[-len(zones):])])
    return _cache_put(_FLOOR_SLABS_CACHE, key, out)


def slabs(p: ThermalParameters) -> tuple[Slab, ...]:
    """The house's slabs, the upper floor's first."""
    return tuple(slab for slab in floor_slabs(p) if slab is not None)


def with_upper_slab(floors: Floors, state: ThermalState) -> ThermalState:
    """``state`` with the upper slab a house of ``floors`` has: 1 K over the room where none was kept yet."""
    if len(floors) < 2 or floors[0] is None or state.upper_slab_temperature is not None:
        return state
    return replace(state, upper_slab_temperature=state.room_temperature + 1.0)


def slab_temp(state: ThermalState, field: str) -> float | None:
    """The temperature of the named slab field on ``state``, without reflective lookup."""
    return state.slab_temperature if field == "slab_temperature" else state.upper_slab_temperature


def slab_reading_flags(flags: Mapping[str, bool], params: ThermalParameters) -> dict[str, bool]:
    """Which published temperatures a reading backs: floor return reads only ``read_fields``."""
    return {**flags, "slab_temperature": False, **dict.fromkeys(read_fields(params), flags["slab_temperature"])}


def slab_estimates(fields: Sequence[str], replayed: ThermalState | None, planned: Any) -> dict[str, float]:
    """Each unsensed slab's temperature from ``replayed``, else ``planned(trajectory_key)``."""
    out: dict[str, float] = {}
    for field in fields:
        val = slab_temp(replayed, field) if replayed is not None else planned(field.replace("temperature", "temp_trajectory"))
        if val is not None:
            out[field] = float(val)
    return out


def circuit_nodes(floors: Floors, state: ThermalState) -> tuple[Any, ...]:
    """The temperature each zone's circuit heats in ``state``: its slab's, or its air's."""
    if len(floors) == 1:
        return (state.room_temperature if floors[0] is None else state.slab_temperature,)
    if all((floors[0] is not None, state.upper_slab_temperature is None)):
        state = with_upper_slab(floors, state)
    f0, f1 = floors[0], floors[1]
    n0 = state.upper_floor_temperature if f0 is None else (state.slab_temperature if f0.field == "slab_temperature" else state.upper_slab_temperature)
    n1 = state.lower_floor_temperature if f1 is None else (state.slab_temperature if f1.field == "slab_temperature" else state.upper_slab_temperature)
    return (n0, n1)


def held_slabs(p: ThermalParameters, state: ThermalState) -> list[tuple[Slab, float]]:
    """Each slab of the house with its temperature in ``state``: what every reader of stored heat loops over."""
    nodes = circuit_nodes(floor_slabs(p), state)
    return [(slab, nodes[slab.zone]) for slab in slabs(p)]


def slab_fields(p: ThermalParameters) -> tuple[str, ...]:
    """The :class:`ThermalState` fields this house's slabs are kept in. ``slab_temperature`` is the lower
    floor's, or the only one's, which a slab above then keeps in its own field too; none without a slab."""
    held = slabs(p)
    return tuple(dict.fromkeys([*(slab.field for slab in held), "slab_temperature"])) if held else ()


def read_fields(p: ThermalParameters) -> tuple[str, ...]:
    """Those of the slab the floor-return sensor reads: the lower floor's or a one-zone house's, or the upper
    floor's where the owner says the sensor sits in that loop. None where the floor it sits on has no slab."""
    slab = floor_slabs(p)[0 if p.floor_return_loop == LOOP_UPPER and not p.nzone_active else -1]
    if slab is None:
        return ()
    return (slab.field,) if len(slabs(p)) > 1 else slab_fields(p)


def modelled_slabs(p: ThermalParameters, unsensed: bool) -> list[str]:
    """The state's slab fields the model advances this cycle: all where the floor return read nothing (``unsensed``), else the slab it cannot read."""
    return [field for field in slab_fields(p) if unsensed or field not in read_fields(p)]




def heat_shares(p: ThermalParameters) -> tuple[float, ...]:
    """Each zone's part of the pump's heat, in zone order."""
    return (p.radiator_power_fraction, 1.0 - p.radiator_power_fraction) if p.two_zone_enabled else (1.0,)


def setup_heat_share(ratio: float, upper: str, lower: str) -> float:
    """The share the setup stores for the upper floor with ``ratio`` of the area: its part of the heat where the
    model runs both floors as told, else the radiators' part, as the model of before reads it."""
    told = (Emitter(upper),), (Emitter(lower),)
    return ratio if floor_kinds(told) == told else _radiators_part(ratio, (upper, lower))


def _radiators_part(ratio: float, kinds: tuple[str | None, str | None]) -> float:
    return sum([part for part, kind in zip((ratio, 1.0 - ratio), kinds) if kind == EMITTER_RADIATORS], 0.0)


def upper_heat_share(stored: float, ratio: float, answers: tuple[str | None, str | None]) -> float:
    """The upper floor's part of the heat, from the stored share and that floor's part of the area.

    The setup once stored the radiators' part instead: 0 or 1 where both floors have one kind, the lower
    floor's part where the radiators are below. With both floors answered, that figure, or a 0 or 1 an older answer left,
    reads as the area's part, rounded as the setup stores it. Any other number is the user's."""
    if None in answers:
        return stored
    return round(ratio, 2) if stored in (0.0, 1.0, round(_radiators_part(ratio, answers), 2)) else stored


class Circuit(NamedTuple):
    """One kind of emitter in one zone: a circuit of its own.

    ``share`` is its part of what every circuit gives; ``ua`` its conductance behind
    a valve, kW/K at 30 K, 0 where no water moves; ``bend`` its output's, see
    :func:`steepening`; ``slab`` what it heats, None for the zone's air."""

    zone: int
    kind: str
    share: float
    ua: float
    bend: float
    slab: Slab | None
    water_moves: bool = True


class House(NamedTuple):
    """The zones' slabs and the circuits, and what follows from them alone: a trajectory reads it once for all its steps.

    By circuit: ``places``, where what it heats stands among the zones' air and then their nodes
    (:func:`circuit_nodes`); ``direct``, whether it drinks raw tank water, around the valve; ``masses`` it heats, kWh/K.
    ``alone`` where each zone has one circuit, so its heat is the zone's. ``bend`` is the largest of theirs.

    ``ua`` is every circuit's conductance behind a valve, kW/K, and ``curve_ua`` the one the trajectory's curve
    is asked with, which ``through`` carries to each zone's air. ``c_buf`` is the tank's capacity, kWh/K.
    ``stiffness`` is the fastest rate no weather changes, 1/h, and ``air`` what each zone's air exchanges beside
    its loss, kW/K, over which mass."""

    floors: Floors
    circuits: tuple[Circuit, ...]
    places: tuple[int, ...]
    direct: tuple[bool, ...]
    masses: tuple[float, ...]
    alone: bool
    bend: float
    ua: float
    curve_ua: float
    through: tuple[float, ...]
    c_buf: float
    stiffness: float = 0.0
    air: tuple[tuple[float, float], ...] = ()


def evidence_stay(p: ThermalParameters) -> str | None:
    """Why this house's plan spends no learned strength, whatever its tank shows, or None.

    Each is a plant whose draw the evidence cannot read, or whose split between the
    emitters nobody has told, so a truer total would steer it nowhere better."""
    listed = dict(p.zone_emitters)
    unanswered = [zone for zone, answer in zip(zone_ids(True), (p.upper_floor_emitter, p.lower_floor_emitter)) if answer is None and zone not in listed]
    return next((why for why, stays in (
        ("no_valve", not mixing_valve.is_throttling(p.mixing_valve_mode)),
        ("zone_groups", p.nzone_active),
        ("combi", p.one_store),
        ("second_source", p.second_source),
        ("emitters_unanswered", p.two_zone_enabled and bool(unanswered)),
        ("several_kinds", any(len(zone) > 1 for zone in zone_entries(p))),
    ) if stays), None)


def nameplate_ua(p: ThermalParameters) -> float:
    """The nameplate output over the design flow-to-zone difference, kW/K."""
    return p.max_electrical_power * p.cop_nominal_floored / p.emitter_design_delta_t_floored


def _series_first(want: float, transfer: float) -> float:
    """Series conductance meeting ``want`` through ``transfer``, capped at :data:`SERIES_CAP` times ``want``."""
    return min(want * transfer / (transfer - want) if transfer > want else math.inf, SERIES_CAP * want)


def nzone_first_ua(p: ThermalParameters, group: Any) -> float:
    """First-value conductance, kW/K at 30 K, for one zone group from its normalized ``ua_share``."""
    total_loss = sum(g.ua_share for g in p.zone_groups) or 1.0
    is_slab = group.emitter_kind == "slab"
    law = LAWS[EMITTER_FLOOR if is_slab else EMITTER_RADIATORS]
    want = (p.heat_loss_coefficient * group.ua_share / total_loss) * DESIGN_LIFT_K / law.design_k / float(steepening(law.design_k, law.bend))
    return _series_first(want, group.slab_transfer_kw_per_k) if is_slab and group.slab_transfer_kw_per_k > 0.0 else want


def nzone_start_uas(p: ThermalParameters) -> list[float]:
    """Each zone group's kW/K before any sample: the weaker of its two figures, as :func:`start_uas`."""
    return [min(nameplate, nzone_first_ua(p, group)) for nameplate, group in zip(nzone_nameplate_uas(p), p.zone_groups)]


def nzone_nameplate_uas(p: ThermalParameters) -> list[float]:
    """Each zone group's part of the nameplate conductance, kW/K, by its ``emitter_share``."""
    total = sum(group.emitter_share for group in p.zone_groups)
    return [nameplate_ua(p) * (group.emitter_share / total) if total > 0.0 else 0.0 for group in p.zone_groups]


def _first_value(emitter: Emitter, load_kw: float, slab: Slab | None) -> float:
    """The conductance, kW/K at 30 K, by ``emitter``'s own size, else the one that gives ``load_kw`` on
    the design day, together with the ``slab`` it heats through."""
    law = LAWS[emitter.kind]
    if emitter.size is not None:
        return emitter.size * law.per_size
    want = load_kw / law.design_k / float(steepening(law.design_k, law.bend))
    return want if slab is None else _series_first(want, slab.transfer)


def configured_loss(p: ThermalParameters) -> float:
    """The house's loss as configured, kW/K: no learned scale, whose replays spend the figure sized on it."""
    return p.upper_floor_heat_loss + p.lower_floor_heat_loss if p.two_zone_enabled else p.heat_loss_coefficient


def _entry_circuits(p: ThermalParameters, floors: Floors) -> list[tuple[int, Emitter, float, Slab | None]]:
    """Every zone's entries in order: the zone, the entry, its part of the house's heat, and the slab it heats."""
    return [(zone, one, part * weight, slab if one.kind == EMITTER_FLOOR else None)
            for zone, (entries, part, slab) in enumerate(zip(zone_entries(p), heat_shares(p), floors))
            for one, weight in zip(entries, _weights(entries))]


def emitter_ends(p: ThermalParameters) -> tuple[tuple[float, ...], tuple[float, ...]]:
    """Each circuit's kW/K by the pump's nameplate, and its first figure, by its size or sized on the
    configured loss. One zone's follow a 0 where the upper floor's would be."""
    power, design_dt, load = p.max_electrical_power * p.cop_nominal_floored, p.emitter_design_delta_t_floored, configured_loss(p) * DESIGN_LIFT_K
    entries, none = _entry_circuits(p, floor_slabs(p)), () if p.two_zone_enabled else (0.0,)
    return ((*none, *(share * power / design_dt for _, _, share, _ in entries)),
            (*none, *(_first_value(one, share * load, slab) for _, one, share, slab in entries)))


def start_uas(p: ThermalParameters) -> tuple[float, ...]:
    """Each circuit's kW/K before any sample: a zone's first figures, or its nameplate ones where those sum to less.

    Neither is measured, and a belief too strong leaves the rooms cold where one too weak costs money. A zone
    whose every size is told keeps its first figure: that is a fact about the emitter, the nameplate one about the pump."""
    entries = _entry_circuits(p, floor_slabs(p))
    rated, firsts = (end[-len(entries):] for end in emitter_ends(p))
    out: list[float] = []
    for zone in range(len(heat_shares(p))):
        mine = [k for k, entry in enumerate(entries) if entry[0] == zone]
        told = all(entries[k][1].size is not None for k in mine)
        weaker = firsts if told or sum(firsts[k] for k in mine) <= sum(rated[k] for k in mine) else rated
        out.extend(weaker[k] for k in mine)
    return tuple(out)


def _runs_on_law(p: ThermalParameters) -> bool:
    """Whether the emitters draw from the tank by their own law: behind a valve that throttles, but for the nameplate's own curve."""
    return not p.emitters_rated and mixing_valve.is_throttling(p.mixing_valve_mode)


def _raw_uas_and_bends(
    p: ThermalParameters, entries: Sequence[tuple[int, Emitter, float, Slab | None]], ids: tuple[str, ...],
) -> tuple[list[float], list[float]]:
    """Each circuit's kW/K before its water is asked for, and its bend. Behind a valve that is the first figure times its zone's
    learned strength, or :func:`start_uas` while the zone has none; else the heat is split by share, on straight lines."""
    if p.nzone_active or not _runs_on_law(p):
        power, design_dt = p.max_electrical_power * p.cop_nominal_floored, p.emitter_design_delta_t_floored
        return [share * power / design_dt * p.emitter_open_part for _, _, share, _ in entries], [0.0] * len(entries)
    learned = dict(p.emitter_output) if evidence_stay(p) is None else {}
    firsts = emitter_ends(p)[1][-len(entries):]
    return ([(first * learned[ids[zone]] if ids[zone] in learned else start) * p.emitter_open_part
             for (zone, _, _, _), first, start in zip(entries, firsts, start_uas(p))],
            [LAWS[one.kind].bend for _, one, _, _ in entries])


def emitter_circuits(p: ThermalParameters) -> tuple[Circuit, ...]:
    """The one owner of what the emitters take: every circuit, at the figure
    and the bend :func:`_raw_uas_and_bends` gives it.

    A circuit whose water stands gives nothing. The others keep their conductance
    behind a valve, scaled by ``p.emitter_open_part``; without one the pump's
    heat goes to them."""
    entries, ids = _entry_circuits(p, floor_slabs(p)), zone_ids(p.two_zone_enabled)
    uas, bends = _raw_uas_and_bends(p, entries, ids)
    water_map = dict(p.zone_water_moves)
    moves = [
        water_map.get(ids[zone], True) and (one.kind != EMITTER_FAN_CONVECTORS or ids[zone] not in p.still_fans)
        for zone, one, _, _ in entries
    ]
    if p.still_fans or p.zone_water_moves:
        uas = [ua * moving for ua, moving in zip(uas, moves)]
    total = sum(uas) if moved(p) else 0.0
    return tuple(
        Circuit(zone, one.kind, ua / total if total else share, ua, bend, slab, moving)
        for (zone, one, share, slab), ua, bend, moving in zip(entries, uas, bends, moves))


def moved(p: ThermalParameters) -> bool:
    """Whether the circuits give anything but the nameplate figure."""
    return bool(p.still_fans or p.zone_water_moves) or p.emitter_open_part != 1.0 or (not p.nzone_active and _runs_on_law(p))


def valve_ua(p: ThermalParameters, circuits: tuple[Circuit, ...] | None = None) -> float:
    """Every emitter's conductance behind a valve, kW/K: the circuits', or the zone groups' own; the nameplate's
    whole output at the design flow-to-zone difference where nothing moves it."""
    if p.nzone_active and _runs_on_law(p):
        return float(circuit_total(zone_conductances(p)))
    return sum(c.ua for c in circuits or emitter_circuits(p)) if moved(p) else nameplate_ua(p)


def circuit_total(terms: Sequence[Any]) -> Any:
    """Left-to-right sum of per-circuit terms: builtin ``sum`` compensates on
    exact floats and not on arrays, which would split the scalar step from its
    batch twin."""
    total = terms[0]
    for term in terms[1:]:
        total = total + term
    return total


def buffer_capacity(p: ThermalParameters) -> float:
    """The buffer tank's heat capacity, kWh/K, as every step integrates it:
    a vanishing configured mass falls back to the 35 L tank's 0.04."""
    c_buf = p.buffer_tank_thermal_mass
    return 0.04 if c_buf < 1e-6 else c_buf


def house_emitters(p: ThermalParameters) -> House:
    """This house's :class:`House`. A slab feeds around the valve in the layout that says so."""
    key = (
        p.two_zone_enabled, p.nzone_active, p.slab_fed_direct, p.mixing_valve_mode, p.valve_flow_written,
        p.emitters_rated, p.emitter_output, p.upper_floor_emitter, p.lower_floor_emitter, p.zone_emitters,
        p.still_fans, p.room_thermal_mass, p.slab_thermal_mass, p.slab_heat_transfer_floored,
        p.upper_floor_thermal_mass, p.lower_floor_thermal_mass, p.upper_floor_area_ratio, p.heated_area_m2,
        p.upper_slab_fit, p.upper_floor_heat_loss, p.lower_floor_heat_loss, p.heat_loss_coefficient,
        p.buffer_tank_thermal_mass, p.buffer_max_temp, p.max_electrical_power, p.cop_nominal_floored,
        p.emitter_design_delta_t_floored, p.radiator_power_fraction, p.one_store, p.second_source,
        p.emitter_open_part, p.zone_water_moves, p.zone_open_parts, p.zone_groups,
    )
    if (hit := _HOUSE_CACHE.get(key)) is not None:
        return hit
    floors, circuits, direct = floor_slabs(p), emitter_circuits(p), p.two_zone_enabled and p.slab_fed_direct
    ua = valve_ua(p, circuits)
    curve_ua = circuit_total([c.ua for c in circuits]) if p.two_zone_enabled else ua
    house = House(
        floors, circuits, tuple([c.zone if c.slab is None else len(floors) + c.zone for c in circuits]),
        tuple([direct and c.slab is not None for c in circuits]), tuple(circuit_masses(p, circuits)),
        len(circuits) == len(floors), max([c.bend for c in circuits]), ua, curve_ua, (), buffer_capacity(p))
    stiffness, air = _stiffness(p, house)
    out = house._replace(
        through=tuple(through_slabs(house, [c.share * curve_ua for c in circuits])), stiffness=stiffness, air=air)
    return _cache_put(_HOUSE_CACHE, key, out)


def _stiffness(p: ThermalParameters, house: House) -> tuple[float, tuple[tuple[float, float], ...]]:
    """:class:`House`'s ``stiffness`` and ``air``, by each circuit's steepest slope behind the valve. Without
    a valve the tank passes the heat on, so nothing depends on what the circuits heat."""
    ua = house.ua if p.mixing_valve_mode in mixing_valve.THROTTLING_MODES else 0.0
    straight = [c.share * ua for c in house.circuits]
    slopes = [steepest_slope(kw_k, c.bend, p.buffer_max_temp) for kw_k, c in zip(straight, house.circuits)]
    worst, air = (ua + circuit_total([slope - kw_k for slope, kw_k in zip(slopes, straight)])) / house.c_buf, []
    masses = (p.upper_floor_thermal_mass, p.lower_floor_thermal_mass) if p.two_zone_enabled else (p.room_thermal_mass,)
    for slab, ua_zone, ua_air, mass in zip(house.floors, *zone_heat(house, slopes), masses):
        if slab is not None:
            worst, ua_zone = max(worst, (slab.transfer + (ua_zone - ua_air)) / slab.mass), slab.transfer + ua_air
        air.append((ua_zone, mass))
    return worst, tuple(air)


def opened_house(p: ThermalParameters, state: ThermalState) -> tuple[House, ThermalState]:
    """This house's emitters and ``state`` with its slabs: what a caller that steps the model itself takes once before its loop."""
    house = house_emitters(p)
    fl = house.floors
    if len(fl) < 2 or fl[0] is None or state.upper_slab_temperature is not None:
        return house, state
    return house, with_upper_slab(fl, state)




def zone_heat(house: House, heats: Any) -> tuple[list[Any], list[Any]]:
    """The circuits' ``heats``, kW, as each zone gets them: all of it, and what of it heats the
    air beside a slab, 0 where the zone's circuits heat one thing."""
    if house.alone:
        return heats, [0.0] * len(heats)
    every: list[Any] = [0.0] * len(house.floors)
    beside: list[Any] = [0.0] * len(house.floors)
    for c, kw in zip(house.circuits, heats):
        every[c.zone] = every[c.zone] + kw
        if c.slab is None and house.floors[c.zone] is not None:
            beside[c.zone] = beside[c.zone] + kw
    return every, beside




def zone_conductances(p: ThermalParameters) -> list[float]:
    """Each zone's conductance behind a valve, kW/K, in the zones' order: for groups their learned
    conductances, or :func:`nzone_start_uas` behind a valve and shares of the nameplate total without; else the sum of its circuits.
    Closed circuits (``zone_water_moves`` false) draw 0.0; partially calling groups scale
    by ``zone_open_parts`` (or ``emitter_open_part`` when unset)."""
    if p.nzone_active:
        learned = dict(p.emitter_output) if _runs_on_law(p) and not p.one_store and not p.second_source else {}
        moves = dict(p.zone_water_moves)
        open_parts = dict(p.zone_open_parts)
        out: list[float] = []
        for group, unlearned in zip(p.zone_groups, nzone_start_uas(p) if _runs_on_law(p) else nzone_nameplate_uas(p)):
            if not moves.get(group.group_id, True):
                out.append(0.0)
                continue
            if group.group_id in learned:
                part = open_parts.get(group.group_id, p.emitter_open_part)
                out.append(nzone_first_ua(p, group) * float(learned[group.group_id]) * part)
            else:
                out.append(unlearned * p.emitter_open_part)
        return out
    return zone_heat(house := house_emitters(p), [c.ua for c in house.circuits])[0]


def through_slabs(house: House, uas: list[float]) -> list[Any]:
    """The conductance from the water to each zone's air, kW/K: its circuits', one that heats a slab in series with it."""
    return zone_heat(house, [
        ua if c.slab is None else ua * c.slab.transfer / (ua + c.slab.transfer) for ua, c in zip(uas, house.circuits)])[0]


def circuit_masses(p: ThermalParameters, circuits: tuple[Circuit, ...]) -> list[float]:
    """The mass each circuit heats, kWh/K: its slab, or its zone's air."""
    air = (p.upper_floor_thermal_mass, p.lower_floor_thermal_mass) if p.two_zone_enabled else (p.room_thermal_mass,)
    return [air[c.zone] if c.slab is None else c.slab.mass for c in circuits]


def still_fans(reader: Any, p: ThermalParameters) -> tuple[str, ...]:
    """The zones whose fan convectors read off now. Only a usable ``off`` counts:
    a fan with no entity, or none that can be read, is taken as running."""
    if p.nzone_active:
        return ()
    reads = [
        (zone, reader.read_bool(CONF_UPPER_FAN_ENTITY) if zone == "upper" else reader.read_bool(CONF_LOWER_FAN_ENTITY))
        for zone, entries in zip(zone_ids(p.two_zone_enabled), zone_entries(p))
        if any(one.kind == EMITTER_FAN_CONVECTORS for one in entries)
    ]
    return tuple(zone for zone, read in reads if read.ok and read.flag is False)


def emitter_setup(config: Mapping[str, Any], parsed: EntryConfig, two_zone: bool) -> dict[str, Any]:
    """The ``ThermalParameters`` fields :func:`evidence_stay` and the written flow read, off the entry: ``parsed``'s where it carries the key, else ``config``'s."""
    upper, lower = (a if (a := config.get(key)) in (EMITTER_FLOOR, EMITTER_RADIATORS) else None for key in (CONF_UPPER_EMITTER, CONF_LOWER_EMITTER))
    return {
        "upper_floor_emitter": upper,
        "lower_floor_emitter": lower,
        "zone_emitters": read_zone_emitters(config.get(CONF_ZONE_EMITTERS))[0],
        "floor_return_loop": answer if two_zone and (answer := config.get(CONF_FLOOR_RETURN_LOOP)) in (LOOP_UPPER, LOOP_LOWER) else None,
        "valve_flow_written": config.get(CONF_MIXING_VALVE_MODE) == mixing_valve.MODE_SMART_WRITE
        and bool(parsed.mixing_valve_write_entity)
        and parsed.mixing_valve_write_target_kind == mixing_valve.WRITE_TARGET_FLOW
        and not mixing_valve.flow_needs_two_zone(parsed.mixing_valve_write_target_kind, two_zone),
    }


#: Minimum house-loop flow counted as moving water, kg/s (matches ``flow_meter.MIN_RUN_FLOW_KG_S``).
LOOP_MIN_FLOW_KG_S: Final = 0.02


def loop_running(reader: Any) -> bool | None:
    """Whether the space loop's water reads as moving now, None where nothing shows it (#4239, note 2; #5016).

    The space circulation pump's entity and the house circuit's flow meter are asked: either one that reads off, or
    below :data:`LOOP_MIN_FLOW_KG_S`, says it stands, and unreadable entities say nothing.
    """
    seen = None
    read_bool = getattr(reader, "read_bool", None)
    if read_bool is not None:
        pump = read_bool(CONF_SPACE_PUMP_ENTITY)
        if pump.ok and pump.flag is False:
            return False
        seen = True if pump.ok and pump.flag else None
    read_flow = getattr(reader, "read_flow_kg_s", None) or getattr(reader, "read", None)
    if read_flow is None:
        return seen
    try:
        flow = read_flow(CONF_HOUSE_FLOW_METER_ENTITY)
    except KeyError:
        return seen
    val = getattr(flow, "ok_value", getattr(flow, "value", None))
    return val >= LOOP_MIN_FLOW_KG_S if flow.ok and val is not None else seen


def loop_stopped(reader: Any) -> bool:
    """Whether the space loop reads stopped now: :func:`loop_running`'s no, never its silence."""
    return loop_running(reader) is False
