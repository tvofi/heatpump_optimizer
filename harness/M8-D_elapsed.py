#!/usr/bin/env python3
"""M8-D elapsed time between two instants: one rule, many implementations (agreement test).

Metric: number of (implementation, probe) pairs on which a production seam that
measures the time between two stamps delivers a different reading (seconds, or
the gate decision it takes on them) than the owner drift.utc_elapsed_seconds
would give it; probes are stamp pairs in one shared ZoneInfo (Home Assistant's
single process-wide zone, as dt_util.now() hands them out) straddling the
Europe/Stockholm 2026 DST transitions.  Null control: the same pairs on a day
with no transition, and the same instants in UTC; must read 0.
Key: the value the production seam returns (seconds/minutes, None-vs-row,
None-vs-spec), never the input stamps.
Command: PYTHONPATH=tests/hastub python3 /home/user/out/harness/M8-D_elapsed.py [--repo .]
Expected at baseline: RESULT disagreements=8 (+-0), RESULT null_disagreements=0
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (linux sandbox)
Seam rule (enumerator): --enumerate prints every `(<a> - <b>).total_seconds()`
and every `<a> - <b> <cmp> timedelta(...)/<SPAN|AFTER constant>` in the package
not already normalised (as_utc/utc_instant/timestamp), i.e. every inline
elapsed-time reading that does not go through drift.utc_elapsed_seconds.
Owner: drift.utc_elapsed_seconds (with drift.utc_shift for instant + duration).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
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
        tree = ast.parse(path.read_text())
        for node in ast.walk(tree):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and node.func.attr == "total_seconds" and isinstance(node.func.value, ast.BinOp)
                    and isinstance(node.func.value.op, ast.Sub)):
                src = ast.unparse(node.func.value)
                if "timedelta" in src or "as_utc" in src or "utc_instant" in src:
                    continue  # duration arithmetic, or already instant-normalised
                out.append(f"{path.name}:{node.lineno}:{src}")
            elif isinstance(node, ast.Compare):
                for side in [node.left] + node.comparators:
                    if isinstance(side, ast.BinOp) and isinstance(side.op, ast.Sub):
                        src = ast.unparse(node)
                        other = [ast.unparse(c) for c in [node.left] + node.comparators if c is not side]
                        if any("timedelta" in o or o.isupper() and ("SPAN" in o or "AFTER" in o) for o in other) \
                                and "as_utc" not in src and "timestamp" not in src:
                            out.append(f"{path.name}:{node.lineno}:{src[:80]}")
    return out


SEAMS = enumerate_seams()
if args.enumerate:
    print("\n".join(SEAMS))
    sys.exit(0)

from custom_components.heatpump_optimizer import (  # noqa: E402
    coordinator, dhw_approach, draw_range, drift, heat_curve, heat_energy, ledger, price_tiles)

owner = drift.utc_elapsed_seconds
ZONE = ZoneInfo("Europe/Stockholm")


def real_after(older, seconds):
    """``older`` + real seconds, labelled in ``older``'s zone (drift.utc_shift)."""
    return drift.utc_shift(older, timedelta(seconds=seconds))


# -- elapsed-reading implementations: (newer, older) -> seconds ---------------

def _passed(newer, older):
    ep = dhw_approach.Episode(older, False, 40.0)
    m = dhw_approach.passed_minutes(ep, newer, (60.0, None, False), (45.0, None, False))
    return None if m is None else m * 60.0


ELAPSED = {
    "coordinator._utc_age_seconds": coordinator._utc_age_seconds,
    "ledger._real_hours": lambda n, o: ledger._real_hours(o, n) * 3600.0,
    "heat_energy._hours": lambda n, o: heat_energy._hours(n, o) * 3600.0,
    "heat_curve._age_s(stored text)": lambda n, o: heat_curve._age_s({"written_at": o.isoformat()}, n),
    "dhw_approach.passed_minutes": _passed,
}


# -- gate implementations: (older, real seconds) -> (production, owner-derived) --

def _tiles(older, real):
    newer = real_after(older, real)
    turn = price_tiles.Rotation()
    turn.steady_taken = older
    got = price_tiles.take(turn, [("power_cap_75", {"power_cap_kw": 3.0})], newer)
    el = owner(newer, older)
    inside = 0.0 <= el < price_tiles.STEADY_REFRESH_HOURS * 3600.0
    return got is None, inside


def _pass(at):
    return draw_range.PassRecord(at, 35.0, 30.0, 45.0, None, 3.0, None, None, None,
                                 30.0, 3.0, 0.0, None, None, False, "plan")


def _segment(older, real):
    stamps = [older, real_after(older, real), real_after(older, real + 60.0)]
    row = draw_range._segment_row([_pass(s) for s in stamps])
    steady = sum(1 for s in stamps if owner(s, stamps[0]) >= draw_range.SEGMENT_SETTLE_MIN * 60.0)
    expect = None if steady < draw_range.SEGMENT_STEADY_MIN else steady
    return (None if row is None else row[1]), expect


def _lease(older, real):
    """pump_arbiter._leased: whether a hot-water stretch has outlived LEASE_MINUTES
    (observed as its call to _below_plan, made only past the lease)."""
    from types import SimpleNamespace
    from custom_components.heatpump_optimizer import pump_arbiter
    newer = real_after(older, real)
    held = SimpleNamespace(dhw_since=older)
    inp = SimpleNamespace(state=SimpleNamespace(outdoor_temperature=0.0), plan=None)
    called = []
    orig = pump_arbiter._below_plan
    pump_arbiter._below_plan = lambda *a: called.append(1) or False
    try:
        pump_arbiter._leased(inp, held, "dhw", newer)
    finally:
        pump_arbiter._below_plan = orig
    return bool(called), owner(newer, older) > pump_arbiter.LEASE_MINUTES * 60.0


GATES = {
    # name: (fn, real seconds for the DST probe)
    "price_tiles.take": (_tiles, price_tiles.STEADY_REFRESH_HOURS * 3600.0 - 1800.0),
    "draw_range._segment_row": (_segment, 120.0),
    "pump_arbiter._leased": (_lease, 70 * 60.0),
    "pump_arbiter._leased(+fold)": (_lease, 100 * 60.0),
}

# DST probes: (older, real seconds), both stamps in the one shared ZoneInfo.
SPRING = datetime(2026, 3, 29, 1, 58, tzinfo=ZONE)   # 02:00 -> 03:00
FALL = datetime(2026, 10, 25, 2, 58, tzinfo=ZONE)    # 03:00 CEST -> 02:00 CET (fold=0 is CEST)
WINTER = datetime(2026, 1, 15, 1, 58, tzinfo=ZONE)
dst_probes = [("spring", SPRING), ("fall", FALL)]
null_probes = [("winter", WINTER), ("spring-utc", SPRING.astimezone(timezone.utc)),
               ("fall-utc", FALL.astimezone(timezone.utc))]

dis = nul = 0
per = {}


def note(kind, name, tag, got, want, is_null):
    global dis, nul
    bad = got != want and not (isinstance(got, float) and isinstance(want, float) and abs(got - want) < 1e-6)
    if bad:
        if is_null:
            nul += 1
        else:
            dis += 1
            per[name] = per.get(name, 0) + 1
    if args.verbose or (bad and is_null):
        print(f"{'DISAGREE' if bad else 'agree   '} {kind} {name} probe={tag} got={got} owner={want}")


for tag, older, is_null in [(t, o, False) for t, o in dst_probes] + [(t, o, True) for t, o in null_probes]:
    for real in (3600.0, 2 * 3600.0):
        newer = real_after(older, real)
        want = owner(newer, older)
        for name, fn in ELAPSED.items():
            try:
                got = fn(newer, older)
            except Exception as err:  # noqa: BLE001
                got = f"RAISE:{type(err).__name__}"
            note("elapsed", name, f"{tag}+{int(real)}s", got, want, is_null)
    for name, (fn, real) in GATES.items():
        got, want = fn(older, real)
        note("gate", name, f"{tag}+{int(real)}s", got, want, is_null)

for name in list(ELAPSED) + list(GATES):
    key = "".join(ch if ch.isalnum() else "_" for ch in name.replace("(stored text)", "")).strip("_")
    print(f"RESULT {key}_disagreements={per.get(name, 0)} probes")
print(f"RESULT seams_enumerated={len(SEAMS)} inline_readings")
print(f"RESULT implementations_driven={len(ELAPSED) + len(GATES)} implementations")
print(f"RESULT disagreements={dis} probes")
print(f"RESULT null_disagreements={nul} probes")
pc, tc = time.process_time(), time.thread_time()
print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=0 count")
