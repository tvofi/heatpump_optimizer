"""Stand-in for ``homeassistant.components.recorder.statistics`` at HA 2025.6.0.

Provides test-facing ``record_statistics(hass, data, metadata=None)`` plus
``statistics_during_period(hass, start_time, end_time, statistic_ids, period, units, types)``
and ``get_metadata(hass, *, statistic_ids=None, statistic_type=None, statistic_source=None)``.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Literal, TypedDict

_RECORDED_STATS = "_stub_recorder_statistics"
_RECORDED_META = "_stub_recorder_statistics_meta"


class BaseStatisticsRow(TypedDict):
    """Required time key of a processed statistic row."""

    start: float


class StatisticsRow(BaseStatisticsRow, total=False):
    """A processed row of statistic data matching HA 2025.6.0."""

    end: float
    last_reset: float | None
    state: float | None
    sum: float | None
    min: float | None
    max: float | None
    mean: float | None
    mean_weight: float | None
    change: float | None


def _unit_scale(src_unit: str | None, dst_unit: str | None) -> float | None:
    if not src_unit or not dst_unit or src_unit == dst_unit:
        return None
    if src_unit == "Wh" and dst_unit == "kWh":
        return 0.001
    if src_unit == "kWh" and dst_unit == "Wh":
        return 1000.0
    if src_unit == "W" and dst_unit == "kW":
        return 0.001
    if src_unit == "kW" and dst_unit == "W":
        return 1000.0
    return None


def _convert_value(val: Any, src_unit: str | None, dst_unit: str | None) -> Any:
    if val is None or not dst_unit or src_unit == dst_unit:
        return val
    num = float(val)
    scale = _unit_scale(src_unit, dst_unit)
    if scale is not None:
        return num * scale
    if src_unit in ("°F", "F") and dst_unit in ("°C", "C"):
        return (num - 32.0) * 5.0 / 9.0
    if src_unit in ("°C", "C") and dst_unit in ("°F", "F"):
        return num * 9.0 / 5.0 + 32.0
    return num


_UNIT_CLASSES = {"°C": "temperature", "°F": "temperature", "Wh": "energy",
                 "kWh": "energy", "W": "power", "kW": "power"}


def record_statistics(
    hass: Any,
    data: dict[str, list[dict[str, Any]]],
    metadata: dict[str, dict[str, Any]] | None = None,
) -> None:
    """Seed hourly/5min LTS rows and optional metadata on ``hass.data`` for tests."""
    stats_store = hass.data.setdefault(_RECORDED_STATS, {})
    for sid, rows in data.items():
        stats_store[sid] = [dict(row) for row in rows]
    meta_store = hass.data.setdefault(_RECORDED_META, {})
    for sid in data:
        raw_meta = dict((metadata or {}).get(sid, {}))
        meta_store[sid] = {
            "has_mean": bool(raw_meta.get("has_mean", True)),
            "mean_type": raw_meta.get("mean_type", "arithmetic"),
            "has_sum": bool(raw_meta.get("has_sum", False)),
            "name": raw_meta.get("name"),
            "source": str(raw_meta.get("source") or (sid.split(":", 1)[0] if ":" in sid else "recorder")),
            "statistic_id": sid,
            "unit_class": raw_meta.get("unit_class"),
            "unit_of_measurement": raw_meta.get("unit_of_measurement"),
        }


def get_metadata(
    hass: Any,
    *,
    statistic_ids: set[str] | None = None,
    statistic_type: Literal["mean", "sum"] | None = None,
    statistic_source: str | None = None,
) -> dict[str, tuple[int, dict[str, Any]]]:
    """Return ``statistic_id -> (metadata_id, StatisticMetaData)`` matching upstream."""
    meta_store = hass.data.get(_RECORDED_META, {})
    stats_store = hass.data.get(_RECORDED_STATS, {})
    candidates = set(meta_store) | set(stats_store)
    if statistic_ids is not None:
        candidates &= set(statistic_ids)
    out: dict[str, tuple[int, dict[str, Any]]] = {}
    for idx, sid in enumerate(sorted(candidates), start=1):
        meta = dict(meta_store.get(sid) or {
            "has_mean": True,
            "mean_type": "arithmetic",
            "has_sum": False,
            "name": None,
            "source": sid.split(":", 1)[0] if ":" in sid else "recorder",
            "statistic_id": sid,
            "unit_class": None,
            "unit_of_measurement": None,
        })
        if statistic_source is not None and meta.get("source") != statistic_source:
            continue
        if statistic_type == "mean" and not meta.get("has_mean"):
            continue
        if statistic_type == "sum" and not meta.get("has_sum"):
            continue
        out[sid] = (idx, meta)
    return out


def statistics_during_period(
    hass: Any,
    start_time: datetime,
    end_time: datetime | None,
    statistic_ids: set[str] | None,
    period: Literal["5minute", "day", "hour", "week", "month", "year"],
    units: dict[str, str] | None,
    types: set[Literal["change", "last_reset", "max", "mean", "min", "state", "sum"]],
) -> dict[str, list[StatisticsRow]]:
    """Query seeded statistics rows over ``[start_time, end_time)`` matching HA 2025.6.0."""
    stats_store = hass.data.get(_RECORDED_STATS, {})
    meta_store = hass.data.get(_RECORDED_META, {})
    start_ts = start_time.timestamp()
    end_ts = end_time.timestamp() if end_time is not None else None
    sids = sorted(stats_store) if statistic_ids is None else sorted(set(statistic_ids) & set(stats_store))
    out: dict[str, list[StatisticsRow]] = {}
    want_types = set(types or ())
    for sid in sids:
        src_unit = (meta_store.get(sid) or {}).get("unit_of_measurement")
        unit_class = (meta_store.get(sid) or {}).get("unit_class") or _UNIT_CLASSES.get(src_unit)
        # Upstream keys ``units`` by unit class; unrequested, rows take the live state's unit.
        dst_unit = (units or {}).get(unit_class)
        states = getattr(hass, "states", None)
        state = states.get(sid) if states is not None else None
        if dst_unit is None and unit_class and state is not None:
            dst_unit = state.attributes.get("unit_of_measurement")
        rows: list[StatisticsRow] = []
        for raw in stats_store.get(sid, []):
            if period and raw.get("period") and raw.get("period") != period:
                continue
            r_start = float(raw["start"])
            if r_start < start_ts:
                continue
            if end_ts is not None and r_start >= end_ts:
                continue
            item: dict[str, Any] = {
                "start": r_start,
                "end": float(raw.get("end", r_start + 3600.0)),
            }
            for key in want_types:
                if key in raw:
                    val = raw[key]
                    if key in ("mean", "min", "max", "state", "sum", "change"):
                        val = _convert_value(val, src_unit, dst_unit)
                    item[key] = val
            rows.append(item)  # type: ignore[arg-type]
        if rows:
            out[sid] = rows
    return out
