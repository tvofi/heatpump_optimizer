"""The detectors of snow, heater and outage, each the one owner of what it remembers between cycles.

A detector is told what a cycle read and answers; nothing outside it writes its memory.
"""
from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any

from .const import (
    OUTAGE_DHW_DELAY_MINUTES,
    OUTAGE_GAP_MINUTES,
    OUTAGE_RECOVERY_HOURS,
    SNOW_HEAVY_CM,
    SNOW_ROOF_DAYS,
    finite_float,
)
from .drift import EvidenceLog, stored_instant, utc_elapsed_seconds, utc_shift


def _restored_instant(raw: Any, kept: datetime | None) -> datetime | None:
    """A stored ISO instant: ``kept`` where none is stored, None where it does not parse."""
    if not isinstance(raw, str):
        return kept
    return stored_instant(raw, naive_zone=None)


@dataclass
class RoofSnow:
    """#30's roof-snow memory: a decaying accumulator of snowfall and the instant it last crossed "heavy".

    Weather memory, not learning; stored so a restart mid-snow does not brighten the roof.
    """

    accum_cm: float = 0.0
    read_at: datetime | None = None
    heavy_at: datetime | None = None

    def observe(self, now: datetime, rate_cm_h: float) -> bool:
        """Fold this cycle's snowfall rate; True while solar should be damped.

        A 24-hour decaying accumulator trips the "roof snowed over"
        assumption at SNOW_HEAVY_CM, which then holds for SNOW_ROOF_DAYS.
        """
        if self.read_at is not None:
            gap_h = max(0.0, utc_elapsed_seconds(now, self.read_at) / 3600.0)
            # Decay over the FULL gap -- clamping it would keep two-day-old
            # snow "fresh" forever -- but credit new fall only for a bounded
            # window, so a long outage cannot book a blizzard from one rate
            # sample.
            self.accum_cm *= math.exp(-gap_h / 24.0)
            self.accum_cm += rate_cm_h * min(gap_h, 6.0)
        self.read_at = now
        if self.accum_cm >= SNOW_HEAVY_CM:
            self.heavy_at = now
        return self.heavy_at is not None and utc_elapsed_seconds(now, self.heavy_at) < SNOW_ROOF_DAYS * 86400.0

    def stored(self) -> dict[str, Any]:
        """Its part of the learners' document."""
        return {
            "snow_accum_cm": round(self.accum_cm, 3),
            "snow_accum_last": None if self.read_at is None else self.read_at.isoformat(),
            "last_heavy_snow": None if self.heavy_at is None else self.heavy_at.isoformat(),
        }

    def restore(self, stored: Mapping[str, Any]) -> None:
        """The accumulator's clock comes back too: without it a restart after a multi-day
        outage skipped the decay, and stale accumulation could trip the damping again."""
        self.accum_cm = max(0.0, finite_float(stored.get("snow_accum_cm"), 0.0))
        self.heavy_at = _restored_instant(stored.get("last_heavy_snow"), self.heavy_at)
        self.read_at = _restored_instant(stored.get("snow_accum_last"), self.read_at)


@dataclass
class ImmersionWatch:
    """#11: the immersion element announces itself as measured power beyond what the compressor can draw.

    Two agreeing samples latch, two clear ones release, so one meter spike does nothing. ``events`` holds each
    latch and each run of a mapped booster (#1067), at most the last 20; a booster never touches the latch,
    which is the meter's: a flag cannot release it.
    """

    active: bool = False
    log: EvidenceLog = field(default_factory=EvidenceLog)
    events: list[str] = field(default_factory=list)
    _over: int = 0
    _clear: int = 0

    def observe(self, now: datetime, over: bool, measured_kw: float | None, nameplate_kw: float) -> bool:
        """Fold one reading; True on the sample that latches."""
        self._over, self._clear = (self._over + 1, 0) if over else (0, self._clear + 1)
        if over and not self.active and self._over >= 2:
            self.active = True
            self.log.note(
                now, f"measured {measured_kw:.1f} kW over {nameplate_kw:.1f} kW nameplate; immersion element running")
            self.record(now)
            return True
        if self.active and self._clear >= 2:
            self.active = False
            self.log.note(now, "draw back under nameplate; released")
        return False

    def record(self, at: datetime) -> None:
        """One rescue, by the element or by a mapped booster, keeping the last 20 (#4434)."""
        self.events = [*self.events, at.isoformat()][-20:]

    def restore(self, events: list[str]) -> None:
        """Take over the events a store held."""
        self.events = events

    def since(self, cutoff: datetime) -> int:
        """How many events lie at or after ``cutoff``."""
        stamps = (stored_instant(raw, cutoff.tzinfo) for raw in self.events)
        return sum(1 for when in stamps if when is not None and utc_elapsed_seconds(when, cutoff) >= 0.0)


def outage_reading(
    last_tick_iso: str | None, now: datetime, ahead: bool, limit_min: float = OUTAGE_GAP_MINUTES
) -> str | None:
    """What reads as an outage at this restart, or None (#22).

    A gap past ``limit_min`` does. So does a heartbeat ahead of the
    clock (one that ran ahead, or was set back): its gap is unknowable, and
    the store has bounded it to ``now``, so ``ahead`` carries what the bound
    hid, while a raw stamp ahead of ``now`` reads the same way (tvofi, card
    C13: #775's rule).
    """
    last = stored_instant(last_tick_iso, now.tzinfo)
    if last is None:
        return None
    gap_minutes = utc_elapsed_seconds(now, last) / 60.0
    if ahead or gap_minutes < 0.0:
        return "A heartbeat ahead of the clock"
    if gap_minutes <= limit_min:
        return None
    return f"Update gap of {gap_minutes:.0f} minutes"


@dataclass
class PowerCut:
    """The recovery after a power cut (#22): until when it staggers the start, and hot water behind space heating."""

    recovery_until: datetime | None = None
    dhw_until: datetime | None = None

    def begin(self, now: datetime) -> None:
        """Open both windows."""
        self.recovery_until = utc_shift(now, timedelta(hours=OUTAGE_RECOVERY_HOURS))
        self.dhw_until = utc_shift(now, timedelta(minutes=OUTAGE_DHW_DELAY_MINUTES))

    def recovering(self, now: datetime) -> bool:
        """Whether the staggered recovery is under way."""
        return self.recovery_until is not None and utc_elapsed_seconds(self.recovery_until, now) > 0

    def queues_dhw(self, now: datetime) -> bool:
        """Whether hot water still waits behind space heating."""
        return self.dhw_until is not None and utc_elapsed_seconds(self.dhw_until, now) > 0


@dataclass
class FeedOutage:
    """A feed that answers or does not: the failed cycles since it last did, and when they began."""

    cycles: int = 0
    since: datetime | None = None
    #: One reauthentication flow per outage (D10-08).
    reauth_asked: bool = False

    def failed(self, now: datetime) -> int:
        """Count one failed cycle; how many there are now."""
        self.cycles += 1
        if self.since is None or utc_elapsed_seconds(now, self.since) < 0.0:
            self.since = now  # not ahead: the clock may have been set back since the outage began
        return self.cycles

    def ask_reauth(self) -> bool:
        """Whether to start the flow: True once per outage."""
        first, self.reauth_asked = not self.reauth_asked, True
        return first

    def recovered(self) -> int:
        """Close the outage; the failed cycles it lasted."""
        cycles, self.cycles, self.since, self.reauth_asked = self.cycles, 0, None, False
        return cycles

    def stale_hours(self, now: datetime) -> float | None:
        """How long the feed has failed; None while it answers, or where the clock was set back since."""
        age_s = None if self.since is None else utc_elapsed_seconds(now, self.since)
        return None if age_s is None or age_s < 0.0 else round(age_s / 3600.0, 1)
