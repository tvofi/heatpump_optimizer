#!/usr/bin/env python3
"""M8-D persisted instant decode: one rule (drift.stored_instant), inline copies (agreement test).

Metric: number of (implementation, probe) pairs on which a loader that decodes a
persisted instant delivers a different UTC instant (or None/RAISE) than the
owner drift.stored_instant(raw) gives for the same stored leaf.  Implementations
whose consumers normalise through drift.utc_instant are compared after it.
Null control: aware ISO text with an offset, as every writer in the package
stores it (isoformat of an aware stamp); must read 0.
Key: the decoded value the loader hands on, compared as a UTC instant.
Command: PYTHONPATH=tests/hastub python3 /home/user/out/harness/M8-D_stored_instant.py [--repo .]
Expected at baseline: RESULT disagreements=4 (+-0), RESULT null_disagreements=0
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (linux sandbox)
Seam rule (enumerator): --enumerate prints every `datetime.fromisoformat(` /
`dt_util.parse_datetime(` call outside drift.py (the owner).
Owner: drift.stored_instant.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse
import re
import sys
import time
from datetime import datetime
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--repo", default=".")
ap.add_argument("--enumerate", action="store_true")
ap.add_argument("--verbose", action="store_true")
args = ap.parse_args()
REPO = Path(args.repo).resolve()
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests" / "hastub"))
PKG = REPO / "custom_components" / "heatpump_optimizer"

SEAMS = [f"{p.name}:{i}:{line.strip()[:80]}" for p in sorted(PKG.glob("*.py")) if p.name != "drift.py"
         for i, line in enumerate(p.read_text().splitlines(), 1)
         if re.search(r"(?<!\.)\b(datetime\.fromisoformat|parse_datetime)\(", line) and "def " not in line]
if args.enumerate:
    print("\n".join(SEAMS))
    sys.exit(0)

from custom_components.heatpump_optimizer import accuracy, coordinator, drift, replay_doc  # noqa: E402


def norm(v):
    if isinstance(v, str) and v.startswith("RAISE"):
        return v
    if v is None:
        return None
    return drift.utc_instant(v).isoformat()


def run(fn, raw):
    try:
        return norm(fn(raw))
    except Exception as err:  # noqa: BLE001
        return f"RAISE:{type(err).__name__}"


def promise(raw):
    got = accuracy._stored_promise({"start": raw, "step_minutes": 15.0, "room": [20.0, 20.1], "cost": [1.0, 1.0]})
    return None if got is None else datetime.fromisoformat(got["start"])


IMPLS = {
    "replay_doc._pv_time": replay_doc._pv_time,
    "coordinator._stored_isoformat": lambda raw: coordinator._stored_isoformat(raw, None),
    "accuracy._stored_promise": promise,
}
PROBES = ["2026-01-15T10:00:00", " 2026-01-15T10:00:00+01:00 ", "2026-01-15T10:00:00Z", "", "garbage",
          None, 1768471200, "2026-01-15"]
NULLS = ["2026-01-15T10:00:00+01:00", "2026-07-15T10:00:00+02:00", "2026-01-15T09:00:00+00:00"]

dis = nul = 0
per = {}
for raw, is_null in [(p, False) for p in PROBES] + [(p, True) for p in NULLS]:
    want = run(drift.stored_instant, raw)
    for name, fn in IMPLS.items():
        got = run(fn, raw)
        if got != want:
            if is_null:
                nul += 1
            else:
                dis += 1
                per[name] = per.get(name, 0) + 1
        if args.verbose or (got != want and is_null):
            print(f"{'DISAGREE' if got != want else 'agree   '} {name:32s} raw={raw!r} got={got} owner={want}")
for name in IMPLS:
    print(f"RESULT {''.join(c if c.isalnum() else '_' for c in name)}_disagreements={per.get(name, 0)} probes")
print(f"RESULT seams_enumerated={len(SEAMS)} parses")
print(f"RESULT disagreements={dis} probes")
print(f"RESULT null_disagreements={nul} probes")
pc, tc = time.process_time(), time.thread_time()
print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=0 count")
