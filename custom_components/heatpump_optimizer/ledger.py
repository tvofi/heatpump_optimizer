"""A month-keyed ledger of settled energy money (T1 infrastructure).

Nothing in the integration bucketed anything by calendar month before this:
the cost accumulators are lifetime totals, and the capacity tracker keeps
only the current month's peaks. Every bill is monthly, so the gap kept three
features unbuildable — the contract-type shadow settlement (#23), the grid
fee accounting (#1), and eventually the itemised monthly report (#40, T6).

The shape is deliberately dumb: per month, named lines each carrying kWh and
SEK, plus a small meta block for running month-level statistics (today: the
running mean of the spot price, which the månadsspot contract settles on).
T6 adds per-reason lines beside these; the schema does not change for that,
which is the point of naming lines with strings.

Kept free of Home Assistant imports so it can be unit-tested directly. The
coordinator owns the Store; this owns the arithmetic.
"""
from __future__ import annotations

import calendar
import logging
import math
from dataclasses import dataclass, field
from datetime import datetime, time, timedelta, timezone
from typing import Any, Callable, Mapping, NamedTuple, Sequence, cast

import numpy as np

from .const import HYBRID_SOURCE, finite_float
from .drift import utc_elapsed_seconds, utc_shift
from .payload import (
    LINE_BACKUP_HEATER,
    LINE_DHW_BOOSTER,
    RESISTIVE_LINES,
    ContractComparison,
    ElectricHeaterMonth,
    IDLE_REASONS,
    REASON_SCHEDULED,
    REASON_SOLAR_SURPLUS,
    REASON_UNTAGGED,
    SavingsMonth,
)
from .pump_signals import (
    HEATER_MILD_NOTICE_KEY,
    HEATER_SOURCE_BOTH,
    ElectricHeaterInterval,
)
from .plan_step import plan_step_start
from .pv import QuotedRow, covered_share, paid_price
from .wood_fuel import WOOD_SOURCE

_LOGGER = logging.getLogger(__name__)

#: Months kept before pruning. Two years covers a year-over-year comparison
#: with a margin, and keeps the store size bounded forever.
KEEP_MONTHS = 24

#: The lines a receipt's total adds up: what the month cost. Every other line
#: restates one of these. ``space`` and ``dhw`` split the spot energy by
#: circuit, the ``reason:`` lines partition it by why, and the two
#: ``savings_`` lines compare it with a thermostat. Adding any of them
#: counts the same money again (R9-UX-6).
BILLED_LINES = ("spot", "grid_fee", "capacity", *RESISTIVE_LINES, "wear")

#: The month's billed peak, kW, beside the capacity line it prices.
CAPACITY_PEAK_META = "capacity_peak_kw"

#: Hours of settlement the month has seen: the open month's coverage, which
#: its estimate scales by (#2255 item 2).
SETTLED_HOURS_META = "settled_hours"

#: The month's spot samples: one fold per priced settlement, beside the
#: coverage fold the same call makes.
SPOT_PRICE_META = "spot_price"

#: The kWh the plan's own model booked for the intervals the savings lines
#: settle. Beside ``savings_actual``, the metered kWh of the same intervals,
#: it calibrates the modelled thermostat to the meter (owner specification,
#: 2026-10-24): the baseline runs at the power levels the pump recorded.
SAVINGS_PLAN_LINE = "savings_plan"

#: Which reference a month's savings lines were booked against. Stamped on the
#: month's first booking; a month's totals cannot be rebooked, so a row whose
#: stamp is not ``REFERENCE_BASIS`` keeps its two columns and states no saving.
REFERENCE_BASIS_META = "reference_basis"

#: The reference in force: a heat-pump thermostat with no wood tank and no fire,
#: booked as simulated. Bump when the booked reference changes: 1 spread a
#: valved horizon by steady demand (released in v7.1.15), so its months are old.
#: 2 held a valve-limited two-zone house at level floors below the plant's
#: ceiling (released in v7.1.17), where pull request 3587 holds it at the valve top.
#: 3 held a single-zone valved house short of its setpoint, its curve missing the
#: slab in series (released in v10.0.0), which R11-VALVE-REFERENCE's curve reaches.
#: 4 held a two-zone house whose valve feeds the slab short of its setpoint, its
#: curve missing the slab in series and the gains (released in v10.1.0), which
#: R11-SEAM-two-zone-slab's curve reaches.
#: 5 opened a two-zone reference with its floors level, which no plant holds, and
#: priced a tank's stored heat at one COP (released in v10.1.5), where
#: R12-SEAM-solver-tank-credit opens it settled and prices the span.
#: 6 stepped the reference's air and slabs explicitly, where R12-ONE-ENGINE's step is exact.
REFERENCE_BASIS = 7

#: What ``migrate_ledger_v1`` stamps: every month a v1 store booked savings in predates it.
OLD_REFERENCE_BASIS = 0

#: The plan's stored-heat change over the settled intervals, kWh_th (its
#: ``sek`` stays 0). The row converts it once, at the month's mean steady COP
#: (``STEADY_COP_META``), and prices it once, at its own metered kWh price.
#: An interval's own COP or price would cancel the timing saving of a store
#: charged warm or cheap and drawn cold or dear (owner ruling, 2026-11-04).
SAVINGS_STORED_LINE = "savings_stored"

#: The steady COP of the settled intervals, folded per interval.
STEADY_COP_META = "steady_cop"

#: The plan step's readings a pending snapshot carries for the savings
#: settlement (``optimizer.get_current_action``), each named as
#: ``add_savings_settlement``'s keyword.
SETTLEMENT_KEYS = ("baseline_kw", "stored_kw_th", "comfort_kw", "steady_cop")

#: The steady thermostat at the comfort target less at the room the plan
#: delivered, priced per interval as the baseline is: the comfort shortfall
#: the row publishes beside its saving.
SAVINGS_COMFORT_LINE = "savings_comfort"

#: Below this many modelled kWh a month the plan commanded almost nothing:
#: a meter-over-model ratio over it measures the meter's own residue, not
#: the plan's power levels, so the thermostat stays at modelled power.
MIN_CALIBRATION_KWH = 1.0

#: The plan's and the meter's kWh on the intervals wood did not heat (the
#: pending snapshot's ``wood_heated`` False), booked on a wood house only: its
#: month calibrates from this pair, which no fire moves (R10-SAV-METER-FLOOR).
SAVINGS_WOOD_FREE_LINES = ("savings_plan_wood_free", "savings_actual_wood_free")

#: The plan's and the meter's kWh on intervals where an electric heater ran:
#: written only on heater-active intervals so non-heater months stay byte-identical.
SAVINGS_HEATER_LINES = ("savings_plan_heater", "savings_actual_heater")

#: Month meta keys for electric-heater running time (R13-BACKUP-HEATER).
HEATER_OBSERVED_HOURS_META = "heater_observed_hours"
HEATER_HOURS_PREFIX = "heater_hours:"
HEATER_UNMETERED_HOURS_META = "heater_unmetered_hours"
HEATER_MILD_HOURS_META = "heater_mild_hours"

#: A heat source's fuel against the saving (owner ruling, 2026-12-02): one
#: line per source, ``FUEL_LINE_PREFIX`` plus its name, its modelled heat kWh
#: priced at the source's cost in force. ``savings_months`` subtracts every
#: such line, unscaled by calibration, which corrects the pump's power only.
FUEL_LINE_PREFIX = "savings_fuel_"

#: Counterfactual scenario ledger lines skipped by receipts and monthly summaries (N4).
SCENARIO_LINE_PREFIX = "scenario_"

#: Stamped on a month whose first savings booking carried a wood house's
#: snapshot: its wood line covers the month. A wood house's month without it
#: or ``FUEL_ACCOUNT_META`` was booked before the fuel line existed and states
#: no saving.
FUEL_BASIS_META = "fuel_basis"
HYBRID_FUEL_BASIS_META = "hybrid_fuel_basis"

#: Stamped on every month's first savings booking: fuel is accounted from it
#: on, so a source added later needs no basis of its own.
FUEL_ACCOUNT_META = "fuel_account"

#: Memo, never billed: the metered kWh PV surplus covered, at the export price.
SURPLUS_LINE = "surplus_covered"

#: A savings or scenario line's PV-covered part (memo, never billed).
COVERED_SUFFIX = "_covered"

#: Per source, the settled hours it heated with no estimable fuel figure:
#: the source's name plus this suffix. A month holding any states no saving.
UNPRICED_META_SUFFIX = "_unpriced_hours"


def _has_hybrid_snapshot(pending: Mapping[str, Any]) -> bool:
    return pending.get("hybrid_basis") is True or HYBRID_SOURCE in (pending.get("fuel") or {})


def hybrid_month(month: Mapping[str, Any], hybrid_configured: bool = False) -> bool:
    """Whether ``month`` has a hybrid source configured or recorded."""
    meta = month.get("meta") or {}
    lines = month.get("lines") or {}
    return (
        hybrid_configured
        or HYBRID_FUEL_BASIS_META in meta
        or (FUEL_LINE_PREFIX + HYBRID_SOURCE) in lines
        or (HYBRID_SOURCE + UNPRICED_META_SUFFIX) in meta
    )


def _fuel_lines_sek(month: Mapping[str, Any], factor: float) -> dict[str, float]:
    """Per-source SEK from a month's ``FUEL_LINE_PREFIX`` lines, scaled by ``factor``."""
    lines = month.get("lines") or {}
    return {
        name.removeprefix(FUEL_LINE_PREFIX): float(entry.get("sek", 0.0)) * factor
        for name in sorted(lines)
        if name.startswith(FUEL_LINE_PREFIX) and isinstance(entry := lines[name], dict)
    }

#: Booked reference kWh over metered kWh below which a row states no saving.
#: A thermostat that used under half the pump's metered energy over a month of
#: the same weather is a collapsed reference, not a saving. The reference holds
#: no wood term and wood only lowers the meter, so wood cannot trip it. A
#: low-side check only: a ratio above it validates nothing (triage P387).
METER_FLOOR = 0.5

#: The metered energy lines, at the spot price, PV-covered kWh at the export
#: price; contracts settle on them less ``SURPLUS_LINE``. The resistive lines
#: are spot energy carved out of ``spot``
#: (#11), one per source (#2729).
ENERGY_LINES = ("spot", *RESISTIVE_LINES)


def month_key(when: datetime) -> str:
    return when.strftime("%Y-%m")


class Piece(NamedTuple):
    """One stretch at one price row: ``None`` is unknown, or no PV series."""

    hours: float
    spot: float | None
    fee: float | None
    scenario_price: float | None
    surplus: float | None


#: (hours, price per kWh, PV surplus kW) stretches a draw is priced over.
Triples = tuple[tuple[float, float, "float | None"], ...]


class SettledPart(NamedTuple):
    """The stretch of a settled interval one month books; ``None`` is unknown."""

    when: datetime
    hours: float
    spot: float | None
    fee: float | None
    scenario_price: float | None
    pieces: tuple[Piece, ...]

    def priced(self, *, scenario: bool = False, fee: bool = True) -> Triples:
        """The spot or scenario price (plus the fee) over the pieces, for ``drawn``.

        NaN where unknown.
        """
        def of(at: Piece) -> float:
            price = at.scenario_price if scenario else at.spot
            added = at.fee if fee else 0.0
            if price is None or added is None:
                return float("nan")
            return float(price + added) if fee else float(price)

        return tuple((p.hours, of(p), p.surplus) for p in self.pieces)


class SettleTerms(NamedTuple):
    """How a savings interval is priced beyond its one spot, and what heated it."""

    #: PV-surplus stretches the lines are priced over, instead of the spot.
    pieces: Triples | None = None
    export_price: float | None = None
    #: Wood did not heat it: the ``SAVINGS_WOOD_FREE_LINES`` pair books too.
    wood_free: bool = False
    #: An electric heater ran during the interval: books ``SAVINGS_HEATER_LINES`` and skips wood-free.
    heater_active: bool = False


class Metered(NamedTuple):
    """The whole settled interval's metered energy, before it is cut into parts."""

    energy_kwh: float
    dhw_kwh: float
    #: Hot water's share of the draw, before a combi store's recount by use.
    dhw_share: float
    #: The resistive carve-out's line and kWh, ``("", 0.0)`` with none.
    resistive: tuple[str, float]
    draw_kw: float


def drawn(triples: Triples, export_price: float | None, draw_kw: float) -> tuple[float, float | None]:
    """(paid price per kWh, covered share) of a constant draw over ``triples``.

    Each stretch is priced at its own surplus: ``min(draw, surplus)`` is not
    linear. The share is ``None`` where no stretch has a surplus.
    """
    hours = [h for h, _, _ in triples]
    paid = [paid_price(price, export_price, draw_kw, surplus) for _, price, surplus in triples]
    share = None if all(s is None for _, _, s in triples) else _mean_of(
        [covered_share(draw_kw, s) for _, _, s in triples], hours)
    return cast(float, _mean_of(paid, hours)), share


class PriceReads(NamedTuple):
    """The caller's price sources; each answers ``None`` for what it does not know."""

    #: Published spots covering a leading run of the starts given.
    spots: Callable[[list[datetime]], list[float]]
    fee: Callable[[datetime, datetime], float | None]
    scenario: Callable[[float | None, datetime], float | None]


#: (start, spot, fee, scenario price, PV surplus kW); each holds until the next.
PriceRow = tuple[datetime, "float | None", "float | None", "float | None", "float | None"]


def price_steps(now: datetime, reads: PriceReads) -> list[QuotedRow]:
    """``PriceRow`` less the surplus, at ``now`` and each quarter edge two hours ahead."""
    quarter = timedelta(minutes=15)
    edge = plan_step_start(now)
    starts = [now, *(utc_shift(edge, quarter * n) for n in range(1, 10))]
    known: list[float | None] = [*reads.spots(starts[:-1])]
    known += [None] * (len(starts) - 1 - len(known))
    return [(start, spot, reads.fee(start, end), reads.scenario(spot, start))
            for start, end, spot in zip(starts, starts[1:], known)]


def _refilled(row: PriceRow, reads: PriceReads) -> PriceRow:
    """``row`` with a price unpublished at capture looked up once more."""
    start, spot, fee, scenario, surplus = row
    if spot is None and (known := reads.spots([start])):
        return start, known[0], fee, reads.scenario(known[0], start), surplus
    return row


def _mean_of(values: Sequence[float | None], hours: Sequence[float]) -> float | None:
    """The hours-weighted mean, ``None`` where the values are unknown."""
    if values[0] is None:
        return None
    return sum(cast(float, v) * h for v, h in zip(values, hours)) / sum(hours)


def _part_of(found: Sequence[tuple[datetime, Piece]]) -> SettledPart:
    """One part from ``(start, piece)`` pairs."""
    pieces = tuple(piece for _, piece in found)
    hours = [p.hours for p in pieces]
    spot, fee, scenario = (_mean_of([p[i] for p in pieces], hours) for i in (1, 2, 3))
    return SettledPart(found[0][0], sum(hours), spot, fee, scenario, pieces)


def _rows_of(pending: Mapping[str, Any], reads: PriceReads | None) -> list[PriceRow]:
    """The snapshot's price rows, or its scalars as the one row."""
    if held := pending.get("price_steps"):
        return [_refilled(row, reads) if reads else row for row in held]
    return [(pending["when"], pending.get("spot_price"),
             pending.get("grid_fee", 0.0), pending.get("scenario_price"),
             pending.get("pv_surplus_kw"))]


def interval_parts(
    pending: Mapping[str, Any], elapsed_hours: float, reads: PriceReads | None = None,
) -> list[SettledPart]:
    """``[when, when + elapsed)`` cut at price rows and the local month start.

    Rows are ``pending["price_steps"]``, each holding until the next; without
    them the snapshot's scalars are the one row (an absent ``grid_fee`` is 0).
    Pieces fold per month and per set of unknowns into hours-weighted means.
    Draw is taken constant over the interval, so energy times the mean IS the
    piecewise sum.
    """
    start: datetime = pending["when"]
    rows = _rows_of(pending, reads)
    total = elapsed_hours * 3600.0
    # A date walk: adding to the aware stamp itself would be wall-clock arithmetic.
    following = datetime.combine((start.date().replace(day=1) + timedelta(days=32)).replace(day=1), time(), start.tzinfo)
    offsets = [utc_elapsed_seconds(row[0], start) for row in rows]
    cuts = sorted({0.0, total} | {x for x in (*offsets, utc_elapsed_seconds(following, start)) if 0.0 < x < total})
    groups: dict[tuple[Any, ...], list[tuple[datetime, Piece]]] = {}
    for lo, hi in zip(cuts, cuts[1:] or cuts):
        row = next((r for r, x in zip(reversed(rows), reversed(offsets)) if x <= lo), rows[0])
        when = utc_shift(start, timedelta(seconds=lo))
        values = [finite_float(v) for v in row[1:]]
        key = (month_key(when), *(v is None for v in values[:3]))
        groups.setdefault(key, []).append((when, Piece((hi - lo) / 3600.0, *values)))
    return [_part_of(pieces) for pieces in groups.values()]


def snapshot_price(pending: Mapping[str, Any], price: float | None, pieces_key: str) -> tuple[float, Triples]:
    """``price`` plus the snapshot's fee, and the stretches it is booked over: ``pieces_key``'s, else one.

    An absent ``"grid_fee"`` key is no fee. One that cannot be read, like a
    price that cannot, is NaN, which books nothing (#4487).
    """
    unknown = float("nan")
    total = finite_float(price, unknown) + finite_float(pending.get("grid_fee", 0.0), unknown)
    return total, pending.get(pieces_key) or ((1.0, total, pending.get("pv_surplus_kw")),)


def interval_paid_price(
    pending: Mapping[str, Any], parts: Sequence[SettledPart], draw_kw: float,
) -> float | None:
    """The interval's hours-weighted paid price at ``draw_kw``; ``None`` if any part is unpriced."""
    prices = []
    for part in parts:
        if part.spot is None or part.fee is None:
            return None
        prices.append(drawn(part.priced(), pending.get("pv_export_price"), draw_kw)[0])
    return _mean_of(prices, [part.hours for part in parts])


def interval_cost(
    pending: Mapping[str, Any], parts: Sequence[SettledPart], draw_kw: float | None, hours: float,
) -> float | None:
    """What ``draw_kw`` over the interval's ``hours`` cost; ``None`` with no draw read or no price paid."""
    if draw_kw is None or (price := interval_paid_price(pending, parts, draw_kw)) is None:
        return None
    return draw_kw * hours * price


def pro_rata_factor(now: datetime) -> float:
    """Calendar days in this month over max(1, day-of-month)."""
    days = calendar.monthrange(now.year, now.month)[1]
    return days / max(1, now.day)


#: Hours an open month must have settled (or, without a coverage, have run)
#: before it is scaled to the whole month. Below it one quarter-hour stood
#: for the month: x2688 in February (D8-s1-02), a swing of the whole
#: saving per cycle. A day is the shortest span holding a full price cycle.
MIN_COVERAGE_HOURS = 24.0


def _month_start(now: datetime) -> datetime:
    return now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)


def _real_hours(start: datetime, end: datetime) -> float:
    """Elapsed hours from ``start`` to ``end``: UTC-converted when aware, so a
    DST day counts its 23 or 25 hours (two datetimes sharing one ``tzinfo``
    subtract as wall clock)."""
    if start.tzinfo is not None:
        start, end = start.astimezone(timezone.utc), end.astimezone(timezone.utc)
    return (end - start).total_seconds() / 3600.0


def month_hours(now: datetime) -> float:
    """Real hours in ``now``'s calendar month in ``now``'s zone (743 for a
    spring-forward March, 745 for a fall-back October; a naive ``now`` reads
    days x 24)."""
    start = _month_start(now)
    following = (start + timedelta(days=32)).replace(day=1)
    return _real_hours(start, following)


def coverage_factor(meta: Mapping[str, Any], now: datetime) -> float | None:
    """Open-month scale from the month's ``meta``: its hours over the hours it
    settled, or ``None`` below ``MIN_COVERAGE_HOURS`` (no estimate yet).

    The coverage is the month's only when it began with the month's
    first settlement: the call folding it folds a spot sample at most
    once, so a complete coverage has at least as many folds. A month
    booked before the coverage meta existed (an upgrade mid-month) has
    fewer, and its hours describe the upgrade's tail, not the lines it
    would scale (#2255's coverage under v7.0.1: months of bookings over
    minutes of hours). That month, like one with no coverage, falls back
    to the calendar-day ratio, under the same floor on the hours the month
    has run. Every estimated figure takes this one factor. A meta entry
    that is not a dict, or one whose ``sum`` or ``count`` is missing or not
    a finite number, reads as no coverage.
    """
    entry, spot = meta.get(SETTLED_HOURS_META), meta.get(SPOT_PRICE_META)
    settled = finite_float(entry.get("sum"), 0.0) if isinstance(entry, dict) else 0.0
    folds = int(finite_float(entry.get("count"), 0.0)) if isinstance(entry, dict) else 0
    spot_folds = int(finite_float(spot.get("count"), 0.0)) if isinstance(spot, dict) else 0
    if settled > 0 and folds >= spot_folds:
        return None if settled < MIN_COVERAGE_HOURS else max(1.0, month_hours(now) / settled)
    if _real_hours(_month_start(now), now) < MIN_COVERAGE_HOURS:
        return None
    return pro_rata_factor(now)


def savings_pct(baseline_sek: float, savings_sek: float | None) -> float | None:
    """The saving over the baseline, in percent; None when the baseline is ~0
    or the row states no saving (``savings_sek`` None).

    The plan's figure and the settled rows' both. Unclipped: the amounts are
    published beside it, so -100 beside a saving six times its baseline states
    what they refute. A near-zero baseline omits the figure instead.
    """
    if savings_sek is None or baseline_sek <= 0.01:
        return None
    return savings_sek / baseline_sek * 100.0


def applied_calibration(
    measured: float | None,
    wood_free: float | None,
    wood_configured: bool,
    *,
    heater_free: float | None = None,
    heater_ran: bool = False,
) -> tuple[float | None, str | None]:
    """A row's applied calibration and its basis, from ``meter_calibration``'s two reads.

    With no wood, the month's meter (``"meter"``). With wood, the intervals wood
    did not heat (``"wood_free"``), so a model that reads the meter high is
    corrected down and one that reads it low up. Where those booked under
    ``MIN_CALIBRATION_KWH`` of plan (``wood_free`` None), the month's meter,
    only ever raising the thermostat (``"wood_floor"``). On wood-heated
    intervals the meter reads the pump's power error less the pump energy an
    unforeseen fire displaced. A ratio under 1 is then a lower bound, and the
    floor is never further from the error than the uncalibrated 1.0. Scaling
    down by it would charge that wood twice: as a lower reference, and again
    as the fuel line (``FUEL_LINE_PREFIX``).

    When an electric heater ran in the month, the meter reads the pump plus
    resistive heat: calibrate from heater-free intervals (``"heater_free"``),
    else cap at ``min(1.0, measured)`` (``"heater_cap"``). With wood too and
    no clean sample, leave the thermostat unscaled (``"wood_heater_unclear"``).
    """
    if measured is None:
        return None, None
    if heater_ran:
        if wood_configured:
            return (wood_free, "wood_free") if wood_free is not None else (1.0, "wood_heater_unclear")
        return (heater_free, "heater_free") if heater_free is not None else (min(1.0, measured), "heater_cap")
    if not wood_configured:
        return measured, "meter"
    if wood_free is not None:
        return wood_free, "wood_free"
    return max(1.0, measured), "wood_floor"


def wood_month(month: Mapping[str, Any], wood_configured: bool) -> bool:
    """Whether a month's row reads as wood's: wood is configured, or its record
    holds what only a wood house's snapshot books. That is its fuel basis, a
    wood-free pair, a wood fuel line or wood's unpriced hours. Removing wood
    later leaves the row as booked."""
    lines, meta = month.get("lines") or {}, month.get("meta") or {}
    return (wood_configured or FUEL_BASIS_META in meta or SAVINGS_WOOD_FREE_LINES[0] in lines
            or FUEL_LINE_PREFIX + WOOD_SOURCE in lines or WOOD_SOURCE + UNPRICED_META_SUFFIX in meta)


def below_meter_floor(booked_kwh: float, metered_kwh: float) -> bool:
    """Whether a row's booked reference kWh is under ``METER_FLOOR`` of its
    metered kWh, over at least ``MIN_CALIBRATION_KWH`` metered."""
    return metered_kwh >= MIN_CALIBRATION_KWH and booked_kwh < METER_FLOOR * metered_kwh


def migrate_ledger_v1(stored: dict[str, Any]) -> dict[str, Any]:
    """A v1 ledger document at v2: every month it booked savings in is on the old basis.

    A month with no ``savings_baseline`` line booked against no reference, so it
    stays unstamped and its first savings booking stamps the reference then in
    force. Only a meta entry is added; no line, so no total, is rewritten.
    """
    ledger = stored.get("ledger")
    months = ledger.get("months") if isinstance(ledger, dict) else None
    for month in months.values() if isinstance(months, dict) else ():
        meta = month.get("meta") if isinstance(month, dict) else None
        lines = month.get("lines") if isinstance(month, dict) else None
        if isinstance(meta, dict) and isinstance(lines, dict) and "savings_baseline" in lines:
            meta.setdefault(REFERENCE_BASIS_META, {"sum": float(OLD_REFERENCE_BASIS), "count": 1})
    return stored


def _leaf(raw: Any) -> float:
    """One persisted amount as a finite float; raises on anything else."""
    if isinstance(raw, bool):
        raise TypeError("a bool is not an amount")
    value = float(raw)
    if not math.isfinite(value):
        raise ValueError("non-finite amount")
    return value


def _amount(entry: Mapping[str, Any]) -> dict[str, float] | None:
    """One billed line (its kWh with its SEK), or None when either is unreadable."""
    try:
        return {"kwh": _leaf(entry["kwh"]), "sek": _leaf(entry["sek"])}
    except (TypeError, ValueError, KeyError, IndexError, OverflowError):
        return None


def _mean(entry: Mapping[str, Any]) -> dict[str, Any] | None:
    """One meta mean (its sum with its count), or None when either is unreadable."""
    try:
        mean = {"sum": _leaf(entry["sum"]), "count": int(_leaf(entry["count"]))}
    except (TypeError, ValueError, KeyError, IndexError, OverflowError):
        return None
    return mean if mean["count"] >= 1 else None  # the first fold writes 1


def _clean_month(value: Any) -> tuple[dict[str, Any] | None, int]:
    """One persisted month with every leaf a finite number, and how many of its
    entries were dropped; None when it is no month at all.

    Structure alone let a hand-edited ``"12,5"`` load, and every refresh then
    raised in ``line()`` (#1518). A line or a meta mean with a bad leaf is
    dropped alone: each is its own record, and the month's others stand.
    """
    if not isinstance(value, dict):
        return None, 0
    lines, meta = value.get("lines", {}), value.get("meta", {})
    if not isinstance(lines, dict) or not isinstance(meta, dict):
        return None, 0
    kept_lines = {str(name): entry for name, raw in lines.items() if (entry := _amount(raw)) is not None}
    kept_meta = {str(name): entry for name, raw in meta.items() if (entry := _mean(raw)) is not None}
    dropped = len(lines) + len(meta) - len(kept_lines) - len(kept_meta)
    return {"lines": kept_lines, "meta": kept_meta}, dropped


@dataclass
class MonthlyLedger:
    """``months[month]["lines"][name] = {"kwh": …, "sek": …}`` plus meta."""

    months: dict[str, dict[str, Any]] = field(default_factory=dict)

    def _month(self, key: str) -> dict[str, Any]:
        month = self.months.get(key)
        if month is None:
            month = self.months[key] = {"lines": {}, "meta": {}}
            self._prune()
        return month

    def _prune(self) -> None:
        for key in sorted(self.months)[: max(0, len(self.months) - KEEP_MONTHS)]:
            del self.months[key]

    # -- writing ------------------------------------------------------------

    def _entry(self, when: datetime, section: str, name: str, zero: dict[str, Any]) -> dict[str, Any]:
        """The running entry ``name`` of one section of ``when``'s month, started at ``zero``."""
        return cast(dict[str, Any], self._month(month_key(when))[section].setdefault(name, zero))

    def add(self, when: datetime, line: str, *, kwh: float, sek: float) -> None:
        """Accumulate one settled amount onto a named line."""
        if not (np.isfinite(kwh) and np.isfinite(sek)):
            return
        entry = self._entry(when, "lines", line, {"kwh": 0.0, "sek": 0.0})
        entry["kwh"] = float(entry["kwh"]) + float(kwh)
        entry["sek"] = float(entry["sek"]) + float(sek)

    def observe_meta_mean(self, when: datetime, name: str, value: float) -> None:
        """Fold one sample into a running month-level mean (sum and count)."""
        if not np.isfinite(value):
            return
        entry = self._entry(when, "meta", name, {"sum": 0.0, "count": 0})
        entry["sum"] = float(entry["sum"]) + float(value)
        entry["count"] = int(entry["count"]) + 1

    def book_capacity(self, month: str, peak_kw: float, price_per_kw: float) -> None:
        """Restate ``month``'s capacity charge from the peaks billed so far.

        Set, not added: the billed peak is a running figure the peak tracker
        restates, so the line follows it, and it keeps the last statement
        made before the tracker wipes the month's peaks at month change. The
        line is money, not energy (kWh 0), like the wear line.
        """
        if not month or not (math.isfinite(peak_kw) and math.isfinite(price_per_kw)):
            return
        data = self._month(month)
        data["lines"]["capacity"] = {"kwh": 0.0, "sek": float(peak_kw) * float(price_per_kw)}
        data["meta"][CAPACITY_PEAK_META] = {"sum": float(peak_kw), "count": 1}

    def observe_spot_and_settle_savings(
        self,
        when: datetime,
        spot: float,
        pending: Mapping[str, Any],
        actual_kwh: float,
        dt: float, *, heater: ElectricHeaterInterval | None = None,
    ) -> bool:
        """Sample spot for the month mean, then book savings from a settled
        interval's pending snapshot if it carries a baseline.

        The interval's hours fold into the month's coverage first, priced or
        not: the open month's estimate scales by how much of the month was
        settled, not by the calendar day (#2255 item 2). Both savings sides
        are priced at spot plus the interval's per-kWh grid fee, PV-covered
        kWh at the export price. A thermostat
        that drew other kWh would have paid the fee on those, and the bill the
        row is set against carries the fee line (#2255 item 5). An
        interval whose fee cannot be read is not settled (``snapshot_price``).
        """
        if dt > 0:
            self.observe_meta_mean(when, SETTLED_HOURS_META, dt)
        if heater is not None and dt > 0:
            record_heater_interval(self, when, heater, dt)
        self.observe_meta_mean(when, SPOT_PRICE_META, spot)
        price, over = snapshot_price(pending, spot, "paid_pieces")
        first = "savings_baseline" not in self.months.get(month_key(when), {}).get("lines", {})
        terms = SettleTerms(over, pending.get("pv_export_price"), pending.get("wood_heated") is False, bool(heater and heater.active))
        settled = self.add_savings_settlement(
            when, actual_kwh=actual_kwh, spot=price, dt=dt,
            planned_kw=pending.get("power"), terms=terms,
            **{key: pending.get(key) for key in SETTLEMENT_KEYS},
        )
        if settled:
            self._book_fuel(when, pending.get("fuel") or {}, dt)
            if first:
                self._entry(when, "meta", FUEL_ACCOUNT_META, {"sum": 1.0, "count": 1})
            if first and pending.get("wood_heated") is not None:
                self._entry(when, "meta", FUEL_BASIS_META, {"sum": 1.0, "count": 1})
            if first and _has_hybrid_snapshot(pending):
                self._entry(when, "meta", HYBRID_FUEL_BASIS_META, {"sum": 1.0, "count": 1})
        return settled

    def add_savings_settlement(
        self,
        when: datetime,
        *,
        baseline_kw: float | None,
        actual_kwh: float,
        spot: float,
        dt: float,
        planned_kw: float | None = None,
        stored_kw_th: float | None = None,
        comfort_kw: float | None = None,
        steady_cop: float | None = None,
        terms: SettleTerms = SettleTerms(),
    ) -> bool:
        """Book the savings lines, or none.

        ``baseline_kw is None`` means no plan covered the interval — skip.
        A finite 0.0 kW is a real thermostat-off step and must book.
        ``actual_kwh`` is already energy (spot + the resistive lines), not kW.
        ``planned_kw``, the plan's modelled draw, books the plan line; a
        month whose savings lines began without it never gains one, which
        would calibrate a share of its thermostat only. The plan step's
        ``stored_kw_th`` (with its ``steady_cop``) and ``comfort_kw`` book theirs.
        ``terms.wood_free`` also books the ``SAVINGS_WOOD_FREE_LINES`` pair.
        Each line is priced at its own draw over ``terms.pieces`` (else
        ``spot``), comfort at the baseline's. The PV-covered part of the
        baseline, actual and comfort lines is also on its ``COVERED_SUFFIX``
        memo, which the scenario backfill prices apart. Whether it booked:
        the interval's fuel (``_book_fuel``) books only where it did.
        """
        if baseline_kw is None or not all(np.isfinite(v) for v in (baseline_kw, actual_kwh, spot, dt)):
            return False
        lines = self._month(month_key(when))["lines"]
        calibrated = SAVINGS_PLAN_LINE in lines or "savings_baseline" not in lines
        if "savings_baseline" not in lines:
            self._entry(when, "meta", REFERENCE_BASIS_META, {"sum": float(REFERENCE_BASIS), "count": 1})

        over, export_price = terms.pieces or ((1.0, float(spot), None),), terms.export_price
        base = drawn(over, export_price, float(baseline_kw))
        actual = drawn(over, export_price, float(actual_kwh) / max(float(dt), 1e-9))
        book_priced(self, when, "savings_baseline", float(baseline_kw) * float(dt), base, export_price)
        book_priced(self, when, "savings_actual", float(actual_kwh), actual, export_price)
        if calibrated and planned_kw is not None and np.isfinite(planned_kw):
            plan = drawn(over, export_price, float(planned_kw))[0]
            _book_calibration_lines(self, when, terms, float(planned_kw) * float(dt), plan, float(actual_kwh), actual[0])
        if stored_kw_th is not None and steady_cop is not None and np.isfinite(steady_cop):
            self.add(when, SAVINGS_STORED_LINE, kwh=float(stored_kw_th) * float(dt), sek=0.0)
            self.observe_meta_mean(when, STEADY_COP_META, max(float(steady_cop), 1e-3))
        if comfort_kw is not None:
            book_priced(self, when, SAVINGS_COMFORT_LINE, comfort_kw * dt, base, export_price)
        return True

    def _book_fuel(self, when: datetime, fuel: Mapping[str, Any], dt: float) -> None:
        """Per source, [modelled heat kW, cost per kWh]: its ``FUEL_LINE_PREFIX``
        line priced at that cost, or, either missing, the interval's unpriced hours."""
        for source, (kw_th, cost) in fuel.items():
            if finite_float(kw_th) is not None and finite_float(cost) is not None:
                self.add(when, FUEL_LINE_PREFIX + source, kwh=kw_th * dt, sek=kw_th * dt * cost)
            else:
                self.observe_meta_mean(when, source + UNPRICED_META_SUFFIX, dt)

    # -- reading ------------------------------------------------------------

    def line(self, month: str, name: str) -> dict[str, float]:
        """One line's totals, zeros when nothing was booked."""
        entry = self.months.get(month, {}).get("lines", {}).get(name)
        if not isinstance(entry, dict):
            return {"kwh": 0.0, "sek": 0.0}
        return {"kwh": float(entry.get("kwh", 0.0)), "sek": float(entry.get("sek", 0.0))}

    def meta_mean(self, month: str, name: str) -> float | None:
        entry = self.months.get(month, {}).get("meta", {}).get(name)
        if not isinstance(entry, dict) or not entry.get("count"):
            return None
        return float(entry["sum"]) / int(entry["count"])

    def recent_kwh_price(self, now: datetime) -> float | None:
        """What a consumed kWh has cost lately: the time-mean spot price over
        this month and the one before, plus the grid fee their kWh paid.

        A monthly figure priced at it moves with the month's price level, not
        with the hour it is read (#2257 item 6). Once a whole month has
        settled the level never holds less than one month: the previous
        month carries it the day a new one opens. None before any priced
        interval has settled.
        """
        keys = (month_key(now), month_key(now.replace(day=1) - timedelta(days=1)))
        total, count = 0.0, 0
        for key in keys:
            entry = self.months.get(key, {}).get("meta", {}).get(SPOT_PRICE_META)
            if isinstance(entry, dict) and entry.get("count"):
                total += float(entry["sum"])
                count += int(entry["count"])
        if not count:
            return None
        fees = [self.line(key, "grid_fee") for key in keys]
        fee_kwh = sum(f["kwh"] for f in fees)
        fee = sum(f["sek"] for f in fees) / fee_kwh if fee_kwh > 0 else 0.0
        return total / count + fee

    def month_summary(self, month: str) -> dict[str, dict[str, float]]:
        """Every line of one month, rounded for publication."""
        data = self.months.get(month)
        if not isinstance(data, dict):
            return {}
        lines = data.get("lines")
        if not isinstance(lines, dict):
            return {}
        return {
            name: {
                "kwh": round(float(entry.get("kwh", 0.0)), 3),
                "sek": round(float(entry.get("sek", 0.0)), 2),
            }
            for name, entry in lines.items()
            if isinstance(entry, dict) and not name.startswith(SCENARIO_LINE_PREFIX)
        }

    def metered_energy(self, month: str) -> dict[str, float]:
        """The month's bought kWh and their spot cost: ``ENERGY_LINES`` summed,
        less ``SURPLUS_LINE``, which costs the same under every contract.

        The one figure every contract settles on; the contract comparison
        reads it rather than folding the resistive lines back in itself.
        """
        parts = [self.line(month, name) for name in ENERGY_LINES]
        covered = self.line(month, SURPLUS_LINE)
        kwh = sum(part["kwh"] for part in parts) - covered["kwh"]
        if kwh < 1e-6:  # all covered: two accumulated sums leave a residue
            return {"kwh": 0.0, "sek": 0.0}
        return {"kwh": kwh, "sek": sum(part["sek"] for part in parts) - covered["sek"]}

    def meter_calibration(self, month: str, *, wood_free: bool = False) -> float | None:
        """Metered kWh over the plan's modelled kWh, on the same intervals.

        The factor that puts the modelled thermostat at the power levels the
        pump recorded (owner specification, 2026-10-24); ``wood_free``, on the
        ``SAVINGS_WOOD_FREE_LINES``. ``None`` where the plan booked under
        ``MIN_CALIBRATION_KWH``, or nothing (a month older than its line).
        """
        plan_line, actual_line = SAVINGS_WOOD_FREE_LINES if wood_free else (SAVINGS_PLAN_LINE, "savings_actual")
        plan_kwh = self.line(month, plan_line)["kwh"]  # 0.0 where never booked
        if plan_kwh < MIN_CALIBRATION_KWH:
            return None
        return self.line(month, actual_line)["kwh"] / plan_kwh

    def savings_months(
        self, now: datetime, *, wood_configured: bool = False, hybrid_configured: bool = False, heater_configured: bool = False,
    ) -> list[SavingsMonth]:
        """Published rows: months that booked savings_baseline, oldest first."""
        rows: list[SavingsMonth] = []
        for key in sorted(self.months):
            month = self.months[key]
            lines = month.get("lines") or {}
            if "savings_baseline" not in lines:
                continue
            row = build_savings_row(self, key, now, wood_configured=wood_configured, hybrid_configured=hybrid_configured, heater_configured=heater_configured)
            if row is not None:
                rows.append(row)
        return rows

    def _fuel_columns(self, key: str, factor: float, wood: bool, hybrid: bool = False
                      ) -> tuple[float, bool, SavingsMonth]:
        """A row's fuel SEK, unpriced status, and ``fuel_sek``/wood/hybrid labels."""
        month = self.months[key]
        fuel = _fuel_lines_sek(month, factor)
        meta = month.get("meta") or {}
        unaccounted = FUEL_ACCOUNT_META not in meta
        unpriced = any(name.endswith(UNPRICED_META_SUFFIX) for name in meta) or (
            unaccounted and wood and FUEL_BASIS_META not in meta) or (
            unaccounted and hybrid and HYBRID_FUEL_BASIS_META not in meta)
        extra: SavingsMonth = {"fuel_sek": {s: round(sek, 2) for s, sek in fuel.items()}} if fuel else {}
        if wood:
            extra["saving_wood_cost"] = "not_counted" if unpriced else "estimated"
        if hybrid:
            extra["saving_hybrid_cost"] = "not_counted" if unpriced else "estimated"
        return sum(fuel.values()), unpriced, extra

    # -- persistence --------------------------------------------------------

    def as_dict(self) -> dict[str, Any]:
        return {"months": self.months}

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> "MonthlyLedger":
        ledger = cls()
        if not isinstance(data, dict):
            return ledger
        months = data.get("months")
        if isinstance(months, dict):
            clean: dict[str, dict[str, Any]] = {}
            dropped = 0
            for key, value in months.items():
                month, lost = _clean_month(value)
                if month is not None:
                    clean[str(key)] = month
                dropped += 1 if month is None else lost
            if dropped:
                _LOGGER.warning("Quarantined %d malformed ledger month(s) or entries on load; "
                                "the rest of the ledger was kept", dropped)
            ledger.months = clean
            ledger._prune()
        return ledger


def book_priced(
    ledger: MonthlyLedger,
    when: datetime,
    line: str,
    kwh: float,
    at: tuple[float, float | None],
    export_price: float | None,
) -> None:
    """``line`` at ``drawn``'s price, and its PV-covered kWh at export on its memo."""
    ledger.add(when, line, kwh=kwh, sek=kwh * at[0])
    if at[1]:
        ledger.add(when, line + COVERED_SUFFIX, kwh=kwh * at[1], sek=kwh * at[1] * cast(float, export_price))


def book_metered(
    ledger: MonthlyLedger,
    part: SettledPart,
    metered: Metered,
    fraction: float,
    pending: Mapping[str, Any],
) -> dict[str, float]:
    """One part's ``fraction`` of the metered kWh on their lines; its energy costs, ``{}`` if unpriced.

    The spot line excludes the resistive carve-out, so the spot, resistive and
    grid-fee lines sum to the total cost. PV-covered kWh pay the export price
    and no fee. ``pending`` carries the export price and the plan's reasons.
    """
    when, export_price = part.when, pending.get("pv_export_price")
    dhw_kwh = metered.dhw_kwh * fraction
    space_kwh = (metered.energy_kwh - metered.dhw_kwh) * fraction
    resistive_line, resistive_kwh = metered.resistive[0], metered.resistive[1] * fraction
    metered_kwh = (metered.energy_kwh - metered.resistive[1]) * fraction
    energy = metered_kwh + resistive_kwh
    at_spot, covered = drawn(part.priced(fee=False), export_price, metered.draw_kw)
    price = drawn(part.priced(), export_price, metered.draw_kw)[0]
    share = covered or 0.0
    ledger.add(when, "dhw", kwh=dhw_kwh, sek=dhw_kwh * price)
    ledger.add(when, "space", kwh=space_kwh, sek=space_kwh * price)
    ledger.add(when, "spot", kwh=metered_kwh, sek=metered_kwh * at_spot)
    dhw = metered_kwh * metered.dhw_share
    for reason, kwh in explain_metered(
            metered_kwh - dhw, dhw, space_reason=pending.get("space_reason"),
            dhw_reason=pending.get("dhw_reason"), covered=covered):
        ledger.add(when, f"reason:{reason}", kwh=kwh, sek=kwh * at_spot)
    bought = energy * (1.0 - share)
    if part.fee is not None and part.fee != 0.0 and bought > 0:
        fees = tuple((p.hours, cast(float, p.fee), p.surplus) for p in part.pieces)
        fee_sek = energy * drawn(fees, 0.0, metered.draw_kw)[0]
        ledger.add(when, "grid_fee", kwh=bought, sek=fee_sek)
    if resistive_line:
        ledger.add(when, resistive_line, kwh=resistive_kwh, sek=resistive_kwh * at_spot)
    if share and part.spot is not None:
        ledger.add(when, SURPLUS_LINE, kwh=energy * share, sek=energy * share * cast(float, export_price))
    if not np.isfinite(price):
        return {}
    return {"space_cost": space_kwh * price, "dhw_cost": dhw_kwh * price,
            "total_cost": (space_kwh + dhw_kwh) * price}


def _meta_sum(meta: Mapping[str, Any], name: str) -> float:
    """Running sum stored in a ledger meta mean dict, 0.0 when absent or unreadable."""
    entry = meta.get(name)
    return finite_float(entry.get("sum"), 0.0) if isinstance(entry, dict) else 0.0


def _book_calibration_lines(
    ledger: MonthlyLedger, when: datetime, terms: SettleTerms,
    plan_kwh: float, plan_price: float, actual_kwh: float, actual_price: float,
) -> None:
    """Book ``SAVINGS_PLAN_LINE`` plus heater-active or clean wood-free pairs."""
    ledger.add(when, SAVINGS_PLAN_LINE, kwh=plan_kwh, sek=plan_kwh * plan_price)
    if terms.heater_active:
        ledger.add(when, SAVINGS_HEATER_LINES[0], kwh=plan_kwh, sek=plan_kwh * plan_price)
        ledger.add(when, SAVINGS_HEATER_LINES[1], kwh=actual_kwh, sek=actual_kwh * actual_price)
    elif terms.wood_free:
        ledger.add(when, SAVINGS_WOOD_FREE_LINES[0], kwh=plan_kwh, sek=plan_kwh * plan_price)
        ledger.add(when, SAVINGS_WOOD_FREE_LINES[1], kwh=actual_kwh, sek=actual_kwh * actual_price)


def record_heater_interval(
    ledger: MonthlyLedger, when: datetime, heater: ElectricHeaterInterval, dt: float,
) -> None:
    """Fold one settled interval's heater visibility and running hours into month meta."""
    if heater.observed:
        ledger.observe_meta_mean(when, HEATER_OBSERVED_HOURS_META, dt)
    if heater.active and heater.source:
        ledger.observe_meta_mean(when, HEATER_HOURS_PREFIX + heater.source, dt)
        if heater.unmetered:
            ledger.observe_meta_mean(when, HEATER_UNMETERED_HOURS_META, dt)
        if heater.mild_weather:
            ledger.observe_meta_mean(when, HEATER_MILD_HOURS_META, dt)


def heater_free_calibration(ledger: MonthlyLedger, month: str) -> tuple[float | None, bool]:
    """``(ratio, heater_ran)`` excluding heater-active intervals from calibration."""
    data = ledger.months.get(month) or {}
    meta, lines = data.get("meta") or {}, data.get("lines") or {}
    has_meta = any(k.startswith(HEATER_HOURS_PREFIX) for k in meta)
    has_line = any(ledger.line(month, name)["kwh"] > 0.0 or ledger.line(month, name)["sek"] > 0.0 for name in RESISTIVE_LINES)
    has_sav = SAVINGS_HEATER_LINES[0] in lines
    if not (has_meta or has_line or has_sav):
        return None, False
    if not has_sav and has_line:
        return None, True
    plan_kwh = ledger.line(month, SAVINGS_PLAN_LINE)["kwh"] - ledger.line(month, SAVINGS_HEATER_LINES[0])["kwh"]
    if plan_kwh < MIN_CALIBRATION_KWH:
        return None, True
    actual_kwh = ledger.line(month, "savings_actual")["kwh"] - ledger.line(month, SAVINGS_HEATER_LINES[1])["kwh"]
    return max(0.0, actual_kwh) / plan_kwh, True


def _heater_advice(status: str, sources: Mapping[str, float], mild_h: float, active_h: float) -> str:
    if status == "no_reading":
        return "no_reading"
    if HEATER_SOURCE_BOTH in sources:
        return "both_unsplit"
    if mild_h > 0.0:
        return "mild_weather"
    if sources.get(LINE_DHW_BOOSTER, 0.0) > 0.0 and sources.get(LINE_BACKUP_HEATER, 0.0) <= 0.0:
        return "dhw_booster"
    if status == "not_measured":
        return "no_meter"
    return "cold_snap" if active_h > 0.0 else "none"


def _heater_extra_sek(sek: float, cop: float | None) -> float | None:
    return round(sek * (1.0 - 1.0 / cop), 2) if cop is not None and cop > 1.0 else None


def _heater_status_values(
    raw_active: float, observed_h: float, unmetered_h: float,
    kwh: float, sek: float, cop: float | None,
) -> tuple[str, float | None, float | None, float | None, float | None]:
    has_billed = kwh > 0.0 or sek > 0.0
    if raw_active <= 0.0 and not has_billed:
        return ("no_reading", None, None, None, None) if observed_h <= 0.0 else ("measured", 0.0, 0.0, 0.0, 0.0)
    if raw_active <= 0.0:
        return "partial", None, round(kwh, 3), round(sek, 2), _heater_extra_sek(sek, cop)
    if unmetered_h > 0.0 and not has_billed:
        return "not_measured", round(raw_active, 2), None, None, None
    status = "partial" if unmetered_h > 0.0 else "measured"
    return status, round(raw_active, 2), round(kwh, 3), round(sek, 2), _heater_extra_sek(sek, cop)


def electric_heater_summary(
    ledger: MonthlyLedger, month: str, *, configured: bool = False,
) -> ElectricHeaterMonth | None:
    """One owner for a month's electric-heater hours, RESISTIVE_LINES cost, and notice hook."""
    meta = (ledger.months.get(month) or {}).get("meta") or {}
    sources = {
        k.removeprefix(HEATER_HOURS_PREFIX): round(val, 2)
        for k in sorted(meta)
        if k.startswith(HEATER_HOURS_PREFIX) and (val := _meta_sum(meta, k)) > 0.0
    }
    raw_active = sum(_meta_sum(meta, k) for k in meta if k.startswith(HEATER_HOURS_PREFIX))
    kwh = sum(ledger.line(month, name)["kwh"] for name in RESISTIVE_LINES)
    sek = sum(ledger.line(month, name)["sek"] for name in RESISTIVE_LINES)
    if not configured and raw_active <= 0.0 and kwh <= 0.0 and sek <= 0.0:
        return None
    unmetered_h = _meta_sum(meta, HEATER_UNMETERED_HOURS_META)
    mild_h = _meta_sum(meta, HEATER_MILD_HOURS_META)
    status, hours_out, kwh_out, sek_out, extra_out = _heater_status_values(
        raw_active, _meta_sum(meta, HEATER_OBSERVED_HOURS_META), unmetered_h,
        kwh, sek, ledger.meta_mean(month, STEADY_COP_META),
    )
    return {
        "status": status,
        "hours": hours_out,
        "kwh": kwh_out,
        "sek": sek_out,
        "extra_sek": extra_out,
        "unmetered_hours": round(unmetered_h, 2),
        "mild_weather_hours": round(mild_h, 2),
        "sources": sources,
        "advice": _heater_advice(status, sources, mild_h, raw_active),
        "notice_key": HEATER_MILD_NOTICE_KEY if mild_h > 0.0 else None,
    }


def _saving_parts(saved: float, hours_sek: float, stored_sek: float, comfort_sek: float) -> SavingsMonth:
    """A stated saving, before its fuel, as cheaper hours, cooler rooms and the rest; ``stored_sek`` is the fourth part."""
    fewer_kwh = saved - stored_sek - hours_sek
    # A pump too small leaves the thermostat cold as well, and the sun warms rooms for nothing.
    # Cooler rooms are worth no more than the heat gone without, warmer ones no more than the heat bought beyond it.
    spared = fewer_kwh + stored_sek
    cooler = round(min(max(comfort_sek, min(spared, 0.0)), max(spared, 0.0)), 2)
    return {"cheaper_hours_sek": hours_sek, "cooler_rooms_sek": cooler, "less_energy_sek": round(fewer_kwh - cooler, 2)}


def build_savings_row(
    ledger: MonthlyLedger,
    key: str,
    now: datetime,
    *,
    wood_configured: bool = False,
    hybrid_configured: bool = False,
    heater_configured: bool = False,
    baseline_name: str = "savings_baseline",
    actual_name: str = "savings_actual",
    comfort_name: str = SAVINGS_COMFORT_LINE,
    line_factor_scale: float = 1.0,
) -> SavingsMonth | None:
    """Compose one published ``SavingsMonth`` row from a ledger month dict.

    ``N11``: ``stored_sek`` and ``_fuel_columns`` scale by ``factor``
    alone, while electricity lines scale by ``line_factor = factor * line_factor_scale``.
    """
    month = ledger.months[key]
    wood = wood_month(month, wood_configured)
    hybrid = hybrid_month(month, hybrid_configured)
    heater_free, heater_ran = heater_free_calibration(ledger, key)
    calibration, calibration_basis = applied_calibration(
        ledger.meter_calibration(key), ledger.meter_calibration(key, wood_free=True), wood,
        heater_free=heater_free, heater_ran=heater_ran)
    scale = 1.0 if calibration is None else calibration
    actual = ledger.line(key, actual_name)
    cop = ledger.meta_mean(key, STEADY_COP_META)
    stored_sek = 0.0 if cop is None or actual["kwh"] <= 0 else scale * (
        ledger.line(key, SAVINGS_STORED_LINE)["kwh"] / cop * actual["sek"] / actual["kwh"])
    comfort_sek = ledger.line(key, comfort_name)["sek"] * scale
    estimated = key == month_key(now)
    factor = coverage_factor(month.get("meta") or {}, now) if estimated else 1.0
    if factor is None:
        return None
    line_factor = factor * line_factor_scale
    baseline_sek = round(ledger.line(key, baseline_name)["sek"] * scale * line_factor + stored_sek * factor, 2)
    actual_sek = round(actual["sek"] * line_factor, 2)
    stored_sek, comfort_sek = stored_sek * factor, comfort_sek * line_factor
    fuel_sek, unpriced, extra = ledger._fuel_columns(key, factor, wood, hybrid)
    saved = round(baseline_sek - actual_sek - fuel_sek, 2)
    old_basis = ledger.meta_mean(key, REFERENCE_BASIS_META) != REFERENCE_BASIS
    below_floor = not old_basis and below_meter_floor(
        ledger.line(key, baseline_name)["kwh"], actual["kwh"])
    stated = None if old_basis or below_floor or unpriced else saved
    stored_sek, comfort_sek = round(stored_sek, 2), round(comfort_sek, 2)
    if stated is not None:
        baseline = ledger.line(key, baseline_name)
        hours = actual["kwh"] * baseline["sek"] / baseline["kwh"] - actual["sek"] if baseline["kwh"] > 0 else 0.0
        fuel_off = stated + sum(extra.get("fuel_sek", {}).values())
        extra |= _saving_parts(fuel_off, round(hours * line_factor, 2), stored_sek, comfort_sek)
    heater = electric_heater_summary(ledger, key, configured=heater_configured)
    extra |= {"electric_heater": heater} if heater is not None else {}
    return {
        "month": key,
        "baseline_sek": baseline_sek,
        "actual_sek": actual_sek,
        "savings_sek": stated,
        "savings_pct": savings_pct(baseline_sek, stated),
        "old_basis": old_basis,
        "below_meter_floor": below_floor,
        "estimated": estimated,
        "meter_calibration": None if calibration is None else round(calibration, 3),
        "calibration_basis": calibration_basis,
        "stored_heat_sek": stored_sek,
        "comfort_sek": comfort_sek,
        **extra,
    }


def savings_wait_reason(rows: Sequence[Any]) -> str | None:
    """Why published ``rows`` state no open saving, ``None`` where they do.

    With an open (``estimated``) row, which of ``build_savings_row``'s three
    causes withholds it: ``old_basis``, ``below_meter_floor``, else
    ``fuel_unpriced`` (unpriced fuel hours, or a wood or hybrid month booked
    before its fuel basis). Without one, ``open_month_coverage`` while closed
    months have rows (``MIN_COVERAGE_HOURS``), ``settled_savings_month`` with none.
    """
    row = next((r for r in rows if isinstance(r, dict) and r.get("estimated")), None)
    if row is None:
        return "open_month_coverage" if rows else "settled_savings_month"
    if row.get("savings_sek") is not None:
        return None
    if row.get("old_basis"):
        return "old_basis"
    return "below_meter_floor" if row.get("below_meter_floor") else "fuel_unpriced"


def billed_total(lines: Mapping[str, Mapping[str, float]]) -> tuple[float, list[str]]:
    """(total SEK, the billed lines it adds) of a receipt's published lines."""
    basis = [name for name in BILLED_LINES if "sek" in lines.get(name, ())]
    return round(sum(float(lines[name]["sek"]) for name in basis), 2), basis


def explain_metered(
    metered_space_kwh: float,
    metered_dhw_kwh: float,
    *,
    space_reason: str | None,
    dhw_reason: str | None,
    covered: float | None = None,
) -> list[tuple[str, float]]:
    """``[(reason, kWh)]`` partitioning one interval's metered energy.

    A reason names WHY a plan ran a channel. A channel the plan was drawing on
    is explained by the reason for its step, whatever the meter's magnitude. A
    step below the modulation floor is duty cycling within it, so a reading
    above the step's average is the pump's own cycling and not an unplanned
    draw. A channel the plan was drawing NOTHING on — ``payload.IDLE_REASONS``,
    or no reason at all — cannot be explained by its step's reason, so its
    metered share books ``REASON_UNTAGGED``: outside the plan. Until #2256
    every metered kilowatt took the step's reason, so a plan idling at zero
    while the meter saw a draw booked the whole draw as "idle", which made
    "Not heating" the costliest category.

    The split between the channels is the caller's — one meter serves both
    circuits, so it is apportioned by what the plan asked each to draw. Pure,
    and the arithmetic the receipt's partition rests on: the returned kWh sum
    to ``metered_space_kwh + metered_dhw_kwh`` exactly, and no reason is
    returned for a zero share.
    """
    shares: dict[str, float] = {}
    for reason, metered in (
        (space_reason, metered_space_kwh),
        (dhw_reason, metered_dhw_kwh),
    ):
        kwh = float(metered)
        if kwh <= 0.0:
            continue
        # The reason explains this channel's draw unless it says the plan was
        # drawing nothing there, or there is no reason at all. Read as two
        # branches, not a conditional expression: the truthiness test is what
        # narrows ``str | None`` to the ``str`` the share is keyed by.
        if reason and reason != REASON_UNTAGGED and reason not in IDLE_REASONS:
            code = reason
        else:
            code = REASON_UNTAGGED
        if code == REASON_SOLAR_SURPLUS and covered is not None:
            # Only the covered share was solar; the rest was bought.
            if covered < 1.0:
                shares[REASON_SCHEDULED] = shares.get(REASON_SCHEDULED, 0.0) + kwh * (1.0 - covered)
            kwh *= covered
            if kwh <= 0.0:
                continue
        shares[code] = shares.get(code, 0.0) + kwh
    return list(shares.items())


def restate_total(report: dict[str, Any]) -> dict[str, Any]:
    """A stored receipt with its total restated from its own lines.

    Receipts frozen before R9-UX-6 summed every line but the reasons; their
    lines are right, so the total is re-derived from them on load.
    """
    lines = report.get("lines")
    if not isinstance(lines, dict):
        return report
    total, basis = billed_total(lines)
    return {**report, "total_sek": total, "basis": basis}


#: A receipt's fields that reconcile together (``freeze_month_report``): one
#: unreadable field drops the receipt. Each other field is its own record, and
#: the total and basis are restated from the lines (``restate_total``).
_RECEIPT = ("month", "lines", "reasons", "total_kwh", "reasons_reconcile")


def stored_reports(raw: Mapping[str, Any], admit: Callable[[str, Any], bool]) -> dict[str, dict[str, Any]]:
    """The stored receipts by month, each admitted record by record: an
    unreadable reconciling field drops its receipt, any other field only itself."""
    out: dict[str, dict[str, Any]] = {}
    for key, report in raw.items():
        if not isinstance(report, dict):
            continue
        core = {k: report[k] for k in _RECEIPT if k in report}
        if admit(key, core):
            rest = {k: v for k, v in report.items() if k not in core and admit(key, {k: v})}
            out[str(key)] = restate_total({**core, **rest})
    return out


def freeze_month_report(
    ledger: MonthlyLedger,
    month: str,
    *,
    compressor_starts: int,
    contract_comparison: ContractComparison,
) -> dict[str, Any]:
    """One month's itemised receipt, frozen at rollover (#40).

    Everything in it comes from the ledger's own lines -- the receipt is a
    PRESENTATION of the accounting, never a second accounting. The reason
    lines partition the spot line by construction, and the receipt states how
    well that held rather than assuming it.
    """
    lines = ledger.month_summary(month)
    reasons = {
        name.split(":", 1)[1]: entry
        for name, entry in lines.items()
        if name.startswith("reason:")
    }
    # Reconcile on the RAW ledger values, not the rounded publication ones:
    # with a full reason set the accumulated 2-decimal rounding alone can
    # exceed the tolerance and cry wolf on a perfectly partitioned month.
    raw = [ledger.line(month, name) for name in ledger.months.get(month, {}).get("lines", {})
           if name.startswith("reason:")]
    reason_kwh = sum(entry["kwh"] for entry in raw)
    reason_sek = sum(entry["sek"] for entry in raw)
    raw_spot = ledger.line(month, "spot")
    billed = {
        name: entry
        for name, entry in lines.items()
        if not name.startswith("reason:") and not name.startswith(SCENARIO_LINE_PREFIX)
    }
    total, basis = billed_total(billed)
    report: dict[str, Any] = {
        "month": month,
        "lines": billed,
        "reasons": reasons,
        "total_kwh": round(
            sum(lines.get(name, {}).get("kwh", 0.0) for name in ENERGY_LINES), 3
        ),
        "total_sek": total,
        "basis": basis,
        "compressor_starts": compressor_starts,
        "contract_comparison": contract_comparison,
        # The partition check, published instead of asserted: a receipt that
        # hides its own bookkeeping error is worse than one that admits it.
        # None, not False, for a month with no reason lines at all. A
        # pre-T6 month never had a partition to break, and publishing
        # "failed" for it would make an upgrade look like the very bug the
        # flag exists to expose.
        "reasons_reconcile": (
            bool(
                abs(reason_kwh - raw_spot["kwh"]) <= 0.05
                and abs(reason_sek - raw_spot["sek"]) <= 0.05
            )
            if reasons
            else None
        ),
    }
    for key, name, digits in (("mean_spot_price", SPOT_PRICE_META, 4),
                              ("capacity_peak_kw", CAPACITY_PEAK_META, 2)):
        mean = ledger.meta_mean(month, name)
        if mean is not None:
            report[key] = round(mean, digits)
    return report


def roll_receipts(
    ledger: MonthlyLedger,
    reports: dict[str, dict[str, Any]],
    current: str,
    freeze: Callable[[str], dict[str, Any]],
) -> tuple[dict[str, dict[str, Any]], bool]:
    """#40: freeze a receipt for every ledger month before ``current``.

    Derived from the ledger itself rather than a "last month seen" marker:
    any ledger month strictly before the current one that has no frozen
    receipt yet gets one now. Self-healing across restarts and downtime
    spanning a month end -- and bounded, because the ledger prunes itself
    and each month freezes exactly once.

    Pure: it RETURNS the receipts to keep and whether a month closed, rather
    than writing into the mapping it is handed. ``_month_reports`` is the
    coordinator's, and a collaborator module mutating coordinator-held state
    is the hazard ``shared_inplace_writes`` prices (R9-EG-A4), so the caller
    adopts the returned mapping by rebinding its own slot. The copy is
    shallow on purpose: a receipt is frozen once and never edited in place.
    """
    closed = sorted(k for k in ledger.months if k < current and k not in reports)
    kept = dict(reports)
    for month in closed:
        # Defense in depth: MonthlyLedger.from_dict already quarantines
        # malformed months at load time, but a still-live month can in
        # principle be freezable-yet-broken. Never let one bad month wedge
        # every future cycle forever (#D1-01) -- skip it and mark it closed
        # with an empty receipt so the cycle completes and it is not retried.
        try:
            kept[month] = freeze(month)
        except Exception:  # noqa: BLE001 -- must never wedge the coordinator
            _LOGGER.warning(
                "Skipping malformed ledger month %s while freezing monthly "
                "receipts; recording an empty receipt instead",
                month,
                exc_info=True,
            )
            kept[month] = {"month": month, "lines": {}}
    # Receipts follow the ledger's retention; a receipt for a month the
    # ledger no longer holds cannot be reconciled anyway.
    for old in sorted(kept)[: max(0, len(kept) - KEEP_MONTHS)]:
        del kept[old]
    return kept, bool(closed)
