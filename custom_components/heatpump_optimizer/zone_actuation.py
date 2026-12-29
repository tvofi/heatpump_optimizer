"""Pure per-zone TRV / valve actuation, hydraulic safety (C9), shift (C14), and persistence.

Owns Stage B per-zone actuation decisions, onboard thermistor offset tracking,
C3-C7 write cadence and person-override latching, E7 shadow gating (7 of 10 days),
E8 throttled-valve gating, physics-derived hydraulic minimum-flow protection
reconciled with C9 and C14, per-coordinator ``WeakKeyDictionary`` state, and
unified ``off_restore`` teardown.

Pure of ``homeassistant`` imports: entity reads/writes and store I/O cross at
the thin integration edge helpers.
"""
from __future__ import annotations

import asyncio
import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import TYPE_CHECKING, Any, Literal
from weakref import WeakKeyDictionary

from . import inputs, mixing_valve, off_restore, rooms
from .const import DOMAIN, MODE_OFF, finite_float
from .drift import stored_instant, utc_elapsed_seconds
from .store import QuarantiningStore, load_mapping, save_held
from .zone_groups import ZoneActuationSlot, ZoneGroupSpec

if TYPE_CHECKING:
    from .payload import RoomsView

STORE_VERSION = 1
STORE_SUFFIX = "zone_actuation"
RELEASE_KEY = "zone_actuation"

BIAS_K_MIN = -1.0
BIAS_K_MAX = 4.0
BIAS_EMA_ALPHA = 0.15
DWELL_MINUTES_MIN = 30
DROP_BLOCK_HOURS = 6
OVERRIDE_HOLD_MIN_MINUTES = 120
SHADOW_WINDOW_DAYS = 10
SHADOW_REQUIRED_GAIN_DAYS = 7
DEFAULT_MAX_OUTLET_C = 55.0
MIN_FLOW_FLOOR_BASE = 0.25
CLOSED_THERMOSTAT_PART = 0.1
DEFAULT_COP_NOM = 3.0
SETPOINT_MIN_STORED_C = 5.0
SETPOINT_MAX_STORED_C = 45.0
MAX_SHIFT_K = 15.0
_DROP_BLOCK_S = DROP_BLOCK_HOURS * 3600.0
_C9_BISECT_ITERS = 24
_OVERRIDE_AHEAD_MAX_H = 48.0


@dataclass(frozen=True, slots=True)
class RoomTelemetry:
    """Measured state of one zone group's room sensor and actuator."""

    group_id: str
    room_temp_c: float | None
    trv_current_temp_c: float | None
    reported_setpoint_c: float | None
    hvac_mode: str | None = "heat"
    available: bool = True
    stale: bool = False
    unit_step_c: float | None = None


@dataclass(slots=True)
class EntityRecord:
    """Persisted per-entity actuation memory (``store_schema.DOMAINS['zone_actuation']``)."""

    pre_opt_baseline_c: float | None = None
    last_commanded_c: float | None = None
    prior_value_c: float | None = None
    last_drop_block: int | None = None
    last_write_at: str | None = None
    override_until: str | None = None
    bias_k: float = 0.0
    shadow_days: int = 0
    shadow_gain_days: int = 0


@dataclass(frozen=True, slots=True)
class ZoneCommand:
    """One synthesized actuator write; rises are always ordered before drops."""

    group_id: str
    entity_id: str
    actuator_kind: Literal["climate_setpoint", "valve_position", "switch_duty"]
    value: float
    is_rise: bool
    reason: str


@dataclass(frozen=True, slots=True)
class ZoneStatus:
    """Observable status of one slotted zone group."""

    group_id: str
    entity_id: str | None
    state: Literal["watching", "planned", "person", "paused", "monitor"]
    reason: str | None
    opening: float
    target_c: float | None
    command_c: float | None
    override_until: str | None = None
    shadow_days: int = 0
    shadow_gain_days: int = 0


@dataclass(frozen=True, slots=True)
class ActuationDecision:
    """House-wide actuation decision, C9 hydraulic lift, and C14 shift in force."""

    statuses: tuple[ZoneStatus, ...]
    commands: tuple[ZoneCommand, ...]
    shift_in_force_k: float
    c9_lift_k: float
    rho_min_flow: float
    gate_reason: str | None


@dataclass(slots=True)
class CoordActuationState:
    """Per-coordinator side-table entry (``+0`` ``coordinator_attrs``)."""

    store: Any = None
    loaded: bool = False
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    entities: dict[str, EntityRecord] = field(default_factory=dict)
    last_decision: ActuationDecision | None = None
    shift_in_force_k: float = 0.0
    controlled_entities: frozenset[str] = frozenset()


_RECORDS: WeakKeyDictionary[Any, CoordActuationState] = WeakKeyDictionary()


def _clamp(value: float, lo: float, hi: float) -> float:
    return lo if value < lo else hi if value > hi else value


def quantize_step(value: float, step: float, mode: str = "nearest") -> float:
    """Quantize ``value`` onto ``step`` (``nearest``, ``up``, or ``down``)."""
    if step <= 0.0 or not math.isfinite(step):
        return value
    scaled = value / step
    if mode == "up":
        return math.ceil(scaled - 1e-9) * step
    if mode == "down":
        return math.floor(scaled + 1e-9) * step
    return round(scaled) * step


def update_bias_k(
    prev_bias_k: float,
    trv_current_temp_c: float | None,
    room_temp_c: float | None,
    alpha: float = BIAS_EMA_ALPHA,
) -> float:
    """Bounded EMA of ``(trv_current_temp_c - room_temp_c)`` in ``[-1.0, +4.0]`` K."""
    base = _clamp(float(prev_bias_k), BIAS_K_MIN, BIAS_K_MAX) if math.isfinite(prev_bias_k) else 0.0
    trv = finite_float(trv_current_temp_c)
    room = finite_float(room_temp_c)
    if trv is None or room is None:
        return base
    return _clamp((1.0 - alpha) * base + alpha * (trv - room), BIAS_K_MIN, BIAS_K_MAX)


def trv_anchor_temp_c(telemetry: RoomTelemetry, bias_k: float) -> float | None:
    """TRV's own temperature anchor: ``current_temperature`` directly, else ``room_temp + bias_k``."""
    trv = finite_float(telemetry.trv_current_temp_c)
    if trv is not None:
        return trv
    room = finite_float(telemetry.room_temp_c)
    if room is None:
        return None
    return room + _clamp(float(bias_k), BIAS_K_MIN, BIAS_K_MAX)


def trv_opening(ceiling_c: float, trv_temp_c: float, band_k: float = 2.0) -> float:
    """Single algebraic TRV opening law ``clip((T_ceil - T_trv) / band + 0.5, 0, 1)``."""
    width = band_k if band_k > 1e-6 else 2.0
    return _clamp((ceiling_c - trv_temp_c) / width + 0.5, 0.0, 1.0)


def trv_command_c(
    opening: float,
    trv_temp_c: float,
    lo_c: float,
    hi_c: float,
    *,
    band_k: float = 2.0,
    step_c: float = 0.5,
) -> float:
    """Exact inverse of :func:`trv_opening`, clamped to ``[lo_c, hi_c]`` and quantized."""
    raw = trv_temp_c + (_clamp(opening, 0.0, 1.0) - 0.5) * (band_k if band_k > 1e-6 else 2.0)
    upper = max(lo_c, hi_c)
    clipped = _clamp(raw, min(lo_c, upper), upper)
    quant = quantize_step(clipped, step_c, mode="nearest")
    return _clamp(quant, min(lo_c, upper), upper)


def valve_position_pct(opening: float, step_pct: float = 5.0) -> float:
    """Map normalized ``opening`` in ``[0, 1]`` to 0..100% quantized valve position."""
    return _clamp(quantize_step(_clamp(opening, 0.0, 1.0) * 100.0, step_pct), 0.0, 100.0)


def switch_duty_on(
    opening: float,
    now_s: float,
    *,
    cycle_s: float = DWELL_MINUTES_MIN * 60.0,
    min_on_frac: float = 0.1,
) -> bool:
    """Time-proportioned wax-actuator duty command over ``cycle_s`` (``>= 30 min`` default)."""
    u = _clamp(opening, 0.0, 1.0)
    if u < min_on_frac:
        return False
    if u >= 1.0 - 1e-9:
        return True
    period = max(cycle_s, 60.0)
    return ((now_s % period) / period) < u


def c3_lower_bound_c(slot: ZoneActuationSlot, max_wanted_day_night_c: float) -> float:
    """C3 safe lower bound: ``max(min_setpoint_c, max_wanted + 0.5 * trv_band)``."""
    return max(slot.min_setpoint_c, max_wanted_day_night_c + 0.5 * slot.trv_proportional_band_k)


def effective_ua(
    ua_open: float,
    opening: float,
    closed_part: float = CLOSED_THERMOSTAT_PART,
) -> float:
    """Active emitter conductance ``UA_open * (eps + (1 - eps) * u)``."""
    u = _clamp(opening, 0.0, 1.0)
    eps = _clamp(closed_part, 0.0, 1.0)
    return max(ua_open, 0.0) * (eps + (1.0 - eps) * u)


def min_flow_floor_ratio(
    min_elec_kw: float,
    cop_nom: float,
    ua_total_kw_per_k: float,
    max_outlet_c: float | None,
    air_ref_c: float,
) -> float:
    """Physics-derived hydraulic min-flow floor ``rho_min_flow`` in ``[0.25, 1.0]``."""
    if ua_total_kw_per_k <= 1e-9 or not math.isfinite(ua_total_kw_per_k):
        return 1.0
    q_min_th = max(float(min_elec_kw), 0.0) * max(float(cop_nom), 1.0)
    t_out_max = DEFAULT_MAX_OUTLET_C if max_outlet_c is None else float(max_outlet_c)
    dt_head = max(t_out_max - float(air_ref_c), 5.0)
    return _clamp(q_min_th / (ua_total_kw_per_k * dt_head), MIN_FLOW_FLOOR_BASE, 1.0)


def next_day_night_boundary(
    now: datetime,
    day_start_h: float = 6.0,
    night_start_h: float = 22.0,
) -> datetime:
    """Next day or night comfort-schedule transition strictly after ``now``."""
    day_anchor = now.replace(hour=0, minute=0, second=0, microsecond=0)
    candidates: list[datetime] = []
    for day_offset in (0, 1):
        base = day_anchor + timedelta(days=day_offset)
        for hour in (day_start_h, night_start_h):
            cand = base + timedelta(hours=hour)
            if cand > now:
                candidates.append(cand)
    return min(candidates)


def override_expiry(
    now: datetime,
    hold_minutes: int = OVERRIDE_HOLD_MIN_MINUTES,
    day_start_h: float = 6.0,
    night_start_h: float = 22.0,
) -> datetime:
    """C6 override expiry: ``max(now + >=120m, next_day_night_boundary)``."""
    min_until = now + timedelta(minutes=max(int(hold_minutes), OVERRIDE_HOLD_MIN_MINUTES))
    return max(min_until, next_day_night_boundary(now, day_start_h, night_start_h))


def detect_person_override(
    reported_c: float | None,
    record: EntityRecord,
    *,
    step_c: float = 0.5,
    unit_step_c: float | None = None,
) -> bool:
    """C6 override detection with Fahrenheit/step rounding tolerance."""
    rep = finite_float(reported_c)
    if rep is None or record.last_commanded_c is None:
        return False
    tol = max(0.5 * step_c, 0.5 * (unit_step_c or 0.0), 0.15)
    if abs(rep - record.last_commanded_c) <= tol:
        return False
    if record.prior_value_c is not None and abs(rep - record.prior_value_c) <= tol:
        return False
    return True


def _parse_override(iso: str | None, now: datetime) -> datetime | None:
    dt = stored_instant(iso, timezone.utc)
    if dt is None or utc_elapsed_seconds(dt, now) > _OVERRIDE_AHEAD_MAX_H * 3600.0:
        return None
    return dt


@dataclass(frozen=True, slots=True)
class _C9Bounds:
    need_share: bool
    ua_total: float
    rho_min_flow: float
    has_bypass_loop: bool
    closed_part: float


def _c9_satisfied(
    groups: Sequence[ZoneGroupSpec],
    controllable_ceilings: Mapping[str, float],
    anchors_c: Mapping[str, float],
    fixed_openings: Mapping[str, float],
    ua_open: Mapping[str, float],
    lift_k: float,
    bounds: _C9Bounds,
) -> bool:
    flow_sum = 0.0
    ua_sum = 0.0
    for g in groups:
        gid, slot = g.group_id, g.actuation_slot
        if gid in controllable_ceilings and slot is not None:
            u = trv_opening(min(controllable_ceilings[gid] + lift_k, slot.max_setpoint_c), anchors_c[gid], slot.trv_proportional_band_k)
        else:
            u = fixed_openings.get(gid, 1.0)
        if slot is not None:
            flow_sum += slot.min_flow_share * u
        ua_sum += effective_ua(ua_open.get(gid, 0.0), u, bounds.closed_part)
    ok_share = (not bounds.need_share) or flow_sum >= 1.0 - 1e-6
    ok_ua = bounds.has_bypass_loop or bounds.ua_total <= 1e-9 or ua_sum >= bounds.rho_min_flow * bounds.ua_total - 1e-6
    return ok_share and ok_ua


def _c9_bisect(predicate: Callable[[float], bool], max_headroom: float) -> float:
    if not predicate(max_headroom):
        return max_headroom
    lo, hi = 0.0, max_headroom
    for _ in range(_C9_BISECT_ITERS):
        mid = 0.5 * (lo + hi)
        if predicate(mid):
            hi = mid
        else:
            lo = mid
    return hi


def apply_c9_min_flow(
    groups: Sequence[ZoneGroupSpec],
    controllable_ceilings: Mapping[str, float],
    anchors_c: Mapping[str, float],
    fixed_openings: Mapping[str, float],
    ua_open: Mapping[str, float],
    *,
    rho_min_flow: float,
    has_bypass_loop: bool = False,
    closed_part: float = CLOSED_THERMOSTAT_PART,
) -> tuple[dict[str, float], float]:
    """Lift all controlled ceilings by the smallest common ``dT >= 0`` satisfying C9 + ``rho_min_flow``."""
    ua_total = sum(max(ua_open.get(g.group_id, 0.0), 0.0) for g in groups)
    need_share = sum(g.actuation_slot.min_flow_share for g in groups if g.actuation_slot is not None) >= 1.0 - 1e-6
    bounds = _C9Bounds(need_share, ua_total, rho_min_flow, has_bypass_loop, closed_part)
    ok: Callable[[float], bool] = lambda lift_k: _c9_satisfied(
        groups, controllable_ceilings, anchors_c, fixed_openings, ua_open, lift_k, bounds
    )
    if not controllable_ceilings or ok(0.0):
        return dict(controllable_ceilings), 0.0
    active = [(g.group_id, g.actuation_slot) for g in groups if g.group_id in controllable_ceilings and g.actuation_slot is not None]
    max_headroom = max((max(0.0, slot.max_setpoint_c - controllable_ceilings[gid]) for gid, slot in active), default=0.0)
    if max_headroom <= 0.0:
        return dict(controllable_ceilings), 0.0
    lift = _c9_bisect(ok, max_headroom)
    lifted = {gid: min(controllable_ceilings[gid] + lift, slot.max_setpoint_c) for gid, slot in active}
    return lifted, lift


def compute_shift_in_force_k(
    ua_open_by_group: Mapping[str, float],
    openings_by_group: Mapping[str, float],
    planned_heat_kw: float,
    *,
    closed_part: float = CLOSED_THERMOSTAT_PART,
    max_shift_k: float = MAX_SHIFT_K,
) -> float:
    """C14 flow shift ``Q * (1 / UA_act - 1 / UA_total)`` in ``[0, max_shift_k]`` K."""
    if planned_heat_kw <= 1e-9 or not math.isfinite(planned_heat_kw):
        return 0.0
    ua_total = sum(max(v, 0.0) for v in ua_open_by_group.values())
    if ua_total <= 1e-9:
        return 0.0
    ua_act = sum(
        effective_ua(ua_open, openings_by_group.get(gid, 1.0), closed_part)
        for gid, ua_open in ua_open_by_group.items()
    )
    if ua_act >= ua_total - 1e-9 or ua_act <= 1e-9:
        return 0.0
    return _clamp(planned_heat_kw * (1.0 / ua_act - 1.0 / ua_total), 0.0, max_shift_k)


def _group_ua_open(groups: Sequence[ZoneGroupSpec], ua_total_kw_per_k: float) -> dict[str, float]:
    total_share = sum(max(g.emitter_share, 0.0) for g in groups)
    if total_share <= 1e-9:
        return {g.group_id: ua_total_kw_per_k / max(len(groups), 1) for g in groups}
    return {g.group_id: ua_total_kw_per_k * max(g.emitter_share, 0.0) / total_share for g in groups}


def _synthesize_auxiliary_value(
    slot: ZoneActuationSlot, opening: float, now: datetime
) -> tuple[Literal["valve_position", "switch_duty"], float]:
    """Pure mapping for auxiliary ``valve_position`` (0-100%) and ``switch_duty`` wax actuators."""
    if slot.valve_entity and slot.valve_entity.startswith("switch."):
        return "switch_duty", 1.0 if switch_duty_on(opening, now.timestamp()) else 0.0
    return "valve_position", valve_position_pct(opening)


def _house_gate(
    groups: Sequence[ZoneGroupSpec],
    *,
    mixing_valve_mode: str,
    cooling: bool,
    plan_stale: bool,
    has_bypass_loop: bool,
) -> str | None:
    if mixing_valve.is_throttling(mixing_valve_mode):
        return "throttled_valve"
    if cooling:
        return "cooling"
    if plan_stale:
        return "stale_plan"
    climate_slots = [
        g.actuation_slot for g in groups
        if g.actuation_slot is not None and g.actuation_slot.control_mode == "climate"
    ]
    if climate_slots and not has_bypass_loop:
        share_sum = sum(slot.min_flow_share for slot in climate_slots)
        if share_sum < 1.0 - 1e-6:
            return "no_flow_share"
    return None


def _drop_allowed(
    record: EntityRecord,
    reported_c: float,
    cmd_c: float,
    slot: ZoneActuationSlot,
    now: datetime,
    pending_rises: bool,
) -> bool:
    if pending_rises or reported_c - cmd_c < max(slot.deadband_c, 0.5) - 1e-6:
        return False
    block_idx = int(math.floor(now.timestamp() / _DROP_BLOCK_S))
    if record.last_drop_block is not None and block_idx == record.last_drop_block:
        return False
    if record.last_write_at is not None:
        prev = stored_instant(record.last_write_at, timezone.utc)
        if prev is not None and utc_elapsed_seconds(now, prev) < DWELL_MINUTES_MIN * 60.0:
            return False
    return True


_ZoneState = Literal["watching", "planned", "person", "paused", "monitor"]


def _eval_zone_opening(
    group: ZoneGroupSpec,
    telemetry: RoomTelemetry | None,
    record: EntityRecord,
    now: datetime,
) -> tuple[_ZoneState | None, float, float | None, str | None]:
    """Classify one non-gated zone; returns ``(pause_state_or_None, opening, anchor_c, reason)``."""
    slot = group.actuation_slot
    if slot is None or slot.control_mode == "monitor":
        return "monitor", 1.0, None, None
    if slot.control_mode == "valve":
        _synthesize_auxiliary_value(slot, 1.0, now)
        return "monitor", 1.0, None, "monitor_only"
    if len(group.rooms) > 1:
        return "paused", 1.0, None, "multi_room_group"
    if telemetry is None or not telemetry.available or telemetry.stale:
        return "paused", 0.0, None, "silent"
    if telemetry.hvac_mode == "off":
        return "paused", 0.0, None, "off"
    anchor = trv_anchor_temp_c(telemetry, record.bias_k)
    if anchor is None or telemetry.reported_setpoint_c is None:
        return "paused", 0.0, None, "silent"
    rep_u = trv_opening(telemetry.reported_setpoint_c, anchor, slot.trv_proportional_band_k)
    over_until = _parse_override(record.override_until, now)
    is_over = (over_until is not None and over_until > now) or detect_person_override(
        telemetry.reported_setpoint_c, record, step_c=slot.step_c, unit_step_c=telemetry.unit_step_c
    )
    if is_over:
        return "person", rep_u, anchor, "person_override"
    if min(record.shadow_days, record.shadow_gain_days) < SHADOW_REQUIRED_GAIN_DAYS:
        return "watching", rep_u, anchor, "shadow"
    return None, rep_u, anchor, None


def _build_commands(
    slotted: Sequence[ZoneGroupSpec],
    lifted: Mapping[str, float],
    telemetries: Mapping[str, RoomTelemetry],
    pre_state: Mapping[str, tuple[_ZoneState | None, float, str | None, EntityRecord]],
    c9_lift_k: float,
    now: datetime,
) -> tuple[ZoneCommand, ...]:
    rises: list[ZoneCommand] = []
    drop_candidates: list[tuple[ZoneGroupSpec, ZoneActuationSlot, EntityRecord, float, float]] = []
    for g in slotted:
        slot = g.actuation_slot
        if slot is None or g.group_id not in lifted or not slot.climate_entity:
            continue
        rep_c = float(telemetries[g.group_id].reported_setpoint_c or 0.0)
        mode = "up" if c9_lift_k > 0.0 else "nearest"
        cmd_c = _clamp(quantize_step(min(lifted[g.group_id], slot.max_setpoint_c), slot.step_c, mode=mode), slot.min_setpoint_c, slot.max_setpoint_c)
        if cmd_c > rep_c + 1e-6:
            rises.append(ZoneCommand(g.group_id, slot.climate_entity, "climate_setpoint", cmd_c, True, "c9_lift" if c9_lift_k > 0.0 else "planned"))
        elif cmd_c < rep_c - 1e-6:
            drop_candidates.append((g, slot, pre_state[g.group_id][3], rep_c, cmd_c))
    drops = [
        ZoneCommand(g.group_id, str(slot.climate_entity), "climate_setpoint", cmd_c, False, "planned")
        for g, slot, rec, rep_c, cmd_c in drop_candidates
        if _drop_allowed(rec, rep_c, cmd_c, slot, now, bool(rises))
    ]
    return tuple(rises + drops)


def _collect_zone_targets(
    groups: Sequence[ZoneGroupSpec],
    telemetries: Mapping[str, RoomTelemetry],
    planned_openings: Mapping[str, float],
    records: Mapping[str, EntityRecord],
    now: datetime,
    default_wanted_c: float,
    default_max_c: float,
) -> tuple[dict[str, float], dict[str, float], dict[str, float], dict[str, tuple[_ZoneState | None, float, str | None, EntityRecord]]]:
    desired: dict[str, float] = {}
    anchors: dict[str, float] = {}
    fixed: dict[str, float] = {}
    pre_state: dict[str, tuple[_ZoneState | None, float, str | None, EntityRecord]] = {}
    for g in groups:
        slot = g.actuation_slot
        eid = None if slot is None else (slot.climate_entity or slot.valve_entity)
        rec = records.get(eid, EntityRecord()) if eid else EntityRecord()
        p_state, rep_u, anchor, reason = _eval_zone_opening(g, telemetries.get(g.group_id), rec, now)
        pre_state[g.group_id] = (p_state, rep_u, reason, rec)
        if p_state is not None or slot is None or anchor is None:
            fixed[g.group_id] = rep_u
            continue
        max_want = max(
            default_wanted_c if g.comfort_day_c is None else g.comfort_day_c,
            default_wanted_c if g.comfort_night_c is None else g.comfort_night_c,
        )
        hi_c = min(slot.max_setpoint_c, default_max_c if g.comfort_max_c is None else g.comfort_max_c)
        desired[g.group_id] = trv_command_c(
            planned_openings.get(g.group_id, 1.0), anchor, c3_lower_bound_c(slot, max_want), hi_c,
            band_k=slot.trv_proportional_band_k, step_c=slot.step_c,
        )
        anchors[g.group_id] = anchor
    return desired, anchors, fixed, pre_state


def _assemble_statuses(
    groups: Sequence[ZoneGroupSpec],
    lifted: Mapping[str, float],
    anchors: Mapping[str, float],
    fixed_openings: Mapping[str, float],
    pre_state: Mapping[str, tuple[_ZoneState | None, float, str | None, EntityRecord]],
    commands: Sequence[ZoneCommand],
) -> tuple[tuple[ZoneStatus, ...], dict[str, float]]:
    cmd_by_gid = {c.group_id: c for c in commands}
    eff_openings: dict[str, float] = {}
    statuses_out: list[ZoneStatus] = []
    for g in groups:
        p_state, rep_u, reason, rec = pre_state[g.group_id]
        slot = g.actuation_slot
        if g.group_id in lifted and slot is not None:
            eff_openings[g.group_id] = trv_opening(lifted[g.group_id], anchors[g.group_id], slot.trv_proportional_band_k)
        else:
            eff_openings[g.group_id] = fixed_openings.get(g.group_id, rep_u)
        if slot is not None:
            cmd = cmd_by_gid.get(g.group_id)
            st_name: _ZoneState = "planned" if p_state is None else p_state
            statuses_out.append(ZoneStatus(
                g.group_id, slot.climate_entity or slot.valve_entity, st_name, reason,
                round(eff_openings[g.group_id], 3),
                lifted.get(g.group_id), None if cmd is None else cmd.value,
                rec.override_until, rec.shadow_days, rec.shadow_gain_days,
            ))
    return tuple(statuses_out), eff_openings


def decide(
    groups: Sequence[ZoneGroupSpec],
    telemetries: Mapping[str, RoomTelemetry],
    planned_openings: Mapping[str, float],
    records: Mapping[str, EntityRecord],
    *,
    now: datetime,
    planned_heat_kw: float,
    ua_total_kw_per_k: float,
    min_elec_kw: float,
    cop_nom: float = DEFAULT_COP_NOM,
    max_outlet_c: float | None = None,
    mixing_valve_mode: str = mixing_valve.MODE_NONE,
    cooling: bool = False,
    plan_stale: bool = False,
    has_bypass_loop: bool = False,
    default_wanted_c: float = 21.0,
    default_max_c: float = 24.0,
) -> ActuationDecision:
    """Pure house-wide Stage B actuation decision across all zones."""
    slotted = [g for g in groups if g.actuation_slot is not None]
    if not slotted:
        return ActuationDecision((), (), 0.0, 0.0, MIN_FLOW_FLOOR_BASE, None)

    air_temps = [t.room_temp_c for t in telemetries.values() if t.room_temp_c is not None]
    rho = min_flow_floor_ratio(min_elec_kw, cop_nom, ua_total_kw_per_k, max_outlet_c, max(air_temps) if air_temps else default_wanted_c)
    gate = _house_gate(
        groups, mixing_valve_mode=mixing_valve_mode, cooling=cooling,
        plan_stale=plan_stale, has_bypass_loop=has_bypass_loop,
    )
    if gate is not None:
        statuses = tuple(
            ZoneStatus(g.group_id, g.actuation_slot.climate_entity or g.actuation_slot.valve_entity, "paused", gate, 1.0, None, None)
            for g in slotted if g.actuation_slot is not None
        )
        return ActuationDecision(statuses, (), 0.0, 0.0, rho, gate)

    ua_open = _group_ua_open(groups, ua_total_kw_per_k)
    desired, anchors, fixed, pre_state = _collect_zone_targets(
        groups, telemetries, planned_openings, records, now, default_wanted_c, default_max_c,
    )
    lifted, c9_lift_k = apply_c9_min_flow(
        groups, desired, anchors, fixed, ua_open, rho_min_flow=rho, has_bypass_loop=has_bypass_loop,
    )
    commands = _build_commands(slotted, lifted, telemetries, pre_state, c9_lift_k, now)
    statuses_out, eff_openings = _assemble_statuses(groups, lifted, anchors, fixed, pre_state, commands)
    return ActuationDecision(statuses_out, commands, compute_shift_in_force_k(ua_open, eff_openings, planned_heat_kw), c9_lift_k, rho, None)


# --- Per-coordinator side table, persistence & off_restore edge -------------


def _store_for(hass: Any, entry_id: str) -> QuarantiningStore[dict[str, Any]]:
    return QuarantiningStore(hass, STORE_VERSION, f"{DOMAIN}_{entry_id}_{STORE_SUFFIX}")


def state_for(owner: Any) -> CoordActuationState:
    """Return ``owner``'s side-table state without adding a coordinator attribute."""
    st = _RECORDS.get(owner)
    if st is None:
        st = CoordActuationState()
        _RECORDS[owner] = st
    return st


def clear(owner: Any) -> None:
    """Drop ``owner``'s in-memory actuation state on ``async_unload_entry``."""
    _RECORDS.pop(owner, None)


def shift_in_force(owner: Any) -> float:
    """Current C14 flow shift in force for ``owner``, K (``0.0`` when inactive)."""
    st = _RECORDS.get(owner)
    return 0.0 if st is None else float(st.shift_in_force_k)


def controlled_setpoint_entities(owner: Any) -> frozenset[str]:
    """Thermostat entities currently commanded by Stage B (for ``rooms.largest_shortfall`` guard)."""
    st = _RECORDS.get(owner)
    return frozenset() if st is None else st.controlled_entities


def _last_statuses(owner: Any) -> tuple[ZoneStatus, ...]:
    st = _RECORDS.get(owner)
    return () if st is None or st.last_decision is None else st.last_decision.statuses


def zone_control_view(owner: Any) -> dict[str, dict[str, Any]]:
    """Compact unrecorded attribute view per slotted zone; ``{}`` when no Stage B slot exists."""
    return {
        s.group_id: {
            "entity_id": s.entity_id, "state": s.state, "reason": s.reason, "opening": s.opening,
            "target_c": s.target_c, "command_c": s.command_c, "override_until": s.override_until,
            "shadow_days": s.shadow_days, "shadow_gain_days": s.shadow_gain_days,
        }
        for s in _last_statuses(owner)
    }


def _card_mode(state: str, slot: ZoneActuationSlot | None) -> tuple[str, str]:
    card_state = "watching" if state == "monitor" else state
    if state == "monitor" or (slot is not None and slot.control_mode != "climate"):
        return card_state, "monitor_only"
    return card_state, ("shadow" if card_state == "watching" else "live")


def _card_row(
    s: ZoneStatus,
    grp: ZoneGroupSpec | None,
    openings: Sequence[float] | None,
    times: Sequence[datetime],
) -> dict[str, Any]:
    slot = None if grp is None else grp.actuation_slot
    card_state, mode = _card_mode(s.state, slot)
    ctrl: dict[str, Any] = {
        "state": card_state, "mode": mode, "reason": s.reason, "wanted_c": s.target_c,
        "ceiling_c": s.command_c, "command_c": s.command_c, "person_until": s.override_until,
    }
    if card_state == "watching" and mode == "shadow":
        ctrl["days"], ctrl["window_days"] = s.shadow_gain_days, SHADOW_WINDOW_DAYS
    if openings and slot is not None and s.target_c is not None and times:
        lo_c = c3_lower_bound_c(slot, s.target_c)
        ctrl["ceiling_schedule"] = [
            {"t": t.isoformat(), "v": round(trv_command_c(float(u), s.target_c, lo_c, slot.max_setpoint_c, band_k=slot.trv_proportional_band_k, step_c=slot.step_c), 2)}
            for t, u in zip(times, openings)
        ]
    return {
        "group_id": s.group_id, "label": s.group_id if grp is None else grp.label,
        "temp_c": None, "bypasses_valve": False if grp is None else grp.bypasses_valve, "control": ctrl,
    }


def zone_card_rows(owner: Any) -> RoomsView:
    """Per-zone card payload ``{"zones": [...]}`` matching the card's ``zoneControlRows``; ``{}`` when inactive."""
    statuses = _last_statuses(owner)
    if not statuses:
        return {}
    params = getattr(getattr(owner, "model", None), "params", None)
    by_id: dict[str, ZoneGroupSpec] = {g.group_id: g for g in (getattr(params, "zone_groups", ()) or ())}
    result = getattr(owner, "last_result", None)
    sched_map: Mapping[str, Sequence[float]] = getattr(result, "zone_valve_schedule", None) or {}
    times: Sequence[datetime] = getattr(result, "timestamps", None) or ()
    return {"zones": [_card_row(s, by_id.get(s.group_id), sched_map.get(s.group_id), times) for s in statuses]}


def _bounded_sp(value: Any) -> float | None:
    v = finite_float(value)
    return v if v is not None and SETPOINT_MIN_STORED_C <= v <= SETPOINT_MAX_STORED_C else None


def _bounded_int(value: Any, lo: int, hi: int) -> int | None:
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    return value if lo <= value <= hi else None


def _record_as_dict(rec: EntityRecord) -> dict[str, Any]:
    return {
        "pre_opt_baseline_c": rec.pre_opt_baseline_c,
        "last_commanded_c": rec.last_commanded_c,
        "prior_value_c": rec.prior_value_c,
        "last_drop_block": rec.last_drop_block,
        "last_write_at": rec.last_write_at,
        "override_until": rec.override_until,
        "bias_k": round(float(rec.bias_k), 4),
        "shadow_days": int(rec.shadow_days),
        "shadow_gain_days": int(rec.shadow_gain_days),
    }


def _record_from_dict(raw: Any, now: datetime) -> EntityRecord:
    if not isinstance(raw, Mapping):
        return EntityRecord()
    bias = finite_float(raw.get("bias_k"))
    last_write = stored_instant(raw.get("last_write_at"), timezone.utc)
    if last_write is not None and utc_elapsed_seconds(last_write, now) > 0.0:
        last_write = None
    over = _parse_override(raw.get("override_until"), now)
    return EntityRecord(
        pre_opt_baseline_c=_bounded_sp(raw.get("pre_opt_baseline_c")),
        last_commanded_c=_bounded_sp(raw.get("last_commanded_c")),
        prior_value_c=_bounded_sp(raw.get("prior_value_c")),
        last_drop_block=_bounded_int(raw.get("last_drop_block"), 0, 10**9),
        last_write_at=None if last_write is None else last_write.isoformat(),
        override_until=None if over is None else over.isoformat(),
        bias_k=bias if bias is not None and BIAS_K_MIN <= bias <= BIAS_K_MAX else 0.0,
        shadow_days=_bounded_int(raw.get("shadow_days"), 0, SHADOW_WINDOW_DAYS) or 0,
        shadow_gain_days=_bounded_int(raw.get("shadow_gain_days"), 0, SHADOW_WINDOW_DAYS) or 0,
    )


def _dump_entities(entities: Mapping[str, EntityRecord]) -> dict[str, Any]:
    return {"entities": {eid: _record_as_dict(rec) for eid, rec in entities.items()}}


async def async_load(owner: Any, store: Any | None = None, *, now: datetime | None = None) -> None:
    """Hydrate ``owner``'s side table synchronously before the first write."""
    st = state_for(owner)
    if st.loaded:
        return
    async with st.lock:
        if st.loaded:
            return
        if store is not None:
            st.store = store
        elif st.store is None:
            st.store = _store_for(owner.hass, owner.entry.entry_id)
        raw = await load_mapping(st.store, "zone actuation store") or {}
        ref_now = now or datetime.now(timezone.utc)
        raw_entities = raw.get("entities")
        if isinstance(raw_entities, Mapping):
            st.entities = {
                str(eid): _record_from_dict(item, ref_now)
                for eid, item in raw_entities.items()
                if isinstance(eid, str) and isinstance(item, Mapping)
            }
        st.loaded = True


async def _async_save(owner: Any) -> None:
    st = state_for(owner)
    if st.store is None:
        st.store = _store_for(owner.hass, owner.entry.entry_id)
    await save_held(st.store, "zone actuation store", lambda: st.store.async_save(_dump_entities(st.entities)))


def _read_room_temp(
    group: ZoneGroupSpec, rr: rooms.RoomReading | None,
    readings: Mapping[str, rooms.RoomReading], trv_cur: float | None,
) -> float | None:
    room_t = None if rr is None else rooms.usable_c(rr)
    if room_t is None and group.sensor_entity:
        sr = readings.get(group.sensor_entity)
        room_t = None if sr is None else rooms.usable_c(sr)
    return trv_cur if room_t is None else room_t


def _read_one_telemetry(
    owner: Any, group: ZoneGroupSpec, slot: ZoneActuationSlot,
    readings: Mapping[str, rooms.RoomReading], rec: EntityRecord, now: datetime,
) -> RoomTelemetry:
    eid = str(slot.climate_entity)
    rr = readings.get(eid)
    hass = getattr(owner, "hass", None)
    hass_state = None if hass is None else hass.states.get(eid)
    attrs = getattr(hass_state, "attributes", None) or {}
    state_str = None if hass_state is None else str(getattr(hass_state, "state", ""))
    avail = state_str not in (None, "unavailable", "unknown")
    trv_cur = finite_float(attrs.get("current_temperature"))
    rep_sp = rr.target_c if rr is not None and rr.target_c is not None else finite_float(attrs.get("temperature"))
    room_t = _read_room_temp(group, rr, readings, trv_cur)
    rec.bias_k = update_bias_k(rec.bias_k, trv_cur, room_t)
    hvac = rr.hvac_mode if rr is not None and rr.hvac_mode is not None else state_str
    if detect_person_override(rep_sp, rec, step_c=slot.step_c):
        rec.override_until = override_expiry(now, slot.override_hold_minutes).isoformat()
    return RoomTelemetry(group.group_id, room_t, trv_cur, rep_sp, hvac, avail, rr is not None and rr.problem == "stale")


def _read_telemetries(
    owner: Any, groups: Sequence[ZoneGroupSpec], st: CoordActuationState, now: datetime
) -> dict[str, RoomTelemetry]:
    readings = {r.entity_id: r for r in rooms.readings_of(owner)}
    out: dict[str, RoomTelemetry] = {}
    for g in groups:
        slot = g.actuation_slot
        if slot is not None and slot.climate_entity:
            rec = st.entities.setdefault(slot.climate_entity, EntityRecord())
            out[g.group_id] = _read_one_telemetry(owner, g, slot, readings, rec, now)
    return out


async def _ensure_baselines(
    owner: Any, st: CoordActuationState, commands: Sequence[ZoneCommand], tels: Mapping[str, RoomTelemetry]
) -> None:
    dirty = False
    for cmd in commands:
        rec = st.entities.setdefault(cmd.entity_id, EntityRecord())
        if rec.pre_opt_baseline_c is None:
            tel = tels.get(cmd.group_id)
            rec.pre_opt_baseline_c = (
                tel.reported_setpoint_c if tel is not None and tel.reported_setpoint_c is not None
                else inputs.read_setpoint(owner.hass, cmd.entity_id)
            )
            dirty = True
    if dirty:
        await _async_save(owner)


async def _send_commands(
    owner: Any, config: Any, st: CoordActuationState, commands: Sequence[ZoneCommand],
    tels: Mapping[str, RoomTelemetry], in_step: Callable[[], bool] | None, ref_now: datetime,
) -> tuple[bool, bool]:
    if not await off_restore.async_arm(owner.hass, owner.entry, config, RELEASE_KEY):
        return False, False
    if in_step is not None and not in_step():
        return False, False
    owed = False
    block_idx = int(math.floor(ref_now.timestamp() / _DROP_BLOCK_S))
    for cmd in commands:
        if not inputs.delivers_to(owner.hass.states.get(cmd.entity_id)):
            owed = True
            continue
        if await inputs.write_setpoint_c(owner.hass, cmd.entity_id, cmd.value):
            rec = st.entities[cmd.entity_id]
            tel = tels.get(cmd.group_id)
            rec.prior_value_c = None if tel is None else tel.reported_setpoint_c
            rec.last_commanded_c = cmd.value
            rec.last_write_at = ref_now.isoformat()
            if not cmd.is_rise:
                rec.last_drop_block = block_idx
        else:
            owed = True
    return True, owed


def _decide_for_owner(
    inp: Any, groups: Sequence[ZoneGroupSpec], st: CoordActuationState,
    tels: Mapping[str, RoomTelemetry], cooling: bool, ref_now: datetime,
) -> ActuationDecision:
    params = inp.params
    plan_sched: Mapping[str, Sequence[float]] = getattr(inp.plan, "zone_valve_schedule", None) or {}
    planned_openings = {gid: float(seq[0]) for gid, seq in plan_sched.items() if seq}
    ua_total = float(getattr(params, "emitter_ua", 0.0) or float(getattr(params, "heat_loss_coefficient", 0.25)) * 2.0)
    return decide(
        groups, tels, planned_openings, st.entities,
        now=ref_now, planned_heat_kw=float(inp.action.get("power", 0.0)) * DEFAULT_COP_NOM,
        ua_total_kw_per_k=ua_total, min_elec_kw=float(getattr(params, "min_electrical_power", 0.0)),
        max_outlet_c=getattr(params, "pump_max_outlet_c", None),
        mixing_valve_mode=str(getattr(params, "mixing_valve_mode", mixing_valve.MODE_NONE)),
        cooling=cooling, plan_stale=bool(inp.plan_stale),
    )


async def async_write_all(
    owner: Any,
    *,
    cooling: bool = False,
    in_step: Callable[[], bool] | None = None,
    now: datetime | None = None,
) -> bool:
    """One writer inside ``pump_arbiter.run_writers``; hydrates before first write, returns True if owed."""
    inp = owner.arbiter_inputs()
    groups: tuple[ZoneGroupSpec, ...] = getattr(inp.params, "zone_groups", ()) or ()
    if not any(g.actuation_slot is not None for g in groups):
        return False
    ref_now = now or datetime.now(timezone.utc)
    await async_load(owner, now=ref_now)
    st = state_for(owner)
    if inp.mode == MODE_OFF or inp.entry_released:
        st.shift_in_force_k = 0.0
        st.controlled_entities = frozenset()
        return False
    tels = _read_telemetries(owner, groups, st, ref_now)
    decision = _decide_for_owner(inp, groups, st, tels, cooling, ref_now)
    st.last_decision = decision
    st.shift_in_force_k = decision.shift_in_force_k
    st.controlled_entities = frozenset(
        s.entity_id for s in decision.statuses if s.state == "planned" and s.entity_id is not None
    )
    if not decision.commands:
        return False
    await _ensure_baselines(owner, st, decision.commands, tels)
    sent, owed = await off_restore.in_flight(
        owner.hass, owner.entry, RELEASE_KEY,
        _send_commands(owner, inp.config, st, decision.commands, tels, in_step, ref_now),
    )
    if sent:
        await _async_save(owner)
    return owed


def zone_restorer(entity_id: str, baseline_c: float | None = None) -> off_restore.Restorer:
    """Build an ``off_restore.Restorer`` for one modified TRV."""
    return off_restore.Restorer(
        entity_id, inputs.write_setpoint_c, neutral=baseline_c, baseline_of=inputs.read_setpoint,
    )


def _keeps_on_reload(entry: Any) -> bool:
    coord = getattr(entry, "runtime_data", None)
    return coord is not None and bool(getattr(coord, "effective_config", None))


async def _async_release_all(hass: Any, entry: Any, _config: Any, _reason: str) -> bool:
    """Unified release via ``off_restore``: restore every modified TRV to ``pre_opt_baseline_c``."""
    coord = getattr(entry, "runtime_data", None)
    now = datetime.now(timezone.utc)
    if coord is not None:
        await async_load(coord, now=now)
        entities = state_for(coord).entities
    else:
        raw = await load_mapping(_store_for(hass, entry.entry_id), "zone actuation store") or {}
        raw_ent = raw.get("entities") if isinstance(raw, Mapping) else None
        entities = (
            {str(k): _record_from_dict(v, now) for k, v in raw_ent.items() if isinstance(k, str)}
            if isinstance(raw_ent, Mapping) else {}
        )
    all_done = True
    for eid, rec in entities.items():
        if rec.pre_opt_baseline_c is None or rec.last_commanded_c is None:
            continue
        over = _parse_override(rec.override_until, now)
        if over is not None and over > now:
            rec.last_commanded_c = None
            continue  # C11: leave a person's override in force
        if not inputs.delivers_to(hass.states.get(eid)):
            all_done = False
            continue
        rest = zone_restorer(eid, rec.pre_opt_baseline_c)
        if await rest.write(hass, rest.entity_id, rec.pre_opt_baseline_c):
            rec.last_commanded_c = None
        else:
            all_done = False
    if coord is not None:
        st = state_for(coord)
        st.shift_in_force_k = 0.0
        st.controlled_entities = frozenset()
        await _async_save(coord)
    return all_done


off_restore.register_release(RELEASE_KEY, _async_release_all, keeps=_keeps_on_reload)
