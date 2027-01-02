"""One CUSUM primitive for every drift detector in the program (v4.0.0 T4).

Three places need "this signal has been consistently off for a while":
the open-window detector (#26, °C residuals over minutes-to-hours), the
compressor-health watch (#12, relative COP shortfall over weeks) and the
snapshot insurance's bias test (#42, days). Each hand-rolls badly — a
threshold on a single sample false-alarms on noise, a plain mean forgets
the recent past. CUSUM is the standard answer: accumulate the evidence
beyond a per-sample allowance, trip on the accumulated total, and a noisy
but centred signal accumulates nothing.

The primitive is deliberately tiny and fully serialisable; the users
choose thresholds in their own units and own their consequences (freeze,
repair issue, rollback). Symmetry with ``external_heat.py``'s detector
pattern: evidence strings, explicit release, nothing actuates from here.
"""
from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone, tzinfo
from functools import lru_cache
from typing import Any, Final

import numpy as np

from .const import finite_float, typed_number

#: The statistic is capped at this multiple of the threshold. Without a
#: cap, every sample of a long-lived condition keeps accumulating, and the
#: release lag grows with how long the condition lasted — an 8-hour open
#: window would freeze learning for two extra days after it closed.
STAT_CAP_FACTOR = 1.5
#: The tracked reference's prior variance per coefficient (per unit
#: residual variance, so the prior weighs as one sample: the first few
#: samples are a plain least-squares fit); forgetting may inflate each
#: variance back to it and no further -- without the cap, days with a
#: regressor held still wind its slope's variance up until a single
#: sample can swing it.
REFERENCE_PRIOR_COV = 1.0


def utc_instant(value: datetime) -> datetime:
    """``value`` as an aware UTC instant: naive is read as UTC, aware is converted.

    This is the package's one reading of a naive instant's zone (round-11
    D7-s3-04). The stored and solver stamps are UTC-walked, so a naive one is
    UTC, never the host's zone. ``open_meteo`` read it with ``astimezone`` and
    landed nine hours off under a Tokyo host.
    """
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


#: The instants a UTC datetime can hold. An aware stamp outside them has no
#: UTC conversion (it raises ``OverflowError``); comparing is exact and does not.
_UTC_MIN: Final = utc_instant(datetime.min)
_UTC_MAX: Final = utc_instant(datetime.max)


def comparable_ts(
    raw: Any,
    reference: datetime,
    *,
    local_fn: Callable[[datetime], datetime] | None = None,
    naive_zone: tzinfo | None = None,
) -> datetime | None:
    """Parse a timestamp so it can be ordered against ``reference``.

    A naive stamp against an aware reference is read in ``naive_zone`` when
    given, else UTC; an aware stamp against a naive reference uses ``local_fn``
    or its own wall clock. Returns ``None`` if parsing or UTC conversion
    overflows.
    """
    ts = stored_instant(raw, naive_zone=None)
    if ts is None:
        return None
    if ts.tzinfo is None and reference.tzinfo is not None:
        res = ts.replace(tzinfo=naive_zone) if naive_zone is not None else utc_instant(ts)
        try:
            utc_instant(res)
        except OverflowError:
            return None
        return res
    if ts.tzinfo is not None and reference.tzinfo is None:
        try:
            return (local_fn(ts) if local_fn is not None else ts).replace(tzinfo=None)
        except OverflowError:
            return None
    return ts


def utc_elapsed_seconds(newer: datetime, older: datetime) -> float:
    """Seconds between two stamps as instants (round-9 D14-s4-01, P7).

    Two aware stamps that share Home Assistant's one ZoneInfo object subtract
    as wall clock in CPython, an hour off across a DST transition; converting
    both to UTC first measures the instants. A naive pair keeps its wall
    difference, which is what the identity-zone test clock means by it.
    """
    return (utc_instant(newer) - utc_instant(older)).total_seconds()


def opens_day(day: str, last_day: str) -> bool:
    """Whether ISO date ``day`` is a day a daily count has not seen, ``last_day`` being the last it did.

    A clock set back over midnight returns to a day already counted (D14-s1-75). A last day more
    than one ahead was stamped by a wrong clock, not stepped back from: counting resumes at once.
    """
    if day > last_day:
        return True
    try:
        return (date.fromisoformat(last_day) - date.fromisoformat(day)).days > 1
    except ValueError:
        return True  # an unreadable stamp has counted nothing


#: The drift watch reads the room promises made these many hours ahead, two of
#: ``LEAD_BUCKETS``. A house moves slowly, so a badly wrong heat loss is a small
#: error an hour on (D15-s2-05); a day on, the forecast's error joins it
#: (``dev/audit/harnesses/r13_learner_laws.py --drift``). The long one is read
#: where the plan decides the heat. There the short one can prove the model wrong,
#: and never right: it is small whatever the loss.
DRIFT_LEADS_H = (12.0, 1.0)
#: A day's mean error beyond this is out of band, °C.
BIAS_BAND_C = 0.5
#: ... and judges a day on at least this many of them settling in it: half of
#: what the longest planning interval, two hours, files.
DRIFT_MIN_PROMISES = 6


@dataclass
class DriftDays:
    """Per local date and lead: the summed signed error, °C, of the promises settled, and how many.

    Today's and the day before's are kept. Each day stands alone, so neither
    its entry into nor its exit from the drift band waits on older samples
    (D15-s2-04).
    """

    days: dict[str, dict[float, tuple[float, int]]] = field(default_factory=dict)
    #: The leads judged (:meth:`follow`).
    leads_h: tuple[float, ...] = DRIFT_LEADS_H
    #: Every interval since this instant let the house's loss show, as far as the watch has
    #: seen; ``None``: unwatched. In memory: what ran over a restart is unknown.
    clean_since: datetime | None = None
    #: Whether the home was away at the last interval's close.
    away: bool = False

    def follow(self, now: datetime, clean: bool, decided: bool, away: bool) -> None:
        """Close one interval: ``clean``, the room moved in it by the plan's heat and the house's
        loss alone; ``decided``, the plan decides the pump's heat in this house. Where it does
        not, the pump's own choices would be most of a long promise's error. Leaving and coming home
        (``away`` turns) put a new plan in force, which the promises before it do not know."""
        since = not_ahead(self.clean_since, now)
        self.clean_since = since if clean and away == self.away and since is not None else now
        self.away = away
        self.leads_h = DRIFT_LEADS_H if decided else DRIFT_LEADS_H[1:]

    def settle(self, target: datetime, lead_h: float, today: date, error_c: float) -> None:
        """Note a matured promise for ``target`` if its lead is judged and every interval
        since it was made was clean."""
        if lead_h in self.leads_h and self.clean_since is not None and utc_elapsed_seconds(target, self.clean_since) >= lead_h * 3600.0:
            self.note(today, lead_h, error_c)

    def note(self, today: date, lead_h: float, error_c: float) -> None:
        """Add one settled promise's error, predicted less measured."""
        by_lead = self.days.setdefault(today.isoformat(), {})
        total, count = by_lead.get(lead_h, (0.0, 0))
        by_lead[lead_h] = (total + error_c, count + 1)
        for old in sorted(self.days)[:-2]:
            del self.days[old]

    def closed_day_error(self, today: date) -> float | None:
        """The mean error of the day before ``today``, °C, by the longest lead of which
        ``DRIFT_MIN_PROMISES`` settled. ``None`` where that day says nothing: no such lead, or
        a small error of the short one where the long one is the judge."""
        by_lead = self.days.get((today - timedelta(days=1)).isoformat(), {})
        judged = next(((lead, total / count) for lead in DRIFT_LEADS_H for total, count in [by_lead.get(lead, (0.0, 0))]
                       if count >= DRIFT_MIN_PROMISES), None)
        if judged is None or (judged[0] != self.leads_h[0] and abs(judged[1]) <= BIAS_BAND_C):
            return None
        return judged[1]

    def as_dict(self) -> dict[str, list[list[float]]]:
        return {day: [[lead, round(total, 3), count] for lead, (total, count) in by_lead.items()] for day, by_lead in self.days.items()}

    @classmethod
    def from_dict(cls, raw: Any) -> "DriftDays":
        """The readable rows of a stored record; a bad one is dropped."""
        out = cls()
        for day, rows in raw.items() if isinstance(raw, dict) else ():
            for row in rows if isinstance(rows, list) else ():
                try:
                    date.fromisoformat(day)
                    lead, total, count = float(row[0]), float(row[1]), int(row[2])
                except (TypeError, ValueError, OverflowError, IndexError, KeyError):
                    continue
                if lead in DRIFT_LEADS_H and np.isfinite(total) and count >= 1:
                    out.days.setdefault(day, {})[lead] = (total, count)
        return out


def departed(marks: Iterable[tuple[str, datetime | None]], since: datetime | None) -> str | None:
    """The first of ``marks`` a sample opened at ``since`` reaches back over, or ``None``.

    A mark is a way the pump runs other than commanded and the last instant it
    did. The sample ends now, so that instant alone decides, however many
    cycles the sample spans. An unknown start (``None``) reaches over any mark.
    """
    return next((why for why, at in marks if at is not None and (since is None or utc_elapsed_seconds(at, since) >= 0.0)), None)


def not_ahead(stamp: datetime | None, now: datetime) -> datetime | None:
    """``stamp``, or ``now`` where it is ahead of it: the clock was set back since.

    An age limit counted from the stamp then runs out after the limit, not
    after the limit plus the step.
    """
    return now if stamp is not None and utc_elapsed_seconds(now, stamp) < 0.0 else stamp


def utc_shift(when: datetime, delta: timedelta) -> datetime:
    """``when + delta`` as real elapsed time, returned in ``when``'s zone.

    ``+`` on a zoned stamp adds wall clock: across the autumn fold a 2 h lead
    lands 3 h later. Adding in UTC and converting back keeps the label a real
    instant (the same walk ``drift.utc_step_starts`` makes); a naive stamp keeps
    the plain addition.
    """
    if when.tzinfo is None:
        return when + delta
    return (when.astimezone(timezone.utc) + delta).astimezone(when.tzinfo)


def utc_step_starts(
    start: datetime, n: int, step: timedelta, offset: int = 0
) -> list[datetime]:
    """The start of steps ``offset`` .. ``offset + n - 1``, walked in UTC.

    The one horizon clock: the optimizer's horizon, the coordinator's
    forecast and price grids, and the silent-mode schedule all read it
    (#1741), so no two of them can label one step differently. Adding a
    wall-clock step invents the spring DST gap and stretches the autumn
    overlap into a 75-minute step; walking the count in UTC keeps every label
    a real instant, converted back to ``start``'s zone. A naive ``start``
    keeps the wall-clock walk, so unzoned fixtures stay byte-identical.
    """
    tz = start.tzinfo
    if tz is None:
        return [start + step * (offset + i) for i in range(n)]
    base = start.astimezone(timezone.utc)
    return [(base + step * (offset + i)).astimezone(tz) for i in range(n)]


@lru_cache(maxsize=2048)
def _parsed(text: str) -> datetime:
    """``text`` as it reads, kept: the same rows of prices and weather are read many times a cycle."""
    return datetime.fromisoformat(text.strip())


def stored_instant(
    raw: Any, naive_zone: tzinfo | None = timezone.utc
) -> datetime | None:
    """The stored-instant rule: a persisted instant loads aware, or not at all.

    Every consumer diffs a loaded instant against an aware ``now``, so a naive
    one raised ``TypeError`` on every cycle until something rewrote the leaf
    (round 9, D1-s1-01, D1-s3-01). A naive instant is read in ``naive_zone``:
    Home Assistant's configured zone where the loader can see it (the clock
    that reads the value back is in that zone, and a typed time is the user's
    wall clock), UTC in a pure loader that cannot (``Cusum``'s legacy rule).
    Anything that does not parse, or whose UTC conversion leaves datetime's
    representable range, is ``None``. The zone and range are what this decides;
    how far ahead a stored instant may lie is the store boundary's.
    """
    if isinstance(raw, datetime):
        when = raw
    elif isinstance(raw, str):
        try:
            when = _parsed(raw)
        except (ValueError, OverflowError):
            return None
    else:
        return None
    result = (
        when
        if when.tzinfo is not None or naive_zone is None
        else when.replace(tzinfo=naive_zone)
    )
    # An offset is under a day: only the calendar's end years can leave the range.
    if result.tzinfo is not None and not 1 < result.year < 9999 and not _UTC_MIN <= result <= _UTC_MAX:
        return None
    return result


def stored_age_seconds(raw: Any, now: datetime) -> float | None:
    """Seconds from a stored instant to ``now``, or ``None``.

    An instant that does not parse has no age, and one ahead of ``now`` has an
    unknowable one, never 0 (#775's rule).
    """
    when = stored_instant(raw)
    if when is None:
        return None
    age = utc_elapsed_seconds(now, when)
    return age if age >= 0.0 else None


#: Evidence lines a detector keeps, newest last.
EVIDENCE_KEEP = 6


class EvidenceNotes:
    """The evidence log a detector publishes: timestamped lines, the newest few kept.

    The one owner of the line's shape and of the cap (round-11 D7-s1-05, the
    ``note`` arm). The drift detectors, the peak guard and the coordinator's
    immersion inference publish the same list, so they write it through the
    same method; each subclass declares its own ``evidence`` field.
    """

    evidence: list[str]

    def note(self, when: datetime, text: str) -> None:
        """Append ``text`` stamped ``when``, keeping the newest :data:`EVIDENCE_KEEP`."""
        self.evidence.append(f"{when.isoformat(timespec='seconds')}: {text}")
        del self.evidence[:-EVIDENCE_KEEP]


@dataclass
class EvidenceLog(EvidenceNotes):
    """An evidence log with no detector state around it: the coordinator's
    immersion inference keeps its trail here rather than trimming its own list."""

    evidence: list[str] = field(default_factory=list)


@dataclass
class Cusum(EvidenceNotes):
    """A one-sided CUSUM with a drift allowance and hysteresis release.

    ``update`` folds one residual; the statistic accumulates
    ``side·residual − drift`` clipped at zero, trips at ``threshold`` and
    releases when it falls back under ``release`` (default: a quarter of
    the threshold, so a detector does not chatter at the trip line). With
    ``reference_hours`` set it folds the departure from the signal's own
    tracked level instead, for a signal whose zero is not its normal.
    """

    #: Accumulated evidence at which the detector trips.
    threshold: float
    #: Per-sample allowance: ordinary noise must accumulate nothing.
    drift: float
    #: +1 watches positive residuals, -1 negative.
    side: int = 1
    #: Release level; None means threshold / 4.
    release: float | None = None
    stat: float = 0.0
    tripped: bool = False
    #: Human-readable trail, newest last, capped.
    evidence: list[str] = field(default_factory=list)
    #: When the detector was last fed a residual. A tripped detector that
    #: stops being fed (the signal that drives it vanished) must not stay
    #: latched forever — see ``release_if_starved``.
    last_fed: datetime | None = None
    #: Per-sample cap on the departure folded, so no single glitch can trip
    #: the detector alone. None: no cap.
    clip: float | None = None
    #: Hours over which the reference tracks what the signal normally
    #: reads. None: the reference is zero, for a signal centred by
    #: construction. Set, the statistic folds the departure from
    #: ``level + sum(slope_i * regressor_i)``, fitted by least squares that
    #: forget over this time constant: a bias the signal carries for days
    #: -- one that also scales with a regressor -- accumulates nothing, and
    #: only a change does.
    reference_hours: float | None = None
    #: The tracked ``[level, *slopes]`` (None until the first sample seeds
    #: it) and its covariance, row-major.
    reference: list[float] | None = None
    reference_cov: list[float] | None = None

    def update(
        self, when: datetime, residual: float, regressors: tuple[float, ...] = ()
    ) -> bool:
        """Fold one residual in; True when ``tripped`` changed.

        ``regressors`` are what a bias of the signal may scale with; only a
        tracked reference reads them.
        """
        if not (np.isfinite(residual) and all(np.isfinite(x) for x in regressors)):
            return False
        departure = self._departure(when, float(residual), regressors)
        self.last_fed = when
        signed = departure * (1 if self.side >= 0 else -1)
        self.stat = min(
            max(0.0, self.stat + signed - self.drift),
            self.threshold * STAT_CAP_FACTOR,
        )
        release_at = (
            self.release if self.release is not None else self.threshold / 4.0
        )
        if not self.tripped and self.stat >= self.threshold:
            self.tripped = True
            self.note(
                when,
                f"accumulated {self.stat:.2f} over threshold "
                f"{self.threshold:.2f}; tripped",
            )
            return True
        if self.tripped and self.stat <= release_at:
            self.tripped = False
            self.note(when, f"decayed to {self.stat:.2f}; released")
            return True
        return False

    def _departure(
        self, when: datetime, value: float, regressors: tuple[float, ...]
    ) -> float:
        """``value`` less the reference, clipped; the reference then moves.

        The departure is taken against the reference BEFORE this sample
        moves it, so a change shows in full on the sample that carries it.
        The first sample (or the first after the regressors change in
        number) seeds the level, clipped, with no slopes; each later one is
        a recursive least-squares step on the clipped departure, forgetting
        over the elapsed time, so a glitch drags the fit no further than it
        may push the statistic.
        """
        if self.reference_hours is None:
            return self._clipped(value)
        u = np.array((1.0, *(float(x) for x in regressors)))
        k = u.size
        if (
            self.reference is None or self.reference_cov is None
            or len(self.reference) != k or len(self.reference_cov) != k * k
        ):
            self.reference = [self._clipped(value)] + [0.0] * (k - 1)
            self.reference_cov = (np.eye(k) * REFERENCE_PRIOR_COV).ravel().tolist()
            return 0.0
        theta = np.array(self.reference)
        cov = np.array(self.reference_cov).reshape(k, k)
        departure = self._clipped(value - float(theta @ u))
        gap_h = (
            max(0.0, utc_elapsed_seconds(when, self.last_fed) / 3600.0)
            if self.last_fed is not None
            else 0.0
        )
        # Forget, then hold each coefficient's variance at the prior's: a
        # regressor that sits still (no sun for weeks) inflates only its own
        # slope's, never the forgetting the others need. D P D, D diagonal,
        # stays positive definite.
        cov = cov * float(np.exp(gap_h / self.reference_hours))
        shrink = np.sqrt(np.minimum(1.0, REFERENCE_PRIOR_COV / np.diag(cov)))
        cov = cov * np.outer(shrink, shrink)
        cov_u = cov @ u
        gain = cov_u / (1.0 + float(u @ cov_u))
        theta = theta + gain * departure
        cov = cov - np.outer(gain, cov_u)
        self.reference = theta.tolist()
        self.reference_cov = ((cov + cov.T) / 2.0).ravel().tolist()
        return departure

    def _clipped(self, value: float) -> float:
        if self.clip is None:
            return value
        return min(max(value, -self.clip), self.clip)

    def release_if_starved(self, now: datetime, max_gap_hours: float) -> bool:
        """Force-release a tripped detector nothing has fed for too long.

        The feed path can dry up while the latch holds — the open-window
        detector is fed from heat-loss residuals, which stop entirely in
        mild weather (indoor−outdoor below the learning threshold). With
        no residuals the condition that tripped it can no longer be
        observed either way, and staying latched would freeze every
        learner indefinitely. Returns True when it released.
        """
        if not self.tripped:
            return False
        if self.last_fed is None:
            # Unknown feed history (a pre-cap payload): start the clock
            # now rather than releasing on a guess.
            self.last_fed = now
            return False
        if utc_elapsed_seconds(now, self.last_fed) < max_gap_hours * 3600.0:
            return False
        self.tripped = False
        self.stat = 0.0
        self.note(
            now,
            f"no residuals for {max_gap_hours:.0f} h; released as stale",
        )
        return True

    def as_dict(self) -> dict[str, Any]:
        data = {
            "stat": round(self.stat, 4),
            "tripped": self.tripped,
            "evidence": list(self.evidence),
            "last_fed": (
                self.last_fed.isoformat() if self.last_fed is not None else None
            ),
        }
        if self.reference_hours is not None:
            # Only a tracked detector persists a fit: the zero-referenced
            # one's payload is the same as before the reference existed.
            data["reference"] = (
                [round(v, 6) for v in self.reference]
                if self.reference is not None else None
            )
            data["reference_cov"] = (
                [round(v, 9) for v in self.reference_cov]
                if self.reference_cov is not None else None
            )
        return data

    def load(self, data: dict[str, Any] | None) -> None:
        """Restore state; thresholds stay code-owned, never persisted."""
        if not isinstance(data, dict):
            return
        try:
            self.stat = min(max(0.0, float(data.get("stat", 0.0))), self.threshold * STAT_CAP_FACTOR)
        except (TypeError, ValueError, OverflowError):
            self.stat = 0.0
        # `is True`, not truthiness: a corrupt payload ("tripped": "yes")
        # must load as a quiet detector, not a latched one.
        self.tripped = data.get("tripped") is True
        raw = data.get("evidence")
        if isinstance(raw, list):
            self.evidence = [str(e) for e in raw[-EVIDENCE_KEEP:]]
        raw_fed = data.get("last_fed")
        if isinstance(raw_fed, str):
            self.last_fed = stored_instant(raw_fed)
        # A missing or corrupt reference re-seeds at the next sample: a
        # payload from before it existed loads exactly like a fresh one.
        ref = _finite_floats(data.get("reference"))
        cov = _finite_floats(data.get("reference_cov"))
        if (
            ref and cov and len(cov) == len(ref) ** 2
            and all(abs(v) <= REFERENCE_PRIOR_COV for v in cov)
            and _positive_definite(cov, len(ref))
        ):
            self.reference, self.reference_cov = ref, cov
        else:
            self.reference, self.reference_cov = None, None


def _finite_floats(raw: Any) -> list[float] | None:
    """``raw`` as a list of finite floats, or None (a bool is not a number)."""
    if not isinstance(raw, list):
        return None
    vals = [number for v in raw if (number := finite_float(typed_number(v))) is not None]
    return vals if len(vals) == len(raw) else None


def _positive_definite(flat: list[float], k: int) -> bool:
    """Whether ``flat`` is a symmetric positive-definite k x k matrix."""
    m = np.array(flat).reshape(k, k)
    if not np.allclose(m, m.T):
        return False
    try:
        np.linalg.cholesky(m)
    except np.linalg.LinAlgError:
        return False
    return True
