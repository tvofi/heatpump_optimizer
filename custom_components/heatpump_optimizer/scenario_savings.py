"""Pure accounting and D1/D2 backfill for optional counterfactual Scenario savings.

Free of ``homeassistant`` imports: handles config fingerprinting, live price
resolution/currency conversion, live ledger settlement, D1 analytical and
hourly counterfactual backfill, and D2 coverage extrapolation/suppression.
"""
from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime, timedelta, timezone
import json
import math
from typing import TYPE_CHECKING, Any, NamedTuple
import zlib

from . import const as c
from .currency import declared_currency
from .drift import comparable_ts, utc_instant
from .entry_config import EntryConfig
from .grid_fee import MODE_ENTITY, MODE_NONE, MODE_RULES, GridFeeSchedule
from .ledger import (
    COVERED_SUFFIX,
    book_priced,
    drawn,
    SAVINGS_COMFORT_LINE,
    SETTLED_HOURS_META,
    MonthlyLedger,
    build_savings_row,
    month_key,
    savings_pct,
)
from .payload import SavingsMonth
from .plan_step import covering_index
from .price_model import PriceFailure, apply_price_adjustments, prices_from_entity_attributes
from .thermal_model import ThermalModel, power_for_heat_kw

if TYPE_CHECKING:
    from .optimizer import OptimizationConfig

SCENARIO_LINE_PREFIX = "scenario_"
SCENARIO_BASELINE_LINE = "scenario_baseline"
SCENARIO_ACTUAL_LINE = "scenario_actual"
SCENARIO_COMFORT_LINE = "scenario_comfort"

SCENARIO_HOURS_META = "scenario_hours"
SCENARIO_ELIGIBLE_HOURS_META = "scenario_eligible_hours"
SCENARIO_BASIS_META = "scenario_basis"
SCENARIO_BACKFILL_BASIS_META = "scenario_backfill_basis"
SCENARIO_LIVE_START_META = "scenario_live_start"

_SCENARIO_METAS = (
    SCENARIO_HOURS_META,
    SCENARIO_ELIGIBLE_HOURS_META,
    SCENARIO_BASIS_META,
    SCENARIO_BACKFILL_BASIS_META,
    SCENARIO_LIVE_START_META,
)
MIN_SCENARIO_COVERAGE = 0.5

# The scenario rows are judged as published and again after the currency factor.
# Each judgement holds its own latch, apart from the main feed's: under one key
# the clean judgement would clear what the other raised, every cycle.
_PUBLISHED_ROWS_LATCH = "implausible_scenario_price_rows"
_CONVERTED_ROWS_LATCH = "implausible_scenario_price_rows_converted"


class BackfillContext(NamedTuple):
    """Bundled configuration, fee schedule, model, and pricing parameters for D1 backfill."""

    cfg: EntryConfig
    schedule: GridFeeSchedule
    opt_config: Any
    thermal_model: ThermalModel
    vat: float = 1.0
    surcharge: float = 0.0
    feed_currency: str = "SEK"


def scenario_basis(cfg: EntryConfig) -> int:
    """Deterministic CRC32 fingerprint of the active scenario configuration."""
    payload = {
        "source": cfg.scenario_source,
        "template": cfg.scenario_template,
        "flat_price": float(cfg.scenario_flat_price),
        "scale": float(cfg.scenario_scale),
        "offset": float(cfg.scenario_offset),
        "entity": cfg.scenario_entity or "",
        "currency_factor": float(cfg.scenario_currency_factor),
    }
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    return (zlib.crc32(raw) & 0xFFFFFFFF) + 1


def scenario_label(cfg: EntryConfig, currency: str) -> str:
    """Concise human-readable label for the active counterfactual scenario."""
    if cfg.scenario_source == c.SCENARIO_SOURCE_EXTERNAL:
        return cfg.scenario_entity or "ha-nuclear-whatif"
    if cfg.scenario_template == c.SCENARIO_TEMPLATE_SCALED:
        return f"spot * {cfg.scenario_scale:g} + {cfg.scenario_offset:g} {currency}/kWh"
    if cfg.scenario_template == c.SCENARIO_TEMPLATE_ENTITY:
        return cfg.scenario_entity or "price_entity"
    return f"{cfg.scenario_flat_price:g} {currency}/kWh"


def utc_hour_floor(when: datetime) -> datetime:
    """Floor an aware/naive datetime to its UTC hour start."""
    return utc_instant(when).replace(minute=0, second=0, microsecond=0)


def month_bounds_utc(month: str, tz: Any) -> tuple[datetime, datetime]:
    """Return UTC (start, end) boundaries for a ``YYYY-MM`` calendar month in ``tz``."""
    year, mon = map(int, month.split("-"))
    start_local = datetime(year, mon, 1, 0, 0, tzinfo=tz)
    next_year, next_mon = (year + 1, 1) if mon == 12 else (year, mon + 1)
    end_local = datetime(next_year, next_mon, 1, 0, 0, tzinfo=tz)
    return start_local.astimezone(timezone.utc), end_local.astimezone(timezone.utc)


def clear_scenario_month(ledger: MonthlyLedger, month: str) -> None:
    """Clear only scenario lines and scenario meta for one month."""
    entry = ledger.months.get(month)
    if not isinstance(entry, dict):
        return
    lines = entry.get("lines")
    if isinstance(lines, dict):
        for name in list(lines):
            if name.startswith(SCENARIO_LINE_PREFIX):
                lines.pop(name, None)
    meta = entry.get("meta")
    if isinstance(meta, dict):
        for name in _SCENARIO_METAS:
            meta.pop(name, None)


def _set_meta(ledger: MonthlyLedger, when: datetime, key: str, value: float) -> None:
    entry = ledger._month(month_key(when))["meta"]
    entry[key] = {"sum": float(value), "count": 1}


def _meta_int(ledger: MonthlyLedger, month: str, key: str) -> int | None:
    val = ledger.meta_mean(month, key)
    return int(round(val)) if val is not None else None


def _meta_sum(month_data: Mapping[str, Any], key: str) -> float:
    meta = month_data.get("meta")
    entry = meta.get(key) if isinstance(meta, dict) else None
    return c.finite_float(entry.get("sum"), 0.0) if isinstance(entry, dict) else 0.0


def currency_mismatch(declared: str | None, feed: str, factor: Any) -> bool:
    """True when ``declared`` differs from ``feed`` while ``factor`` is left at 1.0."""
    f = c.finite_float(factor)
    return declared is not None and declared != feed and f is not None and abs(f - 1.0) < 1e-12


def _entity_currency_status(declared: str | None, feed: str, factor: Any) -> str:
    """Validate scenario currency factor and check for an unconverted mismatch."""
    f = c.finite_float(factor)
    if f is None or f <= 0.0:
        return "entity_unavailable"
    return "currency_mismatch" if currency_mismatch(declared, feed, f) else "ok"


def _entity_price_check(
    attrs: Mapping[str, Any] | None,
    unit_hint: str | None,
    feed_currency: str,
    cfg: EntryConfig,
    owner: Any,
) -> tuple[list[dict[str, Any]] | None, str]:
    if not isinstance(attrs, dict) or not attrs:
        return None, "entity_unavailable"
    if cfg.scenario_source == c.SCENARIO_SOURCE_EXTERNAL and attrs.get("hypothetical") is False:
        return None, "entity_unavailable"
    rows = prices_from_entity_attributes(
        dict(attrs), vat=1.0, surcharge=0.0, currency=feed_currency,
        owner=owner, latch_key=_PUBLISHED_ROWS_LATCH,
    )
    if isinstance(rows, PriceFailure) or not rows:
        return None, "entity_unavailable"
    ent_cur = declared_currency(unit_hint or attrs.get("unit_of_measurement"), attrs)
    cur_status = _entity_currency_status(ent_cur, feed_currency, cfg.scenario_currency_factor)
    if cur_status != "ok":
        return None, cur_status
    return rows, "ok"


def _resolve_template_price(cfg: EntryConfig, spot_price: float | None) -> tuple[float | None, str]:
    if cfg.scenario_template == c.SCENARIO_TEMPLATE_FLAT:
        val = float(cfg.scenario_flat_price)
        return (val, "ok") if math.isfinite(val) and val >= 0.0 else (None, "ok")
    if cfg.scenario_template == c.SCENARIO_TEMPLATE_SCALED:
        if spot_price is None or not math.isfinite(spot_price):
            return None, "ok"
        val = float(spot_price) * float(cfg.scenario_scale) + float(cfg.scenario_offset)
        return (val, "ok") if math.isfinite(val) else (None, "ok")
    return None, "entity_unavailable"


def _resolve_entity_price(
    cfg: EntryConfig,
    feed_currency: str,
    entity_state: Any,
    vat: float,
    surcharge: float,
    now: datetime,
    *,
    owner: Any,
) -> tuple[float | None, str]:
    if entity_state is None:
        return None, "entity_unavailable"
    raw_state = str(getattr(entity_state, "state", "")).strip().lower()
    attrs = getattr(entity_state, "attributes", None)
    if raw_state in ("unknown", "unavailable", "") and not (isinstance(attrs, dict) and attrs):
        return None, "entity_unavailable"
    unit_hint = attrs.get("unit_of_measurement") if isinstance(attrs, dict) else None
    rows, status = _entity_price_check(attrs, unit_hint, feed_currency, cfg, owner)
    if status != "ok" or rows is None:
        return None, status
    factor = float(cfg.scenario_currency_factor)
    scaled = [{**r, "total": float(r["total"]) * factor} for r in rows]
    adjusted = apply_price_adjustments(
        scaled, vat, surcharge, currency=feed_currency, owner=owner, latch_key=_CONVERTED_ROWS_LATCH,
    )
    pairs = sorted(
        (
            (ts, float(r["total"]))
            for r in adjusted
            if (ts := comparable_ts(r.get("starts_at"), now)) is not None
        ),
        key=lambda item: item[0],
    )
    if not pairs:
        return None, "entity_unavailable"
    idx = covering_index([ts for ts, _ in pairs], now, timedelta(hours=1))
    if idx is None:
        return None, "entity_unavailable"
    price = pairs[idx][1]
    return (price, "ok") if math.isfinite(price) else (None, "entity_unavailable")


def resolve_live_price(
    cfg: EntryConfig,
    feed_currency: str,
    spot_price: float | None,
    entity_state: Any,
    vat: float,
    surcharge: float,
    now: datetime,
    *,
    owner: Any,
) -> tuple[float | None, str]:
    """Resolve current counterfactual electricity price (before grid fee) and status.

    ``owner`` outlives the update cycle, as ``log_held`` requires, and carries
    the two refused-row latches.
    """
    if not cfg.scenario_savings_enabled:
        return None, "ok"
    if (
        cfg.scenario_source == c.SCENARIO_SOURCE_TEMPLATE
        and cfg.scenario_template != c.SCENARIO_TEMPLATE_ENTITY
    ):
        return _resolve_template_price(cfg, spot_price)
    return _resolve_entity_price(cfg, feed_currency, entity_state, vat, surcharge, now, owner=owner)


def prepare_open_month(
    ledger: MonthlyLedger,
    cfg: EntryConfig,
    utc_now: datetime,
) -> tuple[int, float]:
    """Synchronously reset stale open-month scenario basis and pin cutoff epoch."""
    basis = scenario_basis(cfg)
    cutoff = utc_hour_floor(utc_now).timestamp()
    open_m = month_key(utc_now)
    if open_m not in ledger.months:
        return basis, cutoff
    old_basis = _meta_int(ledger, open_m, SCENARIO_BASIS_META)
    if old_basis is not None and old_basis != basis:
        clear_scenario_month(ledger, open_m)
    old_start = ledger.meta_mean(open_m, SCENARIO_LIVE_START_META)
    if old_start is not None and old_basis == basis:
        cutoff = utc_hour_floor(datetime.fromtimestamp(old_start, tz=timezone.utc)).timestamp()
    else:
        _set_meta(ledger, utc_now, SCENARIO_BASIS_META, float(basis))
        _set_meta(ledger, utc_now, SCENARIO_LIVE_START_META, float(cutoff))
    return basis, cutoff


def _prepare_booking_month(
    ledger: MonthlyLedger,
    when: datetime,
    when_utc: datetime,
    basis: int,
    utc_now: datetime | None,
) -> bool:
    mkey = month_key(when)
    ledger._month(mkey)
    old_basis = _meta_int(ledger, mkey, SCENARIO_BASIS_META)
    if old_basis is not None and old_basis != basis:
        clear_scenario_month(ledger, mkey)
        old_basis = None
    if old_basis is None:
        cutoff_ts = utc_hour_floor(utc_now or when_utc).timestamp()
        _set_meta(ledger, when, SCENARIO_BASIS_META, float(basis))
        _set_meta(ledger, when, SCENARIO_LIVE_START_META, cutoff_ts)
        return True
    start_meta = ledger.meta_mean(mkey, SCENARIO_LIVE_START_META)
    return start_meta is None or when_utc.timestamp() >= start_meta


def book_interval(
    ledger: MonthlyLedger,
    when: datetime,
    cfg: EntryConfig,
    pending: Mapping[str, Any],
    actual_kwh: float,
    dt: float,
    primary_settled: bool,
    *,
    utc_now: datetime | None = None,
) -> None:
    """Book counterfactual scenario interval alongside a settled primary interval."""
    baseline_kw = c.finite_float(pending.get("baseline_kw"))
    scen_price = c.finite_float(pending.get("scenario_price"))
    if not cfg.scenario_savings_enabled or not primary_settled or baseline_kw is None:
        return
    if dt <= 0 or not math.isfinite(dt) or not math.isfinite(actual_kwh):
        return
    when_utc = utc_instant(when)
    if not _prepare_booking_month(ledger, when, when_utc, scenario_basis(cfg), utc_now):
        return
    ledger.observe_meta_mean(when, SCENARIO_ELIGIBLE_HOURS_META, float(dt))
    if scen_price is None:
        return
    fee = c.finite_float(pending["grid_fee"]) if "grid_fee" in pending else 0.0
    if fee is None:
        return
    export = pending.get("pv_export_price")
    over = pending.get("scenario_pieces") or ((1.0, scen_price + fee, pending.get("pv_surplus_kw")),)
    base = drawn(over, export, baseline_kw)

    book_priced(ledger, when, SCENARIO_BASELINE_LINE, baseline_kw * dt, base, export)
    book_priced(ledger, when, SCENARIO_ACTUAL_LINE, actual_kwh, drawn(over, export, actual_kwh / dt), export)
    comfort_kw = c.finite_float(pending.get("comfort_kw"))
    if comfort_kw is not None and comfort_kw > 0:
        book_priced(ledger, when, SCENARIO_COMFORT_LINE, comfort_kw * dt, base, export)
    ledger.observe_meta_mean(when, SCENARIO_HOURS_META, dt)


def uniform_month_fee(schedule: GridFeeSchedule, month: str) -> float | None:
    """Return constant monthly grid fee if the schedule is uniform over ``month``, else None."""
    if schedule.mode in (MODE_NONE, MODE_ENTITY):
        return 0.0 if schedule.mode == MODE_NONE else None
    if schedule.mode != MODE_RULES:
        return 0.0
    mon_num = int(month.split("-")[1])
    total = float(schedule.fixed)
    for rule in schedule.rules:
        if rule.rate == 0.0 or (rule.months is not None and mon_num not in rule.months):
            continue
        if rule.days is not None or rule.hours is not None:
            return None
        total += float(rule.rate)
    return total


def _analytical_formula(cfg: EntryConfig, f0: float | None) -> tuple[float, float] | None:
    """Return ``(sek_coeff, kwh_coeff)`` for algebraic counterfactual if eligible."""
    if cfg.scenario_source != c.SCENARIO_SOURCE_TEMPLATE:
        return None
    tpl = cfg.scenario_template
    if tpl == c.SCENARIO_TEMPLATE_FLAT:
        return (0.0, float(cfg.scenario_flat_price) + f0) if f0 is not None else None
    if tpl != c.SCENARIO_TEMPLATE_SCALED:
        return None
    alpha = float(cfg.scenario_scale)
    beta = float(cfg.scenario_offset)
    if abs(alpha - 1.0) < 1e-12:
        return (1.0, beta)
    return (alpha, beta + (1.0 - alpha) * f0) if f0 is not None else None


def _stamp_month_basis(
    ledger: MonthlyLedger,
    stamp: datetime,
    month: str,
    basis: int,
    live_start: float | None = None,
    *,
    clear: bool = True,
) -> None:
    if clear:
        clear_scenario_month(ledger, month)
    _set_meta(ledger, stamp, SCENARIO_BASIS_META, float(basis))
    _set_meta(ledger, stamp, SCENARIO_BACKFILL_BASIS_META, float(basis))
    if live_start is not None:
        _set_meta(ledger, stamp, SCENARIO_LIVE_START_META, live_start)


def _apply_analytical_month(
    ledger: MonthlyLedger,
    month: str,
    cfg: EntryConfig,
    schedule: GridFeeSchedule,
    basis: int,
    utc_now: datetime,
) -> bool:
    """Apply the algebraic identity to a month's bought kWh if applicable; True if handled.

    PV-covered kWh keep their export SEK under every scenario. The identity
    takes the covered share as the savings lines booked it.
    """
    mdata = ledger.months.get(month)
    if not isinstance(mdata, dict) or "savings_baseline" not in (mdata.get("lines") or {}):
        return False
    settled_h = _meta_sum(mdata, SETTLED_HOURS_META)
    coeffs = _analytical_formula(cfg, uniform_month_fee(schedule, month))
    if settled_h <= 0 or coeffs is None:
        return False
    sek_coeff, kwh_coeff = coeffs
    # N18: analytical replaces the full open-month totals.
    stamp = datetime(int(month[:4]), int(month[5:7]), 1, 12, 0, tzinfo=timezone.utc)
    _stamp_month_basis(ledger, stamp, month, basis, utc_now.timestamp(), clear=True)
    for src_name, dst_name in (
        ("savings_baseline", SCENARIO_BASELINE_LINE),
        ("savings_actual", SCENARIO_ACTUAL_LINE),
        (SAVINGS_COMFORT_LINE, SCENARIO_COMFORT_LINE),
    ):
        src, cov = ledger.line(month, src_name), ledger.line(month, src_name + COVERED_SUFFIX)
        if src["kwh"] > 0 or src_name != SAVINGS_COMFORT_LINE:
            sek = sek_coeff * (src["sek"] - cov["sek"]) + kwh_coeff * (src["kwh"] - cov["kwh"]) + cov["sek"]
            ledger.add(stamp, dst_name, kwh=src["kwh"], sek=sek)
    _set_meta(ledger, stamp, SCENARIO_HOURS_META, settled_h)
    _set_meta(ledger, stamp, SCENARIO_ELIGIBLE_HOURS_META, settled_h)
    return True


def backfill_analytical(
    ledger: MonthlyLedger,
    cfg: EntryConfig,
    schedule: GridFeeSchedule,
    utc_now: datetime,
) -> list[str]:
    """Run analytical backfill on eligible months; return pending Path B months."""
    if not cfg.scenario_savings_enabled:
        return []
    basis = scenario_basis(cfg)
    pending: list[str] = []
    for month in sorted(ledger.months):
        mdata = ledger.months[month]
        if "savings_baseline" not in (mdata.get("lines") or {}):
            continue
        if _meta_int(ledger, month, SCENARIO_BACKFILL_BASIS_META) == basis:
            continue
        if _apply_analytical_month(ledger, month, cfg, schedule, basis, utc_now):
            continue
        pending.append(month)
    return pending


def _thermostat_weight(
    opt_config: OptimizationConfig,
    thermal_model: ThermalModel,
    t_out: float,
    h_local: datetime,
    u_calm: float,
) -> float:
    p = thermal_model.params
    t_target = opt_config.get_comfort_temp(h_local.hour + h_local.minute / 60.0)
    cop_h = max(float(thermal_model.compute_cop(t_out)), 1e-3)
    demand_th = max(0.0, u_calm * (t_target - t_out) - p.internal_gains)
    return min(p.max_electrical_power, max(0.0, power_for_heat_kw(p, cop_h, demand_th)))


def _hourly_entity_status(cfg: EntryConfig, hourly: Mapping[str, Any], feed_currency: str) -> str:
    needs_entity = (
        cfg.scenario_source == c.SCENARIO_SOURCE_EXTERNAL
        or cfg.scenario_template == c.SCENARIO_TEMPLATE_ENTITY
    )
    if not needs_entity:
        return "ok"
    return _entity_currency_status(
        hourly.get("scenario_currency"), feed_currency, cfg.scenario_currency_factor
    )


def _pre_cutoff_hours(m_start_utc: datetime, cutoff_utc: datetime) -> list[int]:
    hours: list[int] = []
    cur = utc_hour_floor(m_start_utc)
    while cur < cutoff_utc:
        hours.append(int(cur.timestamp()))
        cur += timedelta(hours=1)
    return hours


def _hourly_fee(schedule: GridFeeSchedule, fee_map: Mapping[int, float], ts: int, h_local: datetime) -> float | None:
    if schedule.mode != MODE_ENTITY:
        return schedule.current_fee(h_local)
    raw_fee = fee_map.get(ts)
    if raw_fee is None or not math.isfinite(float(raw_fee)):
        return None
    return schedule.fixed + float(raw_fee)


def _hourly_bucket(hourly: Mapping[str, Any], key: str, ts: int) -> float | None:
    return c.finite_float((hourly.get(key) or {}).get(ts))


def _hourly_total_rate(
    ctx: BackfillContext,
    hourly: Mapping[str, Any],
    ts: int,
    h_local: datetime,
) -> float | None:
    cfg = ctx.cfg
    fee_h = _hourly_fee(ctx.schedule, hourly.get("grid_fee") or {}, ts, h_local)
    if fee_h is None:
        return None
    needs_entity = (
        cfg.scenario_source == c.SCENARIO_SOURCE_EXTERNAL
        or cfg.scenario_template == c.SCENARIO_TEMPLATE_ENTITY
    )
    if needs_entity:
        raw_p = _hourly_bucket(hourly, "scenario_price", ts)
        if raw_p is None:
            return None
        p_h = raw_p * float(cfg.scenario_currency_factor) * float(ctx.vat) + float(ctx.surcharge)
    elif cfg.scenario_template == c.SCENARIO_TEMPLATE_FLAT:
        p_h = float(cfg.scenario_flat_price)
    else:
        raw_spot = _hourly_bucket(hourly, "spot_price", ts)
        if raw_spot is None:
            return None
        p_h = raw_spot * float(cfg.scenario_scale) + float(cfg.scenario_offset)
    return (p_h + fee_h) if math.isfinite(p_h) else None


def _collect_covered_hours(
    pre_hours_ts: list[int],
    ctx: BackfillContext,
    hourly: Mapping[str, Any],
    local_tz: Any,
    u_calm: float,
) -> list[tuple[float, float, float]]:
    act_map: Mapping[int, float] = hourly.get("actual_kwh") or {}
    tout_map: Mapping[int, float] = hourly.get("outdoor_temp") or {}
    covered: list[tuple[float, float, float]] = []
    for ts in pre_hours_ts:
        e_raw = act_map.get(ts)
        t_raw = tout_map.get(ts)
        if e_raw is None or t_raw is None:
            continue
        e_val, t_out = float(e_raw), float(t_raw)
        if not (math.isfinite(e_val) and math.isfinite(t_out)):
            continue
        h_local = datetime.fromtimestamp(ts, tz=timezone.utc).astimezone(local_tz)
        rate = _hourly_total_rate(ctx, hourly, ts, h_local)
        if rate is None:
            continue
        w_space = _thermostat_weight(ctx.opt_config, ctx.thermal_model, t_out, h_local, u_calm)
        covered.append((rate, e_val, w_space))
    return covered


def _thermostat_dhw_weights(ledger: MonthlyLedger, month: str, covered: list[tuple[float, float, float]]) -> list[float]:
    n_cov = float(len(covered))
    space_kwh = max(0.0, ledger.line(month, "space")["kwh"])
    dhw_kwh = max(0.0, ledger.line(month, "dhw")["kwh"])
    mean_w = sum(item[2] for item in covered) / n_cov
    if mean_w <= 0:
        return [1.0] * len(covered)
    w_dhw = mean_w * (dhw_kwh / space_kwh) if space_kwh > 0 else 0.0
    return [item[2] + w_dhw for item in covered]


def _apply_backfilled_totals(
    ledger: MonthlyLedger,
    m_start_utc: datetime,
    month: str,
    covered: list[tuple[float, float, float]],
    cov_hours: float,
    pre_totals: tuple[float, float, float],
    pre_covered: list[dict[str, float]],
) -> None:
    b_pre, a_pre, c_pre = pre_totals
    n_cov = float(len(covered))
    weights = _thermostat_dhw_weights(ledger, month, covered)
    e_mean = sum(max(0.0, item[1]) for item in covered) / n_cov
    w_mean = sum(weights) / n_cov
    scale_t = cov_hours / n_cov
    a_coeff = (a_pre / cov_hours / e_mean) * scale_t if (a_pre > 0 and e_mean > 0) else 0.0
    b_coeff = (b_pre / cov_hours / w_mean) * scale_t if (b_pre > 0 and w_mean > 0) else 0.0
    c_coeff = (c_pre / cov_hours / w_mean) * scale_t if (c_pre > 0 and w_mean > 0) else 0.0

    b_kwh = b_sek = a_kwh = a_sek = c_kwh = c_sek = 0.0
    for (total_rate, e_raw, _), w_val in zip(covered, weights):
        # N19 zero-energy guard: 0.0 instead of 0.0 / 0.0 NaN
        e_h = max(0.0, e_raw) * a_coeff
        b_h = w_val * b_coeff
        c_h = w_val * c_coeff
        b_kwh += b_h
        b_sek += b_h * total_rate
        a_kwh += e_h
        a_sek += e_h * total_rate
        c_kwh += c_h
        c_sek += c_h * total_rate

    # The hourly rates price the bought kWh; which hours PV covered is not
    # kept, so its share is spread evenly and keeps its export SEK.
    for name, kwh, sek, pre, cov in zip(
            (SCENARIO_BASELINE_LINE, SCENARIO_ACTUAL_LINE, SCENARIO_COMFORT_LINE),
            (b_kwh, a_kwh, c_kwh), (b_sek, a_sek, c_sek), pre_totals, pre_covered):
        if cov["kwh"] > 0 and pre > 0:
            sek = sek * max(0.0, 1.0 - cov["kwh"] / pre) + cov["sek"] * min(1.0, kwh / pre)
        if kwh > 0 or name != SCENARIO_COMFORT_LINE:
            ledger.add(m_start_utc, name, kwh=kwh, sek=sek)
    ledger.observe_meta_mean(m_start_utc, SCENARIO_HOURS_META, cov_hours)


def _pre_covered(ledger: MonthlyLedger, month: str, live_h: float) -> list[dict[str, float]]:
    """The covered memo of the baseline, actual and comfort lines, less what live booking holds."""
    out = []
    for saved, scenario in (("savings_baseline", SCENARIO_BASELINE_LINE), ("savings_actual", SCENARIO_ACTUAL_LINE),
                            (SAVINGS_COMFORT_LINE, SCENARIO_COMFORT_LINE)):
        held = ledger.line(month, saved + COVERED_SUFFIX)
        live = ledger.line(month, scenario + COVERED_SUFFIX) if live_h > 0 else {"kwh": 0.0, "sek": 0.0}
        out.append({key: max(0.0, held[key] - live[key]) if key == "kwh" else held[key] - live[key]
                    for key in ("kwh", "sek")})
    return out


def _pre_cutoff_context(
    ledger: MonthlyLedger, month: str, mdata: Mapping[str, Any], basis: int, open_m: str
) -> tuple[float, float, float, tuple[float, float, float]]:
    settled_total = _meta_sum(mdata, SETTLED_HOURS_META)
    same_open = _meta_int(ledger, month, SCENARIO_BASIS_META) == basis and month == open_m
    live_h = _meta_sum(mdata, SCENARIO_HOURS_META) if same_open else 0.0
    live_elig = _meta_sum(mdata, SCENARIO_ELIGIBLE_HOURS_META) if same_open else 0.0
    b_live = ledger.line(month, SCENARIO_BASELINE_LINE)["kwh"] if live_h > 0 else 0.0
    a_live = ledger.line(month, SCENARIO_ACTUAL_LINE)["kwh"] if live_h > 0 else 0.0
    c_live = ledger.line(month, SCENARIO_COMFORT_LINE)["kwh"] if live_h > 0 else 0.0
    pre_totals = (
        max(0.0, ledger.line(month, "savings_baseline")["kwh"] - b_live),
        max(0.0, ledger.line(month, "savings_actual")["kwh"] - a_live),
        max(0.0, ledger.line(month, SAVINGS_COMFORT_LINE)["kwh"] - c_live),
    )
    return settled_total, live_h, max(0.0, settled_total - max(live_h, live_elig)), pre_totals


def _backfill_single_month(
    ledger: MonthlyLedger,
    month: str,
    basis: int,
    open_m: str,
    cutoff_limit: datetime,
    ctx: BackfillContext,
    hourly: Mapping[str, Any],
    local_tz: Any,
    u_calm: float,
) -> None:
    mdata = ledger.months[month]
    m_start_utc, m_end_utc = month_bounds_utc(month, local_tz)
    cutoff_utc = min(m_end_utc, cutoff_limit)
    settled_total, live_hours, settled_pre, pre_totals = _pre_cutoff_context(ledger, month, mdata, basis, open_m)
    covered = _collect_covered_hours(_pre_cutoff_hours(m_start_utc, cutoff_utc), ctx, hourly, local_tz, u_calm)
    cov_hours = min(settled_pre, float(len(covered)))
    cov_ratio = min(1.0, (cov_hours + live_hours) / settled_total) if settled_total > 0 else 0.0

    prior_basis = _meta_int(ledger, month, SCENARIO_BASIS_META)
    if month != open_m and prior_basis is not None and prior_basis != basis and cov_ratio < MIN_SCENARIO_COVERAGE:
        _set_meta(ledger, m_start_utc, SCENARIO_BACKFILL_BASIS_META, float(basis))
        return
    live_ts = cutoff_utc.timestamp() if (month == open_m and ledger.meta_mean(month, SCENARIO_LIVE_START_META) is None) else None
    _stamp_month_basis(ledger, m_start_utc, month, basis, live_ts, clear=(month != open_m or prior_basis != basis))
    if month == open_m and settled_pre > 0:
        ledger.observe_meta_mean(m_start_utc, SCENARIO_ELIGIBLE_HOURS_META, settled_pre)
    if covered and cov_hours > 0:
        _apply_backfilled_totals(ledger, m_start_utc, month, covered, cov_hours, pre_totals,
                                 _pre_covered(ledger, month, live_hours))


def backfill_from_hourly(
    ledger: MonthlyLedger,
    ctx: BackfillContext,
    hourly: Mapping[str, Any],
    cutoffs: Mapping[str, datetime],
    utc_now: datetime,
) -> str:
    """Run Path B counterfactual backfill over pre-fetched hourly LTS buckets."""
    if not ctx.cfg.scenario_savings_enabled:
        return "ok"
    status = _hourly_entity_status(ctx.cfg, hourly, ctx.feed_currency)
    if status != "ok":
        return status
    basis = scenario_basis(ctx.cfg)
    local_tz = utc_now.tzinfo or timezone.utc
    u_calm = float(ctx.thermal_model.effective_heat_loss_coefficient(ctx.thermal_model.params.house_heat_loss_base))
    open_m = month_key(utc_now)

    for month in sorted(cutoffs):
        mdata = ledger.months.get(month)
        if not isinstance(mdata, dict) or "savings_baseline" not in (mdata.get("lines") or {}):
            continue
        if _meta_int(ledger, month, SCENARIO_BACKFILL_BASIS_META) == basis:
            continue
        _backfill_single_month(ledger, month, basis, open_m, cutoffs[month], ctx, hourly, local_tz, u_calm)
    return "ok"


def _month_coverage(ledger: MonthlyLedger, mdata: Mapping[str, Any], key: str, basis: int, open_m: str) -> tuple[float, bool]:
    settled_h = _meta_sum(mdata, SETTLED_HOURS_META)
    eligible_h = _meta_sum(mdata, SCENARIO_ELIGIBLE_HOURS_META)
    denom = eligible_h if eligible_h > 0 and key == open_m else settled_h
    scen_h = _meta_sum(mdata, SCENARIO_HOURS_META)
    stored_basis = _meta_int(ledger, key, SCENARIO_BASIS_META)
    other_basis = stored_basis is not None and stored_basis != basis
    cov = 0.0 if (other_basis or denom <= 0) else min(1.0, scen_h / denom)
    return cov, other_basis


def _merge_one_row(
    row: SavingsMonth,
    ledger: MonthlyLedger,
    basis: int,
    open_m: str,
    now: datetime,
    wood_configured: bool,
    hybrid_configured: bool,
) -> SavingsMonth:
    key = row["month"]
    mdata = ledger.months.get(key)
    if not isinstance(mdata, dict):
        return {**row}
    cov, other_basis = _month_coverage(ledger, mdata, key, basis, open_m)
    cov_round = round(cov, 4)

    if other_basis or cov < MIN_SCENARIO_COVERAGE or SCENARIO_BASELINE_LINE not in (mdata.get("lines") or {}):
        return {
            **row,
            "scenario_baseline_sek": None,
            "scenario_actual_sek": None,
            "scenario_savings_sek": None,
            "scenario_savings_pct": None,
            "scenario_coverage": cov_round,
            "scenario_estimated": False,
            "scenario_other_basis": bool(other_basis),
        }

    # D2 extrapolation: scale scenario electricity lines by 1.0 / cov while N11 keeps fuel_factor = factor
    scen_row = build_savings_row(
        ledger,
        key,
        now,
        wood_configured=wood_configured,
        hybrid_configured=hybrid_configured,
        baseline_name=SCENARIO_BASELINE_LINE,
        actual_name=SCENARIO_ACTUAL_LINE,
        comfort_name=SCENARIO_COMFORT_LINE,
        line_factor_scale=(1.0 / cov) if cov < 1.0 else 1.0,
    )
    if scen_row is None:
        return {**row}
    stated = scen_row["savings_sek"]
    scen_base = scen_row["baseline_sek"]
    return {
        **row,
        "scenario_baseline_sek": scen_base,
        "scenario_actual_sek": scen_row["actual_sek"],
        "scenario_savings_sek": stated,
        "scenario_savings_pct": savings_pct(scen_base, stated),
        "scenario_coverage": cov_round,
        "scenario_estimated": bool(row.get("estimated")) or cov < 1.0,
        "scenario_other_basis": False,
    }


def merge_scenario_rows(
    rows: list[SavingsMonth],
    ledger: MonthlyLedger,
    cfg: EntryConfig,
    now: datetime,
    *,
    wood_configured: bool = False,
    hybrid_configured: bool = False,
) -> list[SavingsMonth]:
    """Attach counterfactual scenario columns to primary ``SavingsMonth`` rows."""
    if not cfg.scenario_savings_enabled:
        return rows
    basis = scenario_basis(cfg)
    open_m = month_key(now)
    return [_merge_one_row(row, ledger, basis, open_m, now, wood_configured, hybrid_configured) for row in rows]


def maybe_book_interval(
    ledger: MonthlyLedger,
    when: datetime,
    cfg: EntryConfig,
    pending: Mapping[str, Any],
    energy_kwh: float,
    elapsed_hours: float,
    primary_settled: bool,
    *,
    clock: Any = None,
) -> None:
    """Book counterfactual scenario interval when primary settled and scenario savings is enabled."""
    if not primary_settled or not cfg.scenario_savings_enabled:
        return
    utc_now = clock() if clock is not None else datetime.now(timezone.utc)
    book_interval(
        ledger, when, cfg, pending, energy_kwh, elapsed_hours, primary_settled, utc_now=utc_now
    )
