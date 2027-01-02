"""#4590, the refused half: a priced duty switch's unpriced descent started from
two points, the relaxed plan and the guess, instead of the full start set.

Metric, one line: per day, the shipped objective, the priced hot-water
shortfall beside it, the multi-start entries and their starts, both ways.

A record of an earlier tree: ``optimizer._descend`` has changed its signature
since, and no seeded descent runs on this one. Fewer starts for the unpriced descent also cost less, but they
ship other plans: a start set of two loses basins the full one reaches. The
harness patches ``_relaxed_plans`` in memory and never writes the tree.

Null control: ``--null`` prices no stop, so no second descent runs and both
arms must print the same objective on every day.

Run from the repository root; ``--days N`` takes the first N days of the grid:

    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/duty_switch_seeded_descent.py
"""
import argparse
import os
import sys
from unittest import mock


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


for _pin in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_pin, "1")
sys.path[:0] = [str(repo_root(__file__) / p) for p in ("tests", "custom_components")]

import golden  # noqa: E402
import numpy as np  # noqa: E402
from heatpump_optimizer import optimizer as om  # noqa: E402
from profiles import solve_inputs  # noqa: E402

DAYS = [(two, prices, weather)
        for prices, weather in (("winter_moderate", "winter_cold"), ("winter_typical", "winter_cold"),
                                ("flat", "winter_cold"), ("shoulder", "shoulder"), ("winter_extreme", "winter_cold"))
        for two in (True, False)]


def seeded(opt, rescope, scope, headroom, starts, dhw_plan, arm=om._BOTH, memo=None, quieten=False):
    """An earlier ``_relaxed_plans``, the unpriced descent of a cold solve started from two points."""
    def descend(at, begin, descent):
        if not quieten:
            return om._descend(opt, at, begin, dhw_plan, descent, memo)
        return om.descend_quietened(
            lambda x: om._descend(opt, at, x, dhw_plan, descent, memo), begin, dhw_plan, om._lower_bound_start(at[0]))

    priced = opt.config.start_price > 0 and om._priced_stops(opt) is not None
    cold = len(starts) > 2
    relaxed = None
    if arm != om._UNPRICED or not priced or cold:
        relaxed = descend(scope, starts, om._RELAXED)
    res, plans = None, []
    if arm != om._UNPRICED or not priced:
        res = relaxed
        plans.append(np.clip(om._committed_ends(opt, res), 0.0, headroom))
    if arm != om._OPERAND and priced:
        room, free = rescope(None)
        free_starts = [np.minimum(x, room) for x in starts]
        if cold:
            free_starts = om._unique_starts([np.clip(relaxed.x, 0.0, room), free_starts[0]])
        free_res = descend(free, free_starts, om._UNPRICED)
        plans.append(np.clip(om._committed_ends(opt, free_res), 0.0, room))
        res = free_res if res is None else res
    return res, plans


def solve(two, prices, weather, stop, plans):
    """One day's solve: objective, priced shortfall, multi-starts, starts."""
    sc = golden.make(two_zone=two, price_profile=prices, weather_profile=weather, opt_overrides={
        "cycling_cost": 2.0, "duty_switch_stop_probability": (stop, stop), "duty_switch_off_seconds": (300.0, 300.0)})
    entries, real = [], om._multi_start_minimize

    def spy(objective, starts, *args, **kwargs):
        entries.append(len(starts))
        return real(objective, starts, *args, **kwargs)

    kept = []
    lowest = om._lowest_arm
    with mock.patch.object(om, "_multi_start_minimize", spy), mock.patch.object(om, "_relaxed_plans", plans), \
            mock.patch.object(om, "_lowest_arm", lambda *a: kept.append(lowest(*a)) or kept[-1]):
        result = sc["optimizer"].optimize(inputs=solve_inputs(
            initial_state=sc["state"], prices=sc["prices"], outdoor_temps=sc["outdoor"], wind_speeds=sc["wind"],
            precipitation=sc["rain"], solar_radiation=sc["solar"], start_time=golden.START))
    return result.objective_value, kept[-1].dhw_breach_cost, len(entries), sum(entries)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=len(DAYS))
    ap.add_argument("--null", action="store_true")
    a = ap.parse_args()
    stop, real, worst = 0.0 if a.null else 0.5, om._relaxed_plans, 0.0
    for two, prices, weather in DAYS[:a.days]:
        full, seed = (solve(two, prices, weather, stop, p) for p in (real, seeded))
        loss = 100.0 * (seed[0] + seed[1] - full[0] - full[1]) / abs(full[0])
        worst = max(worst, loss)
        print(f"{'two' if two else 'one'}|{prices}: full J {full[0]:.5f} shortfall {full[1]:.2f} "
              f"descents {full[2]} starts {full[3]}; seeded J {seed[0]:.5f} shortfall {seed[1]:.2f} "
              f"descents {seed[2]} starts {seed[3]}; loss {loss:+.4f} %", flush=True)
    print(f"RESULT seeded_worst_loss={worst:.4f} %")


if __name__ == "__main__":
    main()
