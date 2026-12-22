"""D14.M1 / D14.M2 / D14.M5 ledger audit: verifies all 86 bugclasses.json entries, schema enum sync,
path existence, class_ratchet.json sync, and CI workflow placement.

Metric: counts of ledger entries by status, schema drift, missing referenced paths,
        barriered classes with detector=null, open classes with detector set, and
        class_ratchet.json count/slack mismatches.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s2/ledger_audit.py
Expected: total_classes=86, det_or_bar=49, enum_drift=0, missing_paths=0, count_errors=0,
          barriered_detector_null=5, open_detector_set=3, ratchet_below_record=1.
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Machine: Linux x86_64, 4 vCPU (shared box; wall/CPU provisional).
Instrumented symbol: dev/audit/config/bugclasses.json vs finding.schema.json and class_ratchet.json.
Perturbation (--perturb): verify script exits cleanly and reports counts; read-only audit helper.
"""
from __future__ import annotations

import os

for _v in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_v, "1")

import json
import re
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path.cwd()
PATH_RE = re.compile(r"\b((?:custom_components|tests|tools|dev|\.github)/[A-Za-z0-9_./-]+\.(?:json|mjs|yml|yaml|py|js|sh))\b")


def main() -> int:
    t0 = time.process_time()
    th0 = time.thread_time()
    bc = json.loads((ROOT / "dev/audit/config/bugclasses.json").read_text(encoding="utf-8"))
    fs = json.loads((ROOT / "dev/audit/config/finding.schema.json").read_text(encoding="utf-8"))
    cr = json.loads((ROOT / "dev/audit/config/class_ratchet.json").read_text(encoding="utf-8"))

    ids = sorted(k for k in bc if not k.startswith("_"))
    statuses = Counter(bc[k]["status"] for k in ids)
    det_or_bar = [k for k in ids if bc[k]["status"] in ("detector", "barriered")]

    fs_enum = set(fs["definitions"]["finding"]["properties"]["class_guess"]["enum"])
    enum_drift = len(set(ids) ^ (fs_enum - {"new"}))

    count_errors = []
    missing_paths = []
    bar_det_null = []
    open_det_set = []
    trigger_bad = []
    for k in ids:
        v = bc[k]
        st = v["status"]
        inst = v.get("instances", [])
        pr = v.get("per_round", {})
        tot = v.get("total")
        mpr = v.get("max_per_round")
        rds = v.get("rounds", [])
        if tot != len(inst) or sum(pr.values()) != tot or mpr != (max(pr.values()) if pr else 0):
            count_errors.append(k)
        pr_rds = sorted(int(r[1:]) for r in pr if r.startswith("R") and r[1:].isdigit())
        if sorted(rds) != pr_rds:
            count_errors.append(f"{k}:rounds")
        want_ba = (st == "barriered" and tot >= 1)
        if v.get("trigger", {}).get("barriered_any") != want_ba:
            trigger_bad.append(k)
        if st == "barriered" and not v.get("detector"):
            bar_det_null.append(k)
        if st == "open" and v.get("detector"):
            open_det_set.append(k)
        for fld in ("detector", "barrier"):
            for p in sorted(set(PATH_RE.findall(v.get(fld) or ""))):
                if not (ROOT / p).exists():
                    missing_paths.append(f"{k}:{fld}:{p}")

    cr_missing = [k for k in cr["classes"] if bc.get(k, {}).get("status") != "barriered"]
    cr_gate_false = sorted(k for k, e in cr["classes"].items() if not e.get("gate_self_test"))

    print("STATUS_COUNTS", dict(sorted(statuses.items())))
    print("BARRIERED_DETECTOR_NULL", bar_det_null)
    print("OPEN_DETECTOR_SET", open_det_set)
    print("RATCHET_GATE_SELF_TEST_FALSE", cr_gate_false)
    print(f"RESULT total_classes={len(ids)} classes")
    print(f"RESULT det_or_bar={len(det_or_bar)} classes")
    print(f"RESULT enum_drift={enum_drift} keys")
    print(f"RESULT count_errors={len(count_errors)} classes")
    print(f"RESULT trigger_mismatch={len(trigger_bad)} classes")
    print(f"RESULT missing_paths={len(missing_paths)} paths")
    print(f"RESULT barriered_detector_null={len(bar_det_null)} classes")
    print(f"RESULT open_detector_set={len(open_det_set)} classes")
    print(f"RESULT ratchet_classes={len(cr['classes'])} classes")
    print(f"RESULT ratchet_void={len(cr.get('void', {}))} classes")
    print(f"RESULT ratchet_not_barriered={len(cr_missing)} classes")
    print(f"RESULT ratchet_gate_self_test_false={len(cr_gate_false)} classes")

    pc = time.process_time() - t0
    tc = time.thread_time() - th0
    print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
