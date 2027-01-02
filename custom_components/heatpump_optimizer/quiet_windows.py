"""The user's quiet windows: silent and off, on the plan (#1910).

Distinct from :mod:`silent_mode`, which models the pump's OWN night-mode
schedule -- a fact about the hardware the plan must respect. These windows
are the user's wish about noise. Some rows say "run silently here" (the
compressor capped, the plan buying the hours the cap makes cheap), others
say "plan nothing here" (no space heating and no hot-water slots in the
window). By tvofi's decision D1 of 2026-09-30 an Off window means solely that,
with nothing extra written: those steps are ordinary idle steps.

Two option keys, one spec per action, both in the unchanged
``dhw_schedule`` grammar; the fraction a silent row keeps is the existing
``silent_mode_power_fraction``. Four properties are the contract, and
``tests/features.py`` pins each:

* **Inert when unset**. No rows, an unreadable stored spec, or the whole
  horizon meeting no window returns ``None`` everywhere, and ``compose``
  hands the caller's ceiling back as the same object. An install that sets
  nothing plans bit for bit as before, and every value-bearing golden stays
  byte-identical.
* **Floored where silent, zero where off**. A silent step caps electrical
  power at ``max(fraction, CAPACITY_FLOOR_FRACTION) * p_max`` -- the same
  floor as the pump's own schedule and the capacity envelope, so a derate
  can trim the plan but never starve the house. An off step is a deliberate
  zero and is NOT floored: the plan pre-heats before it and the soft comfort
  penalty prices any shortfall through the published breach figures.
* **The solver's clock**. Steps are walked in UTC through
  ``drift.utc_step_starts`` and read in the step's own zone, so a window binds
  the real hours on a DST night.
* **Enforced only where enforceable**. Nothing while the optimizer is off
  (D2: switching it off inside a window undoes nothing). A silent row needs
  a control the optimizer can hold, which today is the capacity-limited slot
  being a ``switch``. That is decided from the entity ID's domain alone, so a
  switch that has not reported yet (state ``unknown``; many Tuya forks
  transmit on change only) is still a usable control: unknown is not off.
  Where a silent row cannot be enforced the plan is not capped for it and
  ``compose`` says so, so the card and one repair issue can say it too.

Where the capacity figure comes from (tvofi, 2026-10-04): a measured figure
is preferred over the configured fraction, while the pump runs with its
capacity-limited entity on. A heat-pump power entity (W or kW) supplies the
in-window ceiling directly, else a compressor-frequency reading scales
nameplate by ``hz / hz_max``. Otherwise the configured fraction
is used exactly as configured, including 1.0 meaning "rows shown,
nothing capped".

Kept free of Home Assistant imports so it can be unit-tested directly, like
``dhw_schedule`` and ``silent_mode``; hass state arrives as a ``get_state``
callable.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta, time, timezone
from typing import Any, Final, NamedTuple, TypeGuard

import numpy as np

from . import freq_control, silent_mode
from .const import (
    CAPACITY_FLOOR_FRACTION,
    CONF_COMPRESSOR_FREQ_ENTITY,
    CONF_COMPRESSOR_FREQ_SENSOR,
    CONF_DHW_WINDOWS,
    CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY,
    CONF_POWER_ENTITY,
    CONF_QUIET_OFF_WINDOWS,
    CONF_QUIET_SILENT_WINDOWS,
    CONF_SILENT_MODE_FRACTION,
    DEFAULT_COMPRESSOR_FREQ_MAX_HZ,
    DEFAULT_COMPRESSOR_FREQ_MIN_HZ,
    DEFAULT_DHW_WINDOWS,
)
from .dhw_schedule import (
    DHWWindowError,
    Window,
    format_day_selector,
    hour_in_windows,
    parse_day_overrides,
    parse_weekly_windows,
    parse_windows,
    windows_for_day,
)
from .entry_config import EntryConfig
from .inputs import InputReader, StateLookupHass, entry_reader
from .modbus_prefill import night_mode_write_ids, package_prefix
from .drift import utc_step_starts
from .plan_step import PLAN_STEP_HOURS, PLAN_STEP_MINUTES, plan_step_start
from .thermal_model import dhw_enabled_from_config

#: The per-step action codes, as one int8 array element per step.
ACTION_NONE: Final = 0
ACTION_SILENT: Final = 1
ACTION_OFF: Final = 2

_DAY_NAMES: Final = (
    "Monday", "Tuesday", "Wednesday", "Thursday", "Friday",
    "Saturday", "Sunday",
)


@dataclass(frozen=True)
class QuietCompose:
    """What quiet windows did to one solve's limits.

    ``caps`` is the electrical ceiling after the silent windows folded in
    (``None`` and the caller's own object unchanged when they cap nothing).
    Off steps are NOT expressed here -- a zero entry would collapse the
    DHW planner's horizon-minimum run cap, so off rides ``off_steps`` and
    the space-heating caps array instead. ``actions`` is the resolved
    per-step action array for publication; ``silent_dropped`` says silent
    rows existed and this solve does not hold them all. The card's "not
    enforced" marker and the repair issue ask :func:`silent_unenforceable`.
    """

    caps: np.ndarray | None
    off_steps: np.ndarray | None
    actions: np.ndarray | None
    silent_dropped: bool
    cap_reasons: np.ndarray | None = None


def step_actions(
    start_time: datetime,
    n_steps: int,
    dt_hours: float,
    silent_spec: str | None,
    off_spec: str | None,
) -> np.ndarray | None:
    """The per-step action array (``ACTION_*`` codes), or ``None``.

    ``None`` when neither spec names a window the horizon reaches, so the
    solve's limits stay free of an array nobody reads. A step inside both
    specs resolves to off -- the specs may not overlap (``overlap_problem``
    refuses it at save), so this can only arrive from a hand-edited store,
    and refusing to plan in the window is the safe reading.
    """
    if n_steps <= 0:
        return None
    parsed = _parse_spec_pair(silent_spec, off_spec)
    if parsed is None:
        return None
    (s_win, s_weekly), (o_win, o_weekly) = parsed
    out = np.full(n_steps, ACTION_NONE, dtype=np.int8)
    for i, step in enumerate(
        utc_step_starts(start_time, n_steps, timedelta(hours=dt_hours))
    ):
        hour = step.hour + step.minute / 60.0
        day = step.weekday()
        if hour_in_windows(hour, windows_for_day(o_weekly, day, o_win)):
            out[i] = ACTION_OFF
        elif hour_in_windows(
            hour, windows_for_day(s_weekly, day, s_win)
        ):
            out[i] = ACTION_SILENT
    return out if bool(np.any(out)) else None


#: The plan's steps of a day.
_DAY_STEPS: Final = 24 * 60 // PLAN_STEP_MINUTES


def _week_actions(silent_spec: str | None, off_spec: str | None) -> np.ndarray | None:
    """:func:`step_actions` over the seven days from a Monday."""
    return step_actions(datetime(2026, 1, 5, tzinfo=timezone.utc), 7 * _DAY_STEPS, PLAN_STEP_HOURS, silent_spec, off_spec)


def silent_rows(spec: Any) -> TypeGuard[str]:
    """Whether ``spec`` names a silent window the week can reach.

    The same :func:`step_actions` the solve uses, over seven days from a Monday,
    so a weekday token and an overnight window are rows and an empty or
    unreadable spec is not. No rows means the switch is never written.
    True only for a ``str``, which is what lets the caller pass it to
    :func:`inside_silent`.
    """
    if not isinstance(spec, str) or not spec.strip():
        return False
    return _week_actions(spec, None) is not None


def inside_silent(silent_spec: str, off_spec: Any, now: datetime) -> bool:
    """Whether the step covering ``now`` is silent, off winning an overlap.

    The same :func:`step_actions` the solve uses, so a hand-edited store whose
    off row overlaps a silent row holds the switch off: that step is idle,
    not a silent one.
    """
    actions = step_actions(plan_step_start(now), 1, PLAN_STEP_HOURS, silent_spec, off_spec)
    return actions is not None and int(actions[0]) == ACTION_SILENT


def _action_at(config: Mapping[str, Any], now: datetime) -> int:
    """The ``ACTION_*`` code of the step covering ``now`` under ``config``'s two specs."""
    actions = step_actions(
        plan_step_start(now), 1, PLAN_STEP_HOURS,
        config.get(CONF_QUIET_SILENT_WINDOWS), config.get(CONF_QUIET_OFF_WINDOWS),
    )
    return ACTION_NONE if actions is None else int(actions[0])


def off_now(config: Mapping[str, Any], now: datetime) -> bool:
    """Whether the step covering ``now`` is inside an Off window: no heat is asked for."""
    return _action_at(config, now) == ACTION_OFF


def longest_open_h(off_spec: str | None) -> float:
    """Each weekday's longest stretch without an Off window, hours, counted from before midnight; the least of the seven."""
    found = _week_actions(None, off_spec)
    week = [False] * (7 * _DAY_STEPS) if found is None else [int(code) == ACTION_OFF for code in found]
    run, longest = 0, [0] * 7
    for i, off in enumerate(week + week):  # twice round: Sunday's stretch runs into Monday
        run = 0 if off else run + 1
        if i >= len(week):
            day = i // _DAY_STEPS - 7
            longest[day] = max(longest[day], run)
    return min(longest) * PLAN_STEP_HOURS


def quiet_reason(config: Mapping[str, Any], now: datetime) -> str | None:
    """Why the step covering ``now`` is inside a configured quiet window, or ``None``.

    The solve honours the windows (``off_steps``, the silent cap); an action
    that replaces the solve's -- the system-identification experiment's step
    -- would not, so the experiment stands down inside one (R10-CEILING-PROBE).
    """
    return {ACTION_OFF: "inside a quiet off window", ACTION_SILENT: "inside a quiet silent window"}.get(_action_at(config, now))


def silent_control_usable(entity_id: Any) -> bool:
    """Whether the optimizer can hold a silent window through ``entity_id``.

    True exactly when the configured capacity-limited slot is a ``switch``:
    the Tuya night/mute switches. A ``binary_sensor`` (GCHV's read-only
    flag) cannot be written, so those installs fall to SW-4's schedule
    registers. Decided from the entity ID's domain and NEVER from the
    state. A switch that has not reported yet reads ``unknown`` -- unknown
    is not off -- and the gate must not drop the window for a silence that
    is only the device transmitting on change.
    """
    if not isinstance(entity_id, str) or "." not in entity_id:
        return False
    return entity_id.split(".", 1)[0].strip().lower() == "switch"


def gchv_schedule_ready(
    config: Mapping[str, Any], get_state: Callable[[str], Any] | None
) -> bool:
    """Whether the GCHV night-mode numbers can hold a silent window.

    The capacity-limited slot must be register 68's flag (so the prefix
    resolves) and all four hour/minute numbers must be present. The flag's
    on/off state is not a control -- the package has no silent on/off
    register -- and is not consulted.
    """
    if get_state is None:
        return False
    prefix = package_prefix(config.get(CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY))
    if not prefix:
        return False
    return all(get_state(eid) is not None for eid in night_mode_write_ids(prefix).values())


def _whole_day(start: float, end: float) -> bool:
    """An equal pair of register times, which cannot hold a window: a whole day."""
    return wall_clock(start) == wall_clock(end)


def gchv_fits_pump(spec: str | None) -> bool:
    """Whether ``spec`` is one daily window the same every day, shorter than the day.

    Registers 518/519 hold one start/end pair for every day, and an equal pair is no window. Two windows
    on one day, or days that differ, cannot be stored; the next window is
    still written and the rest are marked not enforced (#1913).
    """
    days = _gchv_days(spec)
    if days is None or any(len(day) != 1 for day in days):
        return False
    first = days[0][0]
    return not _whole_day(*first) and all(day[0] == first for day in days)


def next_gchv_window(
    now: datetime, spec: str | None
) -> tuple[float, float] | None:
    """The next GCHV window's start/end hours (wraps as start > end).

    A wrapping 22:00-06:00 is one window, even though the DHW grammar
    splits it at midnight. A window that has already started and not yet
    ended is the next one -- the pump should already be holding it.
    """
    days = _gchv_days(spec)
    if days is None:
        return None
    tz = now.tzinfo
    yesterday = now.date() - timedelta(days=1)
    for start, end in days[yesterday.weekday()]:
        if start < end:
            continue
        begin = _gchv_at(yesterday, start, tz)
        finish = _gchv_at(now.date(), end, tz)
        if now < finish:
            if now >= begin:
                return (start, end)
    for offset in range(8):
        day = now.date() + timedelta(days=offset)
        for start, end in days[day.weekday()]:
            if _whole_day(start, end):
                continue
            finish = (
                _gchv_at(day, end, tz) if start < end
                else _gchv_at(day + timedelta(days=1), end, tz)
            )
            if now < finish:
                return (start, end)
    return None


def silent_unenforceable(
    config: Mapping[str, Any], get_state: Callable[[str], Any] | None = None
) -> bool:
    """True when silent rows are configured and cannot be fully held.

    A switch control is fully holdable from its entity-id domain alone.
    A GCHV schedule is fully holdable only when the four numbers resolve
    and the spec is one daily window the same every day.
    """
    spec = config.get(CONF_QUIET_SILENT_WINDOWS)
    if not spec:
        return False
    if silent_control_usable(config.get(CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY)):
        return False
    return not (gchv_schedule_ready(config, get_state) and gchv_fits_pump(spec))


def _gchv_days(spec: str | None) -> list[list[tuple[float, float]]] | None:
    """Per weekday, GCHV windows with midnight wraps merged back together."""
    parsed = _parse_spec_pair(spec, None)
    if parsed is None:
        return None
    (win, weekly), _unused = parsed
    return [_gchv_merge(windows_for_day(weekly, day, win)) for day in range(7)]


def _gchv_merge(segments: list[Window]) -> list[tuple[float, float]]:
    """Rejoin a midnight wrap the DHW normaliser split into two segments."""
    if not segments:
        return []
    segs = list(segments)
    wrap: tuple[float, float] | None = None
    if len(segs) >= 2 and segs[0][0] <= 0.0 and segs[-1][1] >= 24.0:
        wrap = (segs[-1][0], segs[0][1])
        segs = segs[1:-1]
    out = list(segs)
    if wrap is not None:
        out.append(wrap)
    return out


def wall_clock(hour: float) -> tuple[int, int]:
    """An hour-of-day as the wall clock's ``(hour, minute)``, rounded to the minute.

    The end of the day folds to ``(0, 0)``: a clock -- a ``datetime.time``, a
    pump's schedule register -- has no 24:00. A window LABEL keeps 24:00
    (``dhw_schedule.format_clock``).
    """
    minutes = int(round(hour * 60.0)) % (24 * 60)
    return minutes // 60, minutes % 60


def _gchv_at(day: Any, hour: float, tz: Any) -> datetime:
    """``day`` at ``hour`` (hours past midnight, 24 being the next midnight) in ``tz``."""
    return datetime.combine(day + timedelta(days=round(hour * 60.0) // (24 * 60)), time(*wall_clock(hour)), tzinfo=tz)


def _silent_plan_spec(
    config: Mapping[str, Any],
    get_state: Callable[[str], Any] | None,
    start_time: datetime,
    silent_spec: Any,
) -> tuple[str | None, bool]:
    """The silent spec the plan should cap, and whether any row is dropped.

    A GCHV install that needs more than one daily window still caps the
    next window (what the pump will hold) and marks the rest not enforced.
    """
    if not silent_spec:
        return None, False
    spec = str(silent_spec)
    if silent_control_usable(config.get(CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY)):
        return spec, False
    if not gchv_schedule_ready(config, get_state):
        return None, True
    if gchv_fits_pump(spec):
        return spec, False
    nxt = next_gchv_window(start_time, spec)
    if nxt is None:
        return None, True
    return f"{_fmt(nxt[0])}-{_fmt(nxt[1])}", True


def _power_entity_kw(
    power_id: str,
    get_state: Callable[[str], Any],
    *,
    reader: InputReader | None = None,
) -> float | None:
    """A heat-pump power entity's reading in kW, or ``None``.

    The entity's own declared unit converts to kW through the same
    normaliser every other power read uses. An unrecognised unit, a
    non-finite figure and a reading at or below zero are no reading rather
    than a guess, because a wrongly scaled ceiling is worse than none.
    """
    r = reader if reader is not None else InputReader(
        StateLookupHass(get_state), {CONF_POWER_ENTITY: power_id}
    )
    return r.read_state_power_kw(CONF_POWER_ENTITY, entity_id=power_id, sign="positive")


def _within_nameplate(kw: float | None, p_max: float) -> float | None:
    """``kw`` when it is a draw the nameplate admits, ``(0, p_max]``, else ``None``.

    The range bound on a measured ceiling (D7-s2-61): ``silent_cap_kw``
    clipped a reading past the nameplate down to ``p_max`` itself. An
    absurd figure -- a wrong entity, a wrong unit, a frequency past its
    configured maximum -- read as "silent costs nothing" and lifted the cap
    entirely, and the fallbacks never ran. A figure the nameplate does not
    admit is no measurement.
    """
    return kw if kw is not None and 0.0 < kw <= p_max else None


def _runs_silent(reader: InputReader) -> bool:
    """Whether the capacity-limited entity says the pump is in silent mode now.

    A flag its source pushes on change holds until it changes, so one that is
    ``quiet`` past its age limit still answers.
    """
    limited = reader.read_bool(CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY)
    return bool(limited.flag) and (limited.ok or limited.quiet)


def measured_ceiling_kw(
    config: Mapping[str, Any],
    get_state: Callable[[str], Any] | None,
    p_max: float,
    *,
    reader: InputReader | None = None,
) -> float | None:
    """The ceiling measured in silent mode, in kW, or ``None`` when nothing measures it now.

    Preference order (tvofi, 2026-10-04): a heat-pump power entity first,
    then a compressor-frequency reading scaled by ``hz / hz_max`` over the
    range the frequency configuration carries. The figure is read once, on
    the loop, when the solve's inputs are assembled. It answers "what does
    silent cost" only while the capacity-limited entity reads on and the
    compressor runs: an unlimited pump's draw is no silent ceiling, and
    neither is a standby draw (D6-s11-07). Either figure is held to
    :func:`_within_nameplate`, so one the nameplate does not admit falls
    through to the next source.
    """
    from .thermal_model import ThermalParameters, on_threshold_kw

    if get_state is None or p_max <= 0.0:
        return None
    cfg = EntryConfig.from_mapping(config)
    r = reader if reader is not None else entry_reader(StateLookupHass(get_state), cfg)
    if not _runs_silent(r):
        return None
    power_id = config.get(CONF_POWER_ENTITY)
    if isinstance(power_id, str) and power_id:
        kw = _within_nameplate(_power_entity_kw(power_id, get_state, reader=r), float(p_max))
        if kw is not None:
            return kw if kw >= on_threshold_kw(ThermalParameters.from_config(config)) else None
    hz, _, hz_max, _ = freq_control.resolve_reading(
        config.get(CONF_COMPRESSOR_FREQ_ENTITY),
        config.get(CONF_COMPRESSOR_FREQ_SENSOR),
        get_state,
        cfg.compressor_freq_min_hz or DEFAULT_COMPRESSOR_FREQ_MIN_HZ,
        cfg.compressor_freq_max_hz or DEFAULT_COMPRESSOR_FREQ_MAX_HZ,
        reader=r,
    )
    if hz is not None and hz > 0.0 and hz_max > 0.0:
        return _within_nameplate(hz / hz_max * float(p_max), float(p_max))
    return None


def silent_cap_kw(
    config: Mapping[str, Any],
    get_state: Callable[[str], Any] | None,
    p_max: float,
    *,
    reader: InputReader | None = None,
) -> float | None:
    """The in-window electrical ceiling a silent step carries, in kW.

    A figure measured in silent mode (:func:`measured_ceiling_kw`), raised to the same
    floor the configured fraction answers to -- the floor is the capacity
    envelope's, not the fraction's, so it holds for both. Otherwise the
    configured ``silent_mode_power_fraction`` exactly as configured:
    ``None`` at 1.0, which keeps an unconfigured fraction from capping
    anything while the rows still show (and the card still says the
    fraction is unset).
    """
    if p_max <= 0.0:
        return None
    measured = measured_ceiling_kw(config, get_state, p_max, reader=reader)
    if measured is not None:
        return max(measured, CAPACITY_FLOOR_FRACTION * float(p_max))
    fraction = EntryConfig.from_mapping(config).silent_mode_power_fraction
    if fraction is None or fraction >= 1.0:
        return None
    return max(fraction, CAPACITY_FLOOR_FRACTION) * float(p_max)


def tighten_caps(
    caps: np.ndarray | None,
    reasons: np.ndarray | None,
    other: np.ndarray | None,
    reason: str,
) -> tuple[np.ndarray | None, np.ndarray | None]:
    """Tighten ``caps`` by ``other`` (elementwise min), tracking binding ``reason``.

    Ties keep the earlier source so a fuse cap stays credited when another cap
    matches it.
    """
    from .payload import REASON_IDLE_FUSE

    if other is None:
        return caps, reasons
    if caps is None:
        return other, np.full(len(other), reason, dtype=object)
    prev = np.full(len(caps), REASON_IDLE_FUSE, dtype=object) if reasons is None else reasons
    return np.minimum(caps, other), np.where(other < caps, reason, prev)


def compose(
    caps_extra: np.ndarray | None,
    config: Mapping[str, Any],
    get_state: Callable[[str], Any] | None,
    start_time: datetime,
    n_steps: int,
    dt_hours: float,
    p_max: float,
    *,
    optimizer_active: bool = True,
    reader: InputReader | None = None,
    cap_reasons: np.ndarray | None = None,
) -> QuietCompose:
    """The caller's ceiling tightened by the configured quiet windows.

    Silent steps fold into ``caps_extra`` by elementwise minimum -- the one
    ``power_caps_extra`` channel the fuse guard, the capacity envelope and
    the pump's own schedule already share. Off steps come back as the
    ``off_steps`` mask for the solver's space caps and the DHW planner's
    forced-off door. Unset, unreadable, unreachable or unenforceable caps
    nothing: the caller's array comes back as the same object, which is
    the null control an install that sets nothing depends on.

    A silent cap under the level an on/off pump runs at
    (``silent_mode.level_floor_kw``) is dropped: it would plan the whole
    window off, which is what an Off row asks for.
    """
    from .payload import REASON_IDLE_SILENT_MODE

    silent_spec = config.get(CONF_QUIET_SILENT_WINDOWS)
    off_spec = config.get(CONF_QUIET_OFF_WINDOWS)
    if not silent_spec and not off_spec:
        return QuietCompose(caps_extra, None, None, False, cap_reasons)
    if not optimizer_active:
        # D2 (tvofi, 2026-09-30): quiet windows write nothing and plan
        # nothing while the optimizer is off; the pump stays where it was
        # left. The rows are still configured, hence the dropped marker.
        return QuietCompose(caps_extra, None, None, bool(silent_spec), cap_reasons)
    planned, silent_dropped = _silent_plan_spec(
        config, get_state, start_time, silent_spec
    )
    actions = step_actions(
        start_time, n_steps, dt_hours, planned, off_spec,
    )
    if actions is None:
        return QuietCompose(caps_extra, None, None, silent_dropped, cap_reasons)
    off_steps = actions == ACTION_OFF
    caps, reasons = caps_extra, cap_reasons
    silent_steps = actions == ACTION_SILENT
    if bool(np.any(silent_steps)):
        cap = silent_cap_kw(config, get_state, p_max, reader=reader)
        if cap is not None and silent_mode.level_floor_kw(config) <= cap < float(p_max):
            own = np.full(n_steps, float(p_max), dtype=float)
            own[silent_steps] = float(cap)
            caps, reasons = tighten_caps(caps_extra, cap_reasons, own, REASON_IDLE_SILENT_MODE)
    return QuietCompose(
        caps,
        off_steps if bool(np.any(off_steps)) else None,
        actions,
        silent_dropped,
        reasons,
    )


def compose_with_silent(
    caps_extra: np.ndarray | None,
    config: Mapping[str, Any],
    get_state: Callable[[str], Any] | None,
    start_time: datetime,
    n_steps: int,
    dt_hours: float,
    p_max: float,
    *,
    optimizer_active: bool = True,
    reader: InputReader | None = None,
    cap_reasons: np.ndarray | None = None,
) -> QuietCompose:
    """The pump's silent-mode schedule, then the user's quiet windows.

    Silent rows of either source cap through ``power_caps_extra``. Off rows
    come back as ``off_steps``. Nothing is planned for a window while the
    optimizer is off, and a silent quiet-window row needs a control that
    can be held. Hass state is read here, on the loop (#1067, #1910).
    """
    from .payload import REASON_IDLE_SILENT_MODE

    silent = silent_mode.compose(
        None, config, start_time, n_steps, dt_hours, p_max,
    )
    caps, reasons = tighten_caps(
        caps_extra, cap_reasons, silent, REASON_IDLE_SILENT_MODE,
    )
    return compose(
        caps, config, get_state, start_time, n_steps, dt_hours, p_max,
        optimizer_active=optimizer_active, cap_reasons=reasons, reader=reader,
    )


def configured_specs(
    config: Mapping[str, Any], get_state: Callable[[str], Any] | None = None
) -> dict[str, str]:
    """The quiet-window specs as configured, one per action (#1910).

    The card's editor edits the configuration, so it needs the configuration
    -- in the shared grammar, empty string for "no rows" -- not the plan's
    reading of it. The specs are stored canonical by the services that write
    them, so they are handed back as stored. A silent spec no control can
    fully hold carries the not-enforced marker. ``silent_unenforceable``
    decides it -- a switch from its entity ID's domain and never its state,
    so one that has not reported yet (state ``unknown``) is not dropped:
    unknown is not off.
    """
    parsed = EntryConfig.from_mapping(config)
    out: dict[str, str] = {
        "quiet_silent_windows_spec": parsed.quiet_silent_windows,
        "quiet_off_windows_spec": parsed.quiet_off_windows,
    }
    if silent_unenforceable(config, get_state):
        out["quiet_silent_not_enforced"] = "true"
    return out


def overridden_config(
    config: Mapping[str, Any], overrides: Mapping[str, Any]
) -> Mapping[str, Any]:
    """``config`` with the quiet what-if override keys folded in (#1910).

    A what-if that changes the rows must be priced under the caps they
    imply, so the simulator composes against this rather than the stored
    configuration. Unrelated keys pass straight through to whoever else
    reads ``overrides``.
    """
    out = config
    for key in (CONF_QUIET_SILENT_WINDOWS, CONF_QUIET_OFF_WINDOWS):
        if key in overrides:
            out = {**out, key: overrides[key]}
    # A named fraction folds as named, 1.0 included, as apply_schedule
    # stores it; only an absent one leaves the configured fraction.
    if CONF_SILENT_MODE_FRACTION in overrides:
        out = {**out, CONF_SILENT_MODE_FRACTION: overrides[CONF_SILENT_MODE_FRACTION]}
    return out


def apply_config_keys(config: dict[str, Any], params: Mapping[str, Any]) -> None:
    """Fold a parameter write's quiet keys into the live config (#1910).

    The specs and the silent fraction are configuration, not physics, so
    ``set_thermal_parameters`` routes them here: into the config mapping
    the next solve composes from, with the persistence itself done by the
    options write the caller already makes.
    """
    for key in (CONF_QUIET_SILENT_WINDOWS, CONF_QUIET_OFF_WINDOWS):
        if key in params:
            config[key] = params[key]
    if CONF_SILENT_MODE_FRACTION in params:
        config[CONF_SILENT_MODE_FRACTION] = params[CONF_SILENT_MODE_FRACTION]


@dataclass(frozen=True)
class HeldState:
    """What a reader takes of a state, as plain data: a live ``State`` caches a JSON fragment that cannot be copied."""

    entity_id: str
    state: str
    attributes: dict[str, Any]
    last_updated: datetime | None
    last_reported: datetime | None


def _copied_state(entity_id: str, live: Any) -> HeldState | None:
    return None if live is None else HeldState(
        entity_id, live.state, dict(live.attributes), getattr(live, "last_updated", None), getattr(live, "last_reported", None))


def state_snapshot(config: Mapping[str, Any], get_state: Callable[[str], Any]) -> dict[str, HeldState | None]:
    """Capture every entity state read by ``compose_with_silent`` (#4479), copied for a paced turn to keep."""
    ids: set[str] = {
        eid for key in (CONF_POWER_ENTITY, CONF_COMPRESSOR_FREQ_ENTITY, CONF_COMPRESSOR_FREQ_SENSOR,
                        CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY)
        if (eid := config.get(key))
    }
    prefix = package_prefix(config.get(CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY))
    if prefix:
        ids.update(night_mode_write_ids(prefix).values())
    return {eid: _copied_state(eid, get_state(eid)) for eid in sorted(ids)}


def _parse_spec_pair(
    silent_spec: str | None, off_spec: str | None
) -> tuple[
    tuple[list[Window], list[list[Window]] | None],
    tuple[list[Window], list[list[Window]] | None],
] | None:
    """Both specs parsed, or ``None`` when neither carries a window.

    An unreadable stored spec caps nothing rather than failing the solve,
    the same stance ``silent_mode.compose`` takes: the options page and the
    services refuse such a value, so one can only arrive from an older or
    hand-edited entry.
    """
    out: list[tuple[list[Window], list[list[Window]] | None]] = []
    for spec in (silent_spec, off_spec):
        if not spec:
            out.append(([], None))
            continue
        try:
            out.append((parse_windows(spec), parse_weekly_windows(spec)))
        except (DHWWindowError, TypeError, ValueError):
            return None
    if not out[0][0] and out[0][1] is None and not out[1][0] and out[1][1] is None:
        return None
    return out[0], out[1]


class Overlap(NamedTuple):
    """An off window that overlaps another on one weekday.

    ``kind`` is the other window's (``hot_water`` or ``silent``); the windows
    are ``HH:MM-HH:MM`` and ``day`` the spec grammar's day token (``Mo``), so
    a refusal can be worded in the user's language from values the user
    writes. ``str()`` is the English log line.
    """

    kind: str
    window: str
    other: str
    day: str
    day_name: str

    def __str__(self) -> str:
        what = "hot-water" if self.kind == "hot_water" else "silent"
        return f"off window {self.window} overlaps the {what} window {self.other} on {self.day_name}"


def overlap_problem(
    silent_spec: str | None,
    off_spec: str | None,
    dhw_spec: str | None = None,
    day_overrides: list[list[Window] | None] | None = None,
) -> Overlap | None:
    """The first cross-spec overlap the save must refuse, or ``None``.

    The plan's section 2.1 rules: an off window may not overlap a hot-water
    window on the same day (hot water must be available exactly when the
    user asked for it). A silent window may not overlap an off window on
    the same day (one step cannot be both). A silent window MAY overlap a
    hot-water one -- the tank just charges slower. Judged per weekday over
    the specs' own weekly structure, the same resolution
    ``step_actions`` plans by, so what is refused is exactly what could
    otherwise conflict in the plan.
    """
    parsed = _parse_spec_pair(silent_spec, off_spec)
    if parsed is None:
        return None
    (s_win, s_weekly), (o_win, o_weekly) = parsed
    dhw_win: list[Window] = []
    dhw_weekly: list[list[Window]] | None = None
    if dhw_spec:
        try:
            dhw_win = parse_windows(dhw_spec)
            dhw_weekly = parse_weekly_windows(dhw_spec)
        except (DHWWindowError, TypeError, ValueError):
            dhw_win, dhw_weekly = [], None
    for day in range(7):
        off_day = windows_for_day(o_weekly, day, o_win)
        if off_day:
            for window in off_day:
                for kind, others in (("hot_water", windows_for_day(dhw_weekly, day, dhw_win, day_overrides=day_overrides)),
                                     ("silent", windows_for_day(s_weekly, day, s_win))):
                    for other in others:
                        if _overlaps(window, other):
                            return Overlap(
                                kind, f"{_fmt(window[0])}-{_fmt(window[1])}",
                                f"{_fmt(other[0])}-{_fmt(other[1])}",
                                format_day_selector([day]), _DAY_NAMES[day],
                            )
    return None


def save_overlap(stored: Mapping[str, Any], saved: Mapping[str, Any]) -> Overlap | None:
    """The overlap a save of ``saved`` over ``stored`` would put in force, or ``None``.

    One rule for every writer of a quiet or hot-water spec. A save naming a
    quiet spec is judged on the whole result. Any other save is judged on the
    hot-water windows it changes, against the stored off windows. So a
    contradiction already stored does not refuse a save that leaves it alone.
    ``None`` in ``saved`` is a field not given.
    """
    given = {k: v for k, v in saved.items() if v is not None}
    after = {**stored, **given}
    quiet = CONF_QUIET_SILENT_WINDOWS in given or CONF_QUIET_OFF_WINDOWS in given
    if not quiet and _hot_water_week(after) == _hot_water_week(stored):
        return None
    specs = EntryConfig.from_mapping(after)
    return overlap_problem(
        specs.quiet_silent_windows if quiet else "",
        specs.quiet_off_windows,
        day_overrides=list(_hot_water_week(after)),
    )


def _hot_water_week(config: Mapping[str, Any]) -> list[list[Window]]:
    """The hot-water windows ``config`` plans by per weekday, so two spellings of one schedule compare equal.

    Unset, they are the default schedule. Without hot water there are none, whatever is still stored.
    """
    if not dhw_enabled_from_config(config):
        return [[] for _ in range(7)]
    spec = str(config.get(CONF_DHW_WINDOWS, DEFAULT_DHW_WINDOWS) or "")
    try:
        flat, weekly = parse_windows(spec), parse_weekly_windows(spec)
    except DHWWindowError:
        flat, weekly = [], None
    overrides = parse_day_overrides(config)
    return [sorted(windows_for_day(weekly, day, flat, day_overrides=overrides)) for day in range(7)]


def _overlaps(a: Window, b: Window) -> bool:
    """Whether two windows on the same day share any time.

    Both sides come from ``windows_for_day``, whose lists are normalised
    (midnight-wrapping ranges already split), so both are same-day
    intervals and a plain open-interval test is exact.
    """
    return bool(a[0] < b[1] and b[0] < a[1])


def _fmt(hour: float) -> str:
    """An hour-of-day as ``HH:MM``, the grammar's own form."""
    clock_h, clock_m = wall_clock(hour)
    return f"{clock_h:02d}:{clock_m:02d}"
