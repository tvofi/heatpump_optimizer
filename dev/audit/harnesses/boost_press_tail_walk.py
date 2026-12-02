"""The house heat-loss scale's walk under each settling-tail policy, per press arm.

R10-OUTSIDE-LEARNER-ROBUSTNESS-P2's measurement, on tests/boost_drift_replay.py's
own replay: every arm forks from one shared pre-boost state; on each boost day a
space press at each window start, held ``minutes`` and cancelled (a press of
two hours or more is pressed for its length through ``set_channel``'s
``duration`` and expires instead), ``count`` presses one cycle apart. ``press`` arms drive
the true house with the boost for the share of each cycle the press held it;
``freeze`` arms run the same presses and tails with the house on the plan, the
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
row from the one before the first boost day) and ``final``. ``worst`` is
dominated by the sample selection a freeze makes, not by boost heat: a freeze
arm, which carries no boost heat, walks as far, and ``null_no_boost`` walks
further than any bound on it would allow. So each press arm also prints ``C``,
the largest-magnitude ``(press_d - freeze_d) / pre`` over the same 03:00 rows,
against the same policy's freeze twin: the selection is held fixed and only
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
  bound, or the bound would pass a four-hour boost with no tail at all
  (exit 1; orchestrator ruling under mandate 6893738184, option (a)).
- ``BASECAP`` (``basecap`` and ``full`` run): informational, never a gate.
  On every arm whose boosted sum reaches two hours the round-10 cap gives the
  full tail, so ``basecap`` equals ``full`` there, and which of two ``full``
  arms leaks more is a property of the solve's floats, which differ across
  BLAS builds. The line prints whether ``press_240x1_basecap`` equals its
  ``full`` twin, and its C.

    PYTHONPATH=tests/hastub:tests:custom_components \\
        python3 dev/audit/harnesses/boost_press_tail_walk.py [--flat] [policy ...]

``--flat``: the flat-price null control. Every day's price is one constant,
so the plan has no price reason to move heat between hours, and the arms
differ only by the boost heat and the freeze. A tail policy's walk measured
against ``full`` under flat prices is the walk with no price-shaped plan
behind the freeze's sample selection.

Default policies ``production basecap full none``. Every arm replays the cycles past
the shared prefix with a production solve each; it is a harness, not a gate
script.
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
