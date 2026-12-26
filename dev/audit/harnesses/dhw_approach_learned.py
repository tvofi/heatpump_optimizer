#!/usr/bin/env python3
"""The hot-water approach the head learns from Bankaifan's series (R11-OUTSIDE-DHW-APPROACH-LEARNER, #3529).

Reads the fixture ``dhw_short_charge.py`` cut (``dhw_short_charge/contrib-2026-12-05-to-07.json``) and
prints what ``dhw_approach`` (the tree's production module) learns from it. A separate harness, so the
short-charge one stays byte-identical to its own pull request (#4205).

``learned [FIXTURE]`` takes each charge's approach from ``dhw_short_charge.py series`` (a pass at its
approach; a charge that never passes is censored at its minutes, kept at or above ``--served``, else
tallied short) and prints the kept samples and the estimate. ``--tick`` instead drives every charge
through ``duty_switch.note_mode_write`` and a ``note_pass`` each minute, the arbiter's own path.

Perturbations, each the null control of a design figure: ``--drop-above M`` removes the passes above
M minutes. ``--drop M`` removes the pass nearest M; ``--add-censored M`` adds one leg censored at M.
``--append-censored M --count N`` appends N legs censored at M (``served`` for the minimum served each
time) and prints the estimate after each. ``--no-latch`` clears the raised flag at each append.

    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/dhw_approach_learned.py learned
"""
from __future__ import annotations

import argparse
import asyncio
import importlib.util
import json
import sys
from datetime import timedelta
from pathlib import Path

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


ROOT = repo_root(__file__)
HERE = Path(__file__).resolve().parent
FIXTURE = HERE / "dhw_short_charge" / "contrib-2026-12-05-to-07.json"
sys.path[:0] = [str(ROOT / "custom_components"), str(ROOT / "tests" / "hastub")]

from heatpump_optimizer import dhw_approach as ap, duty_switch as ds, pump_mode as pm  # noqa: E402

_spec = importlib.util.spec_from_file_location("dhw_short_charge", HERE / "dhw_short_charge.py")
sc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sc)


def series_approach(fixture: Path, served: float) -> ap.Approach:
    """The series' charges as the learner books them."""
    d = json.loads(fixture.read_text())
    s, out = d["states"], ap.Approach()
    for entry, exit_, _before in sc._charges(s[sc.MODE]):
        times = sorted({sc._t(r[0]) for r in s[sc.SUPPLY] + s[sc.TANK] if entry <= sc._t(r[0]) < exit_})
        passed = next((t for t in times if sc._at(s[sc.SUPPLY], t) > sc._at(s[sc.TANK], t)), None)
        stop = not sc._at(s[sc.FREQ], entry - timedelta(seconds=1))
        if passed is None:
            out.book_leg((exit_ - entry).total_seconds() / 60.0, False, stop, served)
        else:
            out.book_leg((passed - entry).total_seconds() / 60.0, True, stop, served)
    return out


class _Store:
    async def async_save(self, data):
        self.saved = data


def tick_approach(fixture: Path, served: float) -> ap.Approach:
    """The same charges through the record, a pass each minute, both sources polling."""
    d = json.loads(fixture.read_text())
    s = d["states"]
    rows = {e: [(sc._t(r[0]), float(r[1])) for r in s[e]] for e in (sc.SUPPLY, sc.TANK)}

    def ctx(t):
        vals = {}
        for e, key in ((sc.SUPPLY, "supply"), (sc.TANK, "tank")):
            past = [r for r in rows[e] if r[0] <= t]
            vals[f"{key}_c"] = past[-1][1] if past else None
            vals[f"{key}_age_min"] = (t - past[-1][0]).total_seconds() / 60.0 if past else None
            vals[f"{key}_polls"] = True
        return ds.SwitchContext(**vals)

    rec = ds._Record(None, _Store())
    rec.loaded, rec.served_dhw_min = True, served
    for entry, exit_, _before in sc._charges(s[sc.MODE]):
        ds.note_mode_write(rec, entry, pm.MODE_HEAT, pm.MODE_DHW, ctx(entry))
        t = entry + timedelta(minutes=1)
        while t < exit_:
            asyncio.run(ds.note_pass(rec, t, ctx(t)))
            t += timedelta(minutes=1)
        ds.note_mode_write(rec, exit_, pm.MODE_DHW, pm.MODE_HEAT, ctx(exit_))
    return rec.learner.approach


def learned(a: argparse.Namespace) -> None:
    got = (tick_approach if a.tick else series_approach)(a.fixture, a.served)
    samples = list(got.samples)
    if a.drop_above is not None:
        samples = [x for x in samples if not (x.passed and x.minutes > a.drop_above)]
    if a.drop is not None:
        passes = [x for x in samples if x.passed]
        samples.remove(min(passes, key=lambda x: abs(x.minutes - a.drop)))
    if a.add_censored is not None:
        samples.append(ap.Sample(a.add_censored, False, False))
    approach = ap.Approach(tuple(samples), raised=False, short=got.short)
    approach.raised = approach.minutes > 0.0
    print("kept:", " ".join(f"{x.minutes:.2f}{'' if x.passed else '+'}" for x in approach.samples))
    print(f"short: {approach.short}")
    print(f"estimate: {approach.minutes:g}")
    if a.append_censored is not None:
        seq = [approach.minutes]
        for _ in range(a.count):
            at = max(a.served, seq[-1]) if a.append_censored == "served" else float(a.append_censored)
            approach.book_leg(at, False, False, at)
            approach.raised = approach.raised and not a.no_latch
            seq.append(approach.minutes)
        print("appended:", " ".join(f"{v:g}" for v in seq))
        print(f"min after the first append: {min(seq[1:]):g}")


def main() -> int:
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    le = sub.add_parser("learned")
    le.add_argument("fixture", type=Path, nargs="?", default=FIXTURE)
    le.add_argument("--served", type=float, default=10.0)
    le.add_argument("--tick", action="store_true")
    le.add_argument("--drop-above", type=float)
    le.add_argument("--drop", type=float)
    le.add_argument("--add-censored", type=float)
    le.add_argument("--append-censored")
    le.add_argument("--count", type=int, default=14)
    le.add_argument("--no-latch", action="store_true")
    learned(p.parse_args())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
