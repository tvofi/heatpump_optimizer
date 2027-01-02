"""Parsing and evaluation helpers for user-configured DHW demand windows.

A DHW demand window describes a time frame during which domestic hot water must
be available.  Outside of the configured windows there is no availability
requirement, which lets the optimizer let the tank coast and re-heat only when
electricity is cheap.

Windows are configured as a comma (or semicolon) separated list of
``HH:MM-HH:MM`` ranges, for example::

    06:00-08:30, 17:00-22:00

Windows may wrap around midnight (``22:00-06:00``) and are normalized/merged so
that downstream code can rely on a canonical, non-overlapping representation.

**Weekly windows.** A range may carry a day selector prefix, so different days
get different windows (owner request: weekdays vs weekend, or one
weekday)::

    weekdays 06:00-08:30, weekend 08:00-09:30
    Mo 05:30-07:00, Tu-Fr 06:00-08:00, Sa,Su 08:00-09:30

A day selector takes four forms. ``daily`` is the default when absent,
``weekdays`` is Monday–Friday and ``weekend`` Saturday–Sunday; the fourth is a
comma/range list of two-letter day tokens ``Mo Tu We Th Fr Sa Su``. A range
without a selector applies to all seven days, which is exactly the previous
behaviour. The flat spec ``06:00-08:30`` and ``daily 06:00-08:30`` mean the
same thing, and an existing configuration loads unchanged. Later segments
for the same day accumulate (``Mo 06:00-07:00, Mo 18:00-19:00`` is Monday
with two windows), as the flat grammar treats ``06:00-07:00, 18:00-19:00``.

**One grammar, and it is this one.** The segment separator and the day-list
separator are the same comma, so a spec can only be split by a reader that
knows about day selectors. ``_segments`` is that reader and BOTH parsers use
it, so ``parse_windows`` (the every-day view) and ``parse_weekly_windows``
(the per-day view) accept exactly the same strings and differ only in what
they return. ``format_weekly_windows`` writes in that grammar and nothing
else -- one selector per range, never a bare range trailing a selectored one,
because a bare range means all seven days. Together those give the invariant
this module is expected to hold: anything the renderer emits is read back to
the same schedule by every loader production runs on a stored spec
(``parse_windows``, ``parse_weekly_windows``, ``is_valid_spec``,
``spec_problem``). ``tests/features.py`` enumerates it over all 127 non-empty
day-sets rather than by example (#329, #321).

**Per-weekday override keys (#1260).** The day selectors above type a
day-aware schedule into the one spec field; the overrides are the form-based
version -- seven flat config keys (``dhw_windows_mon`` .. ``dhw_windows_sun``)
holding one ordinary window list each for the weekday the key spells, empty =
inherit. ``parse_day_overrides`` assembles them from a config mapping, and
``windows_for_day`` resolves the whole stack for one date: a per-day
override, else the holiday overlay, else the default spec's own structure.
"""
from __future__ import annotations

import logging
import re
from collections.abc import Collection, Mapping
from datetime import date, datetime, time, timedelta, timezone, tzinfo
from typing import TYPE_CHECKING, Any, Final

import numpy as np

from . import const
from .drift import utc_elapsed_seconds, utc_instant, utc_shift
from .plan_step import PLAN_STEP_HOURS

if TYPE_CHECKING:
    from .thermal_model import ThermalParameters

# (start_hour, end_hour) as floats in [0, 24); end may be <= start when the
# window wraps past midnight.
Window = tuple[float, float]

_LOGGER = logging.getLogger(__name__)

_TIME_RE = re.compile(r"^(\d{1,2})(?::(\d{1,2}))?$")

# Full-day window used when the user asks for "always available".
FULL_DAY: Window = (0.0, 24.0)

#: Two-letter day tokens, Monday-first to match ``datetime.weekday()``.
_DAY_TOKENS = ("mo", "tu", "we", "th", "fr", "sa", "su")

_DAY_SELECTOR_RE = re.compile(
    r"^(?P<days>[A-Za-z]{2}(?:\s*(?:-|,)\s*[A-Za-z]{2})*)$"
)


class DHWWindowError(ValueError):
    """Raised when a DHW window specification cannot be parsed.

    ``reason`` names the rule the text broke and ``token`` the part of the
    user's text that broke it, so a refusal can be worded in the user's
    language (``services.py``: the ``windows_<reason>`` translation key);
    the message is the English log line.
    """

    def __init__(self, message: str, *, reason: str, token: str) -> None:
        super().__init__(message)
        self.reason = reason
        self.token = token


def cyclic_span(start: int, end: int, size: int, first: int = 0) -> list[int]:
    """The values a range ``start``..``end`` covers on a cycle, in order.

    The one cyclic-range wrap (D7-s2-59): the cycle holds ``first`` ..
    ``first + size - 1``, and an end before its start wraps it, so
    ``Sa-Mo`` is Sa, Su, Mo and ``Nov-Mar`` five months. The hot-water day
    selector and the grid-fee month and weekday ranges all read it here.
    """
    return [first + (start - first + k) % size for k in range((end - start) % size + 1)]


def _parse_day_selector(token: str) -> list[int]:
    """A day-selector token into the weekday indices it names.

    ``weekdays``/``weekend``/``daily`` name their obvious sets; otherwise the
    token is one or more two-letter day names joined by ``-`` (a contiguous
    range, wrapping Sa-Mo if asked) or ``,`` (a list). Monday-first indices,
    matching ``datetime.weekday()``.
    """
    t = token.strip().lower()
    if t in ("daily", "everyday", "all"):
        return list(range(7))
    # Case-insensitive tokens: selectors are typed by humans.
    if t == "weekdays":
        return [0, 1, 2, 3, 4]
    if t in ("weekend", "weekends"):
        return [5, 6]
    m = _DAY_SELECTOR_RE.match(t)
    if not m:
        return []
    days: list[int] = []
    t = re.sub(r"\s+", "", t)
    parts = re.split(r"-", t)
    if len(parts) == 2:
        try:
            lo = _DAY_TOKENS.index(parts[0])
            hi = _DAY_TOKENS.index(parts[1])
        except ValueError:
            return []
        return sorted(cyclic_span(lo, hi, len(_DAY_TOKENS)))
    for part in t.split(","):
        try:
            days.append(_DAY_TOKENS.index(part))
        except ValueError:
            return []
    return sorted(set(days))


def format_day_selector(days: list[int]) -> str:
    """Render a weekday set back as a selector token, or "" for all seven."""
    if len(days) == 7:
        return "daily"
    ordered = sorted(set(days))
    if ordered == [0, 1, 2, 3, 4]:
        return "weekdays"
    if ordered == [5, 6]:
        return "weekend"
    # Contiguous runs (possibly wrapping) render as ranges; anything else
    # as a comma list. Ranges keep the rendered spec short, which is the
    # point of rendering back at all.
    run = next(
        ((lo, hi) for lo in ordered for hi in ordered
         if sorted(cyclic_span(lo, hi, len(_DAY_TOKENS))) == ordered),
        None,
    )
    if run is not None and len(ordered) >= 3:
        return f"{_DAY_TOKENS[run[0]].capitalize()}-{_DAY_TOKENS[run[1]].capitalize()}"
    return ",".join(_DAY_TOKENS[d].capitalize() for d in ordered)


def _parse_time(token: str) -> float:
    """Parse ``HH`` or ``HH:MM`` into a float hour in [0, 24]."""
    token = token.strip()
    match = _TIME_RE.match(token)
    if not match:
        raise DHWWindowError(
            f"Invalid time '{token}' (expected HH:MM)", reason="invalid_time", token=token
        )
    hour = int(match.group(1))
    minute = int(match.group(2) or 0)
    if minute >= 60:
        raise DHWWindowError(
            f"Invalid minute in '{token}'", reason="invalid_minute", token=token
        )
    if hour == 24 and minute == 0:
        return 24.0
    if hour > 23:
        raise DHWWindowError(
            f"Invalid hour in '{token}'", reason="invalid_hour", token=token
        )
    return hour + minute / 60.0


def parse_windows(spec: str | list[Any] | tuple[Any, ...] | None) -> list[Window]:
    """Parse a DHW window specification into normalized windows.

    Returns an empty list when the specification is empty, which callers should
    interpret as "no DHW demand windows configured".

    Raises:
        DHWWindowError: if the specification is malformed.
    """
    return _normalize(_raw_windows(spec))


def _spec_text(spec: str | list[Any] | tuple[Any, ...]) -> str:
    """A spec of any accepted shape as one normalised string.

    Lists and tuples are joined with the same comma the string form uses, and
    the alternative separators (``;``, newline) become that comma too. Shared
    by both parsers so neither can be looking at a different string.
    """
    if isinstance(spec, (list, tuple)):
        parts: list[str] = []
        for item in spec:
            if isinstance(item, (list, tuple)) and len(item) == 2:
                parts.append(f"{item[0]}-{item[1]}")
            else:
                parts.append(str(item))
        raw = ",".join(parts)
    else:
        raw = str(spec)
    return raw.replace(";", ",").replace("\n", ",").strip()


def _segments(raw: str) -> list[str]:
    """The spec's segments: commas split them, except inside a day selector.

    The comma is both the segment separator and, inside a day selector
    (``Sa,Su 08:00-09:30``), the day-list separator. A chunk with no digits
    that parses as day names is therefore a CONTINUATION of the next chunk's
    selector, not a segment of its own: reassemble before parsing.

    THE one segmenter, for both parsers (#329/#321). It used to live only in
    ``parse_weekly_windows`` while ``_raw_windows`` split on every comma, so
    the two grammars disagreed on exactly the comma-list selectors
    ``format_day_selector`` prefers -- 90 of the 127 non-empty day-sets. The
    renderer emitted what its own first loader rejected, and a canonicalised
    weekly schedule came back as a WARNING and no schedule at all.
    """
    segments: list[str] = []
    pending_selector = ""
    for chunk in raw.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        if not re.search(r"\d", chunk) and _parse_day_selector(chunk):
            pending_selector = (
                f"{pending_selector},{chunk}" if pending_selector else chunk
            )
            continue
        if pending_selector:
            chunk = f"{pending_selector},{chunk}"
            pending_selector = ""
        segments.append(chunk)
    if pending_selector:
        # A selector with no range after it: "weekdays" alone names days
        # and gives them no times, which is almost certainly a truncated
        # edit rather than intent. Refuse it with the text the user typed.
        raise DHWWindowError(
            f"Day selector '{pending_selector}' has no time window "
            f"(expected e.g. 'weekdays 06:00-08:30')",
            reason="selector_without_range",
            token=pending_selector,
        )
    return segments


def _raw_windows(spec: str | list[Any] | tuple[Any, ...] | None) -> list[Window]:
    """The windows exactly as written, one per range, before normalisation.

    ``spec_problem`` judges each range on its own: normalisation merges an
    overlapping one-minute range into its neighbour, and a range that has
    been merged away can no longer be refused.
    """
    if spec is None:
        return []

    raw = _spec_text(spec)
    if not raw:
        return []

    windows: list[Window] = []
    for chunk in _segments(raw):
        windows.extend(_parse_one_range(chunk))
    return windows


def _parse_one_range(chunk: str) -> list[Window]:
    """One ``[days ]HH:MM-HH:MM`` range into its window list.

    The day selector is accepted and IGNORED here. ``parse_windows`` is the
    every-day view, and a day-prefixed spec means "these times, on those
    days". The every-day view keeps the times so nothing downstream breaks
    on a weekly spec it has not been taught about. The weekly structure is
    ``parse_weekly_windows``'s job.
    """
    chunk = chunk.strip()
    # Accept both "-" and en/em-dash as range separators.
    chunk = chunk.replace("\u2013", "-").replace("\u2014", "-")
    # A leading day selector ("weekdays 06:00-08:30") ends at the first
    # digit: selectors are letters/commas/dashes only.
    m = re.match(r"^([A-Za-z][A-Za-z,\s-]*?)\s+(?=\d)", chunk)
    if m and _parse_day_selector(m.group(1)):
        chunk = chunk[m.end():]
    if "-" not in chunk:
        raise DHWWindowError(
            f"Invalid window '{chunk}' (expected HH:MM-HH:MM)",
            reason="invalid_range",
            token=chunk,
        )
    start_token, _, end_token = chunk.partition("-")
    start = _parse_time(start_token)
    end = _parse_time(end_token)
    if start == end:
        # A zero-length window is meaningless; treat "00:00-00:00" as a
        # full day since that is the most likely intent.
        if start == 0.0:
            return [FULL_DAY]
        raise DHWWindowError(
            f"Invalid window '{chunk}' (start and end are identical)",
            reason="empty_range",
            token=chunk,
        )
    return [(start, end)]


def parse_weekly_windows(
    spec: str | list[Any] | tuple[Any, ...] | None,
) -> list[list[Window]] | None:
    """Parse a possibly day-aware window spec into seven day window lists.

    Returns ``None`` when the spec is the plain every-day form (no day
    selectors) -- the caller keeps using ``parse_windows`` and today's
    behaviour is exactly yesterday's. Otherwise returns a Monday-first list
    of seven window lists; a day with no segment gets an empty list, which
    downstream reads as "no requirement that day".

    Raises ``DHWWindowError`` with the offending segment named, so the
    config flow can put the error on the field a user is staring at.
    """
    if spec is None:
        return None
    raw = _spec_text(spec)
    if not raw:
        return None

    weekly: list[list[Window]] | None = None
    every_day: list[Window] = []
    for chunk in _segments(raw):
        chunk = chunk.replace("\u2013", "-").replace("\u2014", "-")
        days = list(range(7))
        m = re.match(r"^([A-Za-z][A-Za-z,\s-]*?)\s+(?=\d)", chunk)
        if m:
            selected = _parse_day_selector(m.group(1))
            if selected:
                days = selected
                chunk = chunk[m.end():]
            # An unparsable leading token is not a selector and will fail
            # as a time below, with the user's own text in the message.
        wins = _parse_one_range(chunk)
        if days != list(range(7)):
            if weekly is None:
                weekly = [[] for _ in range(7)]
            for d in days:
                weekly[d].extend(wins)
        else:
            every_day.extend(wins)
    if weekly is None:
        return None
    # A dayless segment applies to every day, wherever it stands in the spec:
    # "weekdays 06-07, 17-22" gives weekdays both, all days the second -- the
    # same reading the flat grammar gives.
    return [_normalize(day + every_day) for day in weekly]


def format_weekly_windows(weekly: list[list[Window]]) -> str:
    """Render a seven-day window structure back into the spec grammar.

    Days with identical window sets render once under a combined selector,
    so the common weekday/weekend pair stays the two-segment string the
    user typed; the rendering is canonical, not echo.
    """
    by_windows: dict[tuple[Window, ...], list[int]] = {}
    for d, day in enumerate(weekly):
        by_windows.setdefault(tuple(day), []).append(d)
    # Empty days render as their own group only when some day is non-empty;
    # an all-empty schedule renders as the empty string.
    segments: list[str] = []
    for wins, days in sorted(
        by_windows.items(), key=lambda kv: (not kv[0], kv[1][0])
    ):
        if not wins:
            continue
        selector = format_day_selector(days)
        if selector == "daily":
            segments.append(format_windows(list(wins)))
            continue
        # One selector per RANGE, not one per group. The grammar reads a
        # range with no selector as applying to all seven days. A group's
        # second and later ranges must not be left bare: "Mo 06:00-08:30,
        # 17:00-22:00" handed every other day Monday's evening window on the
        # way back in (#329). Repeating the selector is exactly equivalent --
        # later segments for the same day accumulate -- and it is the only
        # form of a multi-range group that survives its own parser.
        segments.extend(f"{selector} {format_windows([w])}" for w in wins)
    return ", ".join(segments)


def windows_for_day(
    weekly: list[list[Window]] | None,
    weekday: int | None,
    fallback: list[Window],
    holiday_windows: list[Window] | None = None,
    holiday: bool = False,
    day_overrides: list[list[Window] | None] | None = None,
) -> list[Window]:
    """The window list in force on one weekday — the one resolution seam.

    Precedence, in order: a per-weekday override (``day_overrides``, from
    the ``dhw_windows_<day>`` keys, #1260), then the holiday overlay, then
    the default spec's own structure (``weekly``, or ``fallback`` when the
    spec names no days). A day whose override slot is ``None`` inherits the
    rest of the chain unchanged. The whole ``day_overrides`` argument
    defaulting to ``None`` reproduces yesterday's behaviour exactly. The
    holiday tier keeps the semantics it had before the overrides existed,
    because no configuration that predates them can carry any.

    ``fallback`` is the flat/every-day set from ``parse_windows``, used when
    no weekly structure exists. It is also what a ``None`` weekday (a caller
    with an hour but no date) gets, so hour-only consumers are untouched by
    the whole feature. That includes overrides, since a caller with no date
    cannot name a day to override.
    """
    if day_overrides is not None and weekday is not None:
        index = max(0, min(6, int(weekday)))
        override = day_overrides[index] if index < len(day_overrides) else None
        if override is not None:
            return override
    if holiday and holiday_windows is not None:
        return holiday_windows
    if weekly is None or weekday is None:
        return fallback
    return weekly[max(0, min(6, int(weekday)))]


def windows_in_force(
    params: Any,
    plan: Any,
    when: datetime,
    holiday_dates: Collection[date] = (),
    days: int = 0,
    binding: bool = False,
) -> list[Window]:
    """The hot-water demand windows in force at ``when`` (D17-s3-51); with ``binding``, as the plan binds them (#4242).

    ``windows_for_day``'s chain over ``params``' day-aware fields -- the
    resolution the planner applies to every step (``dhw_planner._dhw_windows_at``)
    -- for a reader holding a clock instead of a step array. A clock tested
    against the flat every-day union instead reads a weekend window open on a
    weekday morning. The chain ends in the planned windows ``plan`` (the last
    optimization result, or ``None``) published, learned ones included, where
    they parse, else ``params.dhw_demand_windows``. ``days`` moves to a later
    calendar day of ``when``'s date: date arithmetic, never wall-clock.
    """
    info = getattr(plan, "predictive_info", None) or {}
    fallback = list(params.dhw_demand_windows)
    if info.get("dhw_windows"):
        try:
            fallback = parse_windows(info["dhw_windows"])
        except DHWWindowError:
            pass
    # The day-aware fields read as the planner reads them (None: no tier).
    day = when.date() + timedelta(days=days)
    windows = windows_for_day(
        getattr(params, "dhw_weekly_windows", None),
        day.weekday(),
        fallback,
        holiday_windows=getattr(params, "dhw_holiday_windows", None),
        holiday=day in holiday_dates,
        day_overrides=getattr(params, "dhw_day_windows", None),
    )
    return binding_windows(windows) if binding else windows


def _split_wrapping(windows: list[Window]) -> list[Window]:
    """Split midnight-wrapping windows into non-wrapping segments."""
    flat: list[Window] = []
    for start, end in windows:
        if end > start:
            flat.append((start, min(end, 24.0)))
        else:
            flat.append((start, 24.0))
            flat.append((0.0, end))
    return [(s, e) for s, e in flat if e > s]


def _normalize(windows: list[Window]) -> list[Window]:
    """Split wrapping windows, then sort and merge overlapping ranges."""
    flat = sorted(_split_wrapping(windows))
    if not flat:
        return []

    merged: list[Window] = [flat[0]]
    for start, end in flat[1:]:
        last_start, last_end = merged[-1]
        if start <= last_end:
            merged[-1] = (last_start, max(last_end, end))
        else:
            merged.append((start, end))

    if len(merged) == 1 and merged[0][0] <= 0.0 and merged[0][1] >= 24.0:
        return [FULL_DAY]
    return merged


def format_clock(hour: float) -> str:
    """An hour-of-day as the grammar's ``HH:MM``, rounded to the minute.

    A window ending at the end of the day reads ``24:00``, not ``00:00``:
    folding it would label the whole-day window ``00:00-00:00``.
    """
    total_minutes = int(round(hour * 60))
    if total_minutes != 24 * 60:
        total_minutes %= 24 * 60
    return f"{total_minutes // 60:02d}:{total_minutes % 60:02d}"


def format_windows(windows: list[Window]) -> str:
    """Render normalized windows back into the configuration string form."""
    return ", ".join(f"{format_clock(s)}-{format_clock(e)}" for s, e in windows)


def hour_in_windows(hour: float, windows: list[Window]) -> bool:
    """Return True when the given hour-of-day falls inside any window."""
    if not windows:
        return False
    h = hour % 24.0
    for start, end in windows:
        if start <= h < end:
            return True
        # Guard the 24:00 boundary of a full-day window.
        if end >= 24.0 and h >= start:
            return True
    return False


def binding_windows(windows: list[Window], step_hours: float = PLAN_STEP_HOURS) -> list[Window]:
    """``windows`` as the plan binds them: each opening floored onto the step grid (#4242).

    The plan tests each step at its start, so a window opening inside a step
    (13:40 on the quarter-hour grid) first bound at the next step (13:45), and
    the tank was ready up to a step after the time typed. Opened at the start
    of the step it falls in (13:30), the window binds the step it opens in. An
    end needs no move: the step it closes in starts inside the window and
    binds already. A window starting on the grid is returned as it was, so a
    schedule whose windows all start on it plans unchanged. The grid is
    midnight's, which the plan's steps start on (``plan_step.plan_step_start``);
    the windows are ``parse_windows``' normalized, non-wrapping ones.
    """
    step = round(step_hours * 60.0)
    out: list[Window] = []
    for start, end in windows:
        minutes = round(start * 60.0)
        opens = minutes - minutes % step
        out.append((start, end) if opens == minutes else (opens / 60.0, end))
    return out


def overlap_fraction(
    hour_start: float, hour_end: float, windows: list[Window]
) -> float:
    """Fraction of the interval [hour_start, hour_end) covered by the windows.

    The interval is interpreted on a 24-hour clock and may wrap.
    """
    if not windows:
        return 0.0
    length = hour_end - hour_start
    if length <= 0:
        return 0.0

    covered = 0.0
    # Walk the interval in 24h-normalized segments so wrapping works.
    segments: list[tuple[float, float]] = []
    start = hour_start % 24.0
    remaining = min(length, 24.0)
    while remaining > 1e-9:
        seg_end = min(start + remaining, 24.0)
        segments.append((start, seg_end))
        remaining -= seg_end - start
        start = 0.0

    for seg_start, seg_end in segments:
        for win_start, win_end in windows:
            covered += max(
                0.0, min(seg_end, win_end) - max(seg_start, win_start)
            )

    return max(0.0, min(1.0, covered / length))


def hours_until_next_window(
    now: datetime, windows: list[Window], tomorrow: list[Window] | None = None
) -> float | None:
    """Real hours from ``now`` until the next window starts (0.0 when inside one).

    ``windows`` are today's; a start already passed reads in ``tomorrow``'s,
    the next day's windows in force (``windows_in_force``), or today's again
    when ``None`` -- the every-day schedule. Returns None when neither day
    has a window.

    A window start is a wall-clock time in ``now``'s zone, and the answer is
    the time to the first instant the wall clock enters a window (P7, issue
    3786). On a spring-forward day that is 2.5 h from 00:30 to a 04:00 window,
    not the 3.5 h the wall times differ by. In an autumn repeated hour either
    pass opens a start after ``now``. A naive ``now`` is UTC
    (``drift.utc_instant``).
    """
    if windows and hour_in_windows(now.hour + now.minute / 60.0, windows):
        return 0.0
    zone = now.tzinfo or timezone.utc
    day = now.date()
    opens = [
        t
        for on, day_windows in ((day, windows), (day + timedelta(days=1), windows if tomorrow is None else tomorrow))
        for t in _window_entries(zone, on, day_windows)
        if t > utc_instant(now)
    ]
    return utc_elapsed_seconds(min(opens), now) / 3600.0 if opens else None


def _window_entries(zone: tzinfo, on: date, windows: list[Window]) -> list[datetime]:
    """The UTC instants on ``on`` at which ``zone``'s wall clock enters one of ``windows``.

    The clock enters a window at its start, read at each instant that wall time
    occurs: once, twice in an autumn repeated hour, never in a spring skipped
    one. It also enters at a DST jump that lands inside a window it was outside.
    """
    out = []
    for start, _ in windows:
        day, minute = divmod(round(start * 60.0), 24 * 60)
        for fold in (0, 1):
            wall = datetime.combine(on + timedelta(days=day), time(minute // 60, minute % 60, fold=fold), zone)
            instant = utc_instant(wall)
            if instant.astimezone(zone).replace(tzinfo=None) == wall.replace(tzinfo=None):
                out.append(instant)
    jump = _offset_change(zone, on)
    if jump is not None and _wall_inside(jump.astimezone(zone), on, windows) and not _wall_inside(
        (jump - timedelta(seconds=1)).astimezone(zone), on, windows
    ):
        out.append(jump)
    return out


def _wall_inside(wall: datetime, on: date, windows: list[Window]) -> bool:
    """Whether the wall time ``wall`` falls on ``on`` and inside one of ``windows``."""
    return wall.date() == on and hour_in_windows(wall.hour + wall.minute / 60.0, windows)


def _offset_change(zone: tzinfo, on: date) -> datetime | None:
    """The UTC instant, to the second, in ``on``'s local day at which ``zone``'s offset changes."""
    lo, hi = (utc_instant(datetime.combine(on + timedelta(days=d), time(), zone)) for d in (0, 1))
    first = lo.astimezone(zone).utcoffset()
    if hi.astimezone(zone).utcoffset() == first:
        return None
    while hi - lo > timedelta(seconds=1):
        mid = lo + timedelta(seconds=(hi - lo).total_seconds() // 2)
        lo, hi = (mid, hi) if mid.astimezone(zone).utcoffset() == first else (lo, mid)
    return hi


def is_valid_spec(spec: str) -> bool:
    """Return True when the specification parses successfully."""
    try:
        parse_windows(spec)
    except DHWWindowError:
        return False
    return True


#: The shortest window the config flow accepts, in minutes: one planning
#: step. The plan binds whole steps (``binding_windows``), so a shorter
#: window binds the whole step it opens in, longer than typed, and the form
#: refuses it rather than plan a time nobody wrote. Before #4242 one could
#: sit between two step starts and bind nothing: "06:05-06:06" was accepted
#: and changed no plan (audit D4-08, #171). A stored one still parses and
#: binds its step, as ``parse_windows`` stays permissive. Kept equal to
#: ``OptimizationConfig.time_step_minutes``; tests/entities.py pins the two
#: together, since this module cannot import the optimizer.
MIN_WINDOW_MINUTES = 15

#: The config flow's error keys, translated in strings.json under both
#: flows' ``error`` sections. Named here, next to the verdict that returns
#: them, the way ``comfort_band`` names its codes.
ERROR_INVALID = "invalid_dhw_windows"
ERROR_TOO_SHORT = "dhw_window_too_short"


def window_minutes(window: Window) -> float:
    """A window's length in minutes, measured through midnight when it wraps."""
    start, end = window
    hours = end - start if end > start else end + 24.0 - start
    # The grammar is minute-resolution; rounding keeps "06:05-06:20" at
    # exactly 15 rather than at whatever the float subtraction landed on.
    return float(round(hours * 60.0))


def spec_problem(spec: str) -> str | None:
    """The config flow's verdict on a window spec: an error key, or None.

    Stricter than ``parse_windows`` on purpose, and separate from it. The
    parser must stay permissive so a stored spec keeps loading whatever this
    version thinks of it, while the form is where the typo happens and where
    it can still be corrected.
    """
    try:
        windows = _raw_windows(spec)
    except DHWWindowError:
        return ERROR_INVALID
    if any(window_minutes(w) < MIN_WINDOW_MINUTES for w in windows):
        return ERROR_TOO_SHORT
    return None


#: The per-day verdict's own error key: a day selector typed into a field
#: that already names one day. ``parse_windows`` accepts-and-ignores
#: selectors (it is the every-day view), so without this refusal
#: "weekdays 06:00-08:30" in Saturday's field would silently apply those
#: times to Saturday and only Saturday -- a schedule the user never wrote.
ERROR_DAY_SELECTOR: Final = "dhw_windows_day_selector"


def day_spec_problem(spec: str) -> str | None:
    """``spec_problem`` for one per-weekday override field (#1260).

    The ordinary verdicts apply unchanged; on top of them a day selector is
    refused, because the field's own name is the selector. Detection is
    ``parse_weekly_windows`` itself -- it returns non-None exactly when a
    spec names days -- so this can never disagree with the grammar about
    what counts as a selector.
    """
    problem = spec_problem(spec)
    if problem is not None:
        return problem
    if parse_weekly_windows(spec) is not None:
        return ERROR_DAY_SELECTOR
    return None


def day_overrides_enabled(config: Mapping[str, Any]) -> bool:
    """Whether the per-weekday override fields are in force.

    The stored flag wins; an unset flag means "on iff any field holds a
    spec", which is also the toggle's computed default in the options flow,
    so the form and ``from_config`` cannot disagree about what "on" is.
    """
    flag = config.get(const.CONF_DHW_WINDOWS_BY_DAY)
    if flag is not None:
        return bool(flag)
    return any(config.get(key) for key in const.CONF_DHW_WINDOWS_DAY)


def format_resolved_day_spec(
    weekly: list[list[Window]] | None,
    fallback: list[Window],
    day_overrides: list[list[Window] | None] | None,
) -> str | None:
    """The day-aware spec actually in force, overrides folded in (#1260).

    For the card's chart band, which resolves day selectors per timestamp
    on its own: the default spec's seven-day structure with each overridden
    weekday's windows replaced by its override, rendered in the shared
    grammar. ``None`` when no override is in force, so callers publish
    nothing and every consumer keeps reading the configured spec exactly
    as before the feature. Holiday windows stay out on purpose -- they
    resolve by DATE, the grammar resolves by weekday, and the band reads
    the configuration's schedule today too.
    """
    if not day_overrides or not any(day is not None for day in day_overrides):
        return None
    base = weekly if weekly is not None else [list(fallback) for _ in range(7)]
    # The subscript is bound to a local before the None test: mypy narrows
    # a local's type, not a repeat of a non-literal subscript, and both
    # arms must read the SAME local or the narrowing proves nothing.
    resolved: list[list[Window]] = []
    for d in range(7):
        override = day_overrides[d] if d < len(day_overrides) else None
        resolved.append(list(override) if override is not None else list(base[d]))
    return format_weekly_windows(resolved)


def parse_day_overrides(
    config: Mapping[str, Any],
) -> list[list[Window] | None] | None:
    """The seven per-weekday override window lists, or ``None`` when off.

    Monday-first, matching ``CONF_DHW_WINDOWS_DAY`` and
    ``datetime.weekday()``; ``None`` entries inherit the rest of the
    resolution chain. An unparseable stored spec degrades to that one day
    inheriting (with a WARNING), the same permissive stance
    ``_holiday_dhw_windows`` takes: a stored value must keep the rest of
    the schedule loading. All-empty is ``None`` -- revealing the fields and
    saving them empty changes nothing.
    """
    if not day_overrides_enabled(config):
        return None
    days: list[list[Window] | None] = []
    for key in const.CONF_DHW_WINDOWS_DAY:
        spec = config.get(key)
        if not spec:
            days.append(None)
            continue
        try:
            days.append(parse_windows(spec))
        except DHWWindowError as err:
            _LOGGER.warning(
                "Invalid per-day DHW window %r for %s (%s); that day keeps "
                "the default schedule",
                spec,
                key,
                err,
            )
            days.append(None)
    return days if any(day is not None for day in days) else None


def weekdays_before_steps(
    weekly_windows: Any, day_windows: Any, step_datetimes: list[datetime], dt: float
) -> np.ndarray | None:
    """The weekday array weekly DHW windows (#3) and per-day overrides (#1260) need.

    ``None`` when neither is configured -- the flat, no-override install
    every entry was before either feature -- so nothing downstream pays for
    it. The array carries n+1 entries: entry i is the weekday of the step
    BEFORE step i (the pre-horizon step for i=0), entry i+1 the weekday of
    step i itself. Those are the two lookups the window-start edge test needs,
    without re-deriving datetimes inside the builder.
    """
    if weekly_windows is None and day_windows is None:
        return None
    return np.array(
        [utc_shift(step_datetimes[0], -timedelta(hours=dt)).weekday()]
        + [d.weekday() for d in step_datetimes]
    )


def windows_at_step(
    params: ThermalParameters,
    step_weekdays: np.ndarray | list[int] | None,
    index: int,
    windows: list[Window],
    holiday_flags: np.ndarray | None,
) -> list[Window]:
    """The windows in force at entry ``index`` of the step arrays: ``params``' day tiers."""
    weekday = None if step_weekdays is None else int(step_weekdays[index])
    holiday = False
    if holiday_flags is not None and index < len(holiday_flags):
        holiday = bool(holiday_flags[index])
    return windows_for_day(
        params.dhw_weekly_windows,
        weekday,
        windows,
        holiday_windows=getattr(params, "dhw_holiday_windows", None),
        holiday=holiday,
        day_overrides=getattr(params, "dhw_day_windows", None),
    )


def effective_windows(params: ThermalParameters) -> tuple[list[Window], bool]:
    """Return the demand windows to plan against and whether they're learned.

    When the user configured explicit windows those are authoritative. When
    the schedule is switched off, hot water is required around the clock —
    the pre-2.3 behaviour. In between (schedule on but no windows entered)
    the windows are derived from the learned hourly usage profile, so the
    optimizer still avoids keeping the tank hot when nobody draws water.
    """
    if params.dhw_windows_active:
        return list(params.dhw_windows), False
    if not params.dhw_schedule_enabled:
        return [FULL_DAY], False

    pattern = params.effective_dhw_draw_pattern()
    threshold = max(1.0, float(np.percentile(pattern, 60)))
    busy_hours = [h for h in range(24) if pattern[h] >= threshold]
    if not busy_hours:
        return [FULL_DAY], True

    learned: list[Window] = []
    run_start = busy_hours[0]
    prev = busy_hours[0]
    for hour in busy_hours[1:]:
        if hour == prev + 1:
            prev = hour
            continue
        learned.append((float(run_start), float(prev + 1)))
        run_start = hour
        prev = hour
    learned.append((float(run_start), float(prev + 1)))
    return parse_windows(format_windows(learned)) or [FULL_DAY], True


def window_floors(
    params: ThermalParameters, windows: list[Window], step_hours: np.ndarray, step_weekdays: np.ndarray | list[int] | None,
    dt: float, holiday_flags: np.ndarray | None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Per step: inside a demand window, the step before it inside one, and the floor the plan keeps the store above, °C:
    the tap minimum inside the windows, the idle one outside them.

    Each step's windows are its own weekday's (#3), through the whole precedence chain (override #1260 > holiday >
    default) of :func:`windows_for_day`; ``step_weekdays`` is None on a flat spec without overrides, which then reads
    the fallback, every day. A window binds from the step it opens in (#4242, :func:`binding_windows`).
    """
    store, hours = params.dhw_store, np.asarray(step_hours, dtype=float) % 24.0
    tap_c = store.store_temp_for_tap(params.dhw_min_temp)
    days = [binding_windows(windows_at_step(params, step_weekdays, i, windows, holiday_flags), dt) for i in range(len(hours) + 1)]
    inside = np.array([hour_in_windows(float(h), days[i + 1]) for i, h in enumerate(hours)], dtype=bool)
    before = np.array([hour_in_windows(float(h) - dt, days[i]) for i, h in enumerate(hours)], dtype=bool)
    return inside, before, np.where(inside, tap_c, min(store.store_temp_for_tap(params.dhw_idle_min_temp), tap_c)).astype(float)
