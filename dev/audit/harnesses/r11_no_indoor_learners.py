"""R11-D12-no-indoor-learners: what the learners take as evidence with no indoor sensor.

    PYTHONPATH=tests/hastub:tests:. python3 dev/audit/harnesses/r11_no_indoor_learners.py

Part 1 is the designer's probe (design/r11-d12-no-indoor-learners ec9e6994aa,
design.md Appendix, revisions 1 and 2), over the real ``rooms``, the house
learner's fold and residual guard, ``AccuracyTracker`` and ``SnapshotRing``.
It measures candidate rules, not the tree, so it reads alike at both ends:
H = ``rooms.house_c`` (half quorum), F = the whole list usable, else no
evidence, P = the plan stand-in.

Part 2 applies the tree's own rule to the probe's list cases. It drives a
live coordinator with no indoor entity over one 0.5 h dark interval whose
list read the case's opening set at its baseline and its closing set now.
The rooms start at 21 C about the probe's offsets and end 0.1 K cooler at the
close. The house takes the list's ``house_c`` mean at each end (17 C at the
stand-in's fallback). Per case, it prints house heat-loss folds, the freeze
recorded, a curve day recorded, the one-step sample's measured temperature, and
a lead promise scored. The indoor
install is the null control. At the merge base every no-indoor case learns
nothing (not_configured); at the head a whole list learns and every other
case reads rooms_partial.
"""
from __future__ import annotations

import asyncio
from dataclasses import replace
from datetime import datetime, timedelta, timezone

from harness import FakeEntry, FakeHass
import solve_state  # noqa: E402,F401  (setters for the pipeline's read-only names)
from homeassistant.util import dt as dt_util

from custom_components.heatpump_optimizer import coordinator as cm
from custom_components.heatpump_optimizer import rooms
from custom_components.heatpump_optimizer.accuracy import AccuracySample, AccuracyTracker
from custom_components.heatpump_optimizer.coordinator import HOUSE_LOSS_MAX_RESIDUAL, _loss_residual_rejected
from custom_components.heatpump_optimizer.curve_learning import worst_zone_margin_k
from custom_components.heatpump_optimizer.fabric_learning import HOUSE_LOSS_MAX_STEP, fold_house_heat_loss
from custom_components.heatpump_optimizer.snapshots import SnapshotRing
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters, ThermalState


#: each member's name on the coordinator, where not ``_`` + its own
_BEFORE = {"_async_learn_house": "_async_learn_house_heat_loss", "_close_interval": "_close_fabric_interval", "track_comfort": "_track_curve_comfort"}


class _LearnersBefore:
    """The learners' members on a tree where the coordinator holds them itself."""

    def __init__(self, coord):
        object.__setattr__(self, "_coord", coord)

    def __getattr__(self, name):
        return getattr(self._coord, _BEFORE.get(name, "_" + name))

    def __setattr__(self, name, value):
        setattr(self._coord, _BEFORE.get(name, "_" + name), value)


def learners_of(coord):
    """``coord._learned``, or ``coord``'s own members on a tree without ``thermal_learning``."""
    return getattr(coord, "_learned", None) or _LearnersBefore(coord)


def room_list(n, read, offsets, shift=0.0):
    return [rooms.RoomReading(f"sensor.r{i}", 20.0 + shift + offsets[i],
                              problem=None if i in read else "unavailable") for i in range(n)]


def full(readings):
    s = rooms.summarize(readings)
    return None if s is None or s.valid_count != len(readings) else s.mean_c


def rule(name, readings, plan_c):
    if name == "H":
        return rooms.house_c(readings, False, plan_c)
    if name == "F":
        return full(readings)
    return plan_c


p = ThermalParameters()
DT, DTH = 15.0, 0.5
offs20 = [-1.5 + 3.0 * i / 19 for i in range(20)]
CASES = {  # name: (n, read at interval start, read at end, offsets)
    "one room, read": (1, {0}, {0}, [0.0]),
    "one room, unread (no quorum)": (1, set(), set(), [0.0]),
    "20 rooms, all read": (20, set(range(20)), set(range(20)), offs20),
    "20 rooms, 11 read, same set": (20, set(range(9, 20)), set(range(9, 20)), offs20),
    "20 rooms, all read then 19 (coldest drops)": (20, set(range(0, 20)), set(range(1, 20)), offs20),
    "20 rooms, 9 read (no quorum)": (20, set(range(11, 20)), set(range(11, 20)), offs20),
    "2 rooms, 1 read (quorum, flips)": (2, {0}, {1}, [-1.0, 1.0]),
}
print("== part 1: the designer's probe (candidate rules)")
print(f"HOUSE_LOSS_MAX_RESIDUAL={HOUSE_LOSS_MAX_RESIDUAL} HOUSE_LOSS_MAX_STEP={HOUSE_LOSS_MAX_STEP}")
print("case | rule | residual K | rejected | scale after one fold from 1.0")
for truth in (0.0, -0.3):
    print(f"-- the house ends {truth:+.1f} K off the plan's prediction (the learning signal)")
    for case, (n, r0, r1, offs) in CASES.items():
        a, b = room_list(n, r0, offs), room_list(n, r1, offs, truth)
        for name in "HFP":
            e0, e1 = rule(name, a, 20.0), rule(name, b, 20.0)
            if e0 is None or e1 is None:
                print(f"{case} | {name} | none | - | 1.0 (no evidence)")
                continue
            res = e1 - e0  # the house exactly as predicted: any residual is the evidence's
            rej = _loss_residual_rejected(res, "probe")
            fold = None if rej else fold_house_heat_loss(1.0, p, res, DT, DTH)
            print(f"{case} | {name} | {res:+.3f} | {rej} | {('%.4f' % fold[1]) if fold else '-'}")

t0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
print("lead | rule | sigma after 48 scores (true |err| 0.6)")
for name in "HFP":
    acc = AccuracyTracker()
    for k in range(48):
        when = t0 + timedelta(hours=k)
        acc.note_lead_prediction(when, 3.0, 21.0)
        acc.score_lead_predictions(when, {"H": 20.4, "F": 20.4, "P": 21.0}[name], window_hours=0.5)
    print(f"lead | {name} | {acc.sigma(3.0):.3f}")
print("curve | rule | margin K (floor 20.0)")
for name, v in (("indoor (null control)", 20.2), ("H/F rooms mean", 20.2), ("P plan stand-in", 20.5)):
    print(f"curve | {name} | {worst_zone_margin_k((v, v, v), 20.0):+.2f}")
print("drift | rule | bias | alarm day | rollback justified | trust")
for name, actual in (("today (None)", None), ("F rooms mean", 20.4), ("P plan stand-in", 21.0)):
    acc, ring, day_alarm = AccuracyTracker(), SnapshotRing(), None
    for d in range(6):
        for k in range(48):
            acc.record(AccuracySample(when=t0 + timedelta(days=d, minutes=30 * k), predicted_power_kw=None,
                                      actual_power_kw=None, predicted_temp=21.0, actual_temp=actual))
        if ring.observe_bias(t0 + timedelta(days=d, hours=23), acc.temperature_bias(), True) and ring.alarmed:
            day_alarm = d + 1
    print(f"drift | {name} | {acc.temperature_bias()} | {day_alarm} | {ring.auto_rollback_justified} | {acc.trust():.2f}")

# -- part 2: the tree's own rule on the same cases ----------------------------
T1 = datetime(2026, 2, 1, 3, 0, 0, tzinfo=timezone.utc)  # dark: the house learner replays dark intervals only
STATE = ThermalState(room_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=20.0,
                     slab_temperature=27.0, outdoor_temperature=-5.0)
DATA = {"tibber_token": "x", "weather_entity": "weather.home", "outdoor_temp_entity": "sensor.outdoor",
        "curve_learning_enabled": True}


def at(when, call):
    dt_util.freeze(when)
    try:
        return call()
    finally:
        dt_util.freeze(None)


def drive(opening, closing, indoor):
    """One interval of a live coordinator; what each learner took from it."""
    cfg = dict(DATA, **({"indoor_temp_entity": "sensor.indoor"} if indoor else {}))
    if closing:
        cfg["room_temperature_entities"] = [r.entity_id for r in closing]
    c = cm.HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=cfg))
    c._current_state = replace(STATE, room_temperature=21.0 if indoor else rooms.house_c(opening, False, 17.0))
    rooms.record(c, opening)
    at(T1 - timedelta(hours=0.5), learners_of(c)._close_interval)
    rooms.record(c, closing)
    house = 20.9 if indoor else rooms.house_c(closing, False, 17.0)
    c._current_state = replace(STATE, room_temperature=house, upper_floor_temperature=house)
    c._current_action, c._mode = {"power": 2.0}, cm.MODE_AUTO
    at(T1, lambda: learners_of(c).track_comfort(T1))
    c._accuracy.note_lead_prediction(T1, 3.0, house + 0.6)
    c._pending_prediction = {"when": T1 - timedelta(minutes=30), "predicted_temp": 21.0, "power": 2.0}
    at(T1, c._record_accuracy)
    interval = at(T1, learners_of(c)._close_interval)
    at(T1, lambda: asyncio.run(learners_of(c)._async_learn_house(interval)))
    sample = c._accuracy.samples[-1].actual_temp if c._accuracy.samples else None
    return (learners_of(c).house_heat_loss_samples, c._learner_freezes.last, learners_of(c).curve_learner.open_worst is not None,
            None if sample is None else round(sample, 3), not c._accuracy.lead_pending)


print("== part 2: the tree's rule on the same list cases (no indoor entity, house = house_c)")
print("case | folds | freeze | curve day | sample actual | lead scored")
print(f"indoor (null control) | {' | '.join(map(str, drive([], [], True)))}")
for case, (n, r0, r1, offs) in CASES.items():
    opening, closing = room_list(n, r0, offs, 1.0), room_list(n, r1, offs, 0.9)
    print(f"{case} | {' | '.join(map(str, drive(opening, closing, False)))}")
