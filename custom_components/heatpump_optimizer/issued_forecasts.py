"""Compact codec and strict validator for ``hpo-debug/3`` issued forecasts.

Pure stdlib module with no Home Assistant, coordinator, ``const`` or numpy
imports so ``debugger.py``, ``tools/replay/debug_ingest.py``,
``tools/replay/dbg_bundle_gen.py`` and ``tools/audit/regret_oracle.py`` share
one encoder, one validator and one timestamp rule. The coordinator hands each
committed solve's horizon to whatever ``listen`` registered for it, so it names
no observer.
"""
from __future__ import annotations

import math
from collections.abc import Callable, Iterable, Mapping, Sequence
from datetime import datetime
from numbers import Real
from typing import Any
from weakref import WeakKeyDictionary

SECTION_KEY = "issued_forecasts"
SECTION_VERSION = 1
TRACE_GAP = "~"
REDACTED = "**REDACTED**"

REQUIRED_COLS = (
    "prices",
    "price_known",
    "outdoor_temps",
    "wind_speeds",
    "precipitation",
    "solar_radiation",
    "humidity",
)
OPTIONAL_COLS = ("grid_fee", "snowfall")
ALL_COLS = frozenset((*REQUIRED_COLS, *OPTIONAL_COLS))

_COL_DECIMALS: dict[str, int] = {
    "prices": 4,
    "grid_fee": 4,
    "outdoor_temps": 2,
    "wind_speeds": 2,
    "precipitation": 2,
    "solar_radiation": 1,
    "humidity": 1,
    "snowfall": 2,
}
_REQUIRED_TOP = frozenset({"t", "n", "step_minutes", "price_source", "cols"})
_ALLOWED_TOP = _REQUIRED_TOP | frozenset({"weather_stale_h", "weather_fabricated"})
_PRICE_KNOWN_TOKENS = frozenset({"0", "1"})
#: A stamp outside these years is no clock's, and arithmetic on year 1 or 9999 overflows.
_MIN_YEAR, _MAX_YEAR = 2000, 2100
#: Keyed weakly by coordinator; a listener holds no reference back to its key.
_LISTENERS: WeakKeyDictionary[Any, Callable[..., None] | None] = WeakKeyDictionary()


def listen(coordinator: Any, listener: Callable[..., None] | None) -> None:
    """Hand ``listener`` each horizon ``coordinator`` commits a solve on; ``None`` stops it."""
    _LISTENERS[coordinator] = listener


def listener_for(coordinator: Any) -> Callable[..., None] | None:
    return _LISTENERS.get(coordinator)


def _is_real_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _is_nonneg_finite(value: Any) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    return math.isfinite(value) and value >= 0.0


def _require_aware(when: datetime) -> datetime:
    if when.tzinfo is None or when.utcoffset() is None:
        raise ValueError("issued forecast timestamp must be timezone-aware")
    return when


def _check_aware_dt(t: Any) -> datetime:
    if not isinstance(t, datetime):
        raise ValueError("issued forecast timestamp must be a datetime")
    return _require_aware(t)


def _parse_aware_iso(raw: Any) -> datetime:
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError("issued forecast timestamp must be a non-empty string")
    when = _require_aware(datetime.fromisoformat(raw.strip()))
    if not _MIN_YEAR <= when.year <= _MAX_YEAR:
        raise ValueError(f"issued forecast timestamp out of range: {raw!r}")
    return when


def _validate_meta(step_minutes: Any, price_source: Any, price_sources: Sequence[str]) -> None:
    if not _is_real_int(step_minutes) or not 1 <= step_minutes <= 60:
        raise ValueError(f"step_minutes out of range 1..60: {step_minutes!r}")
    if not isinstance(price_source, str) or price_source not in price_sources:
        raise ValueError(f"unknown price_source: {price_source!r}")


def _fmt_num(value: Any, decimals: int) -> str:
    if isinstance(value, bool) or not isinstance(value, Real):
        return TRACE_GAP
    try:
        num = float(value)
    except OverflowError:
        return TRACE_GAP
    if not math.isfinite(num):
        return TRACE_GAP
    return f"{round(num, decimals) + 0.0:.{decimals}f}"


def _rle_encode(cells: Sequence[str]) -> str:
    out: list[str] = []
    prev: str | None = None
    for cell in cells:
        out.append("" if prev is not None and cell == prev else cell)
        prev = cell
    return ",".join(out)


def _is_positive_real(value: Any) -> bool:
    if isinstance(value, bool) or not isinstance(value, Real):
        return False
    try:
        num = float(value)
    except OverflowError:
        return False
    return math.isfinite(num) and num > 0.0


def _encode_optional_cols(cols_in: Mapping[str, Iterable[Any]], n: int) -> dict[str, str]:
    encoded: dict[str, str] = {}
    for key in OPTIONAL_COLS:
        raw = cols_in.get(key)
        if raw is None:
            continue
        values = list(raw)
        if not values:
            continue
        if len(values) != n:
            raise ValueError(f"column {key!r} length {len(values)} != {n}")
        if key == "snowfall" and not any(_is_positive_real(x) for x in values):
            continue
        encoded[key] = _rle_encode([_fmt_num(v, _COL_DECIMALS[key]) for v in values])
    return encoded


def _encode_cols(cols_in: Mapping[str, Iterable[Any]]) -> tuple[int, dict[str, str]]:
    missing = [k for k in REQUIRED_COLS if k not in cols_in]
    if missing:
        raise ValueError(f"missing required columns: {missing}")
    series = {k: list(cols_in[k]) for k in REQUIRED_COLS}
    n = len(series["prices"])
    if n < 1:
        raise ValueError("issued forecast must have at least one step")
    for key, values in series.items():
        if len(values) != n:
            raise ValueError(f"column {key!r} length {len(values)} != {n}")
    pk_cells = ["1" if bool(flag) else "0" for flag in series["price_known"]]
    price_cells = [
        TRACE_GAP if bit == "0" else _fmt_num(val, _COL_DECIMALS["prices"])
        for bit, val in zip(pk_cells, series["prices"])
    ]
    encoded: dict[str, str] = {"prices": _rle_encode(price_cells), "price_known": _rle_encode(pk_cells)}
    for key in REQUIRED_COLS[2:]:
        encoded[key] = _rle_encode([_fmt_num(v, _COL_DECIMALS[key]) for v in series[key]])
    encoded.update(_encode_optional_cols(cols_in, n))
    return n, encoded


def encode_row(
    t: datetime,
    step_minutes: int,
    price_source: str,
    cols: Mapping[str, Iterable[Any]],
    *,
    price_sources: Sequence[str],
    weather_stale_h: float | None = None,
    weather_fabricated: bool = False,
) -> dict[str, Any]:
    """Encode one solve's issued exogenous forecast horizon as a compact RLE row."""
    aware = _check_aware_dt(t)
    _validate_meta(step_minutes, price_source, price_sources)
    n, encoded = _encode_cols(cols)
    row: dict[str, Any] = {
        "t": aware.isoformat(),
        "n": n,
        "step_minutes": step_minutes,
        "price_source": price_source,
    }
    if weather_stale_h is not None:
        if not _is_nonneg_finite(weather_stale_h):
            raise ValueError(f"invalid weather_stale_h: {weather_stale_h!r}")
        row["weather_stale_h"] = float(weather_stale_h)
    if weather_fabricated:
        row["weather_fabricated"] = True
    row["cols"] = encoded
    return row


def encode_horizon(
    solve_now: datetime,
    horizon: Any,
    *,
    price_source: str,
    step_minutes: int,
    price_sources: Sequence[str],
    weather_stale_h: float | None = None,
    weather_fabricated: bool = False,
) -> dict[str, Any] | None:
    """Encode a coordinator ``ForecastArrays`` horizon; ``None`` if empty."""
    n = len(horizon.prices)
    if n < 1:
        return None
    gap = [float("nan")] * n
    cols: dict[str, Iterable[Any]] = {
        "prices": horizon.prices,
        "price_known": horizon.price_known,
        "outdoor_temps": horizon.outdoor_temps,
        "wind_speeds": horizon.wind_speeds,
        "precipitation": horizon.raw_precipitation if len(horizon.raw_precipitation) else gap,
        "solar_radiation": horizon.raw_solar_radiation if len(horizon.raw_solar_radiation) else gap,
        "humidity": horizon.humidity if len(horizon.humidity) else gap,
        "grid_fee": horizon.grid_fee if len(horizon.grid_fee) else None,
        "snowfall": horizon.snowfall if len(horizon.snowfall) else None,
    }
    stale = weather_stale_h if _is_nonneg_finite(weather_stale_h) else None
    return encode_row(
        solve_now, step_minutes, price_source, cols,
        price_sources=price_sources, weather_stale_h=stale,
        weather_fabricated=weather_fabricated,
    )


def _decode_col(col: str, text: Any, n: int, *, allow_redacted: bool) -> tuple[list[Any], int]:
    if not isinstance(text, str):
        raise ValueError(f"column {col!r} is not a string")
    cells = text.split(",")
    if len(cells) != n:
        raise ValueError(f"column {col!r} length {len(cells)} != {n}")
    out: list[Any] = []
    prev: Any = None
    redacted_count = 0
    for cell in cells:
        if REDACTED in cell:
            if not allow_redacted:
                raise ValueError(f"column {col!r} contains redacted cell")
            redacted_count += 1
            prev = None
            out.append(None)
        elif cell == "":
            out.append(prev)
        elif cell == TRACE_GAP:
            prev = None
            out.append(None)
        elif col == "price_known":
            if cell not in _PRICE_KNOWN_TOKENS:
                raise ValueError(f"invalid price_known token: {cell!r}")
            prev = int(cell)
            out.append(prev)
        else:
            val = float(cell)
            if not math.isfinite(val):
                raise ValueError(f"non-finite token in column {col!r}: {cell!r}")
            prev = val
            out.append(val)
    return out, redacted_count


def _decode_cols(raw_cols: Any, n: int, *, allow_redacted: bool) -> tuple[dict[str, list[Any]], dict[str, int]]:
    if not isinstance(raw_cols, dict):
        raise ValueError("cols must be a dict")
    if not set(REQUIRED_COLS) <= raw_cols.keys() or not raw_cols.keys() <= ALL_COLS:
        raise ValueError(f"invalid cols keys: {sorted(raw_cols.keys())}")
    decoded_cols: dict[str, list[Any]] = {}
    redacted: dict[str, int] = {}
    for col, text in raw_cols.items():
        vals, count = _decode_col(col, text, n, allow_redacted=allow_redacted)
        decoded_cols[col] = vals
        if count:
            redacted[col] = count
    for pk, price in zip(decoded_cols["price_known"], decoded_cols["prices"]):
        if pk == 0 and price is not None:
            raise ValueError("prior price step carries a numeric price")
    return decoded_cols, redacted


def _optional_meta(row: Mapping[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    if "weather_stale_h" in row:
        if not _is_nonneg_finite(row["weather_stale_h"]):
            raise ValueError(f"invalid weather_stale_h: {row['weather_stale_h']!r}")
        out["weather_stale_h"] = float(row["weather_stale_h"])
    if "weather_fabricated" in row:
        if not isinstance(row["weather_fabricated"], bool):
            raise ValueError(f"invalid weather_fabricated: {row['weather_fabricated']!r}")
        out["weather_fabricated"] = row["weather_fabricated"]
    return out


def _validate_and_decode(
    row: Any,
    *,
    price_sources: Sequence[str],
    allow_redacted: bool,
) -> dict[str, Any]:
    if not isinstance(row, dict):
        raise ValueError("issued forecast row must be a dict")
    if not _REQUIRED_TOP <= row.keys() or not row.keys() <= _ALLOWED_TOP:
        raise ValueError(f"invalid issued forecast keys: {sorted(row.keys())}")
    when = _parse_aware_iso(row["t"])
    n = row["n"]
    if not _is_real_int(n) or n < 1:
        raise ValueError(f"invalid n: {n!r}")
    _validate_meta(row["step_minutes"], row["price_source"], price_sources)
    meta = _optional_meta(row)
    decoded_cols, redacted = _decode_cols(row["cols"], n, allow_redacted=allow_redacted)
    return {
        "t": when.isoformat(),
        "n": n,
        "step_minutes": row["step_minutes"],
        "price_source": row["price_source"],
        "cols": decoded_cols,
        "redacted": redacted,
        **meta,
    }


def decode_row(row: Any, *, price_sources: Sequence[str]) -> dict[str, Any]:
    """Validate and decode one row; ``REDACTED`` cells decode as counted gaps."""
    return _validate_and_decode(row, price_sources=price_sources, allow_redacted=True)


def repair_row(item: Any, *, price_sources: Sequence[str]) -> dict[str, Any] | None:
    """Return a clean copy of ``item`` when valid, else ``None`` (drop row whole)."""
    try:
        _validate_and_decode(item, price_sources=price_sources, allow_redacted=False)
    except ValueError:
        return None
    return {**item, "cols": dict(item["cols"])}


def horizon_summary(rows: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Manifest summary for ``issued_forecasts`` (computed pre-cut)."""
    stamps: list[tuple[datetime, str]] = []
    steps: list[int] = []
    cols: set[str] = set()
    for row in rows:
        t = row.get("t")
        if isinstance(t, str):
            try:
                stamps.append((_parse_aware_iso(t), t))
            except ValueError:
                pass
        n = row.get("n")
        if _is_real_int(n):
            steps.append(n)
        raw_cols = row.get("cols")
        if isinstance(raw_cols, Mapping):
            cols.update(raw_cols.keys())
    return {
        "rows": len(rows),
        "first_t": min(stamps, key=lambda pair: pair[0])[1] if stamps else None,
        "last_t": max(stamps, key=lambda pair: pair[0])[1] if stamps else None,
        "min_steps": min(steps) if steps else None,
        "max_steps": max(steps) if steps else None,
        "columns": sorted(cols),
    }


def price_spread(
    rows: Sequence[Mapping[str, Any]],
    *,
    price_sources: Sequence[str],
    eps: float = 1e-9,
) -> float | None:
    """Spread across published-price steps only; ``0.0`` when flat within ``eps``."""
    published: list[float] = []
    for row in rows:
        decoded = decode_row(row, price_sources=price_sources)
        for pk, price in zip(decoded["cols"]["price_known"], decoded["cols"]["prices"]):
            if pk == 1 and price is not None and math.isfinite(price):
                published.append(price)
    if not published:
        return None
    diff = max(published) - min(published)
    return 0.0 if diff <= eps else float(diff)


def format_horizon_log(
    prices_len: int,
    price_known_steps: int,
    wind: Iterable[float],
    precip: Iterable[float],
    solar: Iterable[float],
) -> str:
    """Format the coordinator's horizon debug summary line."""
    w = [float(x) for x in wind]
    p = [float(x) for x in precip]
    s = [float(x) for x in solar]
    return (
        f"Forecast data: {prices_len} steps ({price_known_steps} from published prices), "
        f"wind range={min(w):.1f}-{max(w):.1f} m/s, "
        f"precip range={min(p):.1f}-{max(p):.1f} mm/h, "
        f"solar range={min(s):.0f}-{max(s):.0f} W/m²"
    )
