"""Per-room thermostat actuation for houses without a throttling valve (R13-NZONE-ACTUATION).

Implements Part 2 of ``design/r13-per-room-r5`` (contracts C1-C14, E1-E8) with the
POC corrections (``probe/pre-t-poc-r13-room-control``) and review carries from
``R13-NZONE-ROOM-LAW`` and ``R13-NZONE-BARE-VALVES``.

Owning seam: every write to a controlled room's thermostat leaves through this
module and ``write_door``, every hold lives in ``off_restore`` under the family
``room_thermostat/<group_id>``, and every decision is pure (:func:`decide`).

Not coupled to ``R13-THERMOSTAT`` or ``R13-TIMED-WISH``: :class:`ThermostatWishSeam`
is the stub protocol those groups plug into once joined.
"""
from __future__ import annotations

import asyncio
import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta
from typing import Any, NamedTuple, Protocol
from weakref import WeakKeyDictionary

import numpy as np

from . import fault_hold, inputs, mixing_valve, off_restore, room_alloc, room_law, write_door
from .const import MODE_OFF, ROOM_AIR_RANGE_C, finite_float
from .drift import utc_elapsed_seconds, utc_shift
from .entry_config import EntryConfig
from .room_alloc import BLOCK_HOURS, controlled
from .room_law import BAND_K, Thermostat, openings
from .write_record import DAY_S, Sent, Standing, by_person, delivers_to
from .zone_groups import ZoneGroupSpec, deserialize_zone_groups
from .zone_solver import schedule_targets, zone_configs

#: Hold-ledger family prefix (one runtime key per controlled group id).
FAMILY_PREFIX = "room_thermostat/"
#: Consumer-state mapping key inside ``off_restore`` storing command proof, wishes, shadow days, and sensor times.
CONSUMER_STATE_KEY = "room_thermostats"

#: Default step for a climate entity that declares no positive ``target_temp_step``, kelvin (POC item 3: never finer).
DEFAULT_CLIMATE_STEP_K = 0.5
#: R1 tolerance for a thermostat's rounded or hidden-limit form of our command, kelvin (POC item 1).
ROUND_TOLERANCE_K = 0.5
#: R1 window in which a value between ``before`` and ``written`` counts as the thermostat rounding ours, seconds (POC item 1).
ECHO_WINDOW_S = 120.0
#: C9 lift debounce after the last thermostat change so a scene settles before lifting, seconds (POC item 4).
SCENE_SETTLE_S = 10.0
#: Minimum duration a person's manual room change holds before returning at a day/night boundary, hours (C6 / decision 2).
MIN_PERSON_HOLD_H = 2.0

#: E7 shadow-day window and thresholds (POC item 6, room-law review, owner ruling 2027-01-02).
SHADOW_WINDOW_DAYS = 10
SHADOW_ENTRY_DAYS = 7
SHADOW_STAY_DAYS = 1
SHADOW_MIN_GAIN = 0.01

#: Required ratio bounds for confirmed per-room emitter strength (room-law review carry).
EMITTER_RATIO_MIN = 0.8
EMITTER_RATIO_MAX = 1.25

#: Consecutive preemptions of a room-law background run before surfacing ``preempted`` (room-law-2 review carry).
PREEMPT_REASON_AFTER = 2

#: Largest plausible jump backwards or forwards before clamping persisted sensor freshness ages, seconds.
_MAX_FUTURE_SKEW_S = 60.0
#: Default room sensor maximum age for frozen-value detection across restarts, seconds.
DEFAULT_SENSOR_MAX_AGE_S = 2 * 3600.0


# ---------------------------------------------------------------------------
# Wish / thermostat stub seam (no R13-THERMOSTAT or R13-TIMED-WISH coupling)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class PersonWish:
    """A person's manual setpoint on a controlled room thermostat (raw, never clipped to the comfort band)."""

    value_c: float
    until: datetime
    set_at: datetime
    raw: bool = True  # POC item 7: do not cut a wish from a room's own thermostat to the band


class ThermostatWishSeam(Protocol):
    """Stub seam for ``R13-THERMOSTAT`` and ``R13-TIMED-WISH`` to plug into once joined."""

    def external_wish(self, group_id: str, now: datetime) -> PersonWish | None:
        """An external timed wish targeting ``group_id`` if one stands at ``now``, else ``None``."""
        ...

    def notify_person_wish(self, group_id: str, wish: PersonWish | None) -> None:
        """Inform the wish book when a room's thermostat reports or clears a manual change."""
        ...


class NoWishSeam:
    """Default stub seam while ``R13-THERMOSTAT`` and ``R13-TIMED-WISH`` are unjoined."""

    def external_wish(self, group_id: str, now: datetime) -> PersonWish | None:
        return None

    def notify_person_wish(self, group_id: str, wish: PersonWish | None) -> None:
        return None


def next_boundary(
    now: datetime,
    day_start_hour: float = 6.0,
    night_start_hour: float = 22.0,
    *,
    min_hold_h: float = MIN_PERSON_HOLD_H,
) -> datetime:
    """Next day or night boundary at least ``min_hold_h`` after ``now`` (handles 23 h and 25 h DST days).

    Walks candidate local calendar days in UTC elapsed seconds so DST transitions neither skip nor
    shorten the hold below ``min_hold_h``.
    """
    earliest = utc_shift(now, timedelta(hours=min_hold_h))
    tz = now.tzinfo
    local_now = now.astimezone(tz) if tz is not None else now
    hours = sorted({day_start_hour % 24.0, night_start_hour % 24.0})
    candidates: list[datetime] = []
    base_date = local_now.replace(hour=0, minute=0, second=0, microsecond=0)
    for day_offset in range(0, 4):
        day = base_date + timedelta(days=day_offset)
        for h in hours:
            whole_h = int(h)
            mins = round((h - whole_h) * 60.0)
            cand = day.replace(hour=whole_h % 24, minute=mins % 60)
            if mins >= 60:
                cand = cand + timedelta(hours=1)
            if tz is not None:
                cand = cand.astimezone(tz)
            if utc_elapsed_seconds(cand, earliest) >= 0.0:
                candidates.append(cand)
    return min(candidates, key=lambda c: utc_elapsed_seconds(c, now)) if candidates else earliest


def block_key(now: datetime) -> tuple[str, int]:
    """The 6-hour drop block containing ``now`` (C4: at most one drop per room and block)."""
    return (now.date().isoformat(), now.hour // BLOCK_HOURS)


# ---------------------------------------------------------------------------
# Entry evidence, shadow days, emitter confirmation, and override warning
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ShadowDay:
    """One day's shadow evidence for E7 (``no_run`` stays distinct from ``no_gain``)."""

    day: str  # ISO date YYYY-MM-DD
    run_finished: bool
    gain_fraction: float  # (first - candidate) / abs(first)
    emitter_confirmed: bool
    turning_weather_loss: float = 0.0  # > 0.0 when a sunny->frost turn lost beyond noise

    @property
    def status(self) -> str:
        if not self.run_finished:
            return "no_run"
        if not self.emitter_confirmed:
            return "emitter_unread"
        if self.gain_fraction > SHADOW_MIN_GAIN:
            return "gain"
        return "no_gain"

    @property
    def counts(self) -> bool:
        """A day counts only when a run finished, the emitter figure was confirmed, and gain > 1 %."""
        return self.run_finished and self.emitter_confirmed and self.gain_fraction > SHADOW_MIN_GAIN


@dataclass
class ShadowLedger:
    """Rolling last-``SHADOW_WINDOW_DAYS`` shadow record for E7 and turning-weather checks."""

    bindings: str = ""
    days: list[ShadowDay] = field(default_factory=list)
    override_active: bool = False
    consecutive_preempts: int = 0

    def reset_if_rebound(self, bindings: str) -> None:
        if self.bindings != bindings:
            self.bindings = bindings
            self.days.clear()
            self.override_active = False

    def record_day(self, entry: ShadowDay, *, today: str | None = None) -> bool:
        """Record ``entry`` unless stamped ahead of ``today``; returns True when stored."""
        if today is not None and entry.day > today:
            return False
        self.days = [d for d in self.days if d.day != entry.day]
        self.days.append(entry)
        self.days.sort(key=lambda d: d.day)
        if len(self.days) > SHADOW_WINDOW_DAYS:
            self.days = self.days[-SHADOW_WINDOW_DAYS:]
        return True

    def window(self) -> list[ShadowDay]:
        return self.days[-SHADOW_WINDOW_DAYS:]

    def counted_days(self) -> int:
        return sum(1 for d in self.window() if d.counts)

    def no_run_days(self) -> int:
        return sum(1 for d in self.window() if d.status == "no_run")

    def no_gain_days(self) -> int:
        return sum(1 for d in self.window() if d.status == "no_gain")

    def emitter_unread_days(self) -> int:
        return sum(1 for d in self.window() if d.status == "emitter_unread")

    def gain_so_far(self) -> float:
        gains = [d.gain_fraction for d in self.window() if d.run_finished]
        return float(max(gains, default=0.0))

    def turning_weather_clear(self) -> bool:
        return all(d.turning_weather_loss <= 0.0 for d in self.window())

    def as_dict(self) -> dict[str, Any]:
        return {
            "bindings": self.bindings,
            "override_active": self.override_active,
            "consecutive_preempts": self.consecutive_preempts,
            "days": [
                {
                    "day": d.day,
                    "run_finished": d.run_finished,
                    "gain_fraction": d.gain_fraction,
                    "emitter_confirmed": d.emitter_confirmed,
                    "turning_weather_loss": d.turning_weather_loss,
                }
                for d in self.days
            ],
        }

    @classmethod
    def from_dict(cls, raw: Any) -> ShadowLedger:
        if not isinstance(raw, Mapping):
            return cls()
        days: list[ShadowDay] = []
        raw_days = raw.get("days")
        if isinstance(raw_days, list):
            for item in raw_days:
                if not isinstance(item, Mapping) or not isinstance(item.get("day"), str):
                    continue
                gain = finite_float(item.get("gain_fraction"))
                loss = finite_float(item.get("turning_weather_loss"))
                days.append(ShadowDay(
                    day=item["day"],
                    run_finished=bool(item.get("run_finished")),
                    gain_fraction=0.0 if gain is None else gain,
                    emitter_confirmed=bool(item.get("emitter_confirmed")),
                    turning_weather_loss=0.0 if loss is None else loss,
                ))
        days.sort(key=lambda d: d.day)
        preempts = raw.get("consecutive_preempts", 0)
        return cls(
            bindings=str(raw.get("bindings", "")),
            days=days[-SHADOW_WINDOW_DAYS:],
            override_active=bool(raw.get("override_active", False)),
            consecutive_preempts=int(preempts) if isinstance(preempts, int) and not isinstance(preempts, bool) else 0,
        )


@dataclass(frozen=True)
class EmitterEvidence:
    """Measured emitter strength confirmation for direct houses (``emitter_unread`` carry)."""

    measured_ratio: float | None = None
    supply_measured: bool = False

    @property
    def confirmed(self) -> bool:
        return (
            self.supply_measured
            and self.measured_ratio is not None
            and math.isfinite(self.measured_ratio)
            and EMITTER_RATIO_MIN <= self.measured_ratio <= EMITTER_RATIO_MAX
        )


@dataclass(frozen=True)
class OverrideWarning:
    """Warning returned when a person starts room control before E7 completes (owner ruling 2027-01-02)."""

    days_counted: int
    days_required: int
    gain_so_far: float
    emitter_confirmed: bool
    turning_weather_clear: bool
    no_run_days: int
    no_gain_days: int
    missing: tuple[str, ...]

    def as_dict(self) -> dict[str, Any]:
        return {
            "days_counted": self.days_counted,
            "days_required": self.days_required,
            "gain_so_far": round(self.gain_so_far, 4),
            "emitter_confirmed": self.emitter_confirmed,
            "turning_weather_clear": self.turning_weather_clear,
            "no_run_days": self.no_run_days,
            "no_gain_days": self.no_gain_days,
            "missing": list(self.missing),
        }


def build_override_warning(ledger: ShadowLedger, emitter: EmitterEvidence) -> OverrideWarning:
    """Build the warning showing what has not been demonstrated yet when overriding E7."""
    missing: list[str] = []
    counted = ledger.counted_days()
    if counted < SHADOW_ENTRY_DAYS:
        missing.append(f"shadow_days:{counted}/{SHADOW_ENTRY_DAYS}")
    if not emitter.confirmed:
        missing.append("emitter_unread")
    if not ledger.turning_weather_clear():
        missing.append("turning_weather")
    return OverrideWarning(
        days_counted=counted,
        days_required=SHADOW_ENTRY_DAYS,
        gain_so_far=ledger.gain_so_far(),
        emitter_confirmed=emitter.confirmed,
        turning_weather_clear=ledger.turning_weather_clear(),
        no_run_days=ledger.no_run_days(),
        no_gain_days=ledger.no_gain_days(),
        missing=tuple(missing),
    )


def room_entry_reason(
    group: ZoneGroupSpec,
    *,
    single_target_ok: bool,
    range_overlaps: bool,
    separability_code: str,
    offset_k: float | None,
) -> str | None:
    """Per-room evidence E1-E4; returns the first failing reason or None."""
    if not controlled(group):
        return "not_selected"
    if not (single_target_ok and range_overlaps):
        return "unsuitable"
    if separability_code != "separable":
        return separability_code
    if offset_k is None or not math.isfinite(offset_k):
        return "short_history"
    return None


def house_entry_reason(
    params: Any,
    config: EntryConfig,
    ledger: ShadowLedger,
    emitter: EmitterEvidence,
    *,
    cooling: bool,
    already_active: bool,
    start_override: bool = False,
    wrong_model_ok: bool = True,
    shortened_plan: bool = False,
    preempted: bool = False,
) -> tuple[str | None, OverrideWarning | None]:
    """House-level evidence E5-E8 plus ``emitter_unread``, ``turning_weather``, ``wrong_model``, and E7.

    ``start_override`` (owner ruling 2027-01-02) bypasses ONLY E7 (7 of 10 days) and emits an
    :class:`OverrideWarning`. Safety limits (E5 minimum flow, E6 pump driven, E8 throttled valve,
    wrong-model gate, shortened plan) are NEVER bypassed. Once active, control stays until none of
    the last 10 days counts (``SHADOW_STAY_DAYS``).
    """
    # Safety and physical limits first: override NEVER lifts any of these.
    if (why := room_alloc.refusal(params, config, cooling=cooling)) is not None:
        return why, None
    if not wrong_model_ok:
        return "wrong_model", None
    if shortened_plan:
        return "shortened_plan", None
    if preempted or ledger.consecutive_preempts >= PREEMPT_REASON_AFTER:
        return "preempted", None
    warning: OverrideWarning | None = None
    counted = ledger.counted_days()
    if already_active or ledger.override_active:
        # Staying rule: exit only when NONE of the last 10 days counts.
        if counted < SHADOW_STAY_DAYS and not (start_override and ledger.override_active and not ledger.window()):
            return "no_gain", None
        if start_override and (counted < SHADOW_ENTRY_DAYS or not emitter.confirmed or not ledger.turning_weather_clear()):
            warning = build_override_warning(ledger, emitter)
        return None, warning
    # First write gates:
    if not emitter.confirmed:
        if not start_override:
            return "emitter_unread", None
        warning = build_override_warning(ledger, emitter)
    if not ledger.turning_weather_clear():
        if not start_override:
            return "turning_weather", None
        warning = build_override_warning(ledger, emitter)
    if counted < SHADOW_ENTRY_DAYS:
        if not start_override:
            return ("no_run" if ledger.no_run_days() > 0 and ledger.no_gain_days() == 0 else "no_gain"), None
        warning = build_override_warning(ledger, emitter)
    return None, warning


# ---------------------------------------------------------------------------
# Validator refusals (part-2-actuation.md)
# ---------------------------------------------------------------------------


def validate_slot_entities(
    groups: Sequence[ZoneGroupSpec],
    *,
    own_climate: str | None = None,
    pump_entities: Sequence[str] = (),
    dhw_entities: Sequence[str] = (),
    valve_entities: Sequence[str] = (),
) -> None:
    """Refuse invalid thermostat slot bindings with ``ValueError``."""
    forbidden = {e for e in (own_climate, *pump_entities, *dhw_entities, *valve_entities) if e}
    seen: dict[str, str] = {}
    for group in groups:
        slot = group.actuation_slot
        if slot is None or slot.control_mode != "climate":
            continue
        if len(slot.climate_entities) > 1:
            raise ValueError(f"group {group.group_id} names more than one climate entity in climate mode")
        for entity_id in slot.climate_entities:
            if entity_id in forbidden:
                raise ValueError(f"group {group.group_id} cannot control reserved entity {entity_id}")
            if entity_id in seen:
                raise ValueError(
                    f"climate entity {entity_id} is assigned to both {seen[entity_id]} and {group.group_id}"
                )
            seen[entity_id] = group.group_id


# ---------------------------------------------------------------------------
# C3 bounds, unit/step rounding, unified freshness, and POC item 1 (R1/R2)
# ---------------------------------------------------------------------------


def room_step_k(declared_step: float | None) -> float:
    """Effective step for a controlled climate entity: 0.5 K default, never finer (POC item 3)."""
    if declared_step is not None and math.isfinite(declared_step) and declared_step > 0.0:
        return max(float(declared_step), DEFAULT_CLIMATE_STEP_K)
    return DEFAULT_CLIMATE_STEP_K


def round_up_to_step(value: float, step: float) -> float:
    """Round ``value`` up to a multiple of ``step`` (C2/C3: more heat is the safe side)."""
    eff = room_step_k(step)
    ratio = value / eff
    near = round(ratio)
    turns = near if abs(ratio - near) < 1e-9 else math.ceil(ratio)
    return round(turns * eff, 6)


def bounds_for_room(
    opt_config: Any,
    group_index: int,
    *,
    therm_min_c: float | None = None,
    therm_max_c: float | None = None,
    external_heat_kw: float = 0.0,
) -> tuple[float, float]:
    """C3 bounds for one room: ``(lower_c, upper_c)`` at every hour of the day.

    Lower bound is the warmest temperature the person wants on any day at home (away and holiday
    excluded) plus half of ``BAND_K``, so the thermostat stands fully open at the wanted temperature.
    With external hydronic heat (``external_heat_kw > 0``) the lower bound equals the upper bound.
    """
    home_cfg = replace(opt_config, **opt_config.home_fields, zone_bands=())
    own = zone_configs(home_cfg)[group_index]
    low = max(t for t in schedule_targets(own).values() if t is not None) + 0.5 * BAND_K
    high = max(low, float(own.max_temp))
    if therm_min_c is not None and math.isfinite(therm_min_c):
        low = max(low, therm_min_c)
        high = max(high, therm_min_c)
    if therm_max_c is not None and math.isfinite(therm_max_c):
        high = min(high, therm_max_c)
        low = min(low, high)
    if external_heat_kw > 0.0:
        return high, high
    return low, high


@dataclass
class SensorFreshness:
    """Persisted sensor value-change stamp so a restart resetting ``last_changed`` cannot hide a frozen sensor."""

    last_value: float | None = None
    unchanged_since_ts: float | None = None

    def observe(
        self,
        value: float | None,
        now_ts: float,
        *,
        max_age_s: float = DEFAULT_SENSOR_MAX_AGE_S,
        ha_last_changed_ts: float | None = None,
    ) -> bool:
        """Update with ``value`` at ``now_ts``; returns True when the reading is fresh and valid."""
        if value is None or not math.isfinite(value) or not ROOM_AIR_RANGE_C[0] <= value <= ROOM_AIR_RANGE_C[1]:
            return False
        if self.last_value is None or self.unchanged_since_ts is None or value != self.last_value:
            # First time seeing this value: preserve HA's own last_changed if older than now (never newer).
            stamp = now_ts
            if ha_last_changed_ts is not None and math.isfinite(ha_last_changed_ts) and ha_last_changed_ts <= now_ts:
                stamp = ha_last_changed_ts
            self.last_value = value
            self.unchanged_since_ts = stamp
        elif self.unchanged_since_ts > now_ts + _MAX_FUTURE_SKEW_S:
            # Clock jumped backwards far past the recorded stamp: re-anchor to now safely.
            self.unchanged_since_ts = now_ts
        elif ha_last_changed_ts is not None and math.isfinite(ha_last_changed_ts):
            # Never let a restart's reset last_changed move unchanged_since forward!
            if ha_last_changed_ts < self.unchanged_since_ts:
                self.unchanged_since_ts = ha_last_changed_ts
        age = max(0.0, now_ts - self.unchanged_since_ts)
        return age <= max_age_s

    def as_dict(self) -> dict[str, Any]:
        return {"last_value": self.last_value, "unchanged_since_ts": self.unchanged_since_ts}

    @classmethod
    def from_dict(cls, raw: Any) -> SensorFreshness:
        if not isinstance(raw, Mapping):
            return cls()
        val = finite_float(raw.get("last_value"))
        ts = finite_float(raw.get("unchanged_since_ts"))
        return cls(last_value=val, unchanged_since_ts=ts)


@dataclass(frozen=True)
class ActuationReading:
    """Unified reading of one zone group's thermostat and room temperature (room-law-2 carry 1)."""

    group_id: str
    entity_id: str | None
    reported_c: float | None  #: thermostat setpoint in °C (None if unread)
    air_c: float | None  #: room temperature in °C from ``sensor_entity`` if configured, else thermostat
    air_fresh: bool  #: True only when the chosen air source is numeric, in range, and fresh (incl. restart guard)
    answers: bool  #: True when thermostat delivers and its air source is fresh
    hvac_mode: str | None = None
    off: bool = False
    delivers: bool = True
    step_k: float = DEFAULT_CLIMATE_STEP_K
    therm_min_c: float | None = None
    therm_max_c: float | None = None
    changed_by_person: bool = False
    from_outage: bool = False
    # Optional metadata for callers verifying source agreement
    offset_k: float = 0.0
    separate_sensor: bool = False


def _is_thermostat_form_of_ours(
    reported_c: float,
    standing: Standing,
    now_ts: float,
) -> bool:
    """POC item 1 Rule R1: the first value after our write that we never sent is ours if within 0.5 K,
    or if it arrives within 2 min and lies between ``before`` and ``written``."""
    written = standing.written
    if written is None:
        return False
    if abs(reported_c - written) <= ROUND_TOLERANCE_K:
        return True
    if not standing.kept and standing.before is not None and 0.0 <= now_ts - standing.written_at <= ECHO_WINDOW_S:
        # Strictly between ``before`` and ``written``: still reading ``before`` means owed, not ours.
        lo, hi = sorted((standing.before, written))
        if abs(reported_c - standing.before) > 1e-6 and lo - 1e-9 <= reported_c <= hi + 1e-9:
            return True
    return False


def classify_reading(
    standing: Standing,
    reading: ActuationReading,
    now_ts: float,
) -> str:
    """Classify the thermostat's reported setpoint using ``write_record.Standing`` (``by_hand=True``) + R1 + R2.

    Returns one of: ``"none"``, ``"ours"``, ``"owed"``, ``"person"``, ``"unseen"``.
    Never mutates ``Standing.saw``.
    """
    reported = reading.reported_c
    if reported is None or not reading.delivers:
        return "unseen"
    if standing.written is None:
        return "none"
    if reading.changed_by_person:
        return "person"
    # R2: back from an outage with a value neither ours nor before => person turned it while away.
    if reading.from_outage or standing.gone:
        near_ours = abs(reported - standing.written) <= ROUND_TOLERANCE_K
        near_before = standing.before is not None and abs(reported - standing.before) <= ROUND_TOLERANCE_K
        if not near_ours and not near_before:
            return "person"
        if near_ours:
            return "ours"
        return "owed"
    # Exact or R1 match to our written value.
    if _is_thermostat_form_of_ours(reported, standing, now_ts):
        return "ours"
    # Still showing value before write while write is owed (not yet kept).
    if standing.before is not None and abs(reported - standing.before) <= 1e-6 and not standing.kept:
        return "owed"
    return "person"


# ---------------------------------------------------------------------------
# Per-room persisted state and pure decision engine (C1-C14)
# ---------------------------------------------------------------------------


@dataclass
class RoomState:
    """Persisted state for one controlled zone group (stored together in ``off_restore`` consumer state)."""

    group_id: str
    entity_id: str
    status: str = "watching"  # watching | planned | person | paused
    pause_reason: str | None = None
    found_c: float | None = None  #: original setpoint before first write (never overwritten by a person's wish)
    command_c: float | None = None  #: last command written (room scale, °C)
    written_device_c: float | None = None  #: last value sent to device (thermostat scale, °C)
    before_c: float | None = None  #: reading before the last write (thermostat scale, °C)
    last_reported_c: float | None = None  #: newest valid setpoint ever reported (C7)
    last_order: str | None = None  #: "rise" | "drop" | "restore" (bare-valves carry 1)
    owed: bool = False
    last_drop_block: tuple[str, int] | None = None
    wish: PersonWish | None = None
    standing: Standing = field(default_factory=lambda: Standing(by_hand=True))
    sensor: SensorFreshness = field(default_factory=SensorFreshness)

    def hydrate_standing(self) -> None:
        """POC trap 1: refill ``Standing`` from persisted ``written`` and ``before`` after a restart."""
        self.standing.by_hand = True
        if self.written_device_c is not None and self.standing.written is None:
            self.standing.written = self.written_device_c
            self.standing.before = self.before_c

    def as_dict(self) -> dict[str, Any]:
        return {
            "group_id": self.group_id,
            "entity_id": self.entity_id,
            "status": self.status,
            "pause_reason": self.pause_reason,
            "found_c": self.found_c,
            "command_c": self.command_c,
            "written_device_c": self.written_device_c,
            "before_c": self.before_c,
            "last_reported_c": self.last_reported_c,
            "last_order": self.last_order,
            "owed": self.owed,
            "last_drop_block": list(self.last_drop_block) if self.last_drop_block is not None else None,
            "wish": (
                {
                    "value_c": self.wish.value_c,
                    "until": self.wish.until.isoformat(),
                    "set_at": self.wish.set_at.isoformat(),
                    "raw": self.wish.raw,
                }
                if self.wish is not None
                else None
            ),
            "sensor": self.sensor.as_dict(),
        }

    @classmethod
    def from_dict(cls, raw: Mapping[str, Any]) -> RoomState | None:
        gid, eid = raw.get("group_id"), raw.get("entity_id")
        if not isinstance(gid, str) or not isinstance(eid, str):
            return None
        block_raw = raw.get("last_drop_block")
        last_drop: tuple[str, int] | None = None
        if isinstance(block_raw, (list, tuple)) and len(block_raw) == 2 and isinstance(block_raw[0], str) and isinstance(block_raw[1], int):
            last_drop = (block_raw[0], block_raw[1])
        wish: PersonWish | None = None
        wish_raw = raw.get("wish")
        if isinstance(wish_raw, Mapping):
            val = finite_float(wish_raw.get("value_c"))
            try:
                until = datetime.fromisoformat(str(wish_raw.get("until")))
                set_at = datetime.fromisoformat(str(wish_raw.get("set_at")))
                if val is not None:
                    wish = PersonWish(value_c=val, until=until, set_at=set_at, raw=bool(wish_raw.get("raw", True)))
            except (TypeError, ValueError):
                wish = None
        state = cls(
            group_id=gid,
            entity_id=eid,
            status=str(raw.get("status", "watching")),
            pause_reason=raw.get("pause_reason") if isinstance(raw.get("pause_reason"), str) else None,
            found_c=finite_float(raw.get("found_c")),
            command_c=finite_float(raw.get("command_c")),
            written_device_c=finite_float(raw.get("written_device_c")),
            before_c=finite_float(raw.get("before_c")),
            last_reported_c=finite_float(raw.get("last_reported_c")),
            last_order=raw.get("last_order") if isinstance(raw.get("last_order"), str) else None,
            owed=bool(raw.get("owed", False)),
            last_drop_block=last_drop,
            wish=wish,
            sensor=SensorFreshness.from_dict(raw.get("sensor")),
        )
        state.hydrate_standing()
        return state


class Command(NamedTuple):
    """One thermostat write emitted by :func:`decide`."""

    group_id: str
    entity_id: str
    target_c: float  #: thermostat-scale setpoint rounded up to the entity's step
    room_ceiling_c: float  #: room-scale ceiling before offset
    kind: str  #: "rise" | "drop" | "restore"
    reason: str


@dataclass(frozen=True)
class CycleDecision:
    """Output of pure :func:`decide` over all zone groups."""

    states: dict[str, RoomState]
    commands: tuple[Command, ...]
    planned_setpoints: dict[str, float]  #: group_id -> setpoint used by solver (raw wish, last reported, or inf/(-inf))
    minimum_flow_lift_k: float
    reason: str | None  #: None when nominal, or "minimum_flow" / house-level pause reason
    defer_lift_for_scene: bool
    drops_blocked_by_rise: bool


def _group_flow_share(group: ZoneGroupSpec) -> float:
    return 0.0 if group.actuation_slot is None else float(group.actuation_slot.min_flow_share)


def _wish_active(wish: PersonWish | None, now: datetime) -> bool:
    if wish is None:
        return False
    return utc_elapsed_seconds(wish.until, now) > 0.0


def _clamp_wish_clock(wish: PersonWish, now: datetime) -> PersonWish:
    """Guard against clock jumping backward during a manual hold (never extend past original hold length)."""
    elapsed = utc_elapsed_seconds(now, wish.set_at)
    if elapsed < -_MAX_FUTURE_SKEW_S:
        hold = timedelta(seconds=max(0.0, utc_elapsed_seconds(wish.until, wish.set_at)))
        return PersonWish(value_c=wish.value_c, set_at=now, until=utc_shift(now, hold), raw=wish.raw)
    return wish


def decide(
    groups: Sequence[ZoneGroupSpec],
    readings: Mapping[str, ActuationReading],
    states: Mapping[str, RoomState],
    ceilings: Mapping[str, float] | None,
    bounds: Mapping[str, tuple[float, float]],
    now: datetime,
    *,
    house_allowed: bool = True,
    house_reason: str | None = None,
    shortened_plan: bool = False,
    last_change_at: datetime | None = None,
    day_start_hour: float = 6.0,
    night_start_hour: float = 22.0,
    wish_seam: ThermostatWishSeam | None = None,
    external_heat_kw: float = 0.0,
    buffer_is_store: bool = False,
    room_evidence_reasons: Mapping[str, str | None] | None = None,
    enforce_minimum_flow: bool = True,
) -> CycleDecision:
    """Pure decision over all groups simultaneously (C1-C12, C4, C5, C6, C7, C9, POC items 1, 3, 4, 5, 7).

    Returns updated states and ordered commands (rises strictly before drops; drops suppressed
    while any rise C9 relies on is still unreported or within the ``SCENE_SETTLE_S`` debounce window).
    """
    now_ts = now.timestamp()
    block = block_key(now)
    seam = wish_seam or NoWishSeam()
    next_states: dict[str, RoomState] = {}
    planned_setpoints: dict[str, float] = {}
    desired_room: dict[str, float] = {}
    rises: list[Command] = []
    drops: list[Command] = []
    restores: list[Command] = []
    evidence = room_evidence_reasons or {}

    # Pass 1: update state, freshness, C6 person wishes, C7 silent/off handling, and desired base ceiling.
    for group in groups:
        gid = group.group_id
        reading = readings.get(gid)
        if not controlled(group) or reading is None or reading.entity_id is None:
            if reading is not None and reading.off:
                planned_setpoints[gid] = -math.inf
            elif reading is not None and reading.reported_c is not None:
                planned_setpoints[gid] = reading.reported_c
            else:
                planned_setpoints[gid] = math.inf
            continue

        prev = states.get(gid)
        st = replace(prev) if prev is not None and prev.entity_id == reading.entity_id else RoomState(gid, reading.entity_id)
        st.standing = replace(st.standing) if prev is not None and prev.entity_id == reading.entity_id else Standing(by_hand=True)
        st.hydrate_standing()

        # Maintain newest reported setpoint (C7).
        if reading.reported_c is not None and math.isfinite(reading.reported_c) and reading.delivers:
            st.last_reported_c = reading.reported_c

        # Clamp/expire existing wish (clock guard).
        if st.wish is not None:
            st.wish = _clamp_wish_clock(st.wish, now)
            if not _wish_active(st.wish, now):
                st.wish = None
                seam.notify_person_wish(gid, None)

        # External wish seam (for future R13-TIMED-WISH / R13-THERMOSTAT join).
        ext_wish = seam.external_wish(gid, now)
        if ext_wish is not None:
            st.wish = ext_wish

        # Check off / non-answering / stale room sensor (C6 off, C7 silent, unified freshness).
        if reading.off:
            st.status, st.pause_reason, st.owed = "paused", "thermostat_off", False
            planned_setpoints[gid] = -math.inf
            next_states[gid] = st
            continue
        if not reading.delivers or not reading.air_fresh or reading.reported_c is None:
            st.status = "paused"
            st.pause_reason = "no_contact" if not reading.delivers or reading.reported_c is None else "stale_sensor"
            st.owed = False
            planned_setpoints[gid] = st.last_reported_c if st.last_reported_c is not None else math.inf
            next_states[gid] = st
            continue

        # Classify reported setpoint (POC item 1: Standing + R1 + R2).
        verdict = classify_reading(st.standing, reading, now_ts)
        if verdict == "ours":
            st.owed = False
            st.standing.kept = True
            st.standing.gone = False
            st.standing.theirs = False
        elif verdict == "person":
            # C6: person wins immediately, drops owed write, raw wish is NOT clipped to band (POC item 7).
            raw_room_wish = reading.reported_c - reading.offset_k
            st.wish = PersonWish(
                value_c=raw_room_wish,
                set_at=now,
                until=next_boundary(now, day_start_hour, night_start_hour, min_hold_h=MIN_PERSON_HOLD_H),
                raw=True,
            )
            st.owed = False
            st.standing.theirs = True
            st.standing.asked = None
            seam.notify_person_wish(gid, st.wish)

        # If a person's wish stands, leave the thermostat alone and plan at the raw wish.
        if _wish_active(st.wish, now) and st.wish is not None:
            st.status, st.pause_reason = "person", None
            planned_setpoints[gid] = st.wish.value_c
            next_states[gid] = st
            continue

        # House-level or per-room evidence refusal -> restore found value (unless already watching).
        room_why = evidence.get(gid)
        if not house_allowed or room_why is not None:
            st.pause_reason = house_reason if not house_allowed else room_why
            if st.found_c is not None and st.status in ("planned", "paused"):
                target_dev = round_up_to_step(st.found_c + reading.offset_k, reading.step_k)
                if abs(reading.reported_c - target_dev) > 1e-6:
                    restores.append(Command(gid, st.entity_id, target_dev, st.found_c, "restore", st.pause_reason or "restore"))
                    st.last_order = "restore"
                    st.owed = True
                else:
                    st.owed = False
            st.status = "watching"
            planned_setpoints[gid] = st.found_c if st.found_c is not None else reading.reported_c - reading.offset_k
            next_states[gid] = st
            continue

        # Capture found setpoint before first write (never overwritten by later commands).
        if st.found_c is None:
            st.found_c = reading.reported_c - reading.offset_k

        lo_c, hi_c = bounds.get(gid, (reading.reported_c - reading.offset_k, reading.reported_c - reading.offset_k))
        if external_heat_kw > 0.0:
            raw_ceil = hi_c
        elif ceilings is None or gid not in ceilings:
            raw_ceil = st.found_c
        else:
            raw_ceil = float(ceilings[gid])
        # C3: never under lower bound at any hour; upper bound clamped to room/thermostat max.
        desired_room[gid] = min(max(raw_ceil, lo_c), hi_c) if lo_c <= hi_c else lo_c
        st.status, st.pause_reason = "planned", None
        planned_setpoints[gid] = desired_room[gid]
        next_states[gid] = st

    # Pass 2: C9 live minimum-flow lift on measured temperatures and REPORTED setpoints (never our commands).
    lift_k = 0.0
    cycle_reason: str | None = None if house_allowed else house_reason
    defer_lift = False
    if enforce_minimum_flow and not buffer_is_store and groups and desired_room:
        reported_arr = np.array([
            (-math.inf if (r := readings.get(g.group_id)) is not None and r.off
             else (r.reported_c - r.offset_k) if (r is not None and r.reported_c is not None and r.delivers and r.air_fresh)
             else math.inf if (r is None or not controlled(g))
             else -math.inf)
            for g in groups
        ], dtype=float)[:, None]
        air_arr = np.array([
            (r.air_c if (r := readings.get(g.group_id)) is not None and r.air_c is not None else 20.0)
            for g in groups
        ], dtype=float)[:, None]
        flow_arr = np.array([
            (_group_flow_share(g) if (r := readings.get(g.group_id)) is not None and r.answers and not r.off else 0.0)
            for g in groups
        ], dtype=float)
        ours_arr = np.array([g.group_id in desired_room for g in groups], dtype=bool)
        if ours_arr.any():
            base_opened = openings(reported_arr, air_arr, np.zeros_like(flow_arr), np.zeros_like(ours_arr))
            short = float((flow_arr[:, None] * base_opened).sum()) < 1.0 - 1e-9
            if short:
                # POC item 4: wait SCENE_SETTLE_S after the last thermostat change before emitting a C9 lift.
                if last_change_at is not None and 0.0 <= utc_elapsed_seconds(now, last_change_at) < SCENE_SETTLE_S:
                    defer_lift = True
                else:
                    lo, hi = 0.0, room_law.MOST_LIFT_K
                    for _ in range(14):
                        mid = 0.5 * (lo + hi)
                        lifted = openings(reported_arr + mid * ours_arr[:, None], air_arr, np.zeros_like(flow_arr), np.zeros_like(ours_arr))
                        if float((flow_arr[:, None] * lifted).sum()) >= 1.0 - 1e-9:
                            hi = mid
                        else:
                            lo = mid
                    # Verify whether full lift restores minimum flow (POC item 5).
                    at_max = openings(reported_arr + room_law.MOST_LIFT_K * ours_arr[:, None], air_arr, np.zeros_like(flow_arr), np.zeros_like(ours_arr))
                    if float((flow_arr[:, None] * at_max).sum()) < 1.0 - 1e-9:
                        cycle_reason = "minimum_flow"
                        lift_k = room_law.MOST_LIFT_K
                    else:
                        lift_k = hi
                    for gid in list(desired_room):
                        r = readings[gid]
                        lo_c, hi_c = bounds.get(gid, (desired_room[gid], desired_room[gid]))
                        top_c = r.therm_max_c - r.offset_k if r.therm_max_c is not None else hi_c
                        if cycle_reason == "minimum_flow":
                            desired_room[gid] = max(desired_room[gid], top_c)
                        else:
                            desired_room[gid] = min(max(desired_room[gid] + lift_k, lo_c), max(hi_c, top_c))
                        planned_setpoints[gid] = desired_room[gid]

    # Pass 3: emit rises (at once) and drops (once per 6h block, never on shortened plans, never before rises land).
    any_unreported_rise = False
    for group in groups:
        gid = group.group_id
        if gid not in desired_room:
            continue
        r = readings[gid]
        st = next_states[gid]
        assert r.reported_c is not None
        target_room = desired_room[gid]
        target_dev = round_up_to_step(target_room + r.offset_k, r.step_k)
        # Never send below C3 lower bound after rounding.
        lo_c, _hi_c = bounds.get(gid, (target_room, target_room))
        floor_dev = round_up_to_step(lo_c + r.offset_k, r.step_k)
        if target_dev < floor_dev:
            target_dev = floor_dev
        if r.therm_max_c is not None and math.isfinite(r.therm_max_c):
            target_dev = min(target_dev, r.therm_max_c)

        delta = target_dev - r.reported_c
        if abs(delta) <= 1e-6:
            st.owed = False
            st.command_c = target_room
            continue

        if delta > 0.0:
            # C4: a rise is written at once (unless waiting for a scene to settle on a pure C9 lift).
            if defer_lift and lift_k == 0.0 and st.command_c is not None and target_dev <= round_up_to_step(st.command_c + r.offset_k, r.step_k):
                continue
            why = "minimum_flow" if cycle_reason == "minimum_flow" else ("c9_lift" if lift_k > 0.0 else "plan_rise")
            rises.append(Command(gid, st.entity_id, target_dev, target_room, "rise", why))
            st.command_c = target_room
            st.last_order = "rise"
            st.owed = True
            any_unreported_rise = True
        else:
            # C4: drops only once per 6 h block, and never on a shortened plan.
            if shortened_plan or st.last_drop_block == block:
                continue
            drops.append(Command(gid, st.entity_id, target_dev, target_room, "drop", "plan_drop"))

    # Also treat any already-owed rise as blocking drops so C9 never drops before a rise is confirmed.
    for st in next_states.values():
        if st.owed and st.last_order == "rise":
            any_unreported_rise = True

    drops_blocked = any_unreported_rise or defer_lift
    accepted_drops: list[Command] = []
    if not drops_blocked:
        for cmd in drops:
            st = next_states[cmd.group_id]
            st.command_c = cmd.room_ceiling_c
            st.last_order = "drop"
            st.owed = True
            st.last_drop_block = block
            accepted_drops.append(cmd)

    ordered = tuple([*restores, *rises, *accepted_drops])
    return CycleDecision(
        states=next_states,
        commands=ordered,
        planned_setpoints=planned_setpoints,
        minimum_flow_lift_k=lift_k,
        reason=cycle_reason,
        defer_lift_for_scene=defer_lift,
        drops_blocked_by_rise=drops_blocked and bool(drops),
    )


# ---------------------------------------------------------------------------
# C14 pump shift and Point 2 carry measured-water subtraction (one owner)
# ---------------------------------------------------------------------------


def shift_for_pump(
    command_shift_c: float | None,
    *,
    control_active: bool,
    room_left_c: float | None,
    power_loop_active: bool = False,
    write_budget_exhausted: bool = False,
) -> float:
    """How much shift to add to the pump's open-loop command (C14, POC item 8).

    Returns 0.0 when control is inactive, when ``power_loop_active`` (the power loop reads measured
    water directly and must NOT receive a second shift), or when the write budget is exhausted.
    """
    if not control_active or power_loop_active or write_budget_exhausted:
        return 0.0
    if command_shift_c is None or not math.isfinite(command_shift_c) or command_shift_c <= 0.0:
        return 0.0
    if room_left_c is None or not math.isfinite(room_left_c):
        return float(command_shift_c)
    return float(min(command_shift_c, max(room_left_c, 0.0)))


def reduced_water_c(
    measured_c: float | None,
    shift_c: float,
    *,
    physical_max_c: float | None = None,
) -> float | None:
    """Point 2 carry: one rule for comparing measured water against today's curve or map.

    Checks ``physical_max_c`` (e.g. ``FLOW_SUPPLY_MAX_C``) BEFORE subtracting ``shift_c`` so an
    implausible hot reading never slips past the cap once reduced.
    """
    if measured_c is None or not math.isfinite(measured_c):
        return None
    if physical_max_c is not None and measured_c > physical_max_c:
        return None
    if not math.isfinite(shift_c) or shift_c <= 0.0:
        return float(measured_c)
    return float(measured_c) - float(shift_c)


# ---------------------------------------------------------------------------
# Per-coordinator side tables (zero new coordinator attributes)
# ---------------------------------------------------------------------------

_SHIFTS: WeakKeyDictionary[Any, float] = WeakKeyDictionary()
_WANTED: WeakKeyDictionary[Any, dict[str, tuple[float, float]]] = WeakKeyDictionary()
_CONTROLLED: WeakKeyDictionary[Any, frozenset[str]] = WeakKeyDictionary()
_STATES: WeakKeyDictionary[Any, dict[str, RoomState]] = WeakKeyDictionary()
_LEDGERS: WeakKeyDictionary[Any, ShadowLedger] = WeakKeyDictionary()
_LAST_CHANGE: WeakKeyDictionary[Any, datetime] = WeakKeyDictionary()
_LAST_REASON: WeakKeyDictionary[Any, str | None] = WeakKeyDictionary()


def shift_in_force(owner: Any) -> float:
    """Current shift applied to the pump command for ``owner``; 0.0 when uncontrolled."""
    return _SHIFTS.get(owner, 0.0)


def set_shift_in_force(owner: Any, shift_c: float) -> None:
    if shift_c > 0.0 and math.isfinite(shift_c):
        _SHIFTS[owner] = float(shift_c)
    else:
        _SHIFTS.pop(owner, None)


def wanted_map(owner: Any) -> Mapping[str, tuple[float, float]]:
    """``entity_id -> (wanted_c, command_c)`` for controlled rooms (empty when uncontrolled)."""
    return _WANTED.get(owner, {})


def controlled_entities(owner: Any) -> frozenset[str]:
    """Entity ids currently under our command (for marking ``room_history`` rows)."""
    return _CONTROLLED.get(owner, frozenset())


def note_thermostat_change(owner: Any, now: datetime) -> None:
    """Record the latest state change of a controlled thermostat for ``SCENE_SETTLE_S`` debouncing."""
    _LAST_CHANGE[owner] = now


def last_thermostat_change(owner: Any) -> datetime | None:
    return _LAST_CHANGE.get(owner)


def note_room_law_preempt(owner: Any, *, preempted: bool) -> str | None:
    """Track consecutive preemptions of room-law runs (room-law-2 review carry 2)."""
    ledger = _LEDGERS.setdefault(owner, ShadowLedger())
    if preempted:
        ledger.consecutive_preempts += 1
    else:
        ledger.consecutive_preempts = 0
    return "preempted" if ledger.consecutive_preempts >= PREEMPT_REASON_AFTER else None


def has_controlled_rooms(groups: Sequence[ZoneGroupSpec]) -> bool:
    """True iff at least one group satisfies C1 (one room, climate mode, one climate entity)."""
    return any(controlled(g) for g in groups)


def read_actuation_readings(
    reader: Any,
    groups: Sequence[ZoneGroupSpec],
    states: Mapping[str, RoomState],
    now: datetime,
    *,
    max_age_s: float = DEFAULT_SENSOR_MAX_AGE_S,
    offsets: Mapping[str, float] | None = None,
) -> dict[str, ActuationReading]:
    """Read every group's thermostat and unified room-air source (``sensor_entity`` over thermostat)."""
    now_ts = now.timestamp()
    out: dict[str, ActuationReading] = {}
    off_map = offsets or {}
    for group in groups:
        gid = group.group_id
        slot = group.actuation_slot
        if not controlled(group) or slot is None:
            out[gid] = ActuationReading(gid, None, None, None, False, False)
            continue
        eid = slot.climate_entities[0]
        raw_state = reader.hass.states.get(eid)
        delivers = delivers_to(raw_state)
        therm_read = inputs.read_room(reader, eid)
        separate = bool(group.sensor_entity)
        air_read = inputs.read_room(reader, group.sensor_entity) if separate and group.sensor_entity else therm_read
        st = states.get(gid)
        sensor = st.sensor if st is not None else SensorFreshness()
        ha_changed = None
        air_state = reader.hass.states.get(group.sensor_entity if separate else eid)
        if air_state is not None and getattr(air_state, "last_changed", None) is not None:
            ha_changed = air_state.last_changed.timestamp()
        air_fresh = air_read.problem is None and sensor.observe(
            air_read.temperature_c, now_ts, max_age_s=max_age_s, ha_last_changed_ts=ha_changed
        )
        therm_lo, therm_hi = inputs.setpoint_range_c(reader.hass, eid)
        attrs = getattr(raw_state, "attributes", None) or {}
        declared_step = finite_float(attrs.get("target_temp_step"))
        changed_by = by_person(raw_state)
        out[gid] = ActuationReading(
            group_id=gid,
            entity_id=eid,
            reported_c=therm_read.target_c,
            air_c=air_read.temperature_c if air_fresh else None,
            air_fresh=air_fresh,
            answers=delivers and air_fresh and therm_read.target_c is not None,
            hvac_mode=therm_read.hvac_mode,
            off=therm_read.hvac_mode == "off",
            delivers=delivers,
            step_k=room_step_k(declared_step),
            therm_min_c=therm_lo,
            therm_max_c=therm_hi,
            changed_by_person=changed_by,
            offset_k=float(off_map.get(gid, 0.0)),
            separate_sensor=separate,
        )
    return out


# ---------------------------------------------------------------------------
# Hold-ledger family integration and async dispatch through write_door
# ---------------------------------------------------------------------------


def hold_key(group_id: str) -> str:
    return f"{FAMILY_PREFIX}{group_id}"


def _write_room_thermostat_c(hass: Any, entry: Any, entity_id: str, value_c: float, step_k: float) -> Any:
    """Coroutine sending ``value_c`` rounded up to ``room_step_k`` through ``write_door``."""
    target_c = round_up_to_step(value_c, step_k)
    unit = inputs._setpoint_unit_of(hass, entity_id)
    device_val = inputs.temperature_from_c(target_c, unit)
    return write_door.send_command(
        hass,
        "climate",
        "set_temperature",
        {"entity_id": entity_id, "temperature": device_val},
        owner=entry,
        key=f"room_thermostat:{entity_id}",
        text="Room thermostat %s write failed: %s",
        args=(entity_id,),
        arrived=lambda: write_door.shows(hass.states.get(entity_id), "temperature", device_val, ROUND_TOLERANCE_K),
    )


def _thermostat_restorer(config: EntryConfig, group_id: str) -> off_restore.Restorer:
    """``off_restore`` family factory for ``room_thermostat/<group_id>`` (C11, C12, POC item 2)."""
    raw_groups = config.get("zone_groups") or ()
    try:
        groups: Sequence[ZoneGroupSpec] = (
            raw_groups
            if raw_groups and all(isinstance(g, ZoneGroupSpec) for g in raw_groups)
            else deserialize_zone_groups(raw_groups)
        )
    except ValueError:
        groups = ()
    group = next((g for g in groups if g.group_id == group_id), None)
    is_ours = group is not None and controlled(group)
    entity_id = group.actuation_slot.climate_entities[0] if is_ours and group is not None and group.actuation_slot is not None else ""

    async def _write(hass: Any, eid: str, value_c: Any) -> bool:
        target = finite_float(value_c)
        if target is None:
            return False
        attrs = getattr(hass.states.get(eid), "attributes", None) or {}
        step = room_step_k(finite_float(attrs.get("target_temp_step")))
        sent = await _write_room_thermostat_c(hass, hass, eid, target, step)
        return bool(sent)

    def _theirs(hass: Any, eid: str) -> bool:
        # Check persisted wish state across coordinators if available.
        for states in _STATES.values():
            for st in states.values():
                if st.entity_id == eid and st.status == "person" and st.wish is not None:
                    return True
        return False

    def _waits(hass: Any, entry: Any, _cfg: Any, reason: str) -> bool:
        return reason == off_restore.STALE and fault_hold.held(entry)

    return off_restore.Restorer(
        entity_id=entity_id,
        write=_write,
        baseline_of=lambda hass, eid: inputs.read_setpoint(hass, eid),
        ours=is_ours,
        theirs=_theirs,
        waits=_waits,
        same_stands=False,
    )


off_restore.register_family(FAMILY_PREFIX, _thermostat_restorer)


async def async_apply_commands(
    hass: Any,
    entry: Any,
    owner: Any,
    config: Mapping[str, Any],
    groups: Sequence[ZoneGroupSpec],
    decision: CycleDecision,
    readings: Mapping[str, ActuationReading],
    *,
    mode: str,
    now: datetime,
) -> int:
    """Persist state ahead of every write, arm ``off_restore``, and dispatch rises before drops via ``write_door``."""
    if not has_controlled_rooms(groups):
        return 0
    if mode == MODE_OFF:
        await off_restore.async_restore(hass, entry, config, off_restore.OFF)
        return 0

    store_state = await off_restore.async_consumer_state(hass, entry, CONSUMER_STATE_KEY)
    store_rooms = store_state.setdefault("rooms", {})
    for gid, st in decision.states.items():
        store_rooms[gid] = st.as_dict()
    if owner in _LEDGERS:
        store_state["shadow"] = _LEDGERS[owner].as_dict()
    # Save-ahead BEFORE any write so a crash never loses found_c or sensor stamps (bare-valves carry 1).
    await off_restore.async_save_state(hass, entry)

    sent_count = 0
    wanted: dict[str, tuple[float, float]] = {}
    ours_eids: set[str] = set()
    for cmd in decision.commands:
        key = hold_key(cmd.group_id)
        reading = readings.get(cmd.group_id)
        st = decision.states[cmd.group_id]
        if cmd.kind == "restore":
            sent_count += await off_restore.async_restore(hass, entry, config, cmd.reason, only={key})
            continue
        if reading is None or not reading.delivers:
            continue
        async with off_restore.writing(hass, entry, key):
            # Invariant: no write without an armed found value.
            if not await off_restore.async_arm(hass, entry, config, key, before=st.found_c):
                continue
            st.before_c = reading.reported_c
            st.standing.sending(cmd.target_c, before=reading.reported_c, by_hand=True)
            # Re-persist before send so crash leaves written_device_c=None until landed.
            st.written_device_c = None
            store_rooms[cmd.group_id] = st.as_dict()
            await off_restore.async_save_state(hass, entry)
            sent = await _write_room_thermostat_c(hass, entry, cmd.entity_id, cmd.target_c, reading.step_k)
            if sent is Sent.LANDED:
                st.standing.landed(now.timestamp())
                st.written_device_c = cmd.target_c
                st.owed = False
                await off_restore.landed(entry, key, cmd.target_c)
                sent_count += 1
            else:
                st.standing.unsent(raised_at=now.timestamp() if sent is Sent.OWED else None)
                st.owed = sent is Sent.OWED
            store_rooms[cmd.group_id] = st.as_dict()
            await off_restore.async_save_state(hass, entry)

    for gid, st in decision.states.items():
        if st.status == "planned" and gid in decision.planned_setpoints and st.command_c is not None:
            wanted[st.entity_id] = (decision.planned_setpoints[gid], st.command_c)
            ours_eids.add(st.entity_id)
        elif st.status == "person" and st.wish is not None:
            wanted[st.entity_id] = (st.wish.value_c, st.wish.value_c)
    _STATES[owner] = dict(decision.states)
    _LAST_REASON[owner] = decision.reason
    if wanted:
        _WANTED[owner] = wanted
    else:
        _WANTED.pop(owner, None)
    if ours_eids:
        _CONTROLLED[owner] = frozenset(ours_eids)
    else:
        _CONTROLLED.pop(owner, None)
    return sent_count


def diagnostics_view(owner: Any, groups: Sequence[ZoneGroupSpec]) -> Mapping[str, Any] | None:
    """Diagnostics snapshot; returns ``None`` for a house with no controlled room (null control)."""
    if not has_controlled_rooms(groups):
        return None
    states = _STATES.get(owner)
    ledger = _LEDGERS.get(owner)
    if not states and ledger is None:
        return None
    return {
        "reason": _LAST_REASON.get(owner),
        "shift_in_force": round(shift_in_force(owner), 3),
        "shadow": None if ledger is None else ledger.as_dict(),
        "rooms": {
            gid: {
                "status": st.status,
                "pause_reason": st.pause_reason,
                "found_c": st.found_c,
                "command_c": st.command_c,
                "owed": st.owed,
            }
            for gid, st in (states or {}).items()
        },
    }
