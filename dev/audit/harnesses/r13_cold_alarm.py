#!/usr/bin/env python3
"""The cold alarm over simulated winters: healthy houses that alarm, and how late a dead pump is found (R13-MESSAGE-PATH).

100 two-node houses of five builds, 150 winter days in 10 min steps, heated to the floor the solve holds
(``OptimizationConfig.get_temp_bounds`` of the bands ``away`` gives it) by a pump that just holds 21 degC at -15 degC.
The alarm is the production rule, ``cold_watch.step``, on the floor the rails hold (``away.delivered_floors_c``).

Run from the repository root:

    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r13_cold_alarm.py [--seed N] [--old] [--messages] [ARM ...]

``--old`` is the null control: the rule without ``STALLED``, which then finds a pump that died on a holiday date only when
the floor memory of five days ends. ``--messages`` counts what the owner of a house cold for a day and for a week is sent.
An alarm already up 72 h into the run is of the run's own start, and is not counted. No argument: every arm, both seeds of
the design's winters, one process a processor.
"""
from __future__ import annotations

import os

for _pin in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_pin, "1")

import argparse
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np


def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


sys.path.insert(0, str(Path(repo_root(__file__)) / "custom_components"))
from heatpump_optimizer import away, cold_watch, messages  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationConfig  # noqa: E402
from heatpump_optimizer.zone_solver import ZoneComfort, zone_configs  # noqa: E402

DT, DAYS = 1 / 6, 150
N = int(DAYS * 24 / DT)
Z = datetime(2026, 1, 1, tzinfo=timezone.utc)
#: loss kW/K, air kWh/K, slab kWh/K, slab to air kW/K
TYPES = {"light": (.15, 3, 0, 0), "leaky": (.35, 12, 0, 0), "default": (.15, 10, 0, 0), "slab": (.15, 10, 8, .8), "heavy slab": (.10, 18, 14, .8)}
NAMES = [t for t in TYPES for _ in range(20)]
M = len(NAMES)
DATES = frozenset((Z + timedelta(days=d)).date() for d in (20, 21, 22))
TWO_WEEKS = frozenset((Z + timedelta(days=d)).date() for d in range(20, 34))
HOUSE = OptimizationConfig(target_temp=21., min_temp=19., max_temp=23., comfort_temp_day=21., comfort_temp_night=19.5)
HOLIDAY = replace(HOUSE, holiday_comfort_day=16., holiday_comfort_night=16.)


def _zoned(opt, *days):
    return replace(opt, zones=tuple(ZoneComfort(f"z{i}", day_c=d, from_house=True) for i, d in enumerate(days)))


def _gone(c):
    return away.AwayState(active=True, setback_temperature=c, target_temperature=c)


def _home(_t):
    return None


def _trip(c, start=480, end=720):
    return lambda t: _gone(c) if start <= t < end else None


def _work(c, days=range(5)):
    return lambda t: _gone(c) if (t // 24) % 7 in days and 8 <= t % 24 < 17 else None


def _weekend(c):
    return lambda t: _gone(c) if (t // 24) % 7 >= 5 else None


#: name: (configuration, holiday dates, away by hour, the hours a pump dies at)
ARMS = {
    "plain": (HOUSE, frozenset(), _home, (720,)),
    "holiday dates at 16": (HOLIDAY, DATES, _home, (480, 720)),
    "two weeks of dates at 16": (HOLIDAY, TWO_WEEKS, _home, (480, 816)),
    "dates inside a trip at 15": (HOLIDAY, DATES, _trip(15.), (480, 720)),
    "10 days away at 15": (HOUSE, frozenset(), _trip(15.), (480, 720)),
    "weekday absences at 16": (HOUSE, frozenset(), _work(16.), (480, 720)),
    "weekday absences at 18": (HOUSE, frozenset(), _work(18.), (720,)),
    "every weekend at 16": (HOUSE, frozenset(), _weekend(16.), (720,)),
    "absences and holiday dates": (HOLIDAY, DATES, _work(16.), (480, 720)),
    "first zone at 16.5, away": (_zoned(HOUSE, 16.5, 21.), frozenset(), _trip(15.), (720,)),
    "first zone at 22": (_zoned(HOUSE, 22., 18.), frozenset(), _home, (720,)),
}


def floors(opt, dates, state):
    """Per hour, the first zone's floor as the solve holds it and as the rails hold it."""
    held, rails = [], []
    for h in range(int(N * DT) + 1):
        when, st = Z + timedelta(hours=h), state(h)
        cfg = replace(opt, holiday_dates=dates, **away._planned_fields(opt, st, ()))
        held.append((zone_configs(cfg) or (cfg,))[0].get_temp_bounds(float(when.hour), when)[0])
        rails.append(away.delivered_floors_c(opt, st, when, dates, 0., lambda _: None)[0])
    return held, rails


def traces(floor, dead, seed):
    """What each house's thermometer reads, by step."""
    ua, cr, cs, ks = np.array([TYPES[t] for t in NAMES], float).T
    rng, has = np.random.default_rng(seed), cs > 0
    csd, e, w = np.where(has, cs, 1), rng.normal(0, 2.2, (DAYS + 1, M)), np.zeros((DAYS + 1, M))
    for d in range(1, DAYS + 1):
        w[d] = .8 * w[d - 1] + e[d]
    size, room, slab, out = ua * 36, np.full(M, 21.), np.full(M, 25.), np.empty((N, M))
    for i in range(N):
        t, d = i * DT, int(i * DT // 24)
        outdoor = -2 - 6 * np.sin(np.pi * d / DAYS) + w[d] - 3 * np.cos(2 * np.pi * (t % 24 - 3) / 24)
        want = floor[int(t + 1e-9)] + .3
        q = np.clip((want - room) * ua * 6 + ua * (want - outdoor), 0, size) * (dead is None or t < dead)
        q1 = np.where(has, ks * (slab - room), q)
        slab = np.where(has, slab + (q - ks * (slab - room)) * DT / csd, slab)
        room = room + (q1 + .3 - ua * (room - outdoor)) * DT / cr
        out[i] = np.round(room + rng.normal(0, .05, M), 1)
    return out


def run(arm, dead, seed, old):
    """One arm's line: the alarms of healthy houses, or the hours until a dead pump is found."""
    if old:
        cold_watch.STALLED = timedelta(days=999)
    opt, dates, state, _ = ARMS[arm]
    held, rails = floors(opt, dates, state)
    read = traces(held, dead, seed)
    alarms, found = np.zeros(M, int), []
    for j in range(M):
        cold, late = cold_watch.Cold(), None
        for i, room in enumerate(read[:, j].tolist()):
            was, t = cold.standing, i * DT
            cold = cold_watch.step(cold, Z + timedelta(minutes=10 * i), room, rails[int(t + 1e-9)])
            if cold.standing and not was and t >= 72:
                alarms[j] += 1
                late = t - dead if late is None and dead is not None and t >= dead else late
            if late is not None:
                break
        found += [late] if late is not None else []
    head = f"seed {seed:2d}  {arm:27s} {'healthy' if dead is None else f'dead at h {dead}':14s}"
    if dead is None:
        return f"{head} alarms {alarms.sum():3d} in {(alarms > 0).sum():3d} of {M} houses"
    return f"{head} found {len(found):3d}, h median {np.median(found):5.1f} / 90% {np.percentile(found, 90):5.1f} / longest {max(found):5.1f}"


def count_messages():
    """The messages one cold spell sends, by its length, from the table's own waits."""
    for hours in (24, 48, 7 * 24):
        t, times = 0.0, 1
        while (t := t + messages.again_after("house_cold", times) / timedelta(hours=1)) < hours:
            times += 1
        print(f"a house cold for {hours:3d} h after its alarm: {times} messages")


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument("--seed", type=int, action="append")
    ask.add_argument("--old", action="store_true")
    ask.add_argument("--messages", action="store_true")
    ask.add_argument("arms", nargs="*")
    given = ask.parse_args()
    if given.messages:
        return count_messages()
    jobs = [(arm, dead, seed, given.old) for seed in given.seed or (7, 11) for arm in given.arms or ARMS for dead in (None, *ARMS[arm][3])]
    with ProcessPoolExecutor() as pool:
        for line in pool.map(run, *zip(*jobs)):
            print(line, flush=True)


if __name__ == "__main__":
    main()
