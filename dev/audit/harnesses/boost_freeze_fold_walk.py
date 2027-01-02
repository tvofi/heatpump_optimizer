"""Why a heat-free learning freeze moves the house heat-loss scale's 03:00 row.

R11-SEAM-learners-freeze-walk's explanation of the freeze walk that
``dev/audit/harnesses/boost_press_tail_walk.py`` measures. On
``tests/boost_drift_replay.py``'s replay it logs every fold of
``fabric_learning.fold_house_heat_loss`` (patched on ``fabric_learning``,
wrapping the production function, never replacing it) for ``null_no_boost``
and the freeze arms named on argv, and prints:

- ``FOLDS``: per arm, the folds after the fork, how many of the null's folds
  the arm skipped and whether it folded any the null did not (``extra``). A
  freeze that only skips is pure sample selection;
- ``PROFILE``: the null's mean residual per local hour over the days from
  ``BOOST_DAYS[0] - 1`` on, and its overall mean;
- ``SWING``: per arm, the scale's max minus min over each calendar day's folds:
  the oscillation the daily 03:00 row samples one point of;
- ``DECOMP``: per freeze arm and later 03:00 row, the measured freeze-minus-null
  scale against minus the sum of the null's fold steps the freeze skipped;
- ``CONTROL``: the same prediction for a skip of the same size drawn at random
  (seeds 0..199) from the null's folds inside the freeze's span, against the
  hour-selected skip the freeze made.

    PYTHONPATH=tests/hastub:tests:custom_components \\
        python3 dev/audit/harnesses/boost_freeze_fold_walk.py [--flat] [name=surface ...]

Default arms ``f120=freeze:120:1 f10=freeze:10:1``; ``--flat`` as in
``boost_press_tail_walk.py``. Production's settling tail throughout. Each arm
replays separately (the shared prefix repeats), so the log is attributable.
"""
from __future__ import annotations

import collections
import random
import sys

import boost_drift_replay as bdr
import homeassistant.util.dt as dt_mod

import heatpump_optimizer.fabric_learning as fabric_mod

LOG: list[tuple] = []
_fold = fabric_mod.fold_house_heat_loss


def _logged(scale, params, residual, delta_t, dt_h):
    out = _fold(scale, params, residual, delta_t, dt_h)
    if out is not None:
        LOG.append((dt_mod.now(), float(residual), out[1]))
    return out


def _flat_prices() -> None:
    days = bdr.day_arrays

    def flat(day_index: int):
        p, *rest = days(day_index)
        return (p * 0.0 + float(p.mean()), *rest)
    bdr.day_arrays = flat


def replay(name: str, surface: str) -> dict:
    LOG.clear()
    out = bdr.replay({name: surface})[name]
    return {"daily": out["daily"], "folds": list(LOG)}


def steps(folds: list) -> list:
    """``(time, scale step)`` per fold, the first fold's step unknown (0)."""
    out, prev = [], None
    for t, _r, s in folds:
        out.append((t, 0.0 if prev is None else s - prev))
        prev = s
    return out


def main() -> int:
    argv = sys.argv[1:]
    if "--flat" in argv:
        argv.remove("--flat")
        _flat_prices()
        print("PRICES: flat")
    fabric_mod.fold_house_heat_loss = _logged
    arms = dict(a.split("=", 1) for a in (argv or ["f120=freeze:120:1", "f10=freeze:10:1"]))
    runs = {"null": replay("null", "none")}
    runs.update({n: replay(n, s) for n, s in arms.items()})
    start = bdr.START + timedelta_hours(bdr.fork_cycle() * bdr.DT_MIN / 60.0)
    null = runs["null"]
    null_at = {t for t, _r, _s in null["folds"]}
    for name, run in runs.items():
        at = {t for t, _r, _s in run["folds"]}
        print(f"FOLDS {name}: {sum(t >= start for t in at)} after the fork, "
              f"skipped {len(null_at - at)} of the null's, extra {len(at - null_at)}")
    first = bdr.START + timedelta_hours(24.0 * (bdr.BOOST_DAYS[0] - 1))
    hours = collections.defaultdict(list)
    for t, r, _s in null["folds"]:
        if t >= first:
            hours[t.hour].append(r)
    every = [r for v in hours.values() for r in v]
    print("PROFILE null mean residual (K) by local hour: "
          + ", ".join(f"{h:02d}h {sum(v) / len(v):+.4f}" for h, v in sorted(hours.items()))
          + f"; overall {sum(every) / len(every):+.4f} over {len(every)} folds")
    for name, run in runs.items():
        days = collections.defaultdict(list)
        for t, _r, s in run["folds"]:
            days[t.date()].append(s)
        print(f"SWING {name}: " + ", ".join(
            f"{d.day:02d} {max(v) - min(v):.4f}" for d, v in sorted(days.items())))
    null_steps = steps(null["folds"])
    for name, run in runs.items():
        if name == "null":
            continue
        at = {t for t, _r, _s in run["folds"]}
        skipped_in = [(t, s) for t, s in null_steps if t >= start and t not in at]
        for day, scale in sorted(run["daily"].items()):
            if int(day) < bdr.BOOST_DAYS[0] + 1:
                continue
            row = bdr.START + timedelta_hours(24.0 * int(day) + 3.0)
            pred = -sum(s for t, s in skipped_in if t < row)
            print(f"DECOMP {name} day {day} 03:00: measured {scale - null['daily'][day]:+.4f}, "
                  f"predicted {pred:+.4f}")
        if not skipped_in:
            continue
        span = [(t, s) for t, s in null_steps
                if skipped_in[0][0] <= t <= skipped_in[-1][0]]
        sims = sorted(-sum(s for _t, s in random.Random(seed).sample(span, len(skipped_in)))
                      for seed in range(200))
        print(f"CONTROL {name}: random skip of {len(skipped_in)} of {len(span)} null folds in the "
              f"freeze's span: median {sims[100]:+.4f}, 5-95% [{sims[10]:+.4f}, {sims[189]:+.4f}]; "
              f"hour-selected {-sum(s for _t, s in skipped_in):+.4f}")
    return 0


def timedelta_hours(h: float):
    from datetime import timedelta
    return timedelta(hours=h)


if __name__ == "__main__":
    sys.exit(main())
