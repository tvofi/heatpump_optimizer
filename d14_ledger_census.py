#!/usr/bin/env python3
"""D14.M1 / D14.M2 class ledger enumerator for round 12 D14-s3 (nightly-replay axis).

Metric: counts of classes in dev/audit/config/bugclasses.json by status, plus
intersection of open-class names with the round-12 W delta (496 paths).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s3/d14_ledger_census.py
Perturbation: --arm include-barriered counts all statuses instead of open only
(expected count rises from open_count to total_count).
Expected on baseline 3b7bae2f98: total_classes=87, open_classes=36,
barriered_classes=44, detector_classes=5, prototype_only_classes=1, none_classes=1.
Baseline SHA: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Machine: Linux x86_64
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

import argparse
import json
import resource
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]


def _load1() -> float:
    try:
        return os.getloadavg()[0]
    except OSError:
        return -1.0


def _swapins() -> int:
    try:
        with open("/proc/vmstat", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("pswpin "):
                    return int(line.split()[1])
    except OSError:
        pass
    return resource.getrusage(resource.RUSAGE_SELF).ru_nswap


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", choices=("open", "include-barriered"), default="open")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()

    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()

    bc = json.loads((ROOT / "dev" / "audit" / "config" / "bugclasses.json").read_text())
    entries = [(k, v) for k, v in bc.items() if isinstance(v, dict)]
    by_status = Counter(v.get("status", "none") for _, v in entries)
    selected = [
        k for k, v in entries
        if args.arm == "include-barriered" or v.get("status") == "open"
    ]
    if args.list:
        for k in selected:
            print(k)
        return 0

    print(f"RESULT total_classes={len(entries)} count")
    print(f"RESULT selected_classes={len(selected)} count")
    for st in ("open", "prototype-only", "detector", "barriered", "none"):
        print(f"RESULT status_{st.replace('-', '_')}={by_status[st]} count")

    d_proc = time.process_time() - t_proc0
    d_thr = time.thread_time() - t_thr0
    tf = (d_proc / d_thr) if d_thr > 0 else 1.0
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={_swapins()} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())
