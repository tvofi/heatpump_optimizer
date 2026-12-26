#!/usr/bin/env python3
"""R12-SIMPLIFY-P09: the plans of houses that price a compressor start, followed for a day, against another tree's solver.

    python3 dev/audit/harnesses/r12_simplify_p09.py [--tree DIR] [--rows a,b] [--seeds 0,1,2] [--loop LOSS]

Metric: ``r12_simplify_p08.py``'s one number of a followed day (its ``--loop``, its house and its limits), plus what the day's
compressor starts cost at the product's own price for one. Without ``--loop`` the shipped plan's own objective.
Perturbation: ``--tree`` a worktree of the base, whose descents first run with the supply ceiling lifted: the ``*_one_mild`` rows move.
Taking ``_committed_ends`` down to a multi-start's winner alone moves most rows, ``wear3_one_shoulder`` for the worse in every draw.
``free_*`` prices no start and is the null row, equal in all of them.
Null: the draws' spread, as in ``r12_simplify_p08.py``.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import r12_simplify_p08 as p08

TWO, VALVE = {"two_zone": True}, p08.VALVE
#: name: (price profile, weather profile, plant figures, cycling cost, whether the pump is clamped at its floor)
PLANTS = {"one": {}, "two": TWO, "one_valve": VALVE, "two_valve": {**TWO, **VALVE}}
DAYS = {"cold": ("winter_typical", "winter_cold"), "mild": ("flat", "winter_mild"), "shoulder": ("shoulder", "shoulder")}
STARTS = {"clamped": (0.0, True), "wear1": (1.0, False), "wear3": (3.0, True)}
ROWS = {f"{s}_{p}_{d}": (*day, figures, *start) for s, start in STARTS.items() for p, figures in PLANTS.items() for d, day in DAYS.items()}
ROWS |= {f"free_two_{d}": (*day, TWO, 0.0, False) for d, day in DAYS.items()}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--rows", default=",".join(ROWS))
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--loop", type=float)
    args = ap.parse_args()
    for part in ("tests", "custom_components", "tests/hastub"):
        sys.path.insert(0, str(Path(args.tree).resolve() / part))
    import numpy as np
    build, ran, price = p08.build, [], []

    def priced(name: str, seed: int):
        """``p08.build``'s solver with the row's start cost and floor, noting the draw of the hours each plan is followed."""
        opt, inputs = build(name, seed)
        opt.config.cycling_cost, opt.config.clamp_planned_levels = ROWS[name][3:]
        price[:], solve = [opt.config.start_price], opt.optimize

        def noted(**given):
            plan = solve(**given)
            ran.extend(np.asarray(plan.power_schedule[:12], dtype=float) > opt.model.params.min_electrical_power / 2.0)
            return plan
        opt.optimize = noted
        return opt, inputs

    p08.build = priced
    for name in args.rows.split(","):
        px, wx, figures, *_ = ROWS[name]
        p08.ALL[name] = (px, wx, None, False, figures)
        for seed in map(int, args.seeds.split(",")):
            ran.clear()
            if args.loop:
                bill = p08.followed(name, seed, args.loop)
                on = np.array([False, *ran])
                starts = int(np.sum(on[1:] & ~on[:-1]))
                print(f"RESULT followed_{name}_{seed}={bill + starts * price[0]:.4f} starts={starts}", flush=True)
            else:
                opt, inputs = priced(name, seed)
                print(f"RESULT objective_{name}_{seed}={opt.optimize(inputs=inputs).objective_value:.4f}", flush=True)


if __name__ == "__main__":
    main()
