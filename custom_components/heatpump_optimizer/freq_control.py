"""Inverter frequency: observe first, actuate only when told to (T7 #61).

Most heat pumps modulate on a compressor frequency the house never sees.
When a Modbus or ESPHome integration exposes that frequency as a ``number``
entity, two stages become possible, and the order is the whole design:

* **Observe** (the default whenever the entity is configured): learn a
  kW-per-Hz map — the envelope pattern again, per-decile buckets of the
  entity's own range — and publish what frequency the current plan's power
  WOULD ask for. No actuation of any kind. The map is evidence for the
  user's go/no-go, not a controller.
* **Control** (explicit opt-in, per install): write the recommendation via
  ``number.set_value``, rate-limited, clamped to the entity's own min/max,
  and watched — a reported frequency that diverges from the commanded one
  for three consecutive ticks means the hardware is not actually listening
  (wrong register, a pump in a protective mode, a write path that silently
  drops), and the only safe answer is to stand down to observe and say so.

The map deliberately does NOT feed the optimizer: applying a part-load COP
factor in observe mode would change plans with no actuation to realise
them, and even in control mode the plan stays power-denominated — control
only translates the plan's commanded kW into the Hz that delivers it.

Kept free of Home Assistant imports so it can be unit-tested directly.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from collections.abc import Awaitable, Mapping
from datetime import datetime
from typing import Any, Callable

import numpy as np

# The two stages live in const (entry_config parses them, and this module now
# reads thermal_model, which reads entry_config); re-exported here, explicitly,
# for the modules that import them from the frequency map's own module.
from .const import (
    CONF_COMPRESSOR_FREQ_ENTITY,
    CONF_FREQ_CONTROL_MODE,
    FREQ_MODE_CONTROL as FREQ_MODE_CONTROL,
    FREQ_MODE_OBSERVE as FREQ_MODE_OBSERVE,
    finite_float,
)
from .drift import utc_elapsed_seconds
from .entry_config import EntryConfig
from .inputs import InputReader
from .payload import FreqMapBucket
from .plan_step import PLAN_STEP_MINUTES, plan_step_start
from .thermal_model import declared_modulation, planned_draw_runs
from .write_record import Sent

#: Where the reading comes from. Only a number can be written, so control
#: needs ``number``; a sensor alone (#1067: a Modbus package with no
#: writable frequency register) is enough to observe.
FREQ_SOURCE_NUMBER = "number"
FREQ_SOURCE_SENSOR = "sensor"

#: Buckets across the entity's own [min, max] range.
FREQ_DECILES = 10
#: Weeks-scale EWMA once a bucket is seeded; plain mean before that.
FREQ_EWMA_ALPHA = 0.1
FREQ_MIN_SAMPLES = 5
#: The most electrical kW per Hz a bucket may hold: a 20 kW compressor at
#: 20 Hz. A reading above it is a wiring or unit problem, and a stored ratio
#: above it a phantom bucket that answers every target at the range's floor.
FREQ_MAX_KW_PER_HZ = 1.0
#: Reported vs commanded divergence that counts as a strike, Hz.
FREQ_DIVERGENCE_HZ = 5.0
#: Consecutive strikes before control stands down to observe.
FREQ_WATCHDOG_TICKS = 3
#: At most one write per this many seconds (1 per 5 minutes).
FREQ_WRITE_MIN_INTERVAL_S = 300.0
#: Plan steps past the one that booked it in which a duty's frequency may still be sent: two, half an hour. A pump that
#: goes back and forth between two steps of one duty keeps both frequencies; a run of its own long after gets none.
FREQ_KEPT_STEPS = 2
#: Re-writing the same value is noise on the wire.
FREQ_WRITE_EPSILON_HZ = 1.0


def stands_down_on_off(config: Any) -> bool:
    """Whether control is chosen for a compressor declared on/off (D12-s3-05).

    Such a compressor has no frequency to follow, so the forms refuse the
    pair and a stored one only observes. ``config`` answers ``get``, a flow's
    mapping or the coordinator's ``EntryConfig``.
    """
    chosen = EntryConfig.from_mapping(config).freq_control_mode
    return chosen == FREQ_MODE_CONTROL and declared_modulation(config) is False


def mode_in_force(config: Any, stood_down: bool) -> str:
    """The stage a configuration runs, whatever it asks for.

    Control requires ALL of: the number entity, the explicit opt-in, a
    compressor not declared on/off, and a watchdog that has not stood the
    controller down. Everything else is observe -- a frequency sensor alone
    is enough to observe (#1067) -- and with neither there is nothing to
    observe.
    """
    cfg = EntryConfig.from_mapping(config)
    if not cfg.compressor_freq_entity and not cfg.compressor_freq_sensor:
        return "unconfigured"
    if (cfg.compressor_freq_entity and cfg.freq_control_mode == FREQ_MODE_CONTROL
            and not stood_down and not stands_down_on_off(config)):
        return FREQ_MODE_CONTROL
    return FREQ_MODE_OBSERVE


def mode_errors(submit: Mapping[str, Any], current: Mapping[str, Any]) -> dict[str, str]:
    """The refusals of a page that saves the frequency mode: only a number
    entity can be written, and only on a compressor that modulates; a sensor
    alone observes."""
    merged = {**current, **submit}
    cfg = EntryConfig.from_mapping(merged)
    if cfg.freq_control_mode != FREQ_MODE_CONTROL:
        return {}
    if not cfg.compressor_freq_entity:
        return {CONF_FREQ_CONTROL_MODE: "freq_control_needs_number"}
    if stands_down_on_off(merged):
        return {CONF_FREQ_CONTROL_MODE: "freq_control_needs_modulating"}
    return {}


def modulation_errors(submit: Mapping[str, Any], current: Mapping[str, Any]) -> dict[str, str]:
    """The refusal of a page that saves the compressor's modulation, when this
    save is what declares it on/off under frequency control. It refuses the
    page, not a field: the pair's other half is on another page. A pair
    already stored only observes, and does not block another edit."""
    if stands_down_on_off({**current, **submit}) and not stands_down_on_off(current):
        return {"base": "freq_control_needs_modulating"}
    return {}


def defrost_interval(defrosting: bool | None) -> bool:
    """Whether this interval's readings are a defrost's, not the compressor's.

    A defrost reverses the cycle: the meter sees the load of the cycle the
    pump runs to clear its own outdoor coil, not the electrical kW that the
    frequency at that instant delivers, and a reported frequency is whatever
    the hardware is doing to execute it rather than an answer to the last
    command. So one fact answers two questions that used to be answered
    apart (D7-s2-01) -- the map must not fold the interval
    (``FrequencyMap.observe`` would learn a ratio that is not a kW-per-Hz
    point) and the watchdog must not count it (``FrequencyWatchdog``'s
    ``active``). ``None`` -- no flag configured, or no evidence this cycle --
    is not a defrost.
    """
    return bool(defrosting)


def resolve_reading(
    number_id: str | None,
    sensor_id: str | None,
    get_state: Callable[[str], Any],
    hz_min_opt: float,
    hz_max_opt: float,
    reader: InputReader,
) -> tuple[float | None, float, float, str | None]:
    """(reported Hz, range min, range max, source) for the configured entities.

    With a number entity the range is its OWN min/max attributes -- the
    hardware integration knows its register limits, and guessing them would
    let a clamp "protect" the pump into an invalid write -- and the options'
    range stands in only for an attribute the entity does not publish. The
    reported value prefers the actual-frequency sensor when one is set: a
    number is often a setpoint register echoing the last write, and feedback
    read from an echo can never diverge. A configured sensor with no state
    reads as no reading, never as the echo. Without a number, a sensor alone
    reports and the options carry the range. Neither: source None.
    """
    source = (
        FREQ_SOURCE_NUMBER if number_id
        else FREQ_SOURCE_SENSOR if sensor_id
        else None
    )
    if source is None:
        return (None, 0.0, 0.0, None)
    hz_min, hz_max = float(hz_min_opt), float(hz_max_opt)
    if number_id:
        num_state = get_state(number_id)
        if num_state is None:
            return (None, 0.0, 0.0, source)
        attrs = getattr(num_state, "attributes", {}) or {}
        lo, hi = finite_float(attrs.get("min")), finite_float(attrs.get("max"))
        hz_min = hz_min if lo is None else lo
        hz_max = hz_max if hi is None else hi
    # One quantity, one key: the sensor's report wins over the number's echo.
    reading = reader.read(CONF_COMPRESSOR_FREQ_ENTITY, entity_id=sensor_id or number_id)
    return (reading.ok_value, hz_min, hz_max, source)


@dataclass
class FrequencyMap:
    """kW per Hz over frequency deciles — the envelope pattern again.

    ``buckets[decile] = [kw_per_hz_ewma, count]``. Ratios rather than
    absolute kW so a bucket's answer scales with the frequency asked
    about. Buckets are keyed by decile INDEX of whatever range was in
    force when the sample folded — reconfiguring the entity's min/max
    re-labels old ratios onto different frequencies, so the map after a
    range change is approximately right at best and re-learns within
    days (slow EWMA, mean-until-N). A per-decile ratio also carries a
    small within-bucket bias (samples at a bucket's edge are priced at
    its mid), bounded by one decile's width and self-correcting under
    control's own feedback.
    """

    buckets: dict[int, list[float]] = field(default_factory=dict)

    def observe(
        self, hz: float, kw: float, hz_min: float, hz_max: float
    ) -> None:
        """Fold one (frequency, electrical kW) reading into its bucket."""
        span = float(hz_max) - float(hz_min)
        if span <= 0 or not np.isfinite(hz) or not np.isfinite(kw):
            return
        # A stopped compressor teaches nothing about kW per Hz, and a
        # reading outside the entity's own range is a wiring problem.
        if hz < max(1.0, float(hz_min)) or hz > float(hz_max) * 1.05:
            return
        if kw <= 0.05:
            return
        decile = int(np.clip((hz - hz_min) / span * FREQ_DECILES, 0, FREQ_DECILES - 1))
        ratio = float(kw) / float(hz)
        if ratio > FREQ_MAX_KW_PER_HZ:
            return
        entry = self.buckets.setdefault(decile, [ratio, 0])
        count = int(entry[1])
        if count < FREQ_MIN_SAMPLES:
            # Plain mean while young — the COP baseline's own lesson: an
            # EWMA seeded from a single outlier distorts the bucket for
            # its first dozens of folds.
            entry[0] = (float(entry[0]) * count + ratio) / (count + 1)
        else:
            entry[0] = (
                (1.0 - FREQ_EWMA_ALPHA) * float(entry[0])
                + FREQ_EWMA_ALPHA * ratio
            )
        entry[1] = count + 1

    def _evidenced(self, hz_min: float, hz_max: float) -> list[tuple[float, float]]:
        """(mid_hz, predicted_kw) per bucket with enough samples, ascending."""
        span = float(hz_max) - float(hz_min)
        if span <= 0:
            return []
        out = []
        for decile, entry in sorted(self.buckets.items()):
            if int(entry[1]) < FREQ_MIN_SAMPLES:
                continue
            mid = float(hz_min) + (decile + 0.5) * span / FREQ_DECILES
            out.append((mid, float(entry[0]) * mid))
        return out

    def recommend(
        self, target_kw: float, hz_min: float, hz_max: float
    ) -> float | None:
        """The lowest frequency the evidence predicts delivers the target power.

        Lowest on purpose — an inverter runs most efficiently slow. Between
        two evidenced bucket mids the answer is where the line joining their
        predicted kW first crosses the target: the upper mid alone
        over-delivers by up to one decile (#4405). At or below the lowest
        evidenced mid's kW the answer is that mid. Above every evidenced
        bucket's reach it is the entity's maximum (run flat out). With no
        evidence, or nothing to deliver, there is no answer, and None must
        never be turned into a write.
        """
        # "Nothing to deliver" is the plan's own running rule (D8-s1-01):
        # a target the plan calls off asks no frequency of the compressor.
        if not np.isfinite(target_kw) or not planned_draw_runs(target_kw):
            return None
        candidates = self._evidenced(hz_min, hz_max)
        if not candidates:
            return None
        below: tuple[float, float] | None = None  # the last (mid, kW) short of the target
        for mid, predicted in candidates:
            if predicted >= target_kw:
                if below is None:
                    return round(mid, 1)
                share = (target_kw - below[1]) / (predicted - below[1])
                return round(below[0] + share * (mid - below[0]), 1)
            below = mid, predicted
        # Above every evidenced bucket's reach: TRUE flat out — the
        # entity's own maximum, not the highest evidenced mid. This both
        # delivers what can be delivered and generates the high-frequency
        # evidence the map is missing; answering from evidence alone would
        # be the #17 ratchet again — control only revisits frequencies it
        # already knows, so no higher decile could ever earn its samples
        # and capacity would freeze at whatever observation happened to see.
        return round(float(hz_max), 1)

    def evidence_exhausted(
        self, target_kw: float, hz_min: float, hz_max: float
    ) -> bool:
        """True when the target exceeds every evidenced bucket's reach.

        Published so "running flat out on faith" is visible: the flat-out
        answer above is deliberate, but the user watching the advisor
        deserves to know when the map is extrapolating rather than
        answering from evidence.
        """
        if not np.isfinite(target_kw) or not planned_draw_runs(target_kw):
            return False
        candidates = self._evidenced(hz_min, hz_max)
        return bool(candidates) and all(
            predicted < target_kw for _, predicted in candidates
        )

    def summary(self, hz_min: float, hz_max: float) -> dict[str, FreqMapBucket]:
        """The map as published: per-bucket mid-Hz, ratio and count."""
        span = float(hz_max) - float(hz_min)
        out: dict[str, FreqMapBucket] = {}
        for decile, entry in sorted(self.buckets.items()):
            mid = (
                float(hz_min) + (decile + 0.5) * span / FREQ_DECILES
                if span > 0
                else 0.0
            )
            out[str(decile)] = {
                "mid_hz": round(mid, 1),
                "kw_per_hz": round(float(entry[0]), 4),
                "samples": int(entry[1]),
            }
        return out

    # -- persistence --------------------------------------------------------

    def as_dict(self) -> dict[str, Any]:
        return {
            str(decile): [round(float(entry[0]), 5), int(entry[1])]
            for decile, entry in self.buckets.items()
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> "FrequencyMap":
        """The stored map, keeping only what ``observe`` can fold (D1-s3-06).

        A decile index in ``[0, FREQ_DECILES)``, a ratio in
        ``(0, FREQ_MAX_KW_PER_HZ]`` and a count of zero or more.
        """
        fmap = cls()
        if not isinstance(data, dict):
            return fmap
        for key, entry in data.items():
            try:
                ratio = float(entry[0])
                count = int(entry[1])
            except (TypeError, ValueError, OverflowError, IndexError, KeyError):
                continue
            if not np.isfinite(ratio) or not 0 < ratio <= FREQ_MAX_KW_PER_HZ or count < 0:
                continue
            try:
                decile = int(key)
            except (TypeError, ValueError, OverflowError):
                continue
            if 0 <= decile < FREQ_DECILES:
                fmap.buckets[decile] = [ratio, count]
        return fmap


@dataclass
class FrequencyWatchdog:
    """Reported-vs-commanded divergence counter for the control stage.

    Three CONSECUTIVE divergent ticks trip it; a single convergent report
    clears the streak — transient lag during a ramp must not stand the
    controller down. The tick right after a new command is a grace tick
    (the register may not have ramped or re-polled yet), and ticks where
    the plan is not actually asking for the compressor are no evidence at
    all: an idle pump reading 0 Hz, or one pausing for a defrost, is an
    operating point at rest, not a write path that stopped listening.
    """

    commanded: float | None = None
    strikes: int = 0
    tripped: bool = False
    grace: bool = False
    #: The frequency last due for each duty, Hz, and the start of the plan step that booked it.
    last_due: dict[str, tuple[float, datetime]] = field(default_factory=dict)

    def due(
        self, duty: str, step: str, kw: float, limit_kw: float, recommend: Callable[[float], float | None], now: datetime,
    ) -> float | None:
        """The frequency for a pump in ``duty``, in a plan step of ``step`` that books ``kw`` and allows ``limit_kw``.

        The step's own where the two agree. Where they differ, none of the step's (#5209): the one last due for
        ``duty``, for :data:`FREQ_KEPT_STEPS`, then the one that stands; and never above the limit's.
        """
        start, hz = plan_step_start(now), recommend(kw)
        if hz is not None:
            self.last_due[step] = hz, start
        if step == duty:
            return hz
        last, booked = self.last_due.get(duty, (None, start))
        if not 0.0 <= utc_elapsed_seconds(start, booked) <= FREQ_KEPT_STEPS * PLAN_STEP_MINUTES * 60.0:
            last = None
        kept, limit = self.commanded if last is None else last, recommend(limit_kw)
        return None if kept is None or limit is None else min(kept, limit)

    def note_command(self, hz: float) -> None:
        self.commanded = float(hz)
        self.grace = True

    async def command(
        self, hz: float, arm: Callable[[], Awaitable[bool]], send: Callable[[float], Awaitable[Sent]],
    ) -> Sent:
        """The write's tail: dedupe against the last command, arm, send, record what landed.

        ``arm`` arms the entity's restore and False refuses the write;
        ``send`` writes ``hz`` and raises where it fails, which nothing here
        catches and nothing records.
        """
        if self.commanded is not None and abs(hz - self.commanded) < FREQ_WRITE_EPSILON_HZ:
            return Sent.HELD
        if not await arm():
            return Sent.HELD
        if sent := await send(hz):
            self.note_command(hz)
        return sent

    def stand_easy(self) -> None:
        """A restore wrote the entity's baseline: no command stands, and none is due; a trip does."""
        self.commanded, self.strikes, self.grace = None, 0, False
        self.last_due.clear()

    def note_report(self, reported: float | None, active: bool = True) -> bool:
        """Fold one reported frequency; True when this tick trips it.

        ``active`` is the caller's judgement that the divergence question
        is even meaningful this tick — the plan is asking for power, the
        reading is in the compressor's running range, and the interval is
        not a defrost (:func:`defrost_interval`). Inactive ticks
        clear the streak rather than pausing it: strikes must be
        CONSECUTIVE evidence, and an idle gap breaks consecutiveness.
        """
        if self.tripped or self.commanded is None:
            return False
        if not active:
            self.strikes = 0
            return False
        if reported is None or not np.isfinite(reported):
            # No reading is not divergence evidence; it is a stale input,
            # and the staleness watchdog owns that story.
            return False
        if self.grace:
            # The first report after a command: the pump is entitled to
            # still be ramping (or the register to a stale poll).
            self.grace = False
            return False
        if abs(float(reported) - self.commanded) <= FREQ_DIVERGENCE_HZ:
            self.strikes = 0
            return False
        self.strikes += 1
        if self.strikes >= FREQ_WATCHDOG_TICKS:
            self.tripped = True
            return True
        return False

    def reset(self) -> None:
        self.commanded = None
        self.strikes = 0
        self.tripped = False
        self.grace = False
