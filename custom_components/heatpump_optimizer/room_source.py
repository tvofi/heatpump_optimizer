"""Room-side heat sources outside the hydronic loop (#4244, joonas141).

Pure: no Home Assistant imports. Holds per-slot presets, estimation over
surface, power and on/off flag readings, B1-B4 forecast bounds, restart
store encoding, freeze facts, occupancy evidence and options refusals.
"""
from __future__ import annotations

import logging
import math
from collections.abc import Mapping
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Any
from weakref import WeakKeyDictionary

import numpy as np

from .const import (
    CONF_EXTERNAL_HEAT_ENTITY,
    CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY,
    CONF_ROOM_SOURCE_A_BURN_HOURS,
    CONF_ROOM_SOURCE_A_DECAY_HOURS,
    CONF_ROOM_SOURCE_A_FACTOR,
    CONF_ROOM_SOURCE_A_FIRING_KWH,
    CONF_ROOM_SOURCE_A_FLAG_ENTITY,
    CONF_ROOM_SOURCE_A_KIND,
    CONF_ROOM_SOURCE_A_POWER_ENTITY,
    CONF_ROOM_SOURCE_A_RATED_KW,
    CONF_ROOM_SOURCE_A_SURFACE_COEFF,
    CONF_ROOM_SOURCE_A_SURFACE_ENTITY,
    CONF_ROOM_SOURCE_A_ZONE,
    CONF_ROOM_SOURCE_B_BURN_HOURS,
    CONF_ROOM_SOURCE_B_DECAY_HOURS,
    CONF_ROOM_SOURCE_B_FACTOR,
    CONF_ROOM_SOURCE_B_FIRING_KWH,
    CONF_ROOM_SOURCE_B_FLAG_ENTITY,
    CONF_ROOM_SOURCE_B_KIND,
    CONF_ROOM_SOURCE_B_POWER_ENTITY,
    CONF_ROOM_SOURCE_B_RATED_KW,
    CONF_ROOM_SOURCE_B_SURFACE_COEFF,
    CONF_ROOM_SOURCE_B_SURFACE_ENTITY,
    CONF_ROOM_SOURCE_B_ZONE,
    CONF_WOOD_TANK_BOTTOM_ENTITY,
    CONF_WOOD_TANK_TOP_ENTITY,
    ROOM_SOURCE_INSTANT_KINDS,
    ROOM_SOURCE_SLOTS,
    ROOM_SOURCE_STORED_KINDS,
    ROOM_SOURCE_ZONE_BOTH,
    SURFACE_RANGE_C,
    finite_float,
)
from .drift import stored_instant, utc_elapsed_seconds
from .entry_config import EntryConfig
from .inputs import UNBOUNDED
from .learning_freeze import ACCOUNTED_ROOM_EVIDENCE, NO_EVIDENCE, Evidence
from .payload import RoomSourceSlot
from .zone_groups import zone_arrays

_LOGGER = logging.getLogger(__name__)

ROOM_SOURCE_STORE_VERSION = 1
ROOM_SOURCE_MAX_STORED_KWH = 500.0
FLAG_STALE_HOURS = 12.0
FORECAST_HORIZON_CAP_HOURS = 24.0
FORECAST_INSTANT_HOURS = 1.0
FORECAST_ENERGY_FRACTION = 0.8
# Part 2 (design D3b): the learned surface coefficient and decay time, used only
# while the entered option is empty. A step is a fraction of the observed error.
COEFF_ALPHA = 0.05
COEFF_WINDOW_SAMPLES = 96
COEFF_MIN_SAMPLES = 48
COEFF_MIN_EXCESS_SPREAD_K = 3.0
COEFF_RANGE_KW_PER_K = (0.005, 2.0)
COEFF_MIN_EXCESS_K = 5.0
COEFF_MIN_ZONE_WEIGHT = 0.25
TAU_ALPHA = 0.05
TAU_RANGE_H = (0.25, 48.0)
TAU_MIN_EXCESS_K = 3.0

_SLOT_FIELDS: Mapping[str, Mapping[str, str]] = {
    "a": {
        CONF_ROOM_SOURCE_A_KIND: "kind",
        CONF_ROOM_SOURCE_A_ZONE: "zone",
        CONF_ROOM_SOURCE_A_SURFACE_ENTITY: "surface",
        CONF_ROOM_SOURCE_A_POWER_ENTITY: "power",
        CONF_ROOM_SOURCE_A_FLAG_ENTITY: "flag",
        CONF_ROOM_SOURCE_A_SURFACE_COEFF: "surface_coeff",
        CONF_ROOM_SOURCE_A_FIRING_KWH: "firing_kwh",
        CONF_ROOM_SOURCE_A_BURN_HOURS: "burn_hours",
        CONF_ROOM_SOURCE_A_DECAY_HOURS: "decay_hours",
        CONF_ROOM_SOURCE_A_FACTOR: "factor",
        CONF_ROOM_SOURCE_A_RATED_KW: "rated_kw",
    },
    "b": {
        CONF_ROOM_SOURCE_B_KIND: "kind",
        CONF_ROOM_SOURCE_B_ZONE: "zone",
        CONF_ROOM_SOURCE_B_SURFACE_ENTITY: "surface",
        CONF_ROOM_SOURCE_B_POWER_ENTITY: "power",
        CONF_ROOM_SOURCE_B_FLAG_ENTITY: "flag",
        CONF_ROOM_SOURCE_B_SURFACE_COEFF: "surface_coeff",
        CONF_ROOM_SOURCE_B_FIRING_KWH: "firing_kwh",
        CONF_ROOM_SOURCE_B_BURN_HOURS: "burn_hours",
        CONF_ROOM_SOURCE_B_DECAY_HOURS: "decay_hours",
        CONF_ROOM_SOURCE_B_FACTOR: "factor",
        CONF_ROOM_SOURCE_B_RATED_KW: "rated_kw",
    },
}
_SLOT_CONF: Mapping[str, Mapping[str, str]] = {
    s: {role: key for key, role in fields.items()} for s, fields in _SLOT_FIELDS.items()
}

_FOREIGN_ENTITY_KEYS = (
    CONF_EXTERNAL_HEAT_ENTITY,
    CONF_WOOD_TANK_TOP_ENTITY,
    CONF_WOOD_TANK_BOTTOM_ENTITY,
    CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY,
)


@dataclass(frozen=True)
class _Preset:
    stored: bool
    tau_h: float = 0.0
    firing_kwh: float = 0.0
    burn_hours: float = 0.0
    surface_coeff: float = 0.0
    factor: float = 1.0
    rated_kw: float = 0.0


def _instant(factor: float = 1.0, rated_kw: float = 1.0) -> _Preset:
    return _Preset(False, factor=factor, rated_kw=rated_kw)


_PRESETS: Mapping[str, _Preset] = {
    "masonry": _Preset(True, tau_h=10.0, firing_kwh=30.0, burn_hours=2.0, surface_coeff=0.08, rated_kw=0.0),
    "stove": _Preset(True, tau_h=1.5, firing_kwh=8.0, burn_hours=1.5, surface_coeff=0.08, rated_kw=0.0),
    "fireplace": _Preset(True, tau_h=0.5, firing_kwh=5.0, burn_hours=1.5, surface_coeff=0.08, rated_kw=0.0),
    "other-stored": _Preset(True, tau_h=4.0, firing_kwh=15.0, burn_hours=1.5, surface_coeff=0.08, rated_kw=0.0),
    "air-to-air": _instant(factor=3.0, rated_kw=2.0),
    "electric-panel": _instant(),
    "other-instant": _instant(),
}


@dataclass(frozen=True)
class RoomSpec:
    """Resolved specification for one active room-source slot."""

    slot: str
    kind: str
    stored: bool
    zone: str
    surface_entity: str | None
    power_entity: str | None
    flag_entity: str | None
    surface_coeff: float
    firing_kwh: float
    burn_hours: float
    decay_hours: float
    factor: float
    rated_kw: float
    coeff_learned: bool = False
    tau_learned: bool = False


@dataclass(frozen=True)
class SlotState:
    """One slot's estimated state over the last observed interval."""

    release_kw: float = 0.0
    stored_kwh: float = 0.0
    core_lead_kwh: float = 0.0
    firing_since: datetime | None = None
    ignition_surface_c: float | None = None
    unknown: bool = False
    unknown_reason: str | None = None
    mean_kw: float = 0.0
    delivered_kwh: float = 0.0
    accuracy: str = "estimated"
    last_at: datetime | None = None
    excess_k: float | None = None
    mean_excess_k: float = 0.0
    coeff_kw_per_k: float | None = None
    coeff_samples: int = 0
    coeff_moments: tuple[float, float, float, float, float] | None = None
    tau_h: float | None = None
    tau_samples: int = 0


_STATES: WeakKeyDictionary[Any, dict[str, SlotState]] = WeakKeyDictionary()


def kind_is_stored(kind: str | None) -> bool:
    """Whether ``kind`` models thermal mass decay."""
    return kind in ROOM_SOURCE_STORED_KINDS


def kind_is_instant(kind: str | None) -> bool:
    """Whether ``kind`` delivers without thermal storage."""
    return kind in ROOM_SOURCE_INSTANT_KINDS


def preset_defaults(kind: str | None) -> dict[str, float]:
    """Default numbers for ``kind``, keyed by slot suffix."""
    p = _PRESETS.get(kind or "")
    if p is None:
        return {}
    if p.stored:
        return {
            "surface_coeff": p.surface_coeff, "firing_kwh": p.firing_kwh,
            "burn_hours": p.burn_hours, "decay_hours": p.tau_h, "rated_kw": p.rated_kw,
        }
    return {"factor": p.factor, "rated_kw": p.rated_kw}


def _positive_or(value: float | None, default: float, floor: float = 0.0) -> float:
    if value is None or not math.isfinite(value) or value <= floor:
        return default
    return float(value)


def _nonneg_or(value: float | None, default: float) -> float:
    if value is None or not math.isfinite(value) or value < 0.0:
        return default
    return float(value)


def _as_entry_config(config: Mapping[str, Any] | EntryConfig | None) -> EntryConfig:
    return EntryConfig.from_mapping(config or {})


def _slot_values(ec: EntryConfig, slot: str) -> tuple[Any, ...]:
    if slot == "a":
        return (
            ec.room_source_a_kind, ec.room_source_a_zone, ec.room_source_a_surface_entity,
            ec.room_source_a_power_entity, ec.room_source_a_flag_entity, ec.room_source_a_surface_coeff,
            ec.room_source_a_firing_kwh, ec.room_source_a_burn_hours, ec.room_source_a_decay_hours,
            ec.room_source_a_factor, ec.room_source_a_rated_kw,
        )
    return (
        ec.room_source_b_kind, ec.room_source_b_zone, ec.room_source_b_surface_entity,
        ec.room_source_b_power_entity, ec.room_source_b_flag_entity, ec.room_source_b_surface_coeff,
        ec.room_source_b_firing_kwh, ec.room_source_b_burn_hours, ec.room_source_b_decay_hours,
        ec.room_source_b_factor, ec.room_source_b_rated_kw,
    )


def specs(config: Mapping[str, Any] | EntryConfig | None) -> tuple[RoomSpec, ...]:
    """Active room-source slots from ``config``, in slot order."""
    ec = _as_entry_config(config)
    out: list[RoomSpec] = []
    for s in ROOM_SOURCE_SLOTS:
        kind, zone, surf, pwr, flg, coeff, fire, burn, decay, factor, rated = _slot_values(ec, s)
        preset = _PRESETS.get(kind)
        if preset is None:
            continue
        out.append(RoomSpec(
            slot=s,
            kind=kind,
            stored=preset.stored,
            zone=zone,
            surface_entity=surf if preset.stored else None,
            power_entity=pwr if not preset.stored else None,
            flag_entity=flg,
            surface_coeff=_nonneg_or(coeff, preset.surface_coeff),
            firing_kwh=_positive_or(fire, preset.firing_kwh),
            burn_hours=_positive_or(burn, preset.burn_hours, 1e-3),
            decay_hours=_positive_or(decay, preset.tau_h, 1e-3),
            factor=_nonneg_or(factor, preset.factor),
            rated_kw=_nonneg_or(rated, preset.rated_kw),
            coeff_learned=preset.stored and bool(surf) and not flg and coeff is None,
            tau_learned=preset.stored and bool(surf) and bool(flg) and decay is None,
        ))
    return tuple(out)


def learned_spec(spec: RoomSpec, st: SlotState | None) -> RoomSpec:
    """``spec`` with the slot's learned coefficient and decay time where the option is empty."""
    if st is None:
        return spec
    coeff = st.coeff_kw_per_k if spec.coeff_learned and st.coeff_kw_per_k is not None else spec.surface_coeff
    tau = st.tau_h if spec.tau_learned and st.tau_h is not None else spec.decay_hours
    return replace(spec, surface_coeff=coeff, decay_hours=tau)


def configured(config: Mapping[str, Any] | EntryConfig | None) -> bool:
    """Whether any room-source slot is configured."""
    return bool(specs(config))


#: Every room-source entity role, ``(config key, slot, role)`` in slot order:
#: the rows ``topology`` publishes as setup slots, keyed from here so the
#: slot table reads no room-source constant of its own.
ENTITY_ROLES: tuple[tuple[str, str, str], ...] = tuple(
    (_SLOT_CONF[s][role], s, role) for s in ROOM_SOURCE_SLOTS for role in ("surface", "power", "flag")
)


def read_entity_keys(config: Mapping[str, Any] | EntryConfig | None) -> frozenset[str]:
    """The entity keys the model reads on ``config``: per configured slot, its
    flag and the probe its kind runs on -- surface for a stored kind, power for
    an instant one, the split ``specs`` applies. Empty with no slot configured."""
    return frozenset(
        _SLOT_CONF[spec.slot][role]
        for spec in specs(config)
        for role in ("flag", "surface" if spec.stored else "power")
    )


def slot_active(config: Mapping[str, Any] | EntryConfig | None, slot: str) -> bool:
    """Whether ``slot`` has an active kind set."""
    return slot in _SLOT_CONF and _slot_values(_as_entry_config(config), slot)[0] in _PRESETS


def states_for(coord: Any) -> dict[str, SlotState]:
    """Mutable slot-state dict held for ``coord``."""
    try:
        return _STATES.setdefault(coord, {})
    except TypeError:
        return {}


def refusal(config: Mapping[str, Any] | EntryConfig | None) -> dict[str, str]:
    """Options errors keyed by form field: needs-input or shared entity (D1)."""
    ec = _as_entry_config(config)
    errors: dict[str, str] = {}
    foreign = {
        val for key in _FOREIGN_ENTITY_KEYS if isinstance((val := ec.raw.get(key)), str) and val
    }
    for spec in specs(ec):
        keys = _SLOT_CONF[spec.slot]
        has_probe = bool(spec.surface_entity if spec.stored else spec.power_entity)
        if not has_probe and not spec.flag_entity:
            errors[keys["kind"]] = "room_source_needs_input"
        candidates = (
            (keys["surface"], spec.surface_entity),
            (keys["power"], spec.power_entity),
            (keys["flag"], spec.flag_entity),
        )
        for field_key, entity_id in candidates:
            if entity_id:
                if entity_id in foreign:
                    errors[field_key] = "room_source_entity_shared"
                else:
                    foreign.add(entity_id)
    return errors


def _zone_weights(zone: str, params: Any) -> tuple[float, ...]:
    """The part of a source's heat each zone of ``params`` gets, one figure per zone.

    A house without groups has two columns, ``(upper, lower)``. ``zone`` is a
    group's id, or a floor: ``upper`` is the first zone and ``lower`` the
    second. Any other name, and a floor the house has not, is every zone by
    its floor area.
    """
    if groups := getattr(params, "zone_groups", ()):
        shares = tuple(zone_arrays(groups).area_share.tolist())
    elif getattr(params, "two_zone_enabled", False):
        upper = max(0.0, min(1.0, float(getattr(params, "upper_floor_area_ratio", 0.5))))
        shares = (upper, 1.0 - upper)
    else:
        return 0.5, 0.5
    places = {"upper": 0, "lower": 1, **{group.group_id: k for k, group in enumerate(groups)}}
    host = None if zone == ROOM_SOURCE_ZONE_BOTH else places.get(zone)
    if host is None or host >= len(shares):
        return shares
    return tuple(float(k == host) for k in range(len(shares)))


def _residual_weight(weights: tuple[float, ...], params: Any) -> float:
    """The part of a source's heat the house learner's residual reads.

    Of two floors the residual is the upper one's, so only the heat there. One
    zone's residual and zone groups' are the whole house's: all of it.
    """
    two_floors = getattr(params, "two_zone_enabled", False) and not getattr(params, "zone_groups", ())
    return weights[0] if two_floors else 1.0


def _integrate_flag_stored(
    spec: RoomSpec, prev_stored: float, firing_since: datetime | None, prev_at: datetime | None, now: datetime, dt_h: float,
) -> tuple[float, float, float]:
    """Integrate dE/dt = charge - E/tau cleanly across optional burn end."""
    tau = max(spec.decay_hours, 1e-3)
    if firing_since is None or dt_h <= 0.0:
        end_e = max(0.0, prev_stored * math.exp(-dt_h / tau))
        delivered = max(0.0, prev_stored - end_e)
        return end_e, delivered, end_e / tau
    t0_h = utc_elapsed_seconds(prev_at, firing_since) / 3600.0 if prev_at is not None else 0.0
    t0_h = max(0.0, t0_h)
    charge_kw = spec.firing_kwh / spec.burn_hours
    e = max(0.0, prev_stored)
    delivered = 0.0
    burn_left = max(0.0, spec.burn_hours - t0_h)
    burn_dt = min(dt_h, burn_left)
    decay = math.exp(-burn_dt / tau)
    e_next = charge_kw * tau + (e - charge_kw * tau) * decay
    delivered += max(0.0, charge_kw * burn_dt + e - e_next)
    e = max(0.0, e_next)
    tail_dt = dt_h - burn_dt
    e_next = e * math.exp(-tail_dt / tau)
    delivered += e - e_next
    e = e_next
    return e, delivered, e / tau


def _firing_clock(
    flg: Any, surf: Any, prev: SlotState, now: datetime, room_temp: float,
) -> tuple[datetime | None, float | None]:
    firing_since, ignition_surf = prev.firing_since, prev.ignition_surface_c
    if flg is None or not flg.ok:
        return firing_since, ignition_surf
    if not flg.flag:
        return None, None
    if firing_since is None:
        base_surf = surf.value if (surf is not None and surf.ok and surf.value is not None) else room_temp
        return now, base_surf
    return firing_since, ignition_surf


def _unknown_reason(
    surf: Any, pwr: Any, flg: Any, firing_since: datetime | None, now: datetime,
) -> str | None:
    if any(r is not None and not r.ok for r in (surf, pwr, flg)):
        return "probe_unusable"
    if firing_since is not None and utc_elapsed_seconds(now, firing_since) > FLAG_STALE_HOURS * 3600.0:
        return "flag_stuck_on"
    return None


def _step_instant(
    spec: RoomSpec, pwr: Any, flg: Any, firing_since: datetime | None,
    ignition_surf: float | None, accuracy: str, now: datetime, dt_h: float,
) -> SlotState:
    if pwr is not None and pwr.value is not None:
        release = max(0.0, float(pwr.value)) * spec.factor
    else:
        release = spec.rated_kw if (flg is not None and flg.flag) else 0.0
    return SlotState(
        release_kw=release, firing_since=firing_since, ignition_surface_c=ignition_surf,
        mean_kw=release, delivered_kwh=release * dt_h, accuracy=accuracy, last_at=now,
    )


def _step_stored(
    spec: RoomSpec, prev: SlotState, surf: Any, flg: Any, firing_since: datetime | None,
    ignition_surf: float | None, accuracy: str, room_temp: float, now: datetime, dt_h: float,
) -> SlotState:
    tau = max(spec.decay_hours, 1e-3)
    if surf is None:
        stored, delivered, release = _integrate_flag_stored(spec, prev.stored_kwh, firing_since, prev.last_at, now, dt_h)
        return SlotState(
            release_kw=release, stored_kwh=stored, firing_since=firing_since,
            mean_kw=delivered / dt_h if dt_h > 0.0 else release, delivered_kwh=delivered,
            accuracy=accuracy, last_at=now,
        )
    surf_val = float(surf.value)
    excess = max(0.0, surf_val - room_temp)
    surface_stored = spec.surface_coeff * excess * tau
    core_lead = 0.0
    if flg is not None:
        if flg.flag and firing_since is not None:
            elapsed_h = max(0.0, utc_elapsed_seconds(now, firing_since) / 3600.0)
            fired = spec.firing_kwh * min(1.0, elapsed_h / spec.burn_hours)
            rise = max(0.0, surf_val - (room_temp if ignition_surf is None else ignition_surf))
            core_lead = max(0.0, fired - spec.surface_coeff * rise * tau)
        else:
            core_lead = max(0.0, prev.core_lead_kwh * math.exp(-dt_h / tau))
    stored = surface_stored + core_lead
    release = stored / tau
    mean_kw = release if prev.last_at is None else 0.5 * (prev.release_kw + release)
    mean_excess = excess if prev.excess_k is None else 0.5 * (prev.excess_k + excess)
    return SlotState(
        release_kw=release, stored_kwh=stored, core_lead_kwh=core_lead,
        firing_since=firing_since, ignition_surface_c=ignition_surf,
        mean_kw=mean_kw, delivered_kwh=mean_kw * dt_h, accuracy=accuracy, last_at=now,
        excess_k=excess, mean_excess_k=mean_excess,
    )


def _read_slot_a(reader: Any, spec: RoomSpec) -> tuple[Any, Any, Any]:
    return (
        reader.read(CONF_ROOM_SOURCE_A_SURFACE_ENTITY, entity_id=spec.surface_entity) if spec.surface_entity else None,
        reader.read_power_kw(CONF_ROOM_SOURCE_A_POWER_ENTITY) if spec.power_entity else None,
        reader.read_bool(CONF_ROOM_SOURCE_A_FLAG_ENTITY, max_age_minutes=UNBOUNDED, entity_id=spec.flag_entity) if spec.flag_entity else None,
    )


def _read_slot_b(reader: Any, spec: RoomSpec) -> tuple[Any, Any, Any]:
    return (
        reader.read(CONF_ROOM_SOURCE_B_SURFACE_ENTITY, entity_id=spec.surface_entity) if spec.surface_entity else None,
        reader.read_power_kw(CONF_ROOM_SOURCE_B_POWER_ENTITY) if spec.power_entity else None,
        reader.read_bool(CONF_ROOM_SOURCE_B_FLAG_ENTITY, max_age_minutes=UNBOUNDED, entity_id=spec.flag_entity) if spec.flag_entity else None,
    )


def _step_slot(
    spec: RoomSpec, prev: SlotState, reader: Any, now: datetime, room_temp: float, dt_h: float,
) -> SlotState:
    surf, pwr, flg = _read_slot_a(reader, spec) if spec.slot == "a" else _read_slot_b(reader, spec)
    accuracy = "measured" if (not spec.stored and pwr is not None) else "estimated"
    firing_since, ignition_surf = _firing_clock(flg, surf, prev, now, room_temp)
    if (reason := _unknown_reason(surf, pwr, flg, firing_since, now)) is not None:
        return SlotState(unknown=True, unknown_reason=reason, firing_since=firing_since,
                         ignition_surface_c=ignition_surf, accuracy=accuracy, last_at=now)
    if not spec.stored:
        return _step_instant(spec, pwr, flg, firing_since, ignition_surf, accuracy, now, dt_h)
    return _step_stored(spec, prev, surf, flg, firing_since, ignition_surf, accuracy, room_temp, now, dt_h)


def observe_cycle(
    states: dict[str, SlotState], reader: Any, now: datetime, room_temp: float,
    config: Mapping[str, Any] | EntryConfig | None, *, dt_h: float | None = None,
) -> dict[str, SlotState]:
    """Advance all configured room-source slots for this cycle."""
    ec = _as_entry_config(config)
    active = specs(ec)
    if not active:
        states.clear()
        return {}
    default_dt = max(1e-3, float(getattr(ec, "optimization_interval", 30.0)) / 60.0)
    updated: dict[str, SlotState] = {}
    for spec in active:
        prev = states.get(spec.slot, SlotState())
        step_dt = float(dt_h) if dt_h is not None else (
            min(4.0, max(1e-3, utc_elapsed_seconds(now, prev.last_at) / 3600.0))
            if prev.last_at is not None else default_dt
        )
        nxt = _step_slot(learned_spec(spec, prev), prev, reader, now, float(room_temp), step_dt)
        nxt = _fold_tau(spec, prev, replace(
            nxt, coeff_kw_per_k=prev.coeff_kw_per_k, coeff_samples=prev.coeff_samples,
            coeff_moments=prev.coeff_moments, tau_h=prev.tau_h, tau_samples=prev.tau_samples,
        ), step_dt)
        warned = prev.unknown
        if nxt.unknown and not warned:
            _LOGGER.warning("Room source slot %s (%s) unreadable (%s); modelling zero release", spec.slot, spec.kind, nxt.unknown_reason)
        elif not nxt.unknown and prev.unknown:
            _LOGGER.info("Room source slot %s (%s) reading recovered", spec.slot, spec.kind)
        updated[spec.slot] = nxt
    states.clear()
    states.update(updated)
    return updated


def _clamp(value: float, bounds: tuple[float, float]) -> float:
    return min(bounds[1], max(bounds[0], value))


def _fold_tau(spec: RoomSpec, prev: SlotState, nxt: SlotState, dt_h: float) -> SlotState:
    """Fold the decay time from the surface's log cooling slope over a flag-off interval (D3b)."""
    if not spec.tau_learned or nxt.unknown or prev.unknown or prev.last_at is None:
        return nxt
    if prev.firing_since is not None or nxt.firing_since is not None:
        return nxt
    x0, x1 = prev.excess_k, nxt.excess_k
    if x0 is None or x1 is None or min(x0, x1) < TAU_MIN_EXCESS_K or x1 >= x0 or dt_h <= 0.0:
        return nxt
    tau = learned_spec(spec, prev).decay_hours
    tau = _clamp(tau + TAU_ALPHA * (_clamp(dt_h / math.log(x0 / x1), TAU_RANGE_H) - tau), TAU_RANGE_H)
    return replace(nxt, tau_h=tau, tau_samples=prev.tau_samples + 1)


def fold_coefficient(
    states: dict[str, SlotState], config: Mapping[str, Any] | EntryConfig | None, params: Any,
    residual_k: float, capacity_kwh_per_k: float, dt_h: float,
) -> str | None:
    """Fold one slot's learned surface coefficient from the house learner's accepted residual (D3b).

    The source heat the residual implies is its heat ``residual * capacity / dt`` plus the
    coefficient's own release. It is regressed on the slot's mean surface excess over a running
    window. The slope is the coefficient and the intercept takes the house loss's error, so the
    two learners do not trade one residual. Only while one slot releases; returns the slot folded.
    """
    rows = _active_weighted(config, states, params)
    if dt_h <= 0.0 or capacity_kwh_per_k <= 0.0 or not math.isfinite(residual_k):
        return None
    if sum(_is_releasing(st) for _spec, st, _weights in rows) != 1:
        return None
    for spec, st, weights in rows:
        weight = _residual_weight(weights, params)
        if not (spec.coeff_learned and _is_releasing(st)) or st.mean_excess_k < COEFF_MIN_EXCESS_K or weight < COEFF_MIN_ZONE_WEIGHT:
            continue
        coeff, x = learned_spec(spec, st).surface_coeff, st.mean_excess_k
        z = residual_k * capacity_kwh_per_k / dt_h / weight + coeff * x
        n, mx, mz, mxx, mxz = st.coeff_moments or (0.0, 0.0, 0.0, 0.0, 0.0)
        w = max(1.0 / (n + 1.0), 1.0 / COEFF_WINDOW_SAMPLES)
        mx, mz, mxx, mxz = mx + w * (x - mx), mz + w * (z - mz), mxx + w * (x * x - mxx), mxz + w * (x * z - mxz)
        var = mxx - mx * mx
        if n + 1.0 >= COEFF_MIN_SAMPLES and var >= COEFF_MIN_EXCESS_SPREAD_K ** 2:
            coeff = _clamp(coeff + COEFF_ALPHA * ((mxz - mx * mz) / var - coeff), COEFF_RANGE_KW_PER_K)
        states[spec.slot] = replace(st, coeff_kw_per_k=coeff, coeff_samples=st.coeff_samples + 1,
                                    coeff_moments=(n + 1.0, mx, mz, mxx, mxz))
        return spec.slot
    return None


def _active_weighted(
    config: Mapping[str, Any] | EntryConfig | None,
    states: Mapping[str, SlotState],
    params: Any,
) -> list[tuple[RoomSpec, SlotState, tuple[float, ...]]]:
    active = specs(config)
    if not active or not states:
        return []
    return [
        (learned_spec(spec, st), st, _zone_weights(spec.zone, params))
        for spec in active if (st := states.get(spec.slot)) is not None and not st.unknown
    ]


def interval_kw(
    states: Mapping[str, SlotState], config: Mapping[str, Any] | EntryConfig | None, params: Any = None,
) -> tuple[float, ...] | None:
    """Mean kW per zone delivered in the last interval, in ``_zone_weights``' columns; None if inactive/unknown/zero."""
    rows = [[st.mean_kw * w for w in weights] for _spec, st, weights in _active_weighted(config, states, params)
            if st.mean_kw > 0.0]
    zones = tuple(sum(column) for column in zip(*rows))
    return zones if any(kw > 0.0 for kw in zones) else None


def _fill_horizon(n_steps: int, dt_hours: float, cap_h: float, step_at: Any) -> np.ndarray | None:
    out = np.zeros(n_steps, dtype=float)
    for i in range(n_steps):
        t0 = i * dt_hours
        if t0 >= cap_h or (val := step_at(t0, min(t0 + dt_hours, cap_h))) is None:
            break
        out[i] = val
    return out if bool(np.any(out > 0.0)) else None


def _instant_forecast(st: SlotState, step_cap: float, n_steps: int, dt_hours: float) -> np.ndarray | None:
    if st.release_kw <= 0.0:
        return None
    p_val = min(st.release_kw, step_cap) if step_cap > 0.0 else st.release_kw
    return _fill_horizon(
        n_steps, dt_hours, FORECAST_INSTANT_HOURS,
        lambda t0, _t1: p_val * min(1.0, (FORECAST_INSTANT_HOURS - t0) / dt_hours),
    )


def _stored_forecast(spec: RoomSpec, st: SlotState, step_cap: float, n_steps: int, dt_hours: float) -> np.ndarray | None:
    if st.stored_kwh <= 0.0:
        return None
    tau = max(spec.decay_hours, 1e-3)
    cap_h = min(3.0 * tau, FORECAST_HORIZON_CAP_HOURS)
    rem = [st.stored_kwh * FORECAST_ENERGY_FRACTION]

    def _step(t0: float, t1: float) -> float | None:
        if rem[0] <= 0.0:
            return None
        step_e = st.stored_kwh * (math.exp(-t0 / tau) - math.exp(-t1 / tau))
        if step_cap > 0.0:
            step_e = min(step_e, step_cap * dt_hours)
        step_e = min(step_e, rem[0])
        rem[0] -= step_e
        return step_e / dt_hours

    return _fill_horizon(n_steps, dt_hours, cap_h, _step)


def slot_forecast(spec: RoomSpec, st: SlotState, n_steps: int, dt_hours: float) -> np.ndarray | None:
    """Bounded per-step kW series for one slot (B1-B3)."""
    if st.unknown or n_steps <= 0 or dt_hours <= 0.0:
        return None
    step_cap = max(st.release_kw, spec.rated_kw)
    if not spec.stored:
        return _instant_forecast(st, step_cap, n_steps, dt_hours)
    return _stored_forecast(spec, st, step_cap, n_steps, dt_hours)


def forecast(
    states: Mapping[str, SlotState], config: Mapping[str, Any] | EntryConfig | None, params: Any,
    n_steps: int, dt_hours: float, *, cooling: bool,
) -> np.ndarray | None:
    """Bounded room-heat forecast kW, a row per step in ``_zone_weights``' columns, or None (B1-B4)."""
    if cooling or n_steps <= 0:
        return None
    out = np.zeros((n_steps, len(_zone_weights(ROOM_SOURCE_ZONE_BOTH, params))), dtype=float)
    for spec, st, weights in _active_weighted(config, states, params):
        if (series := slot_forecast(spec, st, n_steps, dt_hours)) is not None:
            out += series[:, None] * np.array(weights)
    return out if bool(np.any(out > 0.0)) else None


def _is_releasing(st: SlotState | None) -> bool:
    return st is not None and not st.unknown and st.mean_kw > 0.05


def freeze_fields(states: Mapping[str, SlotState], config: Mapping[str, Any] | EntryConfig | None) -> dict[str, bool]:
    """``learning_freeze.Facts`` fields for room sources; empty when unconfigured."""
    active = specs(config)
    if not active:
        return {}
    releasing = any(_is_releasing(states.get(spec.slot)) for spec in active)
    unknown = any(
        (st := states.get(spec.slot)) is None or st.unknown
        for spec in active
    )
    return {"room_source_releasing": releasing, "room_source_unknown": unknown}


def occupancy_evidence(states: Mapping[str, SlotState]) -> Evidence:
    """Internal-gains evidence: accounted only while every releasing slot is measured."""
    releasing = [st for st in states.values() if _is_releasing(st)]
    if releasing and all(st.accuracy == "measured" for st in releasing):
        return ACCOUNTED_ROOM_EVIDENCE
    return NO_EVIDENCE


def dump(states: Mapping[str, SlotState], config: Mapping[str, Any] | EntryConfig | None, now: datetime) -> dict[str, Any]:
    """Serialize stored state for ``store.DOMAINS['room_source']``."""
    active = {spec.slot: spec for spec in specs(config)}
    out: dict[str, Any] = {}
    for s, spec in active.items():
        if not spec.stored or (st := states.get(s)) is None:
            continue
        learned = _dump_learned(st)
        if st.unknown and not learned:
            continue
        out[s] = {
            "stored_kwh": 0.0 if st.unknown else round(max(0.0, float(st.stored_kwh)), 4),
            "core_lead_kwh": 0.0 if st.unknown else round(max(0.0, float(st.core_lead_kwh)), 4),
            "firing_since": st.firing_since.isoformat() if st.firing_since is not None else None,
            "ignition_surface_c": None if st.ignition_surface_c is None else round(float(st.ignition_surface_c), 3),
            "at": (st.last_at or now).isoformat(),
            **learned,
        }
    return out


def learned_payload(states: Mapping[str, SlotState]) -> dict[str, Any]:
    """Each slot's learned pair for the weekly snapshot: never its stored heat, which is this hour's."""
    return {slot: learned for slot, st in states.items() if (learned := _dump_learned(st))}


def restore_learned(states: dict[str, SlotState], raw: Mapping[str, Any]) -> None:
    """Every slot's learned pair as the snapshot ``raw`` held it; unlearned where it held none."""
    for slot, st in states.items():
        rec = raw.get(slot)
        unlearned = replace(st, coeff_kw_per_k=None, coeff_samples=0, coeff_moments=None, tau_h=None, tau_samples=0)
        states[slot] = replace(unlearned, **_restore_learned(rec)) if isinstance(rec, Mapping) else unlearned


def _dump_learned(st: SlotState) -> dict[str, Any]:
    """The learned coefficient and decay time with their sample counts; empty while neither has folded."""
    out: dict[str, Any] = {}
    if st.coeff_kw_per_k is not None:
        out |= {"surface_coeff": round(float(st.coeff_kw_per_k), 6), "coeff_samples": int(st.coeff_samples)}
    if st.tau_h is not None:
        out |= {"decay_hours": round(float(st.tau_h), 4), "tau_samples": int(st.tau_samples)}
    return out


def _restore_learned(rec: Mapping[str, Any]) -> dict[str, Any]:
    """:func:`_dump_learned`'s fields read back; a value out of its range is dropped with its count."""
    out: dict[str, Any] = {}
    if (coeff := _bounded_float(rec.get("surface_coeff"), *COEFF_RANGE_KW_PER_K)) is not None:
        out |= {"coeff_kw_per_k": coeff, "coeff_samples": int(_bounded_float(rec.get("coeff_samples"), 0.0, 1e9) or 0)}
    if (tau := _bounded_float(rec.get("decay_hours"), *TAU_RANGE_H)) is not None:
        out |= {"tau_h": tau, "tau_samples": int(_bounded_float(rec.get("tau_samples"), 0.0, 1e9) or 0)}
    return out


def _bounded_float(value: Any, lo: float, hi: float) -> float | None:
    val = finite_float(value)
    return val if val is not None and lo <= val <= hi else None


def restore(states: dict[str, SlotState], config: Mapping[str, Any] | EntryConfig | None, raw: Mapping[str, Any] | None, now: datetime) -> None:
    """Restore decaying stored heat after restart (``exp(-age/tau)``)."""
    active = {spec.slot: spec for spec in specs(config)}
    if not active or not isinstance(raw, Mapping):
        return
    restored: dict[str, SlotState] = {}
    for s, spec in active.items():
        if not spec.stored or not isinstance((rec := raw.get(s)), Mapping):
            continue
        at = stored_instant(rec.get("at"), now.tzinfo)
        if at is None:
            continue
        raw_stored = _bounded_float(rec.get("stored_kwh"), 0.0, ROOM_SOURCE_MAX_STORED_KWH)
        raw_lead = _bounded_float(rec.get("core_lead_kwh"), 0.0, ROOM_SOURCE_MAX_STORED_KWH)
        age_h = max(0.0, utc_elapsed_seconds(now, at) / 3600.0)
        learned = _restore_learned(rec)
        tau = learned_spec(spec, SlotState(**learned)).decay_hours  # both bounded: the option at 1e-3, the store at TAU_RANGE_H
        decay = math.exp(-age_h / tau)
        stored_val = (0.0 if raw_stored is None else raw_stored) * decay
        lead_val = (0.0 if raw_lead is None else raw_lead) * decay
        firing_since = stored_instant(rec.get("firing_since"), now.tzinfo)
        ign_val = _bounded_float(rec.get("ignition_surface_c"), *SURFACE_RANGE_C)
        restored[s] = SlotState(
            release_kw=stored_val / tau,
            stored_kwh=stored_val,
            core_lead_kwh=lead_val,
            firing_since=firing_since,
            ignition_surface_c=ign_val,
            accuracy="estimated",
            last_at=now,
            **learned,
        )
    if restored:
        states.update(restored)


def view(states: Mapping[str, SlotState], config: Mapping[str, Any] | EntryConfig | None) -> dict[str, RoomSourceSlot] | None:
    """Diagnostics/payload view per configured slot, or None when unconfigured."""
    active = specs(config)
    if not active:
        return None
    out: dict[str, RoomSourceSlot] = {}
    for spec in active:
        st = states.get(spec.slot, SlotState())
        out[spec.slot] = {
            "kind": spec.kind,
            "zone": spec.zone,
            "accuracy": st.accuracy,
            "release_kw": round(float(st.release_kw), 3),
            "stored_kwh": round(float(st.stored_kwh), 3),
            "firing_since": st.firing_since.isoformat() if st.firing_since is not None else None,
            "unknown": bool(st.unknown),
            "unknown_reason": st.unknown_reason,
            "mean_kw": round(float(st.mean_kw), 3),
            "delivered_kwh": round(float(st.delivered_kwh), 3),
        }
    return out
