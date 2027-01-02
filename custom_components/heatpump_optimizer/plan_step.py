"""The plan's step grid: how wide one step is, and which step an instant is in.

One concern with one owner. The optimizer plans at this resolution, every
forecast series is resampled to it, and the pump arbiter keys its ledger row
and its silent-window lookup on the same step. Two modules spelled the floor
and its width apart until R10-PUMP-MODEL -- ``coordinator._solve_anchor`` on
``FORECAST_STEP_MINUTES``, ``pump_arbiter._step_start`` on a literal 15 -- and
they agreed only while the two widths happened to be equal. A leaf module, so
both import it and neither imports the other.

It owns "the step covering an instant" too (round-11 ADR-001 part 2,
D7-s3-03): four readers bisected the plan's stamps apart, and the two with no
end rule held the last step's value at any instant past the plan.
"""
from __future__ import annotations

import math

from bisect import bisect_left, bisect_right
from collections.abc import Sequence
from datetime import datetime, timedelta
from typing import Any, Final

from .drift import utc_elapsed_seconds, utc_instant, utc_shift

#: Resolution the optimizer plans at, and therefore the resolution every
#: forecast series is resampled to and the pump arbiter's ledger is keyed on.
PLAN_STEP_MINUTES: Final = 15

#: One plan step in hours, the unit ``quiet_windows.step_actions`` takes.
PLAN_STEP_HOURS: Final = PLAN_STEP_MINUTES / 60

#: One plan step as a span, the width of a plan's last step.
PLAN_STEP: Final = timedelta(minutes=PLAN_STEP_MINUTES)


def plan_step_start(now: datetime) -> datetime:
    """``now`` floored onto the plan's step grid, on the solver's clock.

    ``coordinator._forecast_arrays`` anchors every price and weather step at
    ``midnight + PLAN_STEP_MINUTES·k``, so a solve labelled with the raw
    instant (12:07) published timestamps seven minutes off the quarter its own
    arrays described -- and pins, capacity-window offsets, filed lead promises
    and every card timestamp inherited that skew. The granularity is the
    forecast grid's, deliberately not ``time_step_minutes``: if the two ever
    diverge the arrays disagree first, and the anchor must follow the arrays.
    Wall-clock lookups INTO the plan (``get_current_action``,
    ``_async_drive_pumps``) stay on the raw clock -- they ask what applies now,
    not where step 0 is. The pump arbiter's ledger row and silent-window lookup
    read this same step. ``fold`` and ``tzinfo`` are carried through, so the
    autumn hour's two passes stay two steps.
    """
    step = int(PLAN_STEP_MINUTES)
    return now.replace(minute=(now.minute // step) * step, second=0, microsecond=0)


def covering_index(
    starts: Sequence[Any], now: Any, lone_span: Any, last_span: Any = None
) -> int | None:
    """The index of the entry whose ``[start, end)`` covers ``now``, or ``None``.

    ``starts`` is sorted. An entry ends where the next begins. The last ends
    one predecessor's span after its own start (``lone_span`` when no entry
    starts before it). So a series its source stopped extending stops covering now
    (R10 N-no-expiry, #2229: ``bisect_right(...) - 1`` alone held the last
    entry current forever, and a stale price was published and booked). Before
    the first entry nothing covers ``now`` either; a caller wanting the head
    there says so itself. A series on a fixed grid passes its width as
    ``last_span``: its last entry is that wide whatever gap precedes it. Works
    on any ordered stamps whose difference adds back to a stamp: datetimes
    with timedelta spans, or epoch seconds. Datetimes are compared as UTC
    instants, and only the entries the search touches are converted: a caller
    asks once per step over the same ``starts``.
    """
    key = utc_instant if isinstance(now, datetime) else None
    point = now if key is None else key(now)
    i = bisect_right(starts, point, key=key) - 1
    if i < 0:
        return None
    if i + 1 < len(starts):
        return i
    start = starts[i] if key is None else key(starts[i])
    span = last_span
    if span is None:
        # The last stamp may be there twice (two lists of one price entity): its
        # width is its distance to the one before it, never zero (D2-s3-71).
        before = bisect_left(starts, start, hi=i, key=key) - 1
        span = lone_span if before < 0 else start - (starts[before] if key is None else key(starts[before]))
    return i if point < start + span else None


def plan_step_index(result: Any, now: datetime) -> int | None:
    """The index of the plan step covering ``now``, or ``None`` outside the plan.

    The one reading of a plan's ``timestamps`` that every series lookup takes
    its index from (:func:`covering_index`). A plan is on the step grid, so
    its last step is one :data:`PLAN_STEP` wide, whatever gap precedes it --
    the arbiter's ``_step_index`` rule this replaced: past it the plan says
    nothing.
    """
    stamps = list(getattr(result, "timestamps", None) or [])
    return covering_index(stamps, now, PLAN_STEP, PLAN_STEP)


def planned_value(result: Any, now: datetime, attr: str = "optimal_setpoints") -> float | None:
    """The plan series ``attr`` for the step covering ``now``, ``None`` outside the plan."""
    i = plan_step_index(result, now)
    points = list(getattr(result, attr, None) or [])
    return points[i] if i is not None and i < len(points) else None


def read_instants(starts: Sequence[datetime], steps: Sequence[datetime]) -> Sequence[datetime]:
    """Where in a forecast starting at ``starts`` to read each of ``steps``.

    At the step itself and, past the forecast's end, in its last whole day, over
    and over: the same hour of that day tells the weather best, for every column
    alike. The sun sets, the cold night returns and the wind keeps blowing
    (#4742), also in the last hours before a forecast nobody renews has ended. A
    series shorter than a day has no such hour for every step, so its last row holds.
    """
    last = starts.index(starts[-1]) if starts else 0
    if not last:
        return steps
    width = utc_elapsed_seconds(starts[last], starts[last - 1])  # `covering_index`'s width of the last row
    end = utc_shift(starts[last], timedelta(seconds=width))
    if utc_elapsed_seconds(steps[-1], end) < 0 or utc_elapsed_seconds(end, starts[0]) < 86400.0:
        return steps
    return [utc_shift(step, timedelta(days=-max(0.0, utc_elapsed_seconds(step, end) // 86400.0 + 1))) for step in steps]


OUTDOOR_ANCHOR_TAU_HOURS = 6.0


def hold_current_hour(
    series: list[float], starts: Sequence[datetime], value: float | None,
    *, decay_hours: float = 0.0,
) -> list[float]:
    """``series`` with each step of the first step's hour set to ``value``.

    A live outdoor sensor beats the forecast for the hour it is read in
    (D17-s2-02). When ``decay_hours > 0``, the step-0 bias ``value - series[0]``
    decays exponentially into later hours (#4934); ``value == series[0]`` or
    ``None`` leaves later hours byte-identical.
    """
    if value is None or not starts:
        return series
    first = starts[0].timestamp()
    end = first - first % 3600 + 3600  # absolute seconds: no wall-clock hour
    delta = (value - series[0]) if (decay_hours > 0.0 and series) else 0.0
    if not math.isfinite(delta) or delta == 0.0:
        return [value if i < len(starts) and starts[i].timestamp() < end else v
                for i, v in enumerate(series)]
    tau_s = decay_hours * 3600.0
    return [
        value if i < len(starts) and starts[i].timestamp() < end
        else (v + delta * math.exp(-(starts[i].timestamp() - first) / tau_s) if i < len(starts) else v)
        for i, v in enumerate(series)
    ]
