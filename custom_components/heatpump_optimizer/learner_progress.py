"""How far each thermal learner has come, and the one honest ETA (R10-IDENT Q3).

A learner whose target moves (the season, the coupling between learners)
has no honest "days until converged": the round-10 study scored count and
drift ETAs against the true settle day on synthetic plants and found both
13-37 days early. What a learner CAN say is which phase it is in:

* ``counting``: a gate opens at a sample count -- the house learner's
  convergence predicate, the solar aperture's minimum sample count, the
  internal-gains learner's wait on the heat-loss level. A count reached at
  a measured rate is the one honest day figure, so ``eta_days`` is set
  here and nowhere else.
* ``settling``: past every gate, the value is measurement and still moving.
  ``progress`` is the fraction of the learner's EWMA walk traversed --
  how much of the value is measurement rather than prior -- never a time.
* ``waiting``: nothing was counted over the rate window and the weather
  blocks the learner's own sample gate right now (``waiting_for``).
* ``frozen``: a space boost, or the slab heat it left behind, holds the
  learner; ``frozen_until`` is when that ends, ``None`` while unknown.
* ``off``: disabled, or not measurable on this install.

A read-only view: the coordinator passes the learners' counts, the freezes
and the weekly snapshot ring, and this module computes.
"""
from __future__ import annotations

import logging
import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from .const import SOLAR_APERTURE_ALPHA, SOLAR_APERTURE_MIN_IRRADIANCE, SOLAR_APERTURE_MIN_SAMPLES
from .drift import stored_instant, utc_elapsed_seconds
from .fabric_learning import (
    HOUSE_LOSS_MIN_DELTA,
    house_loss_confidence,
    house_loss_converged,
    internal_gains_gate_open,
    learned_zone_temperature,
)
from .payload import LearnerProgress
from .thermal_model import ThermalParameters, ThermalState, is_sunlit_interval
from .zone_groups import zone_place, zone_temperatures
from .zone_learning import LOWER, split_keys, split_zones

_LOGGER = logging.getLogger(__name__)

#: A snapshot younger than this gives no rate: a day is the shortest window
#: that spans one night and one noon, the dark and sunlit gates' cycle.
MIN_RATE_WINDOW_DAYS = 1.0

#: Where each learner's sample count sits in the thermal-learning payload
#: a snapshot stores under ``learners`` (``ThermalLearning.payload``). A zone group's is by its id.
SNAPSHOT_COUNT_PATHS: Mapping[str, tuple[str, ...]] = {
    "house": ("house_heat_loss_samples",),
    "lower": ("lower_floor_loss_samples",),
    "solar": ("solar_aperture", "n"),
}


@dataclass(frozen=True)
class LearnerInputs:
    """One learner as its owner sees it, passed in by the coordinator."""

    #: False: disabled, or not measurable on this install.
    enabled: bool
    samples: int
    #: The learner's own gate predicate on its sample count, or None when
    #: nothing opens at a count.
    gate: Callable[[int], bool] | None
    #: The fraction of the learner's EWMA walk a count has traversed, by
    #: the learner's own law, or None where no count of the walk exists.
    walked: Callable[[int], float] | None
    #: What the weather must do before the sample gate admits one now.
    blocked_by: str | None
    #: Samples per day over the rate window, None while unmeasured.
    rate_per_day: float | None


def snapshot_rates(
    snapshots: Sequence[Mapping[str, Any]],
    now: datetime,
    counts: Mapping[str, int],
    paths: Mapping[str, tuple[str, ...]] = SNAPSHOT_COUNT_PATHS,
) -> dict[str, float | None]:
    """Samples per day since the newest snapshot at least a day old.

    A snapshot stamped ahead of ``now`` has an unknowable age and is passed
    over; a count below the snapshot's (a restore, a reset) reads as a
    negative rate, which ``learner_progress`` treats as nothing counted.
    """
    rates: dict[str, float | None] = dict.fromkeys(counts)
    # Declared, not inferred: mypy 2.4's reversed() overload reads Any out of
    # a sequence whose element type holds Any.
    snap: Mapping[str, Any]
    for snap in reversed(snapshots):
        taken = stored_instant(snap.get("taken_at"))
        if taken is None:
            continue
        days = utc_elapsed_seconds(now, taken) / 86400.0
        if days < MIN_RATE_WINDOW_DAYS:
            continue
        for name, now_n in counts.items():
            then = _snapshot_count(snap, paths[name])
            if then is not None:
                rates[name] = (now_n - then) / days
        break
    return rates


def _snapshot_count(snap: Mapping[str, Any], path: tuple[str, ...]) -> float | None:
    """The sample count at ``path`` in a snapshot, None if absent or malformed."""
    value: Any = snap
    for key in ("learners", "thermal_learning", *path):
        if not isinstance(value, Mapping):
            return None
        value = value.get(key)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value) if math.isfinite(value) else None


def gate_count(gate: Callable[[int], bool], samples: int, horizon: int = 10_000) -> int | None:
    """The first count at or above ``samples`` the gate admits, None past ``horizon``.

    Searched on the predicate itself, so no second spelling of the
    learner's threshold exists. Every gate here is monotone in the count and
    opens within a few hundred samples; the horizon, months of samples at any
    rate a learner folds, turns a gate that never opens into "no gate" rather
    than an endless search. A negative count is the gate's own to clamp.
    """
    return next((n for n in range(samples, samples + horizon) if gate(n)), None)


#: The freeze the learners obey: ``(reason, end)`` -- ``_learning_frozen``'s
#: answer and when it ends, ``None`` where the reason has no known end.
Freeze = tuple[str, datetime | None]


def pauses(reason: str | None) -> bool:
    """Whether a ``_learning_frozen`` reason shows the learner as ``frozen``.

    The census of every reason ``_learning_frozen`` and ``_tail_freeze`` can
    return. Shown, the reason in ``waiting_for``: the boost (``boost_space``,
    with an end where one is known), an open window (``ventilation``) and an
    unusable reading (``<problem>:<entity key>``, but not ``not_configured:``). Each holds the learner
    until something changes, and a count that stands still hides it. Kept as
    the count: the early cut-off (one interval, gone next cycle), the
    unmetered-power freeze and an unread room (a property of the install that
    never ends, so a pause would promise a resume). So are the plant states the
    heat pump itself signals (external heat, defrost, fault), which come and
    go within cycles. Which learner a reason holds is not this census's: each
    card learner reads only the record of the learner it folds in
    (:data:`HELD_BY`).
    """
    if reason is None:
        return False
    if reason in ("boost_space", "ventilation"):
        return True
    problem, _, key = reason.partition(":")
    return bool(key) and problem != "not_configured"


#: Each card learner and the learner whose freeze holds it. The solar aperture
#: (``ThermalLearning._fold_aperture``) and the internal gains (``ThermalLearning._fold_gains``)
#: fold inside the house learner's cycle, behind its freeze gate, so the house
#: learner's freeze is theirs; no other learner's record reaches a card learner.
HELD_BY: Mapping[str, str] = {"house": "house", "lower": "lower", "solar": "house", "gains": "house"}


class FreezeRecord(dict[str, str]):
    """The freeze each learner recorded this cycle, by learner, in recording order.

    One learner's unusable probe is its own: a shared slot handed the last
    learner's reason to every learner on the card (a lower-floor probe paused
    the house learner, which never freezes on it).
    """

    def note_freeze(self, learner: str, reason: str) -> None:
        """``learner`` froze on ``reason``; it becomes the last one recorded."""
        self.pop(learner, None)
        self[learner] = reason

    @property
    def last(self) -> str | None:
        """The reason recorded last this cycle (the published ``learner_freeze_reason``)."""
        return next(reversed(self.values()), None)


def log_skip(clean: bool, what: str, why: str, *args: object) -> bool:
    """At DEBUG: why ``what`` took no sample this cycle; returns ``clean`` unchanged.

    The learners refuse far more often than they fold, and a count that
    stands still says nothing about which gate held it. ``why`` is a
    ``%``-format and ``args`` its values, left to the logger so that nothing
    is formatted with DEBUG off.
    """
    _LOGGER.debug("No %s sample this cycle: " + why + "%s", what, *args, "" if clean else " (the open counter span is spoiled)")
    return clean


def _why_off(frozen: Freeze | None) -> str | None:
    """What an off learner still says: that its zone has no thermometer (``zone_learning.held_back``), which no resume follows."""
    return frozen[0] if frozen is not None and frozen[0].startswith("no_sensor:") else None


def learner_progress(learner: LearnerInputs, frozen: Freeze | None = None) -> LearnerProgress:
    """The phase, progress, wait and (counting only) ETA of one learner.

    ``frozen``: the answer the learners obey, ``None`` when nothing holds
    them. Ranked above the weather wait, below off: a frozen learner takes
    nothing whatever the weather does.
    """
    if not learner.enabled:
        return _status("off", None, _why_off(frozen), None, learner.samples, None)
    n = learner.samples
    # A rate of zero or below (a restore, a reset) is nothing counted.
    rate = learner.rate_per_day if (learner.rate_per_day or 0.0) > 0.0 else None
    needed = gate_count(learner.gate, n) if learner.gate is not None else None
    progress: float | None
    eta: float | None = None
    if needed is not None and needed > n:
        phase, progress = "counting", n / needed
        if rate is not None:
            eta = (needed - n) / rate
    else:
        phase = "settling"
        progress = learner.walked(n) if learner.walked is not None else None
    if frozen is not None and pauses(frozen[0]):
        until = frozen[1].isoformat() if frozen[1] is not None else None
        return _status("frozen", progress, frozen[0], None, n, needed, until)
    if learner.blocked_by is not None and rate is None:
        return _status("waiting", progress, learner.blocked_by, None, n, needed)
    return _status(phase, progress, None, eta, n, needed)


def _status(
    phase: str,
    progress: float | None,
    waiting_for: str | None,
    eta_days: float | None,
    samples: int,
    samples_needed: int | None,
    frozen_until: str | None = None,
) -> LearnerProgress:
    status: LearnerProgress = {
        "phase": phase,
        "progress": round(progress, 3) if progress is not None else None,
        "waiting_for": waiting_for,
        "eta_days": round(eta_days, 1) if eta_days is not None else None,
        "samples": int(samples),
        "samples_needed": samples_needed,
    }
    if phase == "frozen":
        status["frozen_until"] = frozen_until
    return status


def solar_aperture_walked(samples: int) -> float:
    """The aperture's EWMA walk: one ``SOLAR_APERTURE_ALPHA`` step per sample past its gate."""
    walk = max(0, samples - SOLAR_APERTURE_MIN_SAMPLES)
    return 1.0 - (1.0 - SOLAR_APERTURE_ALPHA) ** walk


def _colder(state: ThermalState, zone: float) -> str | None:
    """The house and lower folds' own ΔT gate, on the reading in force now."""
    return "colder" if zone - state.outdoor_temperature < HOUSE_LOSS_MIN_DELTA else None


def _loss_wait(state: ThermalState, zone: float) -> str | None:
    """What a heat-loss fold on ``zone`` waits for: that gate, then the folds' dark one (#2223)."""
    return _colder(state, zone) or ("darker" if is_sunlit_interval(state.solar_radiation) else None)


def _split_row(key: str) -> str:
    """The card row of the zone whose ratio is held at ``key``."""
    return "lower" if key == LOWER else zone_place(key)


def _split_rows(
    state: ThermalState, params: ThermalParameters, config: Any,
    splits: Mapping[str, tuple[int, str | None]], rates: Mapping[str, float | None],
) -> dict[str, tuple[LearnerInputs, Freeze | None]]:
    """The row of every zone in ``splits``, and what holds its ratio back; off where the house has no such zone or reads it nowhere."""
    air, sensed = dict(zip(split_keys(params), zone_temperatures(params, state)[0][1:].tolist())), {z.zone_id for z in split_zones(params, config)}
    # A group no thermometer reads says so itself: where none has one, the learner looks no further and holds nothing back.
    bare = {key: f"no_sensor:{key}" for key in air if key not in sensed and key != LOWER}
    return {
        name: (LearnerInputs(
            key in sensed, count, None, house_loss_confidence,  # the same HOUSE_LOSS_ALPHA step
            _loss_wait(state, air[key]) if key in air else None, rates[name]), (why, None) if why else None)
        for key, (count, held) in splits.items() for name, why in ((_split_row(key), bare.get(key, held)),)}


def learner_progress_view(
    state: ThermalState,
    params: ThermalParameters,
    config: Any,
    snapshots: Sequence[Mapping[str, Any]],
    now: datetime,
    samples: tuple[float, float, float],
    frozen: Mapping[str, Freeze | None] | None = None,
    groups: Mapping[str, tuple[int, str | None]] | None = None,
) -> dict[str, LearnerProgress]:
    """Each thermal learner's phase, progress and wait (R10-IDENT Q3).

    ``samples`` are the house, lower and solar learners' counts; a
    non-finite one (a corrupted store) counts as none. ``frozen``: the
    freeze each learner recorded this cycle, with its end, by learner; a
    card learner reads its own (``HELD_BY``).
    ``groups``: per zone group that has a ratio, its count and what holds it back.
    """
    counts = {
        name: int(n) if math.isfinite(n) else 0
        for name, n in zip(("house", "lower", "solar"), samples)
    } | {zone_place(group): count for group, (count, _held) in (groups or {}).items()}
    paths = {**{zone_place(group): ("zone_loss_samples", group) for group in groups or {}}, **SNAPSHOT_COUNT_PATHS}
    rates = snapshot_rates(snapshots, now, counts, paths)
    zones = _split_rows(state, params, config, {LOWER: (counts["lower"], None), **(groups or {})}, rates)
    house_air = learned_zone_temperature(state, params)
    house_cold, house_wait = _colder(state, house_air), _loss_wait(state, house_air)
    # The aperture folds inside the house learner, behind its ΔT gate and
    # ahead of its dark one.
    irradiance = float(state.solar_radiation or 0.0)
    solar_wait = "sunnier" if irradiance < SOLAR_APERTURE_MIN_IRRADIANCE else house_cold
    learners = {
        "house": LearnerInputs(
            True, counts["house"], house_loss_converged, house_loss_confidence,
            house_wait, rates["house"],
        ),
        "lower": zones["lower"][0],
        "solar": LearnerInputs(
            bool(config.solar_aperture_learning_enabled), counts["solar"],
            lambda n: n >= SOLAR_APERTURE_MIN_SAMPLES, solar_aperture_walked,
            solar_wait, rates["solar"],
        ),
        # Counts the house learner's samples until its gate opens; the profile
        # has no count of its own past it, so settling carries no progress.
        "gains": LearnerInputs(
            bool(config.internal_gains_learning_enabled), counts["house"],
            internal_gains_gate_open, None, house_wait, rates["house"],
        ),
    }
    held = dict(frozen or {})
    splits_frozen = held.get("lower")  # one freeze for every zone's ratio
    for name, (inputs, why) in zones.items():
        learners[name], held[name] = inputs, (splits_frozen if inputs.enabled else None) or why
    return {name: learner_progress(inputs, held.get(HELD_BY.get(name, name))) for name, inputs in learners.items()}
