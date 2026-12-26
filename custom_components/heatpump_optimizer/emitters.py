"""What the emitters behind a mixing valve take from the store: one owner of the figure.

The nameplate output over 15 K makes a house's emitters several times too strong
where the pump is large for the house; the figure sized on the house's own loss
is the other end. ``ThermalParameters.emitter_evidence`` says where between them
this house has shown itself to be (R12-OWNER-EMITTER-CONDUCTANCE)."""

from __future__ import annotations

import math
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, NamedTuple

import numpy as np

from . import mixing_valve
from .const import (
    CONF_HYBRID_SOURCE_ENABLED, CONF_LOWER_EMITTER, CONF_MIXING_VALVE_MODE, CONF_UPPER_EMITTER, EMITTER_FLOOR, EMITTER_RADIATORS,
)
from .room_source import configured as room_source_configured
from .wood_fuel import wood_furnace_on
from .zone_groups import zone_arrays

if TYPE_CHECKING:
    from .entry_config import EntryConfig
    from .thermal_model import ThermalParameters

#: The design day the first value is sized on: 21 degC inside, -15 degC outside.
DESIGN_LIFT_K = 36.0
#: Flow over room on that day, K: radiators at a 55 degC flow, floors at 35 degC.
RADIATOR_DESIGN_DELTA_T_K = 34.0
FLOOR_DESIGN_DELTA_T_K = 14.0
#: A radiator's conductance at half its design heat, as a part of that at full (exponent 1.3).
RADIATOR_HALF_LOAD = 0.5 ** (0.3 / 1.3)
#: A slab or loop too weak for the wanted output is met by at most this many times that output.
SERIES_CAP = 4.0
#: The hottest flow the plan may ask of a valve with a floor circuit behind it, degC.
FLOOR_FLOW_MAX_C = 45.0


class Emitters(NamedTuple):
    """The emitters behind a valve, kW/K: each circuit's conductance, all of them, and the radiators' part."""

    radiators: float
    floor: float
    total: float
    radiator_share: float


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
        ("wood", p.wood_furnace),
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
    with the slab or loop ``series_kw_k`` it heats through (None: straight to the air)."""
    want = load_kw / RADIATOR_DESIGN_DELTA_T_K * RADIATOR_HALF_LOAD if radiators else load_kw / FLOOR_DESIGN_DELTA_T_K
    if series_kw_k is None:
        return want
    return min(want * series_kw_k / (series_kw_k - want) if series_kw_k > want else math.inf, SERIES_CAP * want)


def configured_loss(p: ThermalParameters) -> float:
    """The house's loss as configured, kW/K: no learned scale, whose replays spend the figure sized on it."""
    return p.upper_floor_heat_loss + p.lower_floor_heat_loss if p.two_zone_enabled else p.heat_loss_coefficient


def emitter_ends(p: ThermalParameters) -> tuple[tuple[float, float], tuple[float, float]]:
    """The (radiators, floor) kW/K at evidence 0, the nameplate's, and at 1, sized
    on the configured loss. One zone is one circuit, on the slab, of its stored kind."""
    today, slab, load = nameplate_emitters(p), p.slab_heat_transfer_floored, configured_loss(p) * DESIGN_LIFT_K
    if not p.two_zone_enabled:
        return (0.0, today.total), (0.0, _first_circuit(load, p.lower_floor_emitter == EMITTER_RADIATORS, slab))
    share = p.radiator_power_fraction
    return (today.radiators, today.floor), (_first_circuit(share * load, True, None), _first_circuit((1.0 - share) * load, False, slab))


def emitter_circuits(p: ThermalParameters) -> Emitters:
    """The one owner of what the emitters behind a valve take: the nameplate's
    figure moved towards the first value by ``p.emitter_evidence``, each circuit
    on a log scale. At 0, or where :func:`evidence_stay` names a reason, the
    nameplate expression itself."""
    if p.emitter_evidence <= 0.0 or evidence_stay(p) is not None:
        return nameplate_emitters(p)
    e = p.emitter_evidence
    radiators, floor = (a ** (1.0 - e) * b ** e for a, b in zip(*emitter_ends(p)))
    return Emitters(radiators, floor, radiators + floor, radiators / (radiators + floor))


def zone_conductances(p: ThermalParameters) -> np.ndarray:
    """Each zone's circuit behind the valve, kW/K, in the order of the zones."""
    legacy = getattr(p, "legacy", p)  # the spike's arm only: a switched house stores no groups, so part 4 has no such line
    if legacy.emitter_evidence <= 0.0 or evidence_stay(legacy) is not None:
        return nameplate_emitters(p).total * zone_arrays(p.zone_groups).emitter_share
    circuits = emitter_circuits(legacy)
    return np.array(circuits[:2] if p.two_zone_enabled else [circuits.total])


def radiator_share(p: ThermalParameters) -> float:
    """The radiators' part of :func:`emitter_circuits`' total; the configured share where no evidence moved it."""
    return p.radiator_power_fraction if p.emitter_evidence <= 0.0 else emitter_circuits(p).radiator_share


def emitter_setup(config: Mapping[str, Any], parsed: EntryConfig) -> dict[str, Any]:
    """The ``ThermalParameters`` fields :func:`evidence_stay` and the written flow read, off the entry: ``parsed``'s where it carries the key, else ``config``'s."""
    upper, lower = (a if (a := config.get(key)) in (EMITTER_FLOOR, EMITTER_RADIATORS) else None for key in (CONF_UPPER_EMITTER, CONF_LOWER_EMITTER))
    return {
        "upper_floor_emitter": upper,
        "lower_floor_emitter": lower,
        "wood_furnace": wood_furnace_on(config),
        "second_source": bool(config.get(CONF_HYBRID_SOURCE_ENABLED)) or room_source_configured(config),
        "valve_flow_written": config.get(CONF_MIXING_VALVE_MODE) == mixing_valve.MODE_SMART_WRITE
        and bool(parsed.mixing_valve_write_entity)
        and parsed.mixing_valve_write_target_kind == mixing_valve.WRITE_TARGET_FLOW,
    }
