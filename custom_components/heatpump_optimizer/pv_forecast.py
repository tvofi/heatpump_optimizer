"""User-supplied PV production forecast sensors (R11-OUTSIDE-SOLAR-FORECAST-SENSOR).

Reads configured forecast entities under the integration's staleness limit and
converts power or energy units. Maps period averages or instantaneous watt
samples onto the optimization step grid by timestamp and merges multiple
entities (earlier wins on overlap). Latches one held log per outage and
validates submissions on the ``solar_pv`` options page.

Attribute spelling and row parsing live in :mod:`.replay_doc` (zero sibling
imports there); this module imports both from it so live reads and replay
canonicalisation share one parser.
"""
from __future__ import annotations

import statistics
from collections.abc import Callable, Sequence
from datetime import datetime, timedelta, timezone
from typing import Any

import numpy as np

from .const import (
    CONF_PV_FORECAST_ENTITIES,
    ENERGY_UNIT_TO_KWH,
    POWER_UNIT_TO_KW,
)
from .drift import utc_step_starts
from .inputs import has_value
from .log_latch import log_held
from .plan_step import PLAN_STEP_MINUTES
from .replay_doc import PV_FORECAST_SPELLING, parse_pv_forecast_attributes

#: Most forecast entities allowed on the ``solar_pv`` page (one entity per
#: forecast day for Solcast / Open-Meteo Solar Forecast plus spare).
MAX_PV_FORECAST_ENTITIES = 8

_REASON_SEVERITY = {
    "missing_entity": 0,
    "unavailable": 1,
    "stale": 2,
    "no_forecast_attribute": 3,
    "no_unit": 4,
    "unknown_unit": 5,
    "invalid_series": 6,
    "past_only": 7,
    "partial_coverage": 8,
}


def _to_epoch(dt: datetime) -> float:
    return (dt if dt.tzinfo is not None else dt.replace(tzinfo=timezone.utc)).timestamp()


def _unit_scale(unit: str | None, kind: str | None) -> tuple[str, float] | None:
    if not unit:
        return None
    if unit in POWER_UNIT_TO_KW:
        return "power", float(POWER_UNIT_TO_KW[unit])
    if unit in ENERGY_UNIT_TO_KWH and kind == "period":
        return "energy", float(ENERGY_UNIT_TO_KWH[unit])
    return None


def _period_intervals(
    rows: Sequence[tuple[datetime, datetime | None, float]],
    unit_kind: str,
    scale: float,
) -> list[tuple[float, float, float]]:
    """Convert canonical period rows into ``(start_s, end_s, kw)`` intervals."""
    starts_s = [_to_epoch(s) for s, _, _ in rows]
    spacings = [
        starts_s[i + 1] - starts_s[i]
        for i in range(len(starts_s) - 1)
        if starts_s[i + 1] > starts_s[i]
    ]
    median_spacing = statistics.median(spacings) if spacings else 0.0
    intervals: list[tuple[float, float, float]] = []
    for idx, (_start_dt, end_dt, val) in enumerate(rows):
        p0 = starts_s[idx]
        if end_dt is not None:
            p1 = _to_epoch(end_dt)
        elif idx + 1 < len(rows) and starts_s[idx + 1] > p0:
            p1 = starts_s[idx + 1]
        elif median_spacing > 0.0:
            p1 = p0 + median_spacing
        else:
            continue
        if p1 <= p0:
            continue
        kw = val * scale if unit_kind == "power" else (val * scale) / ((p1 - p0) / 3600.0)
        intervals.append((p0, p1, kw))
    return intervals


def _covered_step_mean(
    intervals: list[tuple[float, float, float]], a: float, b: float, step_s: float
) -> float | None:
    spans: list[tuple[float, float]] = []
    weighted = 0.0
    total_ov = 0.0
    for p0, p1, kw in intervals:
        lo = a if a > p0 else p0
        hi = b if b < p1 else p1
        if hi > lo:
            ov = hi - lo
            spans.append((lo, hi))
            weighted += ov * kw
            total_ov += ov
    if not spans or total_ov <= 0.0:
        return None
    spans.sort()
    merged_s = 0.0
    cur_lo, cur_hi = spans[0]
    for lo, hi in spans[1:]:
        if lo <= cur_hi + 1e-6:
            if hi > cur_hi:
                cur_hi = hi
        else:
            merged_s += cur_hi - cur_lo
            cur_lo, cur_hi = lo, hi
    merged_s += cur_hi - cur_lo
    return (weighted / total_ov) if merged_s >= step_s - 1e-6 else None


def _map_periods(
    rows: Sequence[tuple[datetime, datetime | None, float]],
    unit_kind: str,
    scale: float,
    step_starts_s: list[float],
    step_s: float,
) -> tuple[np.ndarray, np.ndarray, str | None]:
    n_steps = len(step_starts_s)
    values = np.zeros(n_steps, dtype=float)
    covered = np.zeros(n_steps, dtype=bool)
    intervals = _period_intervals(rows, unit_kind, scale)
    if not intervals:
        return values, covered, "invalid_series"
    if max(p1 for _, p1, _ in intervals) <= step_starts_s[0]:
        return values, covered, "past_only"

    for k, a in enumerate(step_starts_s):
        mean = _covered_step_mean(intervals, a, a + step_s, step_s)
        if mean is not None:
            values[k] = mean
            covered[k] = True

    reason = None if bool(np.all(covered)) else "partial_coverage"
    return values, covered, reason


def _map_samples(
    rows: Sequence[tuple[datetime, datetime | None, float]],
    scale: float,
    step_starts_s: list[float],
    step_s: float,
) -> tuple[np.ndarray, np.ndarray, str | None]:
    n_steps = len(step_starts_s)
    values = np.zeros(n_steps, dtype=float)
    covered = np.zeros(n_steps, dtype=bool)
    ts = np.array([_to_epoch(s) for s, _, _ in rows], dtype=float)
    kws = np.array([v * scale for _, _, v in rows], dtype=float)
    if ts.size == 0:
        return values, covered, "invalid_series"
    h_start = step_starts_s[0]
    if float(ts[-1]) <= h_start:
        return values, covered, "past_only"
    if ts.size < 2:
        return values, covered, "partial_coverage"

    t_first, t_last = float(ts[0]), float(ts[-1])
    for k, a in enumerate(step_starts_s):
        b = a + step_s
        if t_first > a + 1e-9 or b > t_last + 1e-9:
            continue
        inner = ts[(ts > a) & (ts < b)]
        pts = np.concatenate(([a], inner, [b]))
        ys = np.interp(pts, ts, kws)
        area = float(np.sum(0.5 * (ys[:-1] + ys[1:]) * (pts[1:] - pts[:-1])))
        values[k] = area / step_s
        covered[k] = True

    reason = None if bool(np.all(covered)) else "partial_coverage"
    return values, covered, reason


def map_to_grid(
    rows: Sequence[tuple[datetime, datetime | None, float]] | None,
    unit: str | None,
    kind: str | None,
    step_starts: Sequence[datetime],
    step_minutes: int = PLAN_STEP_MINUTES,
) -> tuple[np.ndarray, np.ndarray, str | None]:
    """Map parsed canonical rows onto ``step_starts`` in kW."""
    n_steps = len(step_starts)
    zeros = np.zeros(n_steps, dtype=float)
    empty = np.zeros(n_steps, dtype=bool)
    if n_steps == 0:
        return zeros, empty, None
    scaled = _unit_scale(unit, kind)
    if scaled is None:
        return zeros, empty, "unknown_unit" if unit else "no_unit"
    if not rows:
        return zeros, empty, "invalid_series"
    unit_kind, scale = scaled
    step_s = float(step_minutes) * 60.0
    step_starts_s = [_to_epoch(s) for s in step_starts]
    if kind == "sample":
        return _map_samples(rows, scale, step_starts_s, step_s)
    return _map_periods(rows, unit_kind, scale, step_starts_s, step_s)


def _worst_reason(reasons: list[str]) -> str | None:
    if not reasons:
        return None
    return min(reasons, key=lambda r: (_REASON_SEVERITY.get(r, 99), r))


def read(
    owner: Any,
    reader_factory: Callable[[], Any],
    entities: Sequence[str],
    midnight: datetime | None,
    n_steps: int,
    step_offset: int,
) -> tuple[np.ndarray | None, np.ndarray | None, str | None]:
    """Read configured PV forecast sensors and merge onto the plan horizon.

    Never invokes ``reader_factory`` when ``entities`` is empty or ``midnight``
    is None (stub coordinator paths without a time grid).
    """
    if not entities or midnight is None or n_steps <= 0:
        return None, None, None

    reader = reader_factory()
    step_starts = utc_step_starts(
        midnight, n_steps, timedelta(minutes=PLAN_STEP_MINUTES), step_offset
    )
    merged = np.zeros(n_steps, dtype=float)
    covered = np.zeros(n_steps, dtype=bool)
    reasons: list[str] = []

    for entity_id in tuple(entities)[:MAX_PV_FORECAST_ENTITIES]:
        reading = reader.read_state(
            CONF_PV_FORECAST_ENTITIES, entity_id=entity_id, valid=lambda _s: True
        )
        if reading.problem is not None:
            reasons.append(str(reading.problem))
            continue
        state = reader.hass.states.get(entity_id)
        attrs = getattr(state, "attributes", None) if state is not None else None
        rows, unit, kind, err = parse_pv_forecast_attributes(attrs)
        if err is not None:
            reasons.append(err)
            continue
        ent_vals, ent_cov, ent_reason = map_to_grid(
            rows, unit, kind, step_starts, PLAN_STEP_MINUTES
        )
        take = ent_cov & ~covered
        if np.any(take):
            merged = np.where(take, ent_vals, merged)
            covered |= ent_cov
        if ent_reason is not None and ent_reason != "partial_coverage":
            reasons.append(ent_reason)

    if not bool(np.all(covered)):
        reasons.append("partial_coverage")
    reason = _worst_reason(reasons)
    log_held(
        owner,
        "pv_forecast",
        reason is not None,
        "PV forecast sensor(s) %s fell back to modelled PV on uncovered steps (%s)",
        ", ".join(tuple(entities)[:MAX_PV_FORECAST_ENTITIES]),
        reason or "unknown",
    )
    return merged, covered, reason


async def save_errors(
    hass: Any, submit: dict[str, Any], stored: dict[str, Any]
) -> dict[str, str]:
    """Validate ``pv_forecast_entities`` on save of the ``solar_pv`` options page."""
    raw = (
        submit.get(CONF_PV_FORECAST_ENTITIES)
        if CONF_PV_FORECAST_ENTITIES in submit
        else stored.get(CONF_PV_FORECAST_ENTITIES)
    )
    if not raw:
        return {}
    entities = (raw,) if isinstance(raw, str) else tuple(raw)
    if len(entities) > MAX_PV_FORECAST_ENTITIES:
        return {CONF_PV_FORECAST_ENTITIES: "too_many_pv_forecast_entities"}
    if hass is None:
        return {}
    for entity_id in entities:
        state = hass.states.get(entity_id)
        if state is None or not has_value(state):
            continue
        attrs = getattr(state, "attributes", None)
        rows, unit, kind, err = parse_pv_forecast_attributes(attrs)
        if err == "no_unit":
            return {CONF_PV_FORECAST_ENTITIES: "pv_forecast_no_unit"}
        if err is not None or not rows:
            return {CONF_PV_FORECAST_ENTITIES: "pv_forecast_unreadable"}
        if _unit_scale(unit, kind) is None:
            return {CONF_PV_FORECAST_ENTITIES: "pv_forecast_no_unit"}
    return {}


assert PV_FORECAST_SPELLING  # keep spelling table import pinned in one place
