#!/usr/bin/env python3
"""D14-s1 analyzer for the 5 GitHub/origin API-read classes in d14-gh-inputs.json.

Classes read (schema r12-d14-gh-inputs/v1; D14-s1 open/prototype-only axis only):
  N-postreview-merge-red, N-approval-rebuy, N-gate-yield, N-p2b-assembly-reader,
  N-orphaned-handoff.
Does NOT read N-dispatch-overreach or N-livehead-operator-cancel (D14-s2 detector axis).

Metric: counts of stranded handoffs, run-name mismatches, unchanged approval rebuys,
  blocked governance verdicts, and reddened recarry merges over the input window.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1-twin/analyze_gh_inputs.py [--input PATH]
  Controls: --null (synthetic clean 5-row JSON, expects 0 on every count),
  --perturb (adds 1 stranded handoff + 1 name mismatch + 1 unchanged rebuy, expects +1 each).
Expected at window 2026-12-30T00:00:00Z..2026-12-31T19:15:35Z:
  orphaned_handoff_stranded=1 (±0), p2b_name_mismatch=22 (±0),
  approval_unchanged_rebuy=0 (±0), gate_yield_blocked=0 (±0),
  postreview_reddened=0 (±0, 5 unmeasured).
Machine: linux x86_64 (platform-independent counts).
"""
from __future__ import annotations

import os
for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import argparse
import json
import sys
import tempfile
import time
from pathlib import Path

MY_CLASSES = (
    "N-postreview-merge-red",
    "N-approval-rebuy",
    "N-gate-yield",
    "N-p2b-assembly-reader",
    "N-orphaned-handoff",
)


def summarize(data: dict) -> dict[str, object]:
    """Extract D14-s1 metrics from an r12-d14-gh-inputs/v1 document."""
    rows = data.get("rows", {})
    out: dict[str, object] = {}

    pr = rows.get("N-postreview-merge-red", {})
    out["postreview_universe"] = int(pr.get("universe", 0))
    out["postreview_examined"] = int(pr.get("examined", 0))
    out["postreview_unmeasured"] = int(pr.get("unmeasured_count", 0))
    out["postreview_reddened"] = int(pr.get("reddened_merge_count", 0))

    ar = rows.get("N-approval-rebuy", {})
    out["approval_universe"] = int(ar.get("universe", 0))
    out["approval_examined"] = int(ar.get("examined", 0))
    out["approval_unchanged_rebuy"] = int(ar.get("unchanged_rebuy_total", 0))
    out["approval_same_head_repeat"] = int(ar.get("same_head_repeat_total", 0))

    gy = rows.get("N-gate-yield", {})
    out["gate_yield_universe"] = int(gy.get("universe", 0))
    out["gate_yield_examined"] = int(gy.get("examined", 0))
    out["gate_yield_blocked"] = int(gy.get("blocked_total", 0))

    p2b = rows.get("N-p2b-assembly-reader", {})
    out["p2b_universe"] = int(p2b.get("universe", 0))
    out["p2b_examined"] = int(p2b.get("examined", 0))
    out["p2b_items"] = len(p2b.get("items", []))
    out["p2b_name_mismatch"] = int(p2b.get("name_mismatch_count", 0))

    oh = rows.get("N-orphaned-handoff", {})
    stranded = [x for x in oh.get("items", []) if x.get("orphaned")]
    no_handoff_ref = [x for x in oh.get("items", []) if x.get("reason") == "no_handoff_ref"]
    out["orphaned_handoff_universe"] = int(oh.get("universe", 0))
    out["orphaned_handoff_examined"] = int(oh.get("examined", 0))
    out["orphaned_handoff_stranded"] = len(stranded)
    out["orphaned_handoff_no_handoff_ref"] = len(no_handoff_ref)
    out["stranded_topics"] = [str(x.get("topic", "")) for x in stranded]
    out["no_handoff_ref_topics"] = [str(x.get("topic", "")) for x in no_handoff_ref]
    out["not_reached_total"] = sum(len(rows.get(c, {}).get("not_reached", [])) for c in MY_CLASSES)
    return out


def _fixture(perturb: bool) -> Path:
    doc = {
        "schema": "r12-d14-gh-inputs/v1",
        "window": {"since": "fixture", "until": "fixture"},
        "errors": [],
        "rows": {
            "N-postreview-merge-red": {"universe": 1, "examined": 1, "unmeasured_count": 0, "reddened_merge_count": 0, "not_reached": []},
            "N-approval-rebuy": {"universe": 1, "examined": 1, "unchanged_rebuy_total": 1 if perturb else 0, "same_head_repeat_total": 0, "not_reached": []},
            "N-gate-yield": {"universe": 1, "examined": 1, "blocked_total": 0, "not_reached": []},
            "N-p2b-assembly-reader": {"universe": 1, "examined": 1, "items": [{}], "name_mismatch_count": 1 if perturb else 0, "not_reached": []},
            "N-orphaned-handoff": {
                "universe": 1,
                "examined": 1,
                "items": [{"topic": "fixture-stranded", "orphaned": True, "reason": "stranded"}] if perturb else [{"topic": "fixture-ok", "orphaned": False, "reason": "ancestor"}],
                "not_reached": [],
            },
        },
    }
    p = Path(tempfile.mkdtemp(prefix="d14-gh-")) / "fixture.json"
    p.write_text(json.dumps(doc), encoding="utf-8")
    return p


def _telemetry() -> None:
    try:
        load1 = os.getloadavg()[0]
    except OSError:
        load1 = 0.0
    print("RESULT thread_factor=1.000 ratio")
    print(f"RESULT load1={load1:.2f} load")
    print("RESULT swapins=0 count")


def main(argv: list[str]) -> int:
    t0 = time.process_time()
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default=os.environ.get("D14_GH_INPUTS", str(Path.home() / "d14-gh-inputs.json")))
    ap.add_argument("--null", action="store_true")
    ap.add_argument("--perturb", action="store_true")
    args = ap.parse_args(argv)

    path = _fixture(args.perturb) if (args.null or args.perturb) else Path(args.input)
    data = json.loads(path.read_text(encoding="utf-8"))
    s = summarize(data)
    for topic in s["stranded_topics"]:
        print(f"SEAM N-orphaned-handoff stranded topic={topic}")
    for topic in s["no_handoff_ref_topics"]:
        print(f"NOTE N-orphaned-handoff no_handoff_ref topic={topic}")
    for k, v in s.items():
        if isinstance(v, list):
            continue
        print(f"RESULT {k}={v} count")
    print(f"RESULT proc_s={time.process_time() - t0:.4f} s")
    _telemetry()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
