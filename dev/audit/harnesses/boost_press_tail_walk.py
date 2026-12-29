"""The house heat-loss scale's walk under each settling-tail policy, per press arm.

R10-OUTSIDE-LEARNER-ROBUSTNESS-P2's measurement, on tests/boost_drift_replay.py's
own replay: every arm forks from one shared pre-boost state. On each boost day a
space press runs at each window start, held ``minutes`` and cancelled (a press of
two hours or more is pressed for its length through ``set_channel``'s
``duration`` and expires instead), for ``count`` presses one cycle apart. Arm ``press``
drives the true house with the boost for the share of each cycle the press held it.
Arm ``freeze`` runs the same presses and tails with the house on the plan, the
freeze with no boost heat behind it.

A policy replaces ``BoostState.settle`` for the arm's run, except
``production``, which runs the tree's own (the ``slope6h`` tail since
R10-OUTSIDE-LEARNER-ROBUSTNESS-P3, owner ruling 2026-11-12, continued to
``BOOST_MAX`` by R11-OWNER-BOOST-DURATION's remedy A):

- ``full``: the full tail from every boost's end, whatever its length;
- ``none``: no tail;
- ``basecap``: the round-10 tail, ``12 h + 6 h * ln(boosted / 2 h)``, floor
  1.5 h, capped at 12 h from a boosted sum of the two-hour window on (the
  base's ``settle_tail`` before remedy A);
- ``slope6h``: ``12 h + 6 h * ln(boosted / 2 h)``, floor 1.5 h, on the boosted
  sum (the adopted formula, commit 7a76f66c8a), continued to its value at
  ``BOOST_MAX`` (R11-OWNER-BOOST-DURATION, remedy A);
- ``slope3h``: ``12 h + 3 h * ln(boosted / 2 h)``, floor 1.5 h, each press
  priced at no less than 10 minutes (commit 36f10fd3ba), continued alike.

Each arm prints ``worst`` (the largest signed excursion of a later 03:00 daily
row from the one before the first boost day) and ``final``. Metric ``worst`` is
dominated by the sample selection a freeze makes, not by boost heat: a freeze
arm, which carries no boost heat, walks as far, and ``null_no_boost`` walks
further than any bound on it would allow. So each press arm also prints ``C``,
the largest-magnitude ``(press_d - freeze_d) / pre`` over the same 03:00 rows,
against the same policy's freeze twin. The selection is held fixed and only
the boost heat remains (design review, R11-OWNER-BOOST-DURATION round 3).
Every comparison is within one run, never against a stored number, because
the solve's floats differ across BLAS builds. The verdicts:

- ``PRODUCTION`` (only when ``slope6h`` is run): EQUAL when every production
  arm's summary equals its ``slope6h`` twin's, the tree's formula. A
  ``DIFFERS`` exits 1.
- ``NULL CONTROL`` (``none`` and ``full`` run): at least one press arm under
  ``none`` must differ from ``full``, and ``|C(120x1, none)|`` must exceed
  ``|C(120x1, full)|``, or the C metric cannot see boost heat (exit 1).
- ``BOUND`` per production press arm: an arm whose summary equals its
  ``basecap`` twin's is one remedy A does not reach and prints UNCHANGED,
  ungated; every other ``|C(arm, production)|`` must not exceed
  ``|C(120x1, full)|``. A FAIL exits 1: it gates R11-OWNER-BOOST-DURATION's
  handoff and fix review.
- ``PERTURBATION`` (``none`` and ``full`` run): ``none`` on ``240x1``, the
  tail under test removed on an arm remedy A reaches, must FAIL the same
  bound. Otherwise the bound would pass a four-hour boost with no tail at all
  (exit 1; orchestrator ruling under mandate 6893738184, option (a)).
- ``BASECAP`` (``basecap`` and ``full`` run): informational, never a gate.
  On every arm whose boosted sum reaches two hours the round-10 cap gives the
  full tail, so ``basecap`` equals ``full`` there. Which of two ``full`` arms
  leaks more depends on the solve's floats, which differ across BLAS builds.
  The line prints whether ``press_240x1_basecap`` equals its ``full`` twin,
  and its C.

    PYTHONPATH=tests/hastub:tests:custom_components \
        python3 dev/audit/harnesses/boost_press_tail_walk.py [--flat] [policy ...]

``--flat``: the flat-price null control. Every day's price is one constant,
so the plan has no price reason to move heat between hours, and the arms
differ only by the boost heat and the freeze. A tail policy's walk measured
against ``full`` under flat prices is the walk with no price-shaped plan
behind the freeze's sample selection.

``--shift H``: every boost window starts ``H`` hours later than
``boost_drift_replay.BOOST_STARTS``. This is the control owed to a formula's
arms, to show they are not tuned to the scenario's hours.

Default policies ``production basecap full none``. Every arm replays the cycles past
the shared prefix with a production solve each; it is a harness, not a gate
script.

Outcome, R11-SEAM-learners-freeze-walk (measured at 6aee1e5b, after
R11-OWNER-BOOST-DURATION): outcome (3). There is no learner defect, and no
formula meets the precondition. The round-10 carry is dismissed on this record.

- The explanation (``dev/audit/harnesses/boost_freeze_fold_walk.py``): a frozen
  house heat-loss learner only skips. Every freeze arm folds a subset of
  ``null_no_boost``'s folds and none of its own. The 03:00 row still moves
  because the null's scale is not stationary within a day. The replay leaves an
  hour-structured residual (null, from ``BOOST_DAYS[0] - 1`` on: +0.04 K at
  01:00, -0.02 K at 08:00, overall -0.0005 K). Folded at ``HOUSE_LOSS_ALPHA``
  per half-hour sample, it swings the scale 3.0 to 3.5 % within each day
  (2.1 to 3.0 % at flat prices). A freeze removes a contiguous block of that
  oscillation, and the row reads where the partial sum of the skipped steps
  leaves it. So the walk is not monotone in the tail: a longer tail moves the
  block's end across hours whose steps change sign. At each later 03:00 row,
  the freeze-minus-null has the sign of minus the null's skipped steps and
  0.14 to 0.91 of their size. The rest is the steps the kept folds take from
  a different scale.
- The precondition, on this file's own C metric: no formula meets it.
  Policy ``production`` leaves the arms the floor prices (10x1, 30x1) above
  the bound (priced 30x1 +0.0079 vs 0.0052; flat 10x1 +0.0085 vs 0.0062).
  Policy ``slope3h`` holds every press arm at the scenario's hours (priced max
  |C| 0.0037 vs 0.0052; flat 0.0046 vs 0.0062). With ``--shift 1`` it fails
  (priced 120x1 0.0037 vs 0.0034; flat, five arms over a bound of 0.0002).
  The bound itself, |C(press_120x1_full)|, ranges 0.0002 to 0.0062 over those
  four runs, and ``full``'s own 30x1 arm reaches 0.0104 at ``--flat --shift 1``.
  A bound of that size sits inside the selection's scatter, so a formula judged
  against it is judged against the hours.
- Removing the walk lies outside the freeze's sample selection. It needs either
  a learner that folds a day's hours in balance, or a replay with no
  hour-structured residual. Either one is a design, not a build.
"""
from __future__ import annotations

import math
import sys
from datetime import timedelta

import boost_drift_replay as bdr

from heatpump_optimizer.drift import utc_elapsed_seconds, utc_shift

boost_mod = bdr.boost_mod
LENGTHS = ((10, 1), (30, 1), (60, 1), (120, 1), (10, 4), (240, 1), (480, 1))
WINDOW = timedelta(hours=boost_mod.BOOST_HOURS)
LONGEST = boost_mod.BOOST_MAX
FULL = boost_mod.SPACE_SETTLE_TAIL
FLOOR = timedelta(hours=1.5)


def _scaled(slope: timedelta):
    def tail(boosted):
        if boosted is None or boosted >= LONGEST:
            return FULL + slope * math.log(LONGEST / WINDOW)
        if boosted <= timedelta(0):
            return FLOOR
        return max(FLOOR, FULL + slope * math.log(boosted / WINDOW))
    return tail


def _settle_with(tail_of, press_min=timedelta(0)):
    """``BoostState.settle`` with the tail ``tail_of(boosted sum)``."""
    def settle(self, end, since):
        if since is None or self.space_boosted is None:
            self.space_boosted = None
        else:
            self.space_boosted += max(press_min, timedelta(seconds=utc_elapsed_seconds(end, since)))
        until = utc_shift(end, tail_of(self.space_boosted))
        held = self.space_settle_until
        if held is None or utc_elapsed_seconds(until, held) > 0:
            self.space_settle_until = until
    return settle


def _capped(boosted):
    """The round-10 ``settle_tail``: the full tail from the two-hour window on."""
    if boosted is None or boosted >= WINDOW:
        return FULL
    return _scaled(FULL / 2)(boosted)


POLICIES = {
    "production": None,
    "basecap": _settle_with(_capped),
    "full": _settle_with(lambda _b: FULL),
    "none": _settle_with(lambda _b: timedelta(0)),
    "slope6h": _settle_with(_scaled(FULL / 2)),
    "slope3h": _settle_with(_scaled(FULL / 4), press_min=timedelta(minutes=10)),
}


def walk(out: dict) -> tuple[float, float]:
    daily = out["daily"]
    pre = daily[bdr.BOOST_DAYS[0] - 1]
    later = [v / pre - 1.0 for d, v in sorted(daily.items()) if d >= bdr.BOOST_DAYS[0]]
    return max(later, key=abs, default=0.0), out["hh_final"] / pre - 1.0


def leak(outs: dict, arm: str) -> float:
    """C: the press arm's largest-magnitude 03:00 excursion from its freeze twin, over ``pre``."""
    press, freeze = outs[arm]["daily"], outs["freeze_" + arm[len("press_"):]]["daily"]
    pre = press[bdr.BOOST_DAYS[0] - 1]
    gaps = [(v - freeze[d]) / pre for d, v in sorted(press.items())
            if d >= bdr.BOOST_DAYS[0] and d in freeze]
    return max(gaps, key=abs, default=0.0)


def comparable(out: dict) -> dict:
    """The arm's summary without its name, which differs between any two arms."""
    return {k: ([s.as_dict() for s in v] if k in ("tagged", "untagged") else v)
            for k, v in out.items() if k != "arm"}


def run(policy: str) -> dict:
    arms = {f"{kind}_{m}x{c}_{policy}": f"{kind}:{m}:{c}"
            for m, c in LENGTHS for kind in ("press", "freeze")}
    production = boost_mod.BoostState.settle
    if POLICIES[policy] is not None:
        boost_mod.BoostState.settle = POLICIES[policy]
    try:
        return bdr.replay(arms)
    finally:
        boost_mod.BoostState.settle = production


def _flat_prices() -> None:
    days = bdr.day_arrays

    def flat(day_index: int):
        p, *rest = days(day_index)
        return (p * 0.0 + float(p.mean()), *rest)
    bdr.day_arrays = flat


def main() -> int:
    argv = sys.argv[1:]
    if "--flat" in argv:
        argv.remove("--flat")
        _flat_prices()
        print("PRICES: flat")
    if "--shift" in argv:
        at = argv.index("--shift")
        hours = float(argv[at + 1])
        del argv[at:at + 2]
        bdr.BOOST_STARTS = tuple(s + hours for s in bdr.BOOST_STARTS)
        print(f"BOOST_STARTS: {bdr.BOOST_STARTS}")
    policies = argv or ["production", "basecap", "full", "none"]
    outs = bdr.replay({"null_no_boost": "none"})
    for policy in policies:
        outs.update(run(policy))
    for arm, out in outs.items():
        w = walk(out)
        c = f", C {leak(outs, arm):+.4f}" if arm.startswith("press_") else ""
        print(f"WALK {arm}: worst {w[0]:+.4f}, final {w[1]:+.4f}{c}, daily {out['daily']}")
    status = 0
    if "production" in policies and "slope6h" in policies:
        pairs = [(a, a[: -len("production")] + "slope6h") for a in outs if a.endswith("_production")]
        same = [comparable(outs[a]) == comparable(outs[b]) for a, b in pairs]
        print(f"PRODUCTION: {'EQUAL' if all(same) else 'DIFFERS'} to slope6h on "
              f"{sum(same)} of {len(pairs)} arms")
        status |= 0 if all(same) else 1
    if "full" not in policies:
        print("BOUND: not measured, the bound is press_120x1_full's C")
        return status
    bound = abs(leak(outs, "press_120x1_full"))
    if "none" in policies:
        moved = [a for a in outs if a.startswith("press_") and a.endswith("_none")
                 and comparable(outs[a]) != comparable(outs[a[: -len("none")] + "full"])]
        blind_c = abs(leak(outs, "press_120x1_none"))
        sees = bool(moved) and blind_c > bound
        print(f"NULL CONTROL: none differs from full on {len(moved)} press arm(s); "
              f"|C(120x1, none)| {blind_c:.4f} vs bound {bound:.4f}: {'SEES' if sees else 'BLIND'}")
        status |= 0 if sees else 1
    if "production" in policies and "basecap" in policies:
        for arm in (a for a in outs if a.startswith("press_") and a.endswith("_production")):
            twin = arm[: -len("production")] + "basecap"
            c = leak(outs, arm)
            if comparable(outs[arm]) == comparable(outs[twin]):
                print(f"BOUND {arm}: C {c:+.4f}, equal to {twin}: UNCHANGED")
                continue
            held = abs(c) <= bound
            print(f"BOUND {arm}: |C {c:+.4f}| vs {bound:.4f}: {'PASS' if held else 'FAIL'}")
            status |= 0 if held else 1
    if "none" in policies:
        c = leak(outs, "press_240x1_none")
        caught = abs(c) > bound
        print(f"PERTURBATION press_240x1_none: |C {c:+.4f}| vs {bound:.4f}: "
              f"{'FAIL (seen)' if caught else 'PASS (blind)'}")
        status |= 0 if caught else 1
    if "basecap" in policies:
        same = comparable(outs["press_240x1_basecap"]) == comparable(outs["press_240x1_full"])
        print(f"BASECAP press_240x1_basecap: C {leak(outs, 'press_240x1_basecap'):+.4f}, "
              f"{'equal' if same else 'differs'} to press_240x1_full (informational, ungated)")
    return status


if __name__ == "__main__":
    sys.exit(main())
