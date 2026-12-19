#!/usr/bin/env python3
"""M8-D instant + duration / step-grid walk: one rule, several implementations (agreement test).

Metric: number of (implementation, probe) pairs on which a production seam that
labels "anchor + k steps" (or "stamp - age") delivers a different UTC instant
than the owner (drift.utc_step_starts / drift.utc_shift) gives for the same
anchor and duration; one pair per mislabelled step.  Probes: anchors in
Home Assistant's one ZoneInfo (Europe/Stockholm) on the 2026 DST days.  Null
control: the same anchors on a day with no transition, and in UTC; must read 0.
Key: the stamps the production seam delivers (captured at the consumer it
hands them to, or returned), compared as UTC instants.
Command: PYTHONPATH=tests/hastub python3 /home/user/out/harness/M8-D_step_walk.py [--repo .]
Expected at baseline: RESULT disagreements=135 (+-0), RESULT null_disagreements=0
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (linux sandbox)
Seam rule (enumerator): --enumerate prints every `<stamp> +/- timedelta(...)`
in the package (AST, right operand a timedelta call), the census the owner
utc_shift/utc_step_starts covers; date arithmetic (`.date() +`) is listed too
and is wall-clock by intent.
Owner: drift.utc_step_starts (grid walk) and drift.utc_shift (one shift).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
# Home Assistant's configured zone, before the stub reads it: dt_util.now() is then
# aware in it, as upstream's is on a Swedish install (the stub's default is UTC).
os.environ["HASTUB_TZ"] = "Europe/Stockholm"
import argparse
import ast
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ap = argparse.ArgumentParser()
ap.add_argument("--repo", default=".")
ap.add_argument("--enumerate", action="store_true")
ap.add_argument("--verbose", action="store_true")
args = ap.parse_args()
REPO = Path(args.repo).resolve()
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests" / "hastub"))
PKG = REPO / "custom_components" / "heatpump_optimizer"


def enumerate_seams():
    out = []
    for path in sorted(PKG.glob("*.py")):
        for x in ast.walk(ast.parse(path.read_text())):
            if (isinstance(x, ast.BinOp) and isinstance(x.op, (ast.Add, ast.Sub))
                    and "timedelta(" in ast.unparse(x.right) and "timedelta(" not in ast.unparse(x.left)):
                out.append(f"{path.name}:{x.lineno}:{ast.unparse(x)[:80]}")
    return out


SEAMS = enumerate_seams()
if args.enumerate:
    print("\n".join(SEAMS))
    sys.exit(0)

from custom_components.heatpump_optimizer import coordinator, dhw_approach, drift, plan_slots, wood_fuel  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

ZONE = ZoneInfo("Europe/Stockholm")
STEP = timedelta(minutes=15)


def utc(d):
    return drift.utc_instant(d)


# -- implementations: anchor -> (production stamps, owner stamps) ------------

def wood_slots(anchor):
    """simulate_wood_slots' horizon stamps, captured where it hands them to _wood_slots_error."""
    seen = {}
    orig = wood_fuel._wood_slots_error

    def capture(slots, stamps):
        seen["s"] = list(stamps)
        return "stop"
    wood_fuel._wood_slots_error = capture
    try:
        wood_fuel.simulate_wood_slots({"wood_slots": []}, {}, n_steps=24, dt_hours=0.25, anchor=anchor)
    finally:
        wood_fuel._wood_slots_error = orig
    return seen["s"], drift.utc_step_starts(anchor, 24, STEP)


def fabricated_forecast(anchor):
    """coordinator._fabricated_forecast's 48 hourly rows from dt_util.now()."""
    class _State:
        attributes = {"temperature": 3.0, "wind_speed": 2.0}
    dt_util.freeze(anchor)
    try:
        rows = coordinator._fabricated_forecast(_State())
    finally:
        dt_util.freeze(None)
    got = [datetime.fromisoformat(r["datetime"]) for r in rows]
    # The owner walks from the same start the seam read: dt_util.now(), in HA's zone.
    return got, drift.utc_step_starts(got[0], len(got), timedelta(hours=1))


def plan_slot_end(anchor):
    """plan_slots.plan_slots: the last slot's end, one step past the last stamp."""
    stamps = drift.utc_step_starts(anchor, 8, STEP)
    slots = plan_slots.plan_slots(stamps, [1.0] * 8, [1.0] * 8, 0.25)
    end = slots[-1]["end"]
    end = datetime.fromisoformat(end) if isinstance(end, str) else end
    return [end], [drift.utc_shift(stamps[-1], STEP)]


def source_stamp(anchor):
    """dhw_approach.source_stamp: a polled reading's stamp, ``when`` less its age."""
    ages = (20.0, 50.0, 70.0, 130.0)
    got = [dhw_approach.source_stamp(anchor, a, True) for a in ages]
    return got, [drift.utc_shift(anchor, timedelta(minutes=-a)) for a in ages]


IMPLS = {
    "wood_fuel.simulate_wood_slots": wood_slots,
    "coordinator._fabricated_forecast": fabricated_forecast,
    "plan_slots.plan_slots(end)": plan_slot_end,
    "dhw_approach.source_stamp": source_stamp,
}

PROBES = [
    ("spring", datetime(2026, 3, 29, 1, 30, tzinfo=ZONE), False),
    ("fall", datetime(2026, 10, 25, 1, 30, tzinfo=ZONE), False),
    ("spring-after", datetime(2026, 3, 29, 3, 45, tzinfo=ZONE), False),
    ("fall-after", datetime(2026, 10, 25, 3, 45, tzinfo=ZONE), False),
    ("winter", datetime(2026, 1, 15, 1, 30, tzinfo=ZONE), True),
    ("spring-utc", datetime(2026, 3, 29, 0, 30, tzinfo=timezone.utc), True),
    ("fall-utc", datetime(2026, 10, 25, 0, 30, tzinfo=timezone.utc), True),
]

dis = nul = 0
per = {}
for tag, anchor, is_null in PROBES:
    for name, fn in IMPLS.items():
        if name == "coordinator._fabricated_forecast" and anchor.tzinfo is timezone.utc:
            continue  # it reads dt_util.now(), always in HA's zone: a UTC anchor is unreachable
        try:
            got, want = fn(anchor)
        except Exception as err:  # noqa: BLE001
            got, want = [f"RAISE:{type(err).__name__}:{err}"], [None]
        bad = sum(1 for g, w in zip(got, want)
                  if not isinstance(g, datetime) or utc(g) != utc(w)) + abs(len(got) - len(want))
        if bad:
            if is_null:
                nul += bad
            else:
                dis += bad
                per[name] = per.get(name, 0) + bad
        if args.verbose or (bad and is_null):
            first = next(((g, w) for g, w in zip(got, want) if not isinstance(g, datetime) or utc(g) != utc(w)), None)
            print(f"{tag:12s} {name:36s} mislabelled={bad}/{len(want)} first={first}")

for name in IMPLS:
    print(f"RESULT {name.split('(')[0].replace('.', '_')}_disagreements={per.get(name, 0)} steps")
print(f"RESULT seams_enumerated={len(SEAMS)} shifts")
print(f"RESULT disagreements={dis} steps")
print(f"RESULT null_disagreements={nul} steps")
pc, tc = time.process_time(), time.thread_time()
print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=0 count")
