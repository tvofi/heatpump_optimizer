"""Time-of-use grid transfer fees, layered onto the spot price (item #1).

Swedish DSOs increasingly price the grid by time, not only by peak kW:
höglast energy fees (roughly +25 öre/kWh weekday 06–22, November–March at
several DSOs), and per-hour dynamic fees are on the way. The spot price the
integration plans against — Tibber's ``total`` — includes tax and VAT but
**not** the DSO transfer fee, so a fee layer here is additive, never
double-counted.

Rules are configured as comma- or newline-separated lines of the form::

    Nov-Mar Mon-Fri 06:00-22:00 = 0.25
    Jul = 0.10

A newline and ``;`` always separate rules. A comma between digits is a
decimal separator (``0,25`` is ``0.25``, as a Swedish keyboard writes it),
so it never splits a rule; every other comma separates rules.

Each part before the ``=`` is optional and narrows when the rate applies.
A part is a month or month range (wrapping allowed, ``Nov-Mar``), a weekday
or weekday range (``Mon-Fri``), or a time-of-day range in the same
``HH:MM-HH:MM`` grammar as the DHW demand windows (wrapping allowed). A rule with no
qualifiers applies always. **Overlapping rules add**: real tariffs are often
a base transfer fee plus a high-load surcharge, and addition composes those
without asking the user to pre-merge them.

Kept free of Home Assistant imports so it can be unit-tested directly, like
``dhw_schedule`` and ``tariff``. The live-entity mode is therefore expressed
as a value the caller reads from Home Assistant and passes in; this module
only decides what it means.
"""
from __future__ import annotations

import logging
import math
import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime, time, timedelta, timezone
from typing import Any

import numpy as np

from .const import (
    CONF_GRID_FEE_MODE,
    CONF_GRID_FEE_RULES,
    CONF_PEAK_TARIFF_COUNT,
    CONF_PEAK_TARIFF_DISTINCT_DAYS,
    CONF_PEAK_TARIFF_ENABLED,
    CONF_PEAK_TARIFF_HOURS,
    CONF_PEAK_TARIFF_MONTHS,
    CONF_PEAK_TARIFF_OFFPEAK_FACTOR,
    CONF_PEAK_TARIFF_PRICE,
    CONF_PEAK_TARIFF_WEEKDAYS_ONLY,
    CONF_PEAK_TARIFF_WINDOW,
    DEFAULT_GRID_FEE_MODE,
    DEFAULT_PEAK_TARIFF_OFFPEAK_FACTOR,
    DEFAULT_PEAK_TARIFF_WINDOW,
)
from .currency import money_scale
from .dhw_schedule import (
    DHWWindowError, Window, cyclic_span, hour_in_windows, parse_windows,
)
from .drift import utc_elapsed_seconds
from .plan_step import PLAN_STEP_MINUTES

_LOGGER = logging.getLogger(__name__)

#: Above this a single per-kWh fee component is implausible for any DSO the
#: integration can plan against — real ToU transfer fees run 0.05–1.5 per
#: kWh in every currency Tibber prices in. 25 in a whole-unit field is öre
#: or cents, the classic 100× slip. Two layers use the bound (audit D4-05,
#: #169). The config flow refuses a rules text above it (``spec_problem``),
#: because the form is where the typo happens and can still be corrected.
#: The coordinator raises a warn-only repair issue for a value that arrived
#: any other way and never touches it, because the parser must stay
#: permissive. A stored fee that stopped loading, or was silently capped,
#: would be worse than a wrong one the user was told about.
IMPLAUSIBLE_FEE_SEK_PER_KWH = 10.0


def fee_bound(currency: Any = None) -> float:
    """``IMPLAUSIBLE_FEE_SEK_PER_KWH`` in ``currency``'s whole units (#1657).

    Ten is a SEK-sized number: a real 20 HUF/kWh fee sat above it.
    """
    return IMPLAUSIBLE_FEE_SEK_PER_KWH * money_scale(currency)

#: The config flow's error keys for a rules text, translated in
#: strings.json under ``options.error``. Named here, next to the verdict
#: that returns them, the way ``comfort_band`` names its codes.
ERROR_INVALID = "invalid_grid_fee_rules"
ERROR_NEGATIVE = "grid_fee_rules_negative"
ERROR_IMPLAUSIBLE = "grid_fee_rules_implausible"

#: ``grid_fee_mode`` values. "none" is the sentinel default: every vector is
#: zeros and an untouched install is byte-for-byte what it was.
MODE_NONE = "none"
MODE_RULES = "rules"
MODE_ENTITY = "entity"
MODES = (MODE_NONE, MODE_RULES, MODE_ENTITY)


def _mode_of(config: Mapping[str, Any]) -> str:
    return str(config.get(CONF_GRID_FEE_MODE, DEFAULT_GRID_FEE_MODE))


def reads_entity(config: Mapping[str, Any]) -> bool:
    """Whether the fee comes from the live entity."""
    return _mode_of(config) == MODE_ENTITY

#: The peak-tariff measurement windows the grid page offers, minutes as text.
PEAK_WINDOW_OPTIONS = ("15", "60")


def peak_window_shown(current: Mapping[str, Any]) -> str:
    """The stored measurement window as the option text the grid page offers.

    The window is stored as whole minutes, but a migration from v10.1.3 to
    v10.1.9 stored a float, which ``str`` renders as ``'60.0'``: no option,
    so the page could not be saved untouched. Any stored whole number is shown
    as its option; anything else shows the default.
    """
    stored = current.get(CONF_PEAK_TARIFF_WINDOW, DEFAULT_PEAK_TARIFF_WINDOW)
    try:
        minutes = float(stored)
    except (TypeError, ValueError):
        minutes = math.nan
    shown = str(int(minutes)) if minutes.is_integer() else ""
    return shown if shown in PEAK_WINDOW_OPTIONS else str(DEFAULT_PEAK_TARIFF_WINDOW)


_MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
    # Swedish spellings that differ from the English three-letter forms —
    # a Swedish integration that rejected "maj" would be embarrassing.
    "maj": 5, "okt": 10,
}
_DAYS = {
    "mon": 0, "tue": 1, "wed": 2, "thu": 3, "fri": 4, "sat": 5, "sun": 6,
    # Swedish
    "mån": 0, "man": 0, "tis": 1, "ons": 2, "tor": 3, "fre": 4,
    "lör": 5, "lor": 5, "sön": 6, "son": 6,
}


class GridFeeError(ValueError):
    """Raised when a grid-fee specification cannot be parsed."""


def _parse_cyclic_range(
    token: str, names: dict[str, int], first: int, size: int, what: str
) -> frozenset[int]:
    """``"<a>-<b>"`` or ``"<a>"`` over a named cycle, as the values it covers.

    ``names`` maps each spelling to its value in ``first .. first + size - 1``;
    a range whose end comes before its start wraps the cycle, so ``Nov-Mar``
    is Nov, Dec, Jan, Feb, Mar and ``Sat-Mon`` is Sat, Sun, Mon.
    """
    token = token.strip().lower()
    if "-" in token:
        start_token, _, end_token = token.partition("-")
        start = names.get(start_token.strip())
        end = names.get(end_token.strip())
        if start is None or end is None:
            raise GridFeeError(f"Unknown {what} in '{token}'")
        return frozenset(cyclic_span(start, end, size, first))
    value = names.get(token)
    if value is None:
        raise GridFeeError(f"Unknown {what} '{token}'")
    return frozenset({value})


def parse_month_range(token: str) -> frozenset[int]:
    """``"Nov-Mar"`` or ``"Jul"`` as the set of month numbers it covers."""
    return _parse_cyclic_range(token, _MONTHS, 1, 12, "month")


def valid_months_spec(spec: Any) -> bool:
    """Whether a #13 month-mask spec parses; empty means every month."""
    text = str(spec or "").strip()
    try:
        for chunk in text.replace(";", ",").split(","):
            if chunk.strip():
                parse_month_range(chunk)
    except GridFeeError:
        return False
    return True


def parse_day_range(token: str) -> frozenset[int]:
    """``"Mon-Fri"`` or ``"Sat"`` as the set of ``datetime.weekday()`` values."""
    return _parse_cyclic_range(token, _DAYS, 0, 7, "weekday")


@dataclass(frozen=True)
class FeeRule:
    """One parsed rule: a rate and the times it applies to."""

    rate: float
    #: None means "any month"; likewise for days and hours.
    months: frozenset[int] | None = None
    days: frozenset[int] | None = None
    hours: tuple[Window, ...] | None = None

    def applies(self, when: datetime) -> bool:
        if self.months is not None and when.month not in self.months:
            return False
        if self.days is not None and when.weekday() not in self.days:
            return False
        if self.hours is not None:
            hour = when.hour + when.minute / 60.0
            if not hour_in_windows(hour, list(self.hours)):
                return False
        return True

    def coverage(self, start: datetime, end: datetime) -> float:
        """Fraction of ``[start, end)`` covered by this rule, exact at window edges (#4665)."""
        tz = start.tzinfo or timezone.utc
        cur, stop = (t.replace(tzinfo=t.tzinfo or tz).astimezone(timezone.utc) for t in (start, end))
        total_s = utc_elapsed_seconds(stop, cur)
        if total_s <= 0.0:
            return 1.0 if self.applies(start) else 0.0
        covered_s = 0.0
        first = cur.astimezone(tz).date()
        for n in range((stop.astimezone(tz).date() - first).days + 1):
            day = first + timedelta(days=n)
            midnight, following = (
                datetime.combine(d, time(), tz).astimezone(timezone.utc) for d in (day, day + timedelta(days=1))
            )
            lo, hi = max(cur, midnight), min(stop, following)
            if lo < hi and (self.months is None or day.month in self.months) and (
                self.days is None or day.weekday() in self.days
            ):
                covered_s += _segment_covered_seconds(self.hours, lo, hi, tz)
        return covered_s / total_s


def _segment_covered_seconds(
    hours: tuple[Window, ...] | None, start: datetime, end: datetime, tz: Any
) -> float:
    """Seconds of non-empty single-day UTC ``[start, end)`` inside ``hours``.

    A segment whose first and last instants differ in UTC offset is halved
    until the DST change falls between two halves.
    """
    local, last = start.astimezone(tz), (end - timedelta(microseconds=1)).astimezone(tz)
    if local.utcoffset() == last.utcoffset():
        return _day_covered_seconds(hours, local, utc_elapsed_seconds(end, start))
    mid = start + (end - start) // 2
    return _segment_covered_seconds(hours, start, mid, tz) + _segment_covered_seconds(hours, mid, end, tz)


def _day_covered_seconds(
    hours: tuple[Window, ...] | None, local: datetime, seg_s: float
) -> float:
    """Seconds of one constant-offset, single-day segment starting at ``local`` inside ``hours``."""
    if hours is None:
        return seg_s
    h0 = local.hour + local.minute / 60.0 + local.second / 3600.0 + local.microsecond / 3_600_000_000.0
    h1 = h0 + seg_s / 3600.0
    hit_h = 0.0
    for lo, hi in hours:
        for s_lo, s_hi in (((lo, 24.0), (0.0, hi)) if hi < lo else ((lo, hi),)):
            hit_h += max(0.0, min(h1, s_hi) - max(h0, s_lo))
    return min(seg_s, hit_h * 3600.0)


def _parse_rule(line: str) -> FeeRule:
    body, sep, rate_token = line.rpartition("=")
    if not sep:
        raise GridFeeError(f"Rule '{line}' has no '= rate' part")
    try:
        rate = float(rate_token.strip().replace(",", "."))
    except ValueError as err:
        raise GridFeeError(f"Bad rate in '{line}'") from err
    if not np.isfinite(rate):
        raise GridFeeError(f"Bad rate in '{line}'")

    months: frozenset[int] | None = None
    days: frozenset[int] | None = None
    hours: tuple[Window, ...] | None = None
    for token in body.split():
        token = token.strip()
        if not token:
            continue
        if ":" in token or token.replace("-", "").isdigit():
            # A time range in the DHW window grammar.
            if hours is not None:
                raise GridFeeError(f"Two time ranges in '{line}'")
            try:
                hours = tuple(parse_windows(token))
            except DHWWindowError as err:
                raise GridFeeError(str(err)) from err
            continue
        head = token.partition("-")[0].strip().lower()
        if head in _MONTHS:
            if months is not None:
                raise GridFeeError(f"Two month ranges in '{line}'")
            months = parse_month_range(token)
        elif head in _DAYS:
            if days is not None:
                raise GridFeeError(f"Two weekday ranges in '{line}'")
            days = parse_day_range(token)
        else:
            raise GridFeeError(f"Unrecognised token '{token}' in '{line}'")
    return FeeRule(rate=rate, months=months, days=days, hours=hours)


def parse_rules(spec: str | None) -> list[FeeRule]:
    """Parse a whole rule specification. Empty input is an empty list.

    A newline, CR or ``;`` always separates rules. Within one chunk, a comma
    with a digit on both sides is a decimal comma (#929); every other comma
    separates rules. Running the decimal-comma split per chunk prevents a rate
    ending in a digit from joining a next line starting with a time (#4439).
    """
    if not spec:
        return []
    rules = []
    for chunk in re.split(r"[\r\n;]", str(spec)):
        for line in re.split(r"(?<!\d),|,(?!\d)", chunk):
            line = line.strip()
            if line:
                rules.append(_parse_rule(line))
    return rules


def spec_problem(spec: str, currency: Any = None) -> str | None:
    """The config flow's verdict on a rules text: an error key, or None.

    A transfer fee is a charge, so a negative rate is a sign slip that the
    parser would otherwise store as a permanent subsidy on exactly the hours
    the grid company charges most for. A rate above the implausibility bound
    is öre typed where whole units were meant. The sign is judged first --
    "= -25" is two mistakes, and the sign is the one that inverts the plan.
    Stricter than ``parse_rules`` on purpose, and separate from it, for the
    reason ``IMPLAUSIBLE_FEE_SEK_PER_KWH`` spells out.
    """
    try:
        rules = parse_rules(spec)
    except GridFeeError:
        return ERROR_INVALID
    if any(rule.rate < 0.0 for rule in rules):
        return ERROR_NEGATIVE
    if any(rule.rate > fee_bound(currency) for rule in rules):
        return ERROR_IMPLAUSIBLE
    return None


@dataclass
class GridFeeSchedule:
    """The configured fee layer, evaluated per instant or per step grid."""

    mode: str = MODE_NONE
    #: A flat SEK/kWh component added in every step, in rules and entity mode.
    fixed: float = 0.0
    rules: list[FeeRule] = field(default_factory=list)

    @classmethod
    def from_config(cls, config: dict[str, Any]) -> "GridFeeSchedule":
        """Build from the config entry; a broken spec degrades to no rules.

        Degrading is deliberate: the config flow validates on the way in, so
        a parse failure here means a hand-edited store, and pricing the plan
        with zero fees is better than refusing to plan at all.
        """
        from . import const

        mode = _mode_of(config)
        if mode not in MODES:
            mode = MODE_NONE
        fixed = 0.0
        rules: list[FeeRule] = []
        if mode != MODE_NONE:
            from .entry_config import EntryConfig
            fixed = EntryConfig.from_mapping(config).grid_fee_fixed
        if mode == MODE_RULES:
            try:
                rules = parse_rules(config.get(const.CONF_GRID_FEE_RULES, ""))
            except GridFeeError as err:
                _LOGGER.warning(
                    "Invalid grid fee rules (%s); pricing with no ToU fees", err
                )
                rules = []
        return cls(mode=mode, fixed=fixed, rules=rules)

    @property
    def active(self) -> bool:
        """Whether the layer can produce a non-zero fee at all."""
        if self.mode == MODE_RULES:
            return bool(self.rules) or self.fixed != 0.0
        if self.mode == MODE_ENTITY:
            return True
        return False

    def current_fee(self, when: datetime, entity_value: float | None = None) -> float:
        """SEK/kWh fee at one instant."""
        if self.mode == MODE_ENTITY:
            value = entity_value if entity_value is not None else 0.0
            if not np.isfinite(value):
                value = 0.0
            return self.fixed + float(value)
        if self.mode == MODE_RULES:
            return self.fixed + sum(
                rule.rate for rule in self.rules if rule.applies(when)
            )
        return 0.0

    def interval_fee(
        self, start: datetime, end: datetime, entity_value: float | None = None
    ) -> float:
        """Time-mean SEK/kWh fee over ``[start, end)`` (#4665)."""
        if self.mode != MODE_RULES:
            return self.current_fee(start, entity_value)
        return self.fixed + sum(rule.rate * rule.coverage(start, end) for rule in self.rules)

    def settled_fee(
        self, start: datetime, end: datetime, point: float, entity_value: float | None = None
    ) -> float:
        """``interval_fee``, or ``point`` itself where they agree to rounding."""
        mean = self.interval_fee(start, end, entity_value)
        return point if math.isclose(mean, point, rel_tol=1e-9) else mean

    def fee_vector(
        self,
        step_starts: list[datetime],
        entity_value: float | None = None,
        step_minutes: float = PLAN_STEP_MINUTES,
    ) -> np.ndarray:
        """SEK/kWh per step of a grid, piecewise time-mean over each step (#4665).

        In entity mode the current value is held flat across the horizon:
        an entity reports now, not tomorrow, and holding flat is honest
        about knowing nothing better.
        """
        n = len(step_starts)
        if self.mode == MODE_NONE or n == 0:
            return np.zeros(n, dtype=float)
        if self.mode == MODE_ENTITY:
            return np.full(n, self.current_fee(step_starts[0], entity_value))
        step = timedelta(minutes=step_minutes)
        return np.asarray(
            [
                self.interval_fee(
                    when,
                    when + step
                    if when.tzinfo is None
                    else (when.astimezone(timezone.utc) + step).astimezone(when.tzinfo),
                )
                for when in step_starts
            ],
            dtype=float,
        )


def max_abs_component(
    schedule: GridFeeSchedule, entity_value: float | None = None
) -> tuple[float, str]:
    """The largest-magnitude SEK/kWh component in force, and its source.

    Pure and HA-free like the rest of the module, so the magnitude sanity
    check is unit-testable here while the repair-issue plumbing stays in the
    coordinator. Only inputs the active mode actually prices with are
    inspected: warning about an unused entity or a rules text the mode
    ignores would send the user hunting a fee the plan never charges.
    """
    worst, source = 0.0, "fixed"
    if schedule.mode == MODE_NONE:
        return worst, source
    worst = abs(float(schedule.fixed))
    if schedule.mode == MODE_RULES:
        for rule in schedule.rules:
            if abs(rule.rate) > worst:
                worst, source = abs(rule.rate), "rules"
    elif (
        schedule.mode == MODE_ENTITY
        and entity_value is not None
        and abs(float(entity_value)) > worst
    ):
        worst, source = abs(float(entity_value)), "entity"
    return worst, source


def min_component(
    schedule: GridFeeSchedule, entity_value: float | None = None
) -> tuple[float, str]:
    """The most negative per-kWh component in force, and its source.

    The sign counterpart of ``max_abs_component`` (audit D4-05, #169): the
    config flow refuses a negative rule, but a store written before it did,
    a hand-edited one, or a fee sensor publishing a negative value still
    reaches the plan as a subsidy. Same rule about which inputs count: only
    the ones the active mode prices with. Nothing negative returns the fixed
    component, so a caller can test ``< 0`` and nothing else.
    """
    if schedule.mode == MODE_NONE:
        return 0.0, "fixed"
    lowest, source = float(schedule.fixed), "fixed"
    if schedule.mode == MODE_RULES:
        for rule in schedule.rules:
            if rule.rate < lowest:
                lowest, source = float(rule.rate), "rules"
    elif (
        schedule.mode == MODE_ENTITY
        and entity_value is not None
        and float(entity_value) < lowest
    ):
        lowest, source = float(entity_value), "entity"
    return lowest, source


#: Static Sweden v1 catalog. Dated rows; verify against the bill.
#: Unknown / unparseable product → ``apply_catalog`` returns None (no write).
#:
#: #926 research table (sources-or-stop, per row; every kept row cites the
#: DSO's own price sheet or an authoritative aggregator; unsourced rows are
#: DROPPED, not invented):
#:
#: Ellevio — villa effektabonnemang, HISTORICAL. 81.25 kr/kW incl. moms
#: (example "6,8 kW × 81,25 kronor/kW = 553 kronor per månad",
#: ellevio.se/abonnemang/elnatspriser/hus/). Timmedeleffekt is averaged over
#: "de tre högsta effekttopparna under månaden, fördelade på tre olika
#: dygn" with "mellan klockan 22 och 06 ... räknas bara halva
#: effekttoppen" (ellevio.se/nyheter/energi-hemma/
#: vinterns-energivanor-sa-undviker-du-effekttoppar/) — every month, any
#: day, night 22:00-06:00 at half. ABOLISHED effective 2026-06-01: "Den 1
#: juni 2026 återinförde vi en prismodell baserad på säkringsstorlek. Den
#: ersätter prismodellen med effektavgifter" (ellevio.se/abonnemang/
#: prismodell-utan-effektavgift/). The row stays for bills of that era and
#: is labelled with its end date. Energy side of the same era: "fast
#: avgift 395 kr/mån, överföringsavgift 7 öre/kWh" (ellevio.se/
#: abonnemang/elnatspriser/hus/) — flat, so the rules are "= 0.07". The
#: monthly fixed fee has no config slot and no time dependence, so the
#: catalog does not write it.
#:
#: Göteborg Energi — ordinarie villa elnätsavgift 2026, in force. "49 kr x
#: snittet av månadens tre högsta timmedeleffekt i kW", "beräknas på
#: medelvärdet av de tre högsta topparna fördelat på tre olika dygn",
#: "Priser inkluderar 25% moms", rörlig avgift 23 öre/kWh flat
#: (goteborgenergi.se/privat/elnat/elnatspriser, "Prislista ordinarie
#: elnätsavgift 2026"). No hour or weekday division — peak hours are the
#: whole day ("00:00-24:00") at factor 1.0, so the mask discounts nothing,
#: truthfully. The tidsindelade variant (135 kr/kW högpris vardagar
#: 07:00-20:00 Nov-Mar, 0 kr/kW off-peak) is a product customers must
#: opt into ("Att byta till denna prismodell är frivilligt", same page),
#: so it is NOT this default row.
#:
#: DROPPED, no sourceable terms (documented on #926):
#: vattenfall_eldistribution_effekt_2026 — Vattenfall Eldistribution has an
#: effektavgift only "för en mindre kundgrupp sedan oktober 2025" with no
#: published SEK/kW, and the planned autumn-2026 introduction is paused
#: (vattenfalleldistribution.se/abonnemang-och-avgifter/avtal-och-avgifter/
#: effektguiden/). ``eon_energidistribution_effekt_2026`` — E.ON never
#: introduced one: "du kommer inte att få en ny elnätsavgift med
#: effektavgift från och med den 1 september 2026" (eon.se/el/elnat/
#: effekt; "Vi har sedan tidigare pausat vårt planerade införande och det
#: gäller fortsatt", via.tt.se/4285048). The old rows' 59.0/64.0 kr/kW and
#: their masks matched no price sheet; a stored product id that no longer
#: resolves logs "Unknown DSO catalog product" and writes nothing.
#: ``peak_tariff_offpeak_factor`` comes from the same transcription: a row
#: without the key falls back to the default 1.0, which is byte-for-byte
#: the behaviour its absent key already had.
CATALOG_VERSION = 1
DSO_PRODUCT_NONE = "none"
SWEDEN_CATALOG: dict[str, dict[str, Any]] = {
    "ellevio_villa_effekt_2026": {
        "label": "Ellevio — villa effekt (to 2026-05-31)",
        "dated": "2026 (until 2026-05-31)",
        "grid_fee_rules": "= 0.07",
        "peak_tariff_months": "",
        "peak_tariff_hours": "06:00-22:00",
        "peak_tariff_weekdays_only": False,
        "peak_tariff_window_minutes": 60,
        "peak_tariff_price_per_kw": 81.25,
        "peak_tariff_peaks_averaged": 3,
        "peak_tariff_offpeak_factor": 0.5,
        "peak_tariff_distinct_days": True,
    },
    "goteborg_energi_effekt_2026": {
        "label": "Göteborg Energi — villa elnätsavgift (2026)",
        "dated": "2026",
        "grid_fee_rules": "= 0.23",
        "peak_tariff_months": "",
        "peak_tariff_hours": "00:00-24:00",
        "peak_tariff_weekdays_only": False,
        "peak_tariff_window_minutes": 60,
        "peak_tariff_price_per_kw": 49.0,
        "peak_tariff_peaks_averaged": 3,
        "peak_tariff_offpeak_factor": 1.0,
        "peak_tariff_distinct_days": True,
    },
}


def catalog_choices() -> list[str]:
    return [DSO_PRODUCT_NONE, *SWEDEN_CATALOG]


def apply_catalog(product_id: str | None) -> dict[str, Any] | None:
    """Fields to write for a catalog row, or None when unknown/stale."""
    if not product_id or product_id == DSO_PRODUCT_NONE:
        return None
    row = SWEDEN_CATALOG.get(str(product_id))
    if row is None:
        _LOGGER.warning("Unknown DSO catalog product %s; not writing", product_id)
        return None
    rules = str(row["grid_fee_rules"])
    try:
        parse_rules(rules)
    except GridFeeError:
        _LOGGER.warning(
            "Stale DSO catalog row %s failed parse; not writing", product_id
        )
        return None
    _LOGGER.debug("Applying DSO catalog v%s product %s", CATALOG_VERSION, product_id)
    return {
        CONF_GRID_FEE_RULES: rules,
        CONF_GRID_FEE_MODE: MODE_RULES,
        CONF_PEAK_TARIFF_ENABLED: True,
        CONF_PEAK_TARIFF_MONTHS: row["peak_tariff_months"],
        CONF_PEAK_TARIFF_HOURS: row["peak_tariff_hours"],
        CONF_PEAK_TARIFF_WEEKDAYS_ONLY: row["peak_tariff_weekdays_only"],
        CONF_PEAK_TARIFF_WINDOW: row["peak_tariff_window_minutes"],
        CONF_PEAK_TARIFF_PRICE: row["peak_tariff_price_per_kw"],
        CONF_PEAK_TARIFF_COUNT: row["peak_tariff_peaks_averaged"],
        # #926: the mask without its factor discounted nothing. Sourced rows
        # carry their published factor; an unsourced row falls back to the
        # default 1.0, which is byte-for-byte the behaviour its absent key
        # already had.
        CONF_PEAK_TARIFF_OFFPEAK_FACTOR: row.get(
            "peak_tariff_offpeak_factor", DEFAULT_PEAK_TARIFF_OFFPEAK_FACTOR
        ),
        # #1512: both sourced rows quote "fördelat på tre olika dygn".
        CONF_PEAK_TARIFF_DISTINCT_DAYS: row["peak_tariff_distinct_days"],
    }
