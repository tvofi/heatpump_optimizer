#!/usr/bin/env python3
"""A hot-water leg entered from a stopped compressor, swept over every 4-step plan (R11-OUTSIDE-DHW-SHORT-CHARGE).

Outside report on #3805 by Bankaifan: a 10-min hot-water release from a
stopped compressor left the tank's top sensor flat, and the minimum hot-water
leg (``duty_legs._with_minimums``, R1) read the release as part of a run an
idle step continued. Written by the fixer from the design's spike p2
(design/R11-OUTSIDE-DHW-SHORT-CHARGE 4e70edba68, section 1); no finder
harness exists for an outside report.

The sweep: every plan of 4 steps with space draw in {0, 1, 2} kW and hot-water
draw in {0, 0.2, 0.5, 1, 1.5, 2} kW at floor 0.5. Each runs through
``duty_legs.plan_legs``'s arrays (``_legs``), under every arm of rule first
{dhw, space} x extra {None, 2.0} x before {IDLE, SPACE, DHW} x stopped
{false, true} x dhw_min {0, 10, 15} x heat_min {0, 10}. A tree whose
``LegRule`` has no ``stopped`` field reads every arm as not stopped.

Per tree, ``entry_short`` counts the split steps whose first leg is hot water
entered from a stop (after an idle step, or step 0 of a stopped plan) and
served for less than dhw_min (less ``TOL_MIN``). These are the closed hot-water compressor segments under
the minimum. With ``--base DIR`` it also prints, per arm, the steps whose
legs differ between the two trees (``moved``). It prints those of them that are not
such an entry step (``moved_elsewhere``, the null: 0 in every arm), and the
totals over the rule-"space" arms (the second null: 0 moved).

Run it from a worktree root at the head, naming the base's worktree:

    PYTHONPATH=tests/hastub:custom_components:tests \\
        python3 dev/audit/harnesses/dhw_entry_from_stop.py --base <base worktree>

Without ``--base`` it prints the head's per-arm ``entry_short`` alone.
"""
from __future__ import annotations

import argparse
import io
import itertools
import subprocess
import sys
from pathlib import Path

import numpy as np

SPACE_KW = (0.0, 1.0, 2.0)
DHW_KW = (0.0, 0.2, 0.5, 1.0, 1.5, 2.0)
FLOOR_KW = 0.5
STEPS = 4
#: Minutes: a leg R1 lengthened to the minimum reads it less a float's rounding (9.999999999999998).
TOL_MIN = 1e-6
ARMS = list(itertools.product(("dhw", "space"), (None, 2.0), (0, 1, 2), (False, True), (0.0, 10.0, 15.0),
                              (0.0, 10.0)))


def _plans() -> tuple[np.ndarray, np.ndarray]:
    space = np.array(list(itertools.product(SPACE_KW, repeat=STEPS)))
    dhw = np.array(list(itertools.product(DHW_KW, repeat=STEPS)))
    return np.repeat(space, len(dhw), axis=0), np.tile(dhw, (len(space), 1))


def _dump(tree: Path) -> bytes:
    """Every arm's legs under ``tree``'s ``duty_legs``, as an npz."""
    sys.path[:0] = [str(tree / "custom_components"), str(tree / "tests" / "hastub")]
    from heatpump_optimizer import duty_legs as dl
    from heatpump_optimizer.plan_step import PLAN_STEP_MINUTES

    space, dhw = _plans()
    out = {}
    for n, (first, extra, before, stopped, dhw_min, heat_min) in enumerate(ARMS):
        kw = {"heat_min": heat_min, "dhw_min": dhw_min, "before": before}
        if "stopped" in dl.LegRule._fields:
            kw["stopped"] = stopped
        f, l, t, m = dl._legs(space, dhw, FLOOR_KW, PLAN_STEP_MINUTES, dl.LegRule(first, extra, **kw))
        out[f"a{n}"] = np.stack([f, l, t.astype(float), m], axis=0)
    buf = io.BytesIO()
    np.savez_compressed(buf, **out)
    return buf.getvalue()


def _load(tree: Path) -> dict[str, np.ndarray]:
    raw = subprocess.run([sys.executable, __file__, "--dump", str(tree)], check=True, capture_output=True).stdout
    return dict(np.load(io.BytesIO(raw)))


def _entry(legs: np.ndarray, stopped: bool) -> np.ndarray:
    """Per step: a split step whose first leg is hot water, entered from a stop."""
    first, two = legs[0], legs[2] > 0
    after_idle = np.zeros(first.shape, dtype=bool)
    after_idle[:, 1:] = first[:, :-1] == 0
    after_idle[:, 0] = stopped
    return two & (first == 2) & after_idle


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dump")
    ap.add_argument("--base")
    a = ap.parse_args()
    if a.dump:
        sys.stdout.buffer.write(_dump(Path(a.dump)))
        return 0
    head = _load(Path(__file__).resolve().parents[3])
    base = _load(Path(a.base)) if a.base else None
    totals = {"space_moved": 0, "moved_elsewhere": 0}
    print(f"plans per arm: {len(_plans()[0])}, arms: {len(ARMS)}")
    for n, (first, extra, before, stopped, dhw_min, heat_min) in enumerate(ARMS):
        legs = head[f"a{n}"]
        entry = _entry(legs, stopped)
        short = int((entry & (legs[3] < dhw_min - TOL_MIN)).sum())
        row = f"rule={first} extra={extra} before={before} stopped={int(stopped)} dhw_min={dhw_min:g} " \
              f"heat_min={heat_min:g}: entry_short head={short}"
        if base is not None:
            b = base[f"a{n}"]
            b_short = int((_entry(b, stopped) & (b[3] < dhw_min - TOL_MIN)).sum())
            moved = (b != legs).any(axis=0)
            elsewhere = int((moved & ~(_entry(b, stopped) | entry)).sum())
            row += f" base={b_short} moved={int(moved.sum())} moved_elsewhere={elsewhere}"
            totals["moved_elsewhere"] += elsewhere
            if first == "space":
                totals["space_moved"] += int(moved.sum())
        print(row)
    if base is not None:
        print(f"TOTAL space_moved={totals['space_moved']} moved_elsewhere={totals['moved_elsewhere']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
