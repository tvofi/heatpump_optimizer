#!/usr/bin/env python3
"""Hot-water charges at minute resolution, and the legs R1 serves around them (carry 0af54cf3).

Bankaifan's recording (#3529, comment 7556716141, posted 2026-12-09; window
2026-12-05 to 2026-12-08, Europe/Berlin; ``tools/replay/export.py --days 3``,
``--check`` clean) samples the supply and the tank every 30 s and the power
meter about every 15 s, with the pump's operating-mode sensor. Design notes d3
and d6 of R11-OUTSIDE-DHW-SHORT-CHARGE (design/R11-OUTSIDE-DHW-SHORT-CHARGE
4e70edba68) asked for such a series through a charge from a stop and through
one entered from running heating.

Three subcommands, run from a worktree root:

``cut EXPORT --out FIXTURE`` writes the committed fixture from the
contributor's archive, which is never committed. Of the export it keeps the
format, time zone and window, the four entry options naming ``ROLE_KEYS``'s
roles, and the rows of ``ENTITIES`` from ``PAD`` before each hot-water charge
to ``PAD`` after it. It keeps every operating-mode row, and of the values the row in
force at each ``GRID`` instant (each row's time and state only).
The rest of the config entry, every other entity and every other attribute
are dropped.

``series FIXTURE`` prints, per charge (a run of the operating-mode sensor in
``hot_water``). It prints its entry (local time), what it was entered from (``stop``:
the compressor at 0 Hz as the mode changed; else ``running <mode>``). Then its
minutes, the supply and the tank at the entry, and the approach: the minutes
from the entry to the first supply reading above the tank reading in force,
``never`` where the charge ended first. Null control: the supply at the entry
is below the tank in every charge, so no approach is 0 by construction.

``sweep [--base DIR]`` runs every 4-step plan of space {0, 1, 2} and hot
water {0, 0.2, 0.5, 1, 1.5, 2} kW at floor 0.5 through ``duty_legs._legs``.
The arms are rule first {dhw, space} x before {IDLE, SPACE, DHW} x stopped
{false, true} x dhw_min {0, 10}, heat_min 0, extra None. It counts per arm
``exit_short``: the split steps whose hot-water leg is the step's last, an
idle step right of it, served under dhw_min. With ``--base`` it adds the steps
whose legs differ (``moved``) and those of them that are not such a step
(``moved_elsewhere``, the null: 0), and the moved total of the rule-"dhw" and
dhw_min-0 arms (the second null: 0).

    PYTHONPATH=tests/hastub:custom_components:tests \\
        python3 dev/audit/harnesses/dhw_short_charge.py sweep --base <base worktree>
"""
from __future__ import annotations

import argparse
import bisect
import io
import itertools
import json
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

MODE = "sensor.e_7ed5f45e6c"  # the export's mask of the pump's operating-mode sensor
SUPPLY, TANK, POWER, FREQ = ("sensor.heat_pump_supply_temp", "sensor.dhw_temp", "sensor.heat_pump_power",
                             "sensor.compressor_freq_sensor")
ENTITIES = (MODE, SUPPLY, TANK, POWER, FREQ)
#: The entry options naming the four roles, the one part of the config entry kept.
ROLE_KEYS = {SUPPLY: "heat_pump_supply_temp_entity", TANK: "dhw_temp_entity", POWER: "heat_pump_power_entity",
             FREQ: "compressor_freq_sensor"}
#: Minutes kept either side of a charge: the heating before an entry and the stop after an exit.
PAD = timedelta(minutes=10)
#: The grid a value is kept on: the row in force at each instant (the meter's own period; supply and tank report
#: every 30 s).
GRID = timedelta(seconds=15)
SPACE_KW, DHW_KW, FLOOR_KW, STEPS = (0.0, 1.0, 2.0), (0.0, 0.2, 0.5, 1.0, 1.5, 2.0), 0.5, 4
#: Minutes: a leg R1 lengthened reads the minimum less a float's rounding.
TOL_MIN = 1e-6
ARMS = list(itertools.product(("dhw", "space"), (0, 1, 2), (False, True), (0.0, 10.0)))


def _t(text: str) -> datetime:
    return datetime.fromisoformat(text)


def _charges(rows: list) -> list[tuple[datetime, datetime, str]]:
    """Each run of ``hot_water`` rows: entry, exit and the mode before it."""
    out, entry, prev = [], None, None
    for row in rows:
        if row[1] == "hot_water" and entry is None:
            entry, before = _t(row[0]), prev
        elif row[1] != "hot_water" and entry is not None:
            out.append((entry, _t(row[0]), before))
            entry = None
        prev = row[1]
    return out


def cut(export: Path, out: Path) -> None:
    src = json.loads(export.read_text())
    spans = [(a - PAD, b + PAD) for a, b, _ in _charges(src["states"][MODE])]
    states = {}
    for ent in ENTITIES:
        rows, kept = src["states"][ent], []
        times = [_t(r[0]) for r in rows]
        for a, b in spans:
            if ent == MODE:
                picks = range(max(bisect.bisect_right(times, a) - 1, 0), bisect.bisect_right(times, b))
            else:
                grid = (a + GRID * k for k in range(int((b - a) / GRID) + 1))
                picks = sorted({i for i in (bisect.bisect_right(times, g) - 1 for g in grid) if i >= 0})
            for r in (rows[i] for i in picks):
                row = [r[0], r[1], {}, None]
                if not kept or kept[-1][0] != row[0]:
                    kept.append(row)
        states[ent] = kept
    options = {key: ent for ent, key in ROLE_KEYS.items() if src["entry"]["options"].get(key) == ent}
    fixture = {"format": src["format"], "time_zone": src["time_zone"], "window": src["window"],
               "entry": {"data": {}, "options": options}, "inputs": list(ENTITIES), "states": states}
    out.write_text(json.dumps(fixture, indent=None, separators=(",", ":")) + "\n")


def _at(rows: list, t: datetime) -> float | None:
    i = bisect.bisect_right([_t(r[0]) for r in rows], t) - 1
    try:
        return float(rows[i][1]) if i >= 0 else None
    except (TypeError, ValueError):
        return None


def series(fixture: Path) -> None:
    d = json.loads(fixture.read_text())
    tz, s = ZoneInfo(d["time_zone"]), d["states"]
    print("entry (local)     from             minutes  supply  tank  approach")
    for entry, exit_, before in _charges(s[MODE]):
        hz = _at(s[FREQ], entry - timedelta(seconds=1))
        origin = "stop" if not hz else f"running {before}"
        sup0, tank0 = _at(s[SUPPLY], entry), _at(s[TANK], entry)
        times = sorted({_t(r[0]) for r in s[SUPPLY] + s[TANK] if entry <= _t(r[0]) < exit_})
        passed = next((t for t in times if _at(s[SUPPLY], t) > _at(s[TANK], t)), None)
        approach = "never" if passed is None else f"{(passed - entry).total_seconds() / 60:.1f}"
        print(f"{entry.astimezone(tz):%Y-%m-%d %H:%M}  {origin:15s}  {(exit_ - entry).total_seconds() / 60:7.1f}"
              f"  {sup0:6.1f}  {tank0:4.1f}  {approach}")


def _dump(tree: Path) -> bytes:
    """Every arm's legs under ``tree``'s ``duty_legs``, as an npz."""
    sys.path[:0] = [str(tree / "custom_components"), str(tree / "tests" / "hastub")]
    from heatpump_optimizer import duty_legs as dl
    from heatpump_optimizer.plan_step import PLAN_STEP_MINUTES

    space = np.array(list(itertools.product(SPACE_KW, repeat=STEPS)))
    dhw = np.array(list(itertools.product(DHW_KW, repeat=STEPS)))
    space, dhw = np.repeat(space, len(dhw), axis=0), np.tile(dhw, (len(space), 1))
    out = {}
    for n, (first, before, stopped, dhw_min) in enumerate(ARMS):
        rule = dl.LegRule(first, None, 0.0, dhw_min, before, stopped)
        f, l, t, m = dl._legs(space, dhw, FLOOR_KW, PLAN_STEP_MINUTES, rule)
        out[f"a{n}"] = np.stack([f, l, t.astype(float), m], axis=0)
    buf = io.BytesIO()
    np.savez_compressed(buf, **out)
    return buf.getvalue()


def _load(tree: Path) -> dict[str, np.ndarray]:
    raw = subprocess.run([sys.executable, __file__, "dump", str(tree)], check=True, capture_output=True).stdout
    return dict(np.load(io.BytesIO(raw)))


def _exit_step(legs: np.ndarray) -> np.ndarray:
    """Per step: a split step whose last leg is hot water with an idle step right of it."""
    first, last, two = legs[0], legs[1], legs[2] > 0
    idle_after = np.zeros(first.shape, dtype=bool)
    idle_after[:, :-1] = first[:, 1:] == 0
    return two & (last == 2) & idle_after


def sweep(base: Path | None) -> None:
    head = _load(Path(__file__).resolve().parents[3])
    old = _load(base) if base else None
    nulls = {"moved_elsewhere": 0, "moved_dhw_first_or_off": 0}
    print(f"plans per arm: {len(SPACE_KW) ** STEPS * len(DHW_KW) ** STEPS}, arms: {len(ARMS)}")
    for n, (first, before, stopped, dhw_min) in enumerate(ARMS):
        legs = head[f"a{n}"]

        def short(x: np.ndarray) -> int:
            return int((_exit_step(x) & (15.0 - x[3] < dhw_min - TOL_MIN)).sum())

        row = f"rule={first} before={before} stopped={int(stopped)} dhw_min={dhw_min:g}: exit_short head={short(legs)}"
        if old is not None:
            b = old[f"a{n}"]
            moved = (b != legs).any(axis=0)
            elsewhere = int((moved & ~(_exit_step(b) | _exit_step(legs))).sum())
            row += f" base={short(b)} moved={int(moved.sum())} moved_elsewhere={elsewhere}"
            nulls["moved_elsewhere"] += elsewhere
            if first == "dhw" or dhw_min == 0:
                nulls["moved_dhw_first_or_off"] += int(moved.sum())
        print(row)
    if old is not None:
        print("TOTAL " + " ".join(f"{k}={v}" for k, v in nulls.items()))


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("cut")
    c.add_argument("export", type=Path)
    c.add_argument("--out", type=Path, required=True)
    sub.add_parser("series").add_argument("fixture", type=Path)
    sub.add_parser("sweep").add_argument("--base", type=Path)
    sub.add_parser("dump").add_argument("tree", type=Path)
    a = ap.parse_args()
    if a.cmd == "cut":
        cut(a.export, a.out)
    elif a.cmd == "series":
        series(a.fixture)
    elif a.cmd == "sweep":
        sweep(a.base)
    else:
        sys.stdout.buffer.write(_dump(a.tree))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
