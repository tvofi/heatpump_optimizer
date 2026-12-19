#!/usr/bin/env python3
"""D14-k3 (R12 pre-intake): what the nightly replay's sweep does not judge.

Run from the baseline export root:
    PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
      python3 <this file> --fixture tests/replay/synthetic-dhw-only.json [--step-minutes 60]

Wraps tests/replay.py:sweep (the replay's own entity read-back) so every record
also carries the entity's state_class, then runs tests/replay.py:run_fixture
in-process (the real coordinator cycle). Two metadata invariants the replay
lacks are judged over the records the replay itself sweeps:

  state_class_legal   HA's sensor rules: monetary -> only total; enum and
                      timestamp -> none; energy -> total or total_increasing;
                      temperature/power/frequency/irradiance/battery ->
                      measurement (or none).
  total_increasing    a TOTAL_INCREASING state never decreases between two
                      readable cycles except to 0 (HA reads any drop as a
                      meter reset and books the new value as fresh energy).

Count key: the state_class value the production entity object exposes
(entity.state_class / _attr_state_class) and the native_value it publishes --
never a label this harness sets.

unit_unjudged       entities whose device_class has no row in the table
                      tests/replay.py:inv_unit judges against (units_table()).

RESULT lines: unit_unjudged=<n>, replay_offenders=<sum of the replay's own invariant counts>
metadata_offenders=<state_class_legal + total_increasing>.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "tests"))
import replay as R  # noqa: E402

LEGAL = {
    "monetary": {"total"},
    "enum": {None},
    "timestamp": {None},
    "energy": {"total", "total_increasing"},
    "energy_storage": {"measurement"},
    "temperature": {"measurement"},
    "power": {"measurement"},
    "frequency": {"measurement"},
    "irradiance": {"measurement"},
    "battery": {"measurement"},
    "volume_storage": {"measurement"},
}

_orig_sweep = R.sweep
SEEN: list[list[dict]] = []


def sweep(entities, action, errors, t):
    records = _orig_sweep(entities, action, errors, t)
    by_id = {}
    for e in entities:
        eid = getattr(e, "entity_id", None) or getattr(e, "_attr_unique_id", repr(e))
        by_id[eid] = e
    for r in records:
        e = by_id.get(r["entity_id"])
        sc = getattr(e, "state_class", None) if e is not None else None
        if sc is None and e is not None:
            sc = getattr(e, "_attr_state_class", None)
        r["state_class"] = None if sc is None else str(getattr(sc, "value", sc))
        dc = r.get("device_class")
        r["device_class"] = None if dc is None else str(getattr(dc, "value", dc))
    SEEN.append(records)
    return records


R.sweep = sweep


def judge(cycles: list[list[dict]]) -> tuple[list[str], list[str]]:
    legal, mono = [], []
    flagged = set()
    last: dict[str, float] = {}
    for recs in cycles:
        for r in recs:
            eid, dc, sc = r["entity_id"], r.get("device_class"), r.get("state_class")
            allowed = LEGAL.get(dc) if dc else None
            if sc is not None and allowed is not None and sc not in allowed and eid not in flagged:
                flagged.add(eid)
                legal.append(f"{eid}: device_class {dc} with state_class {sc}")
            if sc == "total_increasing" and r["available"]:
                try:
                    v = float(r["state"])
                except (TypeError, ValueError):
                    continue
                p = last.get(eid)
                if p is not None and v < p - 1e-9 and v != 0.0:
                    mono.append(f"{eid}: {p} -> {v}")
                last[eid] = v
    return legal, mono


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fixture", type=Path, required=True)
    ap.add_argument("--step-minutes", type=int, default=None)
    args = ap.parse_args()
    out = R.run_fixture(args.fixture.resolve(), args.step_minutes)
    legal, mono = judge(SEEN)
    replay_total = sum(v for k, v in out["counts"].items() if k != "cycle_cost")
    print(f"fixture={out['fixture']} cycles={out['cycles']} entities={out['entities']}")
    print("replay_counts=" + json.dumps(out["counts"], sort_keys=True))
    sc_hist: dict[str, int] = {}
    for r in (SEEN[-1] if SEEN else []):
        k = f"{r.get('device_class')}/{r.get('state_class')}"
        sc_hist[k] = sc_hist.get(k, 0) + 1
    print("dc_sc_histogram=" + json.dumps(sc_hist, sort_keys=True))
    for o in legal[:20]:
        print("  state_class_legal:", o)
    for o in mono[:20]:
        print("  total_increasing:", o)
    print(f"RESULT replay_offenders={replay_total}")
    print(f"RESULT state_class_legal={len(legal)} total_increasing={len(mono)}")
    print(f"RESULT metadata_offenders={len(legal) + len(mono)}")
    # unit_unjudged: published (available) entities whose device_class has no
    # row in the table tests/replay.py:inv_unit judges against, so their unit
    # is never checked (monetary has its own rule and is excluded).
    table = R.units_table()
    unj = sorted({f"{r['entity_id']} ({r['device_class']}, {r.get('unit')!r})"
                  for recs in SEEN for r in recs
                  if r["available"] and r.get("device_class")
                  and r["device_class"] != "monetary"
                  and table.get(str(r["device_class"])) is None})
    for o in unj:
        print("  unit_unjudged:", o)
    print(f"RESULT unit_unjudged={len(unj)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
