"""The Driving grade (#65) and the drivers that move it (#2816).

The grade replays each priced day's energy against that day's flat
time-mean spot price: buying ``FULL_SAVING`` below flat scores 100, at or
above flat scores 0, folded over days by ``SCORE_ALPHA``. Its drivers split
the day's saving against the flat replay exactly in two: the energy bought
below the day's mean spot price, and the rest. That mean is known only once
the day is whole, so the day book keeps the energy by the price it was bought
at (``tally``) and the close splits it (``day_drivers``). Both fold with the
grade's EMA, so they sum to it (``REFERENCE``: flat buying scores 0).

The coordinator owns the day book and the grade; the drivers ride this
module's per-coordinator side table (``held``), persisted beside the grade.
Only ``held`` sees the coordinator; the rest take the book or the drivers.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any
from weakref import WeakKeyDictionary

import numpy as np

from .const import SCORE_ALPHA, finite_float

#: The drivers a day's saving splits into, in display order.
CODES = ("cheap_hours", "dear_hours")
#: Buying this fraction below the day's flat price scores 100.
FULL_SAVING = 0.2
#: The grade the drivers move from: buying flat at the day's mean price.
REFERENCE = 0.0

_DRIVERS_BY_OWNER: WeakKeyDictionary[Any, dict[str, float]] = WeakKeyDictionary()


def _add(book: dict[str, Any], key: str, value: float) -> None:
    book[key] = finite_float(book.get(key), 0.0) + value


def held(owner: Any) -> dict[str, float]:
    """``owner``'s drivers, folded with its grade (empty until a day folds)."""
    return _DRIVERS_BY_OWNER.setdefault(owner, {})


def tally(day: Mapping[str, Any], kwh: float, sek: float, spot: float, hours: float) -> dict[str, Any]:
    """The day book with one priced interval booked in it, as a new book.

    The kWh and the SEK paid for them (SIGNED: a paid negative-price hour
    lowers the day's mean paid price), in total and under the spot price they
    were bought at (``bought``), and the time-weighted spot price.
    """
    book = dict(day)
    if np.isfinite(sek):
        _add(book, "kwh", max(0.0, kwh))
        _add(book, "sek", sek)
        if np.isfinite(spot):
            price = repr(float(spot))  # the store's keys are text
            bought = book.get("bought", {})
            kwh_at, sek_at = bought.get(price, (0.0, 0.0))
            book["bought"] = {**bought, price: [kwh_at + max(0.0, kwh), sek_at + sek]}
    if np.isfinite(spot) and hours > 0:
        _add(book, "spot_sum", spot * hours)
        _add(book, "spot_h", hours)
    return book


def _stored_bought(stored: Any, admit: Callable[[dict[str, Any]], bool]) -> dict[str, list[float]]:
    """The energy by price ``stored`` holds, each price's pair kept or dropped alone."""
    if not isinstance(stored, Mapping):
        return {}
    return {
        price: [float(half) for half in pair] for price, pair in stored.items()
        if isinstance(pair, list) and len(pair) == 2 and admit({"bought": {price: pair}})
    }


def stored_book(day: Any, admit: Callable[[dict[str, Any]], bool]) -> dict[str, Any] | None:
    """A stored day book, each of ``tally``'s records kept or dropped alone;
    ``None`` when it is no book (a corrupt book once took the update loop down).

    The day keys the accumulators: unreadable, only the free-day streak
    (#908) stands, as a day-less book does. The energy (kWh with SEK) and the
    spot clock (sum with hours) are each one record, read as the absent-data
    zeros when unreadable; the energy by price splits that energy, so it goes
    with it, and one unreadable price costs that price alone.
    """
    if not isinstance(day, Mapping):
        return None

    def record(keys: tuple[str, ...], absent: dict[str, float]) -> dict[str, float]:
        try:
            part = {key: float(day.get(key, 0.0)) for key in keys}
        except (TypeError, ValueError, OverflowError):
            return absent
        return part if admit(part) else absent  # finite, and in its domain

    streak = record(("free_streak",), {"free_streak": 0.0})
    if "day" not in day or not admit(stamp := {"day": str(day["day"])}):
        return streak
    energy = record(("kwh", "sek"), {})  # empty: unreadable
    bought = _stored_bought(day.get("bought"), admit) if energy else {}
    return {
        **stamp, **(energy or {"kwh": 0.0, "sek": 0.0}),
        **record(("spot_sum", "spot_h"), {"spot_sum": 0.0, "spot_h": 0.0}),
        **({"bought": bought} if bought else {}), **streak,
    }


def day_drivers(book: Mapping[str, Any], mean_spot: float, sample: float) -> dict[str, float]:
    """One priced day's ``sample`` split into its signed drivers.

    ``cheap_hours``, the energy bought below ``mean_spot``, pushes the grade
    up, ``dear_hours`` down; a clipped sample scales both, and one of 0 leaves
    both at 0. They sum to it when ``bought`` holds all the day's energy: what
    a stored book lost, or kept no price for, is left to ``published``.
    """
    saved = dict.fromkeys(CODES, 0.0)
    for price, (kwh_at, sek_at) in book.get("bought", {}).items():
        saved["cheap_hours" if float(price) < mean_spot else "dear_hours"] += mean_spot * kwh_at - sek_at
    total = mean_spot * finite_float(book.get("kwh"), 0.0) - finite_float(book.get("sek"), 0.0)
    scale = sample / total if sample > 0.0 and total > 0.0 else 0.0
    return {code: value * scale for code, value in saved.items()}


def fold(drivers: dict[str, float], grade: float | None, book: Mapping[str, Any], mean_spot: float) -> float:
    """Fold one priced day into ``grade`` (None seeds it) and ``drivers``; the new grade."""
    paid_mean = finite_float(book.get("sek"), 0.0) / finite_float(book.get("kwh"), 0.0)
    saved_fraction = 1.0 - paid_mean / mean_spot
    sample = float(np.clip(saved_fraction / FULL_SAVING, 0.0, 1.0)) * 100.0
    day = day_drivers(book, mean_spot, sample)
    if grade is not None:
        sample = (1.0 - SCORE_ALPHA) * grade + SCORE_ALPHA * sample
        day = {
            code: (1.0 - SCORE_ALPHA) * finite_float(drivers.get(code), 0.0) + SCORE_ALPHA * value
            for code, value in day.items()
        }
    drivers.clear()
    drivers.update(day)
    return sample


def published(drivers: Mapping[str, float], grade: float | None) -> list[dict[str, Any]]:
    """The published drivers of ``grade``: none without one.

    What the held drivers do not account for -- a grade folded before they
    were kept, or energy the day book held no price for -- is
    ``earlier_days``, decaying with the EMA.
    """
    if grade is None:
        return []
    points = {code: finite_float(drivers.get(code), 0.0) for code in CODES}
    points["earlier_days"] = grade - REFERENCE - sum(points.values())
    return [{"code": code, "points": value} for code, value in points.items()]


def restore(drivers: dict[str, float], stored: Any, admitted: Callable[[Any], bool]) -> None:
    """Adopt into ``drivers`` what ``as_stored`` wrote, when the store ``admitted`` it."""
    if isinstance(stored, Mapping) and admitted(stored):
        drivers.clear()
        drivers.update({code: float(stored[code]) for code in CODES if code in stored})


def as_stored(drivers: Mapping[str, float], grade: float | None) -> dict[str, float]:
    """The drivers to persist beside ``grade``: none without one."""
    return dict(drivers) if grade is not None else {}
