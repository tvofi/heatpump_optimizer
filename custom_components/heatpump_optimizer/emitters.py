"""What each floor's emitters are, what they heat, and what they take from the store: one owner.

A floor's answer is its kind. Radiators heat that floor's air; floor heating
heats that floor's slab (:func:`floor_slabs`).

The nameplate output over 15 K makes a house's emitters several times too strong
where the pump is large for the house; the figure sized on the house's own loss
is the other end. ``ThermalParameters.emitter_evidence`` says where between them
this house has shown itself to be (R12-OWNER-EMITTER-CONDUCTANCE)."""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import replace
from typing import TYPE_CHECKING, Any, Literal, NamedTuple

from . import mixing_valve
from .const import (
    CONF_HYBRID_SOURCE_ENABLED, CONF_LOWER_EMITTER, CONF_MIXING_VALVE_MODE, CONF_UPPER_EMITTER, EMITTER_FLOOR, EMITTER_RADIATORS,
)

if TYPE_CHECKING:
    from .entry_config import EntryConfig
    from .thermal_model import ThermalParameters, ThermalState

#: The design day the first value is sized on: 21 degC inside, -15 degC outside.
DESIGN_LIFT_K = 36.0
#: Flow over room on that day, K: radiators at a 55 degC flow, floors at 35 degC.
RADIATOR_DESIGN_DELTA_T_K = 34.0
FLOOR_DESIGN_DELTA_T_K = 14.0
#: A radiator's conductance at half its design heat, as a part of that at full (exponent 1.3).
RADIATOR_HALF_LOAD = 0.5 ** (0.3 / 1.3)
#: A slab too weak for the wanted output is met by at most this many times that output.
SERIES_CAP = 4.0
#: The hottest flow the plan may ask of a valve with a floor circuit behind it, degC.
FLOOR_FLOW_MAX_C = 45.0
#: A heated floor per m2: its slab's mass, kWh/K, and what that passes on to the room, kW/K.
SLAB_MASS_PER_M2 = 0.045
SLAB_TRANSFER_PER_M2 = 0.010
#: The least mass a store may have, kWh/K: the steps divide by it.
THERMAL_MASS_FLOOR: float = 0.1


def floor_kinds(p: ThermalParameters) -> tuple[str, ...]:
    """Each zone's emitters: the upper floor's and the lower's, or the one zone's.

    A house that never answered for both floors has radiators above and floor
    heating below; one zone without an answer has floor heating. So has a house of
    zone groups whatever it answered: each group carries its own kind."""
    if not p.two_zone_enabled:
        return (EMITTER_FLOOR if p.nzone_active else p.lower_floor_emitter or EMITTER_FLOOR,)
    if p.nzone_active or p.upper_floor_emitter is None or p.lower_floor_emitter is None:
        return EMITTER_RADIATORS, EMITTER_FLOOR
    return p.upper_floor_emitter, p.lower_floor_emitter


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


def floor_slabs(p: ThermalParameters) -> Floors:
    """The one answer to which floor has a slab; zone groups carry their own.

    The lower slab is the stored pair. The upper one follows from its floor's area, scaled
    as a fit scaled the stored pair: one sensor cannot tell two slabs apart. Memoised on
    its inputs, as the parameters' own are: a valved step asks for it."""
    key = (p.two_zone_enabled, p.nzone_active, p.upper_floor_emitter, p.lower_floor_emitter, p.slab_thermal_mass,
           p.slab_heat_transfer, p.heated_area_m2, p.upper_floor_area_ratio, p.upper_slab_fit)
    if p._slabs_memo is not None and p._slabs_memo[0] == key:
        return p._slabs_memo[1]
    kinds = floor_kinds(p)
    m2, (mass_fit, transfer_fit) = p.heated_area_m2 * p.upper_floor_area_ratio, p.upper_slab_fit
    every = (
        Slab(0, max(SLAB_MASS_PER_M2 * m2 * mass_fit, THERMAL_MASS_FLOOR), max(SLAB_TRANSFER_PER_M2 * m2 * transfer_fit, 1e-6),
             "upper_slab_temperature", "upper_slab"),
        Slab(len(kinds) - 1, p.slab_thermal_mass, p.slab_heat_transfer_floored, "slab_temperature", "slab"))
    floors = tuple(slab if kind == EMITTER_FLOOR else None for kind, slab in zip(kinds, every[-len(kinds):]))
    p._slabs_memo = (key, floors)
    return floors


def slabs(p: ThermalParameters) -> tuple[Slab, ...]:
    """The house's slabs, the upper floor's first."""
    return tuple(slab for slab in floor_slabs(p) if slab is not None)


def with_upper_slab(floors: Floors, state: ThermalState) -> ThermalState:
    """``state`` with the upper slab a house of ``floors`` has: 1 K over the room where none was kept yet."""
    if len(floors) < 2 or floors[0] is None or state.upper_slab_temperature is not None:
        return state
    return replace(state, upper_slab_temperature=state.room_temperature + 1.0)


def circuit_nodes(floors: Floors, state: ThermalState) -> tuple[Any, ...]:
    """The temperature each zone's circuit heats in ``state``: its slab's, or its air's."""
    state = with_upper_slab(floors, state)
    air = (state.upper_floor_temperature, state.lower_floor_temperature) if len(floors) > 1 else (state.room_temperature,)
    return tuple([a if slab is None else getattr(state, slab.field) for slab, a in zip(floors, air)])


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
    """Those of the slab the floor-return sensor reads: the lower floor's, or the only one's. The model alone moves the other."""
    return tuple(field for field in slab_fields(p) if len(slabs(p)) < 2 or field == "slab_temperature")


def kept_slabs(floors: Floors, nodes: tuple[Any, Any], held: Any) -> tuple[Any, Any]:
    """The two floors' slabs of what their circuits heat, as the state and the tracks keep them, ``(slab, upper_slab)``:
    the first is the lower floor's, or the upper's where only that exists, and ``held`` where there is none."""
    upper, lower = nodes
    if floors[0] is None:
        return held if floors[1] is None else lower, None
    return upper if floors[1] is None else lower, upper


def fed_direct(p: ThermalParameters, floors: Floors) -> tuple[bool, ...]:
    """Which zones' circuits drink raw tank water: the slabs, in the layout that feeds them around the valve."""
    direct = p.slab_fed_direct
    return tuple([direct and slab is not None for slab in floors])


def heat_shares(p: ThermalParameters) -> tuple[float, ...]:
    """Each zone's part of the pump's heat, in zone order."""
    return (p.radiator_power_fraction, 1.0 - p.radiator_power_fraction) if p.two_zone_enabled else (1.0,)


def upper_heat_share(stored: float, ratio: float, answers: tuple[str | None, str | None]) -> float:
    """The upper floor's part of the heat, from the stored share and that floor's part of the area.

    The setup once stored the radiators' part instead: 0 or 1 where both floors have one kind, the lower
    floor's part where the radiators are below. With both floors answered, that figure, or a 0 or 1 an older answer left,
    reads as the area's part, rounded as the setup stores it. Any other number is the user's."""
    if None in answers:
        return stored
    old = sum(part for part, kind in zip((ratio, 1.0 - ratio), answers) if kind == EMITTER_RADIATORS)
    return round(ratio, 2) if stored in (0.0, 1.0, round(old, 2)) else stored


class Emitters(NamedTuple):
    """The emitters behind a valve, kW/K: each floor's circuit, all of them, and the upper floor's part. One zone reads the total."""

    upper: float
    lower: float
    total: float
    upper_share: float


def evidence_stay(p: ThermalParameters) -> str | None:
    """Why this house keeps the nameplate conductance whatever its tank shows, or None.

    Each is a plant whose draw the evidence cannot read or whose split the model
    has wrong, so a truer total would steer it nowhere better."""
    share, answers = p.radiator_power_fraction, (p.upper_floor_emitter, p.lower_floor_emitter)
    return next((why for why, stays in (
        ("no_valve", not mixing_valve.is_throttling(p.mixing_valve_mode)),
        ("zone_groups", p.nzone_active),
        ("direct_slab", p.slab_fed_direct),
        ("combi", p.dhw_combi_tank_enabled),
        ("second_source", p.second_source),
        ("emitters_unanswered", p.two_zone_enabled and None in answers),
        ("one_kind_two_floors", p.two_zone_enabled and (answers[0] == answers[1] or not 0.0 < share < 1.0)),
    ) if stays), None)


def nameplate_emitters(p: ThermalParameters) -> Emitters:
    """The nameplate output over the design flow-to-zone difference, split by the configured share."""
    share, power, design_dt = p.radiator_power_fraction, p.max_electrical_power * p.cop_nominal_floored, p.emitter_design_delta_t_floored
    return Emitters(share * power / design_dt, (1.0 - share) * power / design_dt, power / design_dt, share)


def _first_circuit(load_kw: float, radiators: bool, series_kw_k: float | None) -> float:
    """The conductance, kW/K, that gives ``load_kw`` on the design day, together
    with the slab ``series_kw_k`` it heats through (None: straight to the air)."""
    want = load_kw / RADIATOR_DESIGN_DELTA_T_K * RADIATOR_HALF_LOAD if radiators else load_kw / FLOOR_DESIGN_DELTA_T_K
    if series_kw_k is None:
        return want
    return min(want * series_kw_k / (series_kw_k - want) if series_kw_k > want else math.inf, SERIES_CAP * want)


def configured_loss(p: ThermalParameters) -> float:
    """The house's loss as configured, kW/K: no learned scale, whose replays spend the figure sized on it."""
    return p.upper_floor_heat_loss + p.lower_floor_heat_loss if p.two_zone_enabled else p.heat_loss_coefficient


def emitter_ends(p: ThermalParameters) -> tuple[tuple[float, float], tuple[float, float]]:
    """The (upper, lower) kW/K at evidence 0, the nameplate's, and at 1, sized on the configured
    loss: each floor by its own kind, in series with its own slab. One zone is the lower."""
    today, load = nameplate_emitters(p), configured_loss(p) * DESIGN_LIFT_K
    first = [_first_circuit(share * load, slab is None, None if slab is None else slab.transfer)
             for share, slab in zip(heat_shares(p), floor_slabs(p))]
    return ((today.upper, today.lower), (first[0], first[1])) if p.two_zone_enabled else ((0.0, today.total), (0.0, first[0]))


def emitter_circuits(p: ThermalParameters) -> Emitters:
    """The one owner of what the emitters behind a valve take: the nameplate's
    figure moved towards the first value by ``p.emitter_evidence``, each circuit
    on a log scale. At 0, or where :func:`evidence_stay` names a reason, the
    nameplate expression itself."""
    if p.emitter_evidence <= 0.0 or evidence_stay(p) is not None:
        return nameplate_emitters(p)
    e = p.emitter_evidence
    upper, lower = (a ** (1.0 - e) * b ** e for a, b in zip(*emitter_ends(p)))
    return Emitters(upper, lower, upper + lower, upper / (upper + lower))


def zone_conductances(p: ThermalParameters) -> list[float]:
    """Each zone's conductance behind a valve, kW/K, in the zones' order: the stored groups' shares of the nameplate
    total (groups are a stay), two floors' circuits, or one zone's total. Readers take it, so a split has one owner."""
    circuits = emitter_circuits(p)
    if p.nzone_active:
        weights = [group.emitter_share for group in p.zone_groups]
        return [circuits.total * (weight / sum(weights)) for weight in weights]
    return [circuits.upper, circuits.lower] if p.two_zone_enabled else [circuits.total]


def emitter_setup(config: Mapping[str, Any], parsed: EntryConfig) -> dict[str, Any]:
    """The ``ThermalParameters`` fields :func:`evidence_stay` and the written flow read, off the entry: ``parsed``'s where it carries the key, else ``config``'s."""
    from .room_source import configured as room_source_configured  # here: it reads EntryConfig, whose zone groups read this module
    upper, lower = (a if (a := config.get(key)) in (EMITTER_FLOOR, EMITTER_RADIATORS) else None for key in (CONF_UPPER_EMITTER, CONF_LOWER_EMITTER))
    return {
        "upper_floor_emitter": upper,
        "lower_floor_emitter": lower,
        "second_source": bool(config.get(CONF_HYBRID_SOURCE_ENABLED)) or room_source_configured(config),
        "valve_flow_written": config.get(CONF_MIXING_VALVE_MODE) == mixing_valve.MODE_SMART_WRITE
        and bool(parsed.mixing_valve_write_entity)
        and parsed.mixing_valve_write_target_kind == mixing_valve.WRITE_TARGET_FLOW,
    }
